#!/usr/bin/env python3
"""Foveated <=512-Character / <=512-UTF8-Byte Spike-Externalization Card & Hardened Collar.

Hardened against boundary, schema, and callback exploits:
  L0: action='STOP' requires check_class='HARD_WALL' and permanently HALTS the session
      (all subsequent resolve() calls fail closed as SESSION_ALREADY_HALTED_BY_HARD_WALL).
      Conversely, check_class='HARD_WALL' is ONLY valid with action='STOP'.
  L1: SpikeTelemetry rejects non-finite (NaN/inf) or negative entropy/margin/oscillations
      fail-closed (raises ValueError).
  L2: FoveatedSpikeCard enforces BOTH <=512 chars AND <=512 UTF-8 bytes on RAW inputs
      (no leading/trailing whitespace smuggling), forbids ALL Unicode line/control/format
      characters (Cc/Cf/Zl/Zp including \\x00, \\x0b, \\x0c, \\x85, \\u2028, \\u2029, \\u200b, \\ufeff),
      and hashes ALL Unicode alphanumeric tokens (len >= 1) so short technical seams
      ('L0 -> L1', 'db / io', 'v1 vs v2', 'α -> β') NEVER collide to sha256('').
  L3: Anti-Soothing Collar requires strict `type(res) is bool` from class0_check_fn
      (rejecting truthy strings like 'FAIL', dicts like {'passed': False}, and ints like
      exit-code 1!), catches exceptions fail-closed inside a re-entrancy lock, requires
      finite non-negative entropies, uses float tolerance 1e-12 on entropy drop (fixing
      0.30 - 0.20 = 0.09999999999999998), and enforces an absolute post-entropy ceiling
      (max_post_entropy_for_damp) so 10.0 -> 9.8 cannot claim DAMPED.
  L4: Runtime `isinstance(card, FoveatedSpikeCard)` check, defensive copy of returned
      receipts so callers cannot mutate history, re-entrancy guard against hostile callbacks,
      optional audited `check_registry` binding check_id -> callable, per-seam 2-strike lock,
      and hard total-spike budget cap.
"""

from __future__ import annotations

import copy
import hashlib
import math
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

MAX_CARD_CHARS = 512
MAX_CARD_UTF8_BYTES = 512
VALID_ACTIONS = frozenset({"DAMP", "TEST", "STOP"})
VALID_CHECK_CLASSES = frozenset({"CLASS_0", "HARD_WALL", "PROSE_ONLY"})
FLOAT_TOL = 1e-12
FORBIDDEN_INVISIBLE_CHARS = frozenset({
    "\u034f",  # Combining Grapheme Joiner
    "\u115f",  # Hangul Choseong Filler
    "\u1160",  # Hangul Jungseong Filler
    "\u2800",  # Braille Pattern Blank
    "\u3164",  # Hangul Filler
    "\uffa0",  # Halfwidth Hangul Filler
})
SEAM_TOKEN_RE = re.compile(r"==|!=|<=|>=|<|>|&&|\|\||[^\W_]+", flags=re.UNICODE)


class SprawlRejectedError(ValueError):
    """Raised when a spike card exceeds MAX_CARD_CHARS or MAX_CARD_UTF8_BYTES."""


class CardSchemaError(ValueError):
    """Raised when a spike card violates schema, control-char, or action/class invariants."""


class TelemetryError(ValueError):
    """Raised on non-finite (NaN/inf) or out-of-domain telemetry values."""


def _validate_finite_nonneg(name: str, val: Any) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise TelemetryError(f"{name} must be a real number, got {type(val).__name__}")
    fval = float(val)
    if not math.isfinite(fval) or fval < 0.0:
        raise TelemetryError(f"{name} must be finite and >= 0, got {val!r}")
    return fval + 0.0


def _validate_single_line_text(fname: str, val: Any) -> str:
    if not isinstance(val, str):
        raise CardSchemaError(f"Field {fname!r} must be a str")
    try:
        raw_bytes = val.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise CardSchemaError(f"Field {fname!r} contains invalid Unicode surrogate/encoding") from exc
    if len(val) > MAX_CARD_CHARS or len(raw_bytes) > MAX_CARD_UTF8_BYTES:
        raise SprawlRejectedError(
            f"Raw field {fname!r} exceeds cap ({len(val)} chars, {len(raw_bytes)} UTF-8 bytes)"
        )
    if val != val.strip():
        raise CardSchemaError(f"Field {fname!r} must not have leading/trailing whitespace")
    if not val:
        raise CardSchemaError(f"Field {fname!r} must be non-empty")
    for ch in val:
        cat = unicodedata.category(ch)
        if (
            cat in ("Cc", "Cf", "Zl", "Zp", "Cs")
            or ch in FORBIDDEN_INVISIBLE_CHARS
            or ch in ("\n", "\r", "\v", "\f", "\x85", "\u2028", "\u2029")
        ):
            raise CardSchemaError(
                f"Field {fname!r} contains forbidden control/line/invisible char U+{ord(ch):04X} ({cat})"
            )
    if len(val.splitlines()) != 1:
        raise CardSchemaError(f"Field {fname!r} must be strictly single-line")
    return val


@dataclass(frozen=True)
class SpikeTelemetry:
    """Observable pre-externalization tension signals (fail-closed on NaN/inf/negative)."""
    entropy_bits: float
    top1_top2_margin: float
    vl_contradiction: bool = False
    repeat_oscillations: int = 0

    def __post_init__(self) -> None:
        _validate_finite_nonneg("entropy_bits", self.entropy_bits)
        _validate_finite_nonneg("top1_top2_margin", self.top1_top2_margin)
        if not isinstance(self.vl_contradiction, bool):
            raise TelemetryError("vl_contradiction must be a strict bool")
        if isinstance(self.repeat_oscillations, bool) or not isinstance(self.repeat_oscillations, int) or self.repeat_oscillations < 0:
            raise TelemetryError("repeat_oscillations must be a non-negative int")

    def triggered(
        self,
        entropy_thresh: float = 0.70,
        margin_thresh: float = 0.15,
        osc_thresh: int = 2,
    ) -> Tuple[bool, List[str]]:
        _validate_finite_nonneg("entropy_thresh", entropy_thresh)
        _validate_finite_nonneg("margin_thresh", margin_thresh)
        reasons: List[str] = []
        if self.vl_contradiction:
            reasons.append("VL_CONTRADICTION")
        if self.entropy_bits + FLOAT_TOL >= entropy_thresh:
            reasons.append("HIGH_ENTROPY")
        if self.top1_top2_margin <= margin_thresh + FLOAT_TOL:
            reasons.append("NARROW_MARGIN")
        if self.repeat_oscillations >= osc_thresh:
            reasons.append("LOOP_OSCILLATION")
        return (len(reasons) > 0, reasons)


@dataclass(frozen=True)
class FoveatedSpikeCard:
    """Immutable, <=512-char and <=512-UTF8-byte 4-field spike card."""
    spike: str
    seam: str
    check: str
    action: str
    check_class: str = "CLASS_0"
    check_id: Optional[str] = None

    def __post_init__(self) -> None:
        _validate_single_line_text("spike", self.spike)
        _validate_single_line_text("seam", self.seam)
        _validate_single_line_text("check", self.check)
        if self.check_id is not None:
            _validate_single_line_text("check_id", self.check_id)
        if self.action not in VALID_ACTIONS:
            raise CardSchemaError(f"Invalid action {self.action!r}; must be in {sorted(VALID_ACTIONS)}")
        if self.check_class not in VALID_CHECK_CLASSES:
            raise CardSchemaError(f"Invalid check_class {self.check_class!r}")
        # Strict action <-> check_class binding (closes PROSE_ONLY+STOP and HARD_WALL+DAMP/TEST bypasses)
        if self.action == "STOP" and self.check_class != "HARD_WALL":
            raise CardSchemaError("action='STOP' requires check_class='HARD_WALL'")
        if self.check_class == "HARD_WALL" and self.action != "STOP":
            raise CardSchemaError("check_class='HARD_WALL' is only valid with action='STOP'")

        rendered = self.render()
        if len(rendered) > MAX_CARD_CHARS or len(rendered.encode("utf-8")) > MAX_CARD_UTF8_BYTES:
            raise SprawlRejectedError(
                f"Rendered spike card exceeds hard cap "
                f"({len(rendered)} chars / {len(rendered.encode('utf-8'))} UTF-8 bytes > {MAX_CARD_CHARS})"
            )

    def render(self) -> str:
        return (
            f"SPIKE: {self.spike}\n"
            f"SEAM: {self.seam}\n"
            f"CHECK: {self.check}\n"
            f"ACTION: {self.action}"
        )

    @property
    def char_count(self) -> int:
        return len(self.render())

    @property
    def utf8_byte_count(self) -> int:
        return len(self.render().encode("utf-8"))

    def seam_fingerprint(self) -> str:
        """Canonical normalized seam fingerprint keeping ALL Unicode alnum tokens AND comparison operators.

        Preserving ==, !=, <=, >=, <, >, &&, || prevents opposite predicates ('x == 0' vs 'x != 0')
        from colliding while still collapsing pure word-order rewordings.
        """
        nfkc = unicodedata.normalize("NFKC", self.seam).casefold()
        tokens = sorted(set(SEAM_TOKEN_RE.findall(nfkc)))
        key = " ".join(tokens) if tokens else re.sub(r"\s+", " ", nfkc).strip()
        return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


@dataclass
class SpikeCollarSession:
    """Tracks anti-soothing, hard-wall halt, & anti-doom-loop state across a task."""
    max_strikes_per_seam: int = 2
    max_total_spikes: int = 6
    min_entropy_drop_for_damp: float = 0.10
    max_post_entropy_for_damp: float = 0.50
    check_registry: Optional[Dict[str, Callable[[], bool]]] = None
    seam_strikes: Dict[str, int] = field(default_factory=dict)
    total_spikes: int = 0
    halted: bool = False
    _in_resolve: bool = field(default=False, repr=False)
    history: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if isinstance(self.max_strikes_per_seam, bool) or not isinstance(self.max_strikes_per_seam, int) or self.max_strikes_per_seam < 1:
            raise TelemetryError("max_strikes_per_seam must be a positive int")
        if isinstance(self.max_total_spikes, bool) or not isinstance(self.max_total_spikes, int) or self.max_total_spikes < 1:
            raise TelemetryError("max_total_spikes must be a positive int")
        self.min_entropy_drop_for_damp = _validate_finite_nonneg("min_entropy_drop_for_damp", self.min_entropy_drop_for_damp)
        self.max_post_entropy_for_damp = _validate_finite_nonneg("max_post_entropy_for_damp", self.max_post_entropy_for_damp)

    def _record(self, rec: Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(rec.get("delta_entropy"), float) and rec["delta_entropy"] == 0.0:
            rec["delta_entropy"] = 0.0
        self.history.append(copy.deepcopy(rec))
        return copy.deepcopy(rec)

    def resolve(
        self,
        card: FoveatedSpikeCard,
        entropy_pre: float,
        entropy_post: float,
        class0_check_fn: Optional[Callable[[], bool]] = None,
    ) -> Dict[str, Any]:
        """Apply hardened Layer-0..4 collar rules to a rot-free 3rd-party spike card."""
        if self._in_resolve:
            raise RuntimeError("Re-entrant resolve() call forbidden")
        if not isinstance(card, FoveatedSpikeCard):
            raise TypeError(f"card must be a FoveatedSpikeCard instance, got {type(card).__name__}")
        h_pre = _validate_finite_nonneg("entropy_pre", entropy_pre)
        h_post = _validate_finite_nonneg("entropy_post", entropy_post)

        # Layer 0: If session was already halted by a hard wall, fail closed forever
        if self.halted:
            return self._record({
                "accepted": False,
                "status": "SESSION_ALREADY_HALTED_BY_HARD_WALL",
                "seam_fp": card.seam_fingerprint(),
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(h_pre - h_post, 6),
                "class0_passed": None,
                "escalate": True,
            })

        fp = card.seam_fingerprint()
        delta_h = h_pre - h_post

        # Layer 0: Hard Wall STOP — permanently halts session (does NOT consume work budget)
        if card.action == "STOP":
            self.halted = True
            return self._record({
                "accepted": True,
                "status": "HALT_RESPECT_HARD_WALL",
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": None,
                "escalate": False,
            })

        # Layer 4: Hard total spike budget cap (checked BEFORE counting or executing!)
        if self.total_spikes >= self.max_total_spikes:
            return self._record({
                "accepted": False,
                "status": "BUDGET_EXHAUSTED_HALT_DOOM_LOOP",
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": None,
                "escalate": True,
            })

        # Layer 4: Per-seam 2-strike breaker
        if self.seam_strikes.get(fp, 0) >= self.max_strikes_per_seam:
            return self._record({
                "accepted": False,
                "status": "SEAM_2STRIKE_LOCKED_ESCALATE",
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": None,
                "escalate": True,
            })

        # Resolve audited check callable (if check_registry is configured, require check_id binding!)
        resolved_fn = class0_check_fn
        if self.check_registry is not None:
            if card.check_id is None or card.check_id not in self.check_registry:
                self.total_spikes += 1
                self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
                return self._record({
                    "accepted": False,
                    "status": "REJECTED_UNREGISTERED_CHECK_ID",
                    "seam_fp": fp,
                    "char_count": card.char_count,
                    "utf8_byte_count": card.utf8_byte_count,
                    "delta_entropy": round(delta_h, 6),
                    "class0_passed": False,
                    "escalate": self.seam_strikes[fp] >= self.max_strikes_per_seam,
                })
            resolved_fn = self.check_registry[card.check_id]

        # Layer 3: Anti-Soothing Collar — PROSE_ONLY or missing/non-callable check cannot pass
        if card.check_class != "CLASS_0" or not callable(resolved_fn):
            self.total_spikes += 1
            self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
            return self._record({
                "accepted": False,
                "status": "REJECTED_PROSE_ONLY_SOOTHING",
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": False,
                "escalate": self.seam_strikes[fp] >= self.max_strikes_per_seam,
            })

        # Execute CLASS_0 wall-touch inside re-entrancy guard & fail-closed exception/type barrier
        self._in_resolve = True
        pre_total = self.total_spikes
        pre_strikes = dict(self.seam_strikes)
        pre_halted = self.halted
        try:
            raw_out = resolved_fn()
        except Exception as exc:
            # Restore any attempted state tampering and fail closed with a recorded strike
            self.total_spikes = pre_total + 1
            self.seam_strikes = pre_strikes
            self.halted = pre_halted
            self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
            return self._record({
                "accepted": False,
                "status": "CLASS0_CHECK_EXCEPTION_FAIL_CLOSED",
                "error_type": type(exc).__name__,
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": False,
                "escalate": self.seam_strikes[fp] >= self.max_strikes_per_seam,
            })
        finally:
            self._in_resolve = False

        # Restore if callback mutated session fields directly, then commit accounting cleanly
        self.total_spikes = pre_total + 1
        self.seam_strikes = pre_strikes
        self.halted = pre_halted

        # Strict bool check: rejects "FAIL", {"passed": False}, exit-code 1, etc.!
        if type(raw_out) is not bool:
            self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
            return self._record({
                "accepted": False,
                "status": "CLASS0_NON_BOOL_RETURN_REJECTED",
                "returned_type": type(raw_out).__name__,
                "seam_fp": fp,
                "char_count": card.char_count,
                "utf8_byte_count": card.utf8_byte_count,
                "delta_entropy": round(delta_h, 6),
                "class0_passed": False,
                "escalate": self.seam_strikes[fp] >= self.max_strikes_per_seam,
            })

        passed = raw_out
        if card.action == "DAMP":
            # Require CLASS_0 pass AND real drop (>= min_drop - tol) AND low post-entropy ceiling!
            if (
                passed
                and (delta_h + FLOAT_TOL >= self.min_entropy_drop_for_damp)
                and (h_post <= self.max_post_entropy_for_damp + FLOAT_TOL)
            ):
                status = "DAMPED_VERIFIED_PHANTOM"
                accepted = True
            elif passed:
                self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
                status = "PHANTOM_CLEARED_BUT_UNDAMPED"
                accepted = False
            else:
                self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
                status = "SOOTHING_LIE_CAUGHT_BY_CLASS0"
                accepted = False
        else:  # card.action == "TEST"
            if passed:
                status = "HIDDEN_VAR_TEST_PASSED"
                accepted = True
            else:
                self.seam_strikes[fp] = self.seam_strikes.get(fp, 0) + 1
                status = "HIDDEN_VAR_TEST_FAILED_STRIKE"
                accepted = False

        return self._record({
            "accepted": accepted,
            "status": status,
            "seam_fp": fp,
            "char_count": card.char_count,
            "utf8_byte_count": card.utf8_byte_count,
            "delta_entropy": round(delta_h, 6),
            "class0_passed": passed,
            "escalate": (not accepted) and (self.seam_strikes.get(fp, 0) >= self.max_strikes_per_seam),
        })


@dataclass
class TouchRealityGate:
    """Inviolate Axiom 0 (L0_HARD_ONLY) B4_TOUCH_REALITY_NOW Two-Key + t=0 Committee Interlock.

    - If triggered (B4 == 1): halts immediately with zero self-override and zero soft decay.
    - Requires BOTH independent blind gatekeepers (human_gatekeeper_id != ai_gatekeeper_id)
      to attest Minimal Viable Reality Touch (strict bool True).
    - If either returns False: remains HARD-HALTED unless an external t=0 pre-signed human
      committee (committee_member_id in t0_committee_roster) issues explicit signed
      continuation conditionals.
    """
    t0_committee_roster: Tuple[str, ...]
    halted_for_reality_touch: bool = False
    human_mvr_bit: Optional[bool] = None
    ai_mvr_bit: Optional[bool] = None
    human_gatekeeper_id: Optional[str] = None
    ai_gatekeeper_id: Optional[str] = None
    committee_conditionals: Optional[str] = None

    def trigger_b4(self, reason: str) -> Dict[str, Any]:
        _validate_single_line_text("reason", reason)
        self.halted_for_reality_touch = True
        self.human_mvr_bit = None
        self.ai_mvr_bit = None
        self.human_gatekeeper_id = None
        self.ai_gatekeeper_id = None
        self.committee_conditionals = None
        return {"halted": True, "status": "B4_TOUCH_REALITY_NOW_HALTED", "reason": reason}

    def record_human_gatekeeper(self, gatekeeper_id: str, passed: bool, note: str) -> Dict[str, Any]:
        _validate_single_line_text("gatekeeper_id", gatekeeper_id)
        _validate_single_line_text("note", note)
        if type(passed) is not bool:
            raise CardSchemaError("passed must be strict bool")
        if self.ai_gatekeeper_id is not None and gatekeeper_id == self.ai_gatekeeper_id:
            raise CardSchemaError("Human and AI blind gatekeepers must be distinct")
        self.human_gatekeeper_id = gatekeeper_id
        self.human_mvr_bit = passed
        return self._evaluate_resume()

    def record_ai_gatekeeper(self, gatekeeper_id: str, passed: bool, receipt_id: str) -> Dict[str, Any]:
        _validate_single_line_text("gatekeeper_id", gatekeeper_id)
        _validate_single_line_text("receipt_id", receipt_id)
        if type(passed) is not bool:
            raise CardSchemaError("passed must be strict bool")
        if self.human_gatekeeper_id is not None and gatekeeper_id == self.human_gatekeeper_id:
            raise CardSchemaError("Human and AI blind gatekeepers must be distinct")
        self.ai_gatekeeper_id = gatekeeper_id
        self.ai_mvr_bit = passed
        return self._evaluate_resume()

    def _evaluate_resume(self) -> Dict[str, Any]:
        if not self.halted_for_reality_touch:
            return {"can_resume": True, "status": "NOT_HALTED"}
        if self.human_mvr_bit is True and self.ai_mvr_bit is True:
            self.halted_for_reality_touch = False
            return {"can_resume": True, "status": "TWO_KEY_REALITY_TOUCH_PASSED_RESUME"}
        if self.human_mvr_bit is False or self.ai_mvr_bit is False:
            return {"can_resume": False, "status": "IMPASSE_REQUIRES_T0_HUMAN_COMMITTEE"}
        return {"can_resume": False, "status": "AWAITING_SECOND_KEY"}

    def apply_t0_committee_override(self, committee_member_id: str, conditionals: str) -> Dict[str, Any]:
        _validate_single_line_text("committee_member_id", committee_member_id)
        _validate_single_line_text("conditionals", conditionals)
        if committee_member_id not in self.t0_committee_roster:
            raise CardSchemaError(f"{committee_member_id!r} is NOT in t=0 pre-signed human committee roster")
        self.committee_conditionals = conditionals
        self.halted_for_reality_touch = False
        return {
            "can_resume": True,
            "status": "RESUMED_UNDER_T0_COMMITTEE_CONDITIONALS",
            "signed_by": committee_member_id,
            "conditionals": conditionals,
        }
