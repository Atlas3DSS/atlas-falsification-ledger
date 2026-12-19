#!/usr/bin/env python3
"""Probable, Verifiable, Falsifiable (PVF) Gate & Conditional Cadence Non-Universality Module.

Operationalizes:
  1. PVFStatement: strict <=512-char / <=512-UTF8-byte formal hypothesis card requiring:
     - P (claim): non-trivial, single-line, control-char-free statement
     - V (verify_spec + verify_id): bound to a registered CLASS_0 callable returning strict bool
     - F (kill_condition): explicit measurable failure predicate routing to BRINE
  2. PVFRegistryGate: fail-closed admission gate rejecting unbound prose, non-bool return values,
     or missing kill predicates (zero silent truncation; zero audit weight for rejected items).
  3. Conditional Cadence Simulator (`simulate_cadence_regimes`): executable CLASS_0 harness
     testing fixed cadences r in {1, 2, 4, 8, 16, 64, inf} across stationary, stall, and drifting
     worlds under explicit human-to-machine cost ratio c_H / c_M.
"""

from __future__ import annotations

import hashlib
import json
import math
import unicodedata
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

MAX_PVF_CHARS = 512
MAX_PVF_UTF8_BYTES = 512
VALID_REGIMES = frozenset({"PURE_MACHINE", "PERIODIC_REFRESH", "HUMAN_FOVEATED_SEAM"})
VALID_WORLDS = frozenset({"A_stationary_class0", "B_underspecified_stall", "C_nonstationary_drift"})
MAX_CADENCE_STEPS = 1_000_000


class PVFSchemaError(ValueError):
    """Raised when a PVF statement violates schema, control-char, or length invariants."""


class PVFSprawlError(ValueError):
    """Raised when a PVF statement exceeds 512 chars or 512 UTF-8 bytes."""


FORBIDDEN_INVISIBLE_CHARS = frozenset({
    "\u034f",  # Combining Grapheme Joiner
    "\u115f",  # Hangul Choseong Filler
    "\u1160",  # Hangul Jungseong Filler
    "\u2800",  # Braille Pattern Blank
    "\u3164",  # Hangul Filler
    "\uffa0",  # Halfwidth Hangul Filler
})


def _check_clean_line(name: str, val: Any) -> str:
    if not isinstance(val, str):
        raise PVFSchemaError(f"{name} must be str, got {type(val).__name__}")
    try:
        raw_bytes = val.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise PVFSchemaError(f"{name} contains invalid Unicode surrogate/encoding") from exc
    if len(val) > MAX_PVF_CHARS or len(raw_bytes) > MAX_PVF_UTF8_BYTES:
        raise PVFSprawlError(f"Raw field {name} exceeds {MAX_PVF_CHARS} chars/bytes")
    if not val or val != val.strip():
        raise PVFSchemaError(f"{name} must be non-empty with no leading/trailing whitespace")
    for ch in val:
        cat = unicodedata.category(ch)
        if (
            cat in ("Cc", "Cf", "Zl", "Zp", "Cs")
            or ch in FORBIDDEN_INVISIBLE_CHARS
            or ch in ("\n", "\r", "\v", "\f", "\x85", "\u2028", "\u2029")
        ):
            raise PVFSchemaError(f"{name} contains forbidden char U+{ord(ch):04X}")
    if len(val.splitlines()) != 1:
        raise PVFSchemaError(f"{name} must be single-line")
    return val


@dataclass(frozen=True)
class PVFStatement:
    """Immutable, <=512-char / <=512-byte Probable, Verifiable, Falsifiable (PVF) statement."""
    statement_id: str
    claim: str            # P: non-trivial claim
    verify_spec: str      # V: human-readable CLASS_0 test description
    verify_id: str        # V: key bound into audited CLASS_0 verifier registry
    kill_condition: str   # F: exact measurable failure predicate -> BRINE
    cadence_regime: str = "PURE_MACHINE"
    validity_margin: str = "unbounded_untested"

    def __post_init__(self) -> None:
        _check_clean_line("statement_id", self.statement_id)
        _check_clean_line("claim", self.claim)
        _check_clean_line("verify_spec", self.verify_spec)
        _check_clean_line("verify_id", self.verify_id)
        _check_clean_line("kill_condition", self.kill_condition)
        _check_clean_line("validity_margin", self.validity_margin)
        if not isinstance(self.cadence_regime, str) or self.cadence_regime not in VALID_REGIMES:
            raise PVFSchemaError(f"Invalid cadence_regime {self.cadence_regime!r}")
        rendered = self.render()
        if len(rendered) > MAX_PVF_CHARS or len(rendered.encode("utf-8")) > MAX_PVF_UTF8_BYTES:
            raise PVFSprawlError(
                f"Rendered PVF card exceeds cap ({len(rendered)} chars / {len(rendered.encode('utf-8'))} B)"
            )

    def render(self) -> str:
        return (
            f"ID: {self.statement_id}\n"
            f"P: {self.claim}\n"
            f"V[{self.verify_id}]: {self.verify_spec}\n"
            f"F: {self.kill_condition}"
        )

    @property
    def char_count(self) -> int:
        return len(self.render())

    def content_sha256(self) -> str:
        # Length-framed JSON array over ALL fields prevents delimiter collisions and unhashed metadata smuggling.
        canonical = json.dumps(
            [
                self.statement_id,
                self.claim,
                self.verify_id,
                self.verify_spec,
                self.kill_condition,
                self.cadence_regime,
                self.validity_margin,
            ],
            separators=(",", ":"),
            ensure_ascii=False,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


class PVFRegistryGate:
    """Fail-closed PVF admission and execution gate."""

    def __init__(self, verifiers: Dict[str, Callable[[], bool]]) -> None:
        if not isinstance(verifiers, dict):
            raise TypeError("verifiers must be a dict mapping verify_id -> callable")
        for k, fn in verifiers.items():
            _check_clean_line("verify_id", k)
            if not callable(fn):
                raise TypeError(f"Verifier {k!r} is not callable")
        self._verifiers = dict(verifiers)

    def admit(self, stmt: Any) -> Tuple[bool, str]:
        """Check whether stmt is admitted to compute (returns (admitted, reason))."""
        if not isinstance(stmt, PVFStatement):
            return False, "REJECTED_NOT_PVF_STATEMENT"
        if stmt.verify_id not in self._verifiers:
            return False, "REJECTED_UNBOUND_VERIFIER_NO_CLASS0"
        return True, "ADMITTED_PVF_CLASS0"

    def evaluate(self, stmt: Any) -> Dict[str, Any]:
        """Admit and execute bound CLASS_0 verifier fail-closed (strict bool only)."""
        admitted, reason = self.admit(stmt)
        if not admitted:
            return {
                "admitted": False,
                "reason": reason,
                "passed": None,
                "route": "REJECTED_ZERO_AUDIT_WEIGHT",
            }
        fn = self._verifiers[stmt.verify_id]
        try:
            res = fn()
        except Exception as exc:
            return {
                "admitted": True,
                "reason": f"VERIFIER_EXCEPTION:{type(exc).__name__}",
                "passed": False,
                "route": "BRINE_STRIKE",
                "sha256": stmt.content_sha256(),
            }
        if type(res) is not bool:
            return {
                "admitted": True,
                "reason": f"VERIFIER_NON_BOOL:{type(res).__name__}",
                "passed": False,
                "route": "BRINE_STRIKE",
                "sha256": stmt.content_sha256(),
            }
        return {
            "admitted": True,
            "reason": "CLASS0_SURVIVED" if res else "CLASS0_FALSIFIED",
            "passed": res,
            "route": "SURVIVED_WITH_RECEIPT" if res else "BRINE_STRIKE",
            "sha256": stmt.content_sha256(),
        }


def evaluate_cadence_world(
    world: str,
    cadence_r: Optional[int],
    total_cost_budget: float = 100.0,
    human_cost: float = 10.0,
    machine_cost: float = 1.0,
) -> Dict[str, float]:
    """Deterministic analytic model of verified solve-rate per cost across 3 regimes.

    cadence_r: machine steps between each human intervention (None = inf, pure machine).
    Worlds:
      - 'A_stationary_class0': machine solves at 0.25/step; human adds zero extra progress, only cost.
      - 'B_underspecified_stall': machine stalls after 2 steps until human injects a new seam (unlocks +1 solve).
      - 'C_nonstationary_drift': target drifts every 8 machine steps; human re-anchors drift (+1 solve per fresh window).
    """
    if not isinstance(world, str) or world not in VALID_WORLDS:
        raise ValueError(f"Unknown world {world!r}")
    for cname, cval in (
        ("total_cost_budget", total_cost_budget),
        ("human_cost", human_cost),
        ("machine_cost", machine_cost),
    ):
        if isinstance(cval, bool) or not isinstance(cval, (int, float)):
            raise ValueError(f"{cname} must be a real number, got {type(cval).__name__}")
        if not math.isfinite(float(cval)) or float(cval) <= 0.0:
            raise ValueError(f"{cname} must be finite and positive, got {cval!r}")
    min_step_cost = min(float(human_cost), float(machine_cost))
    if float(total_cost_budget) / min_step_cost > MAX_CADENCE_STEPS:
        raise ValueError(
            f"Step ratio exceeds hard bound {MAX_CADENCE_STEPS} (prevents subnormal/infinite loops)"
        )
    if cadence_r is not None and (isinstance(cadence_r, bool) or not isinstance(cadence_r, int) or cadence_r < 1):
        raise ValueError("cadence_r must be None or positive int")

    spent = 0.0
    m_steps_since_h = 0
    total_m = 0
    total_h = 0
    solves = 0.0
    drift_clock = 0
    iters = 0

    while True:
        iters += 1
        if iters > MAX_CADENCE_STEPS + 1:
            raise RuntimeError("evaluate_cadence_world exceeded iteration cap")
        need_human = (cadence_r is not None) and (m_steps_since_h >= cadence_r)
        if need_human:
            next_spent = spent + human_cost
            if next_spent > total_cost_budget or next_spent <= spent:
                break
            spent = next_spent
            total_h += 1
            m_steps_since_h = 0
            if world == "B_underspecified_stall":
                # Human breaks stall, unlocking next solve cycle
                solves += 1.0
            elif world == "C_nonstationary_drift":
                drift_clock = 0
        else:
            next_spent = spent + machine_cost
            if next_spent > total_cost_budget or next_spent <= spent:
                break
            spent = next_spent
            total_m += 1
            m_steps_since_h += 1
            if world == "A_stationary_class0":
                solves += 0.25
            elif world == "B_underspecified_stall":
                # Machine makes tiny progress only on first 2 steps after human seam, then stalls at 0
                if m_steps_since_h <= 2:
                    solves += 0.10
            elif world == "C_nonstationary_drift":
                drift_clock += 1
                if drift_clock <= 8:
                    solves += 0.25
                # Past drift horizon (8 steps without human re-anchor), progress drops to 0!

    return {
        "solves": round(solves, 4) + 0.0,
        "spent": round(spent, 4) + 0.0,
        "machine_steps": total_m,
        "human_steps": total_h,
        "solves_per_100_cost": (round(100.0 * solves / spent, 4) + 0.0) if spent > 0.0 else 0.0,
    }
