#!/usr/bin/env python3
"""Deterministic Claim-Dependency Propagation & Minimal Viable Response-Card Compiler (v2).

Operationalizes the post-unwrap policy/literature response procedure AND the mandatory
FERM End-of-Experiment Mirror-Twin Resolution Gate:

  - Takes verified empirical/code findings (`evidence_ledger.json`) and explicit
    target-document load-bearing premises (`target_claims.json`).
  - Supports both logical directions:
      * MODUS_TOLLENS_FALSIFIES: Target requires P; CLASS_0 evidence falsifies or
        confounds P -> target claim loses its premise.
      * INVERSE_REPLICATES: CLASS_0 evidence independently replicates P (or refutes ~P).
  - Enforces fail-closed invariants (hardened against all 11 hostile code-audit classes):
      1. Every finding statement (and every outsider/thesis PVF-Test-candidate) passes
         `pvf_gate.PVFStatement` (<=512 chars/bytes, zero surrogates/invisible fillers).
      2. Bound `verify_id` (slug-validated) + structured `verifier_receipt` (strict int
         `exit_code == 0`, non-empty command & substantive observed output) and optional
         live `PVFRegistryGate` execution.
      3. Sealed-vault / blind-hold leak protection: auto-loads `BLIND_VAULT_LEDGER.json`
         (when present under `repo_root`) and hard-denies every non-UNSEALED vault path,
         the ledger file itself, `.git/`, symlinks, path traversal, and paths outside
         allowlisted evidence roots (default: `("results",)`).
      4. Single-open bounded read (`O_NOFOLLOW`, <=16 MiB) verifying exact SHA-256 and
         substantive verbatim quote (>=24 non-whitespace chars, >=3 tokens, zero silent
         strip) for primary proof artifacts, `FULL_TEXT_RETRIEVED` target documents, and
         `RESOLVED_BY_GLASS_BIIMPLICATION` mirror-twin resolution artifacts.
      5. Anti-laundering gate: ONLY `CLASS_0_EXECUTED` findings emit active cards;
         `TOY_SIM_ASSUMED_PREMISE`, `PROSE_UNEXECUTED`, and `BRINE_KILLED_METRIC` are
         deterministically blocked and recorded in the manifest.
      6. Strictly 1 Response Card + 1 Mirror-Twin Defense per case-folded `target_doc_id`
         (with token-Jaccard anti-rubber-stamp checks against premise/implication/claim).
      7. Mandatory 3-way FERM End-Step Mirror-Twin Resolution on EVERY edge:
           - `RESOLVED_BY_GLASS_BIIMPLICATION` (T<->T / F<->F counterfactual chain tied
             to a live-hashed glass/RW artifact -> `RESPONSE_SURVIVES_TWIN_REFUTED` or
             `TWIN_KILLS_RESPONSE_ROUTE_TO_BRINE`)
           - `OPEN_OUTSIDER_TEST_REQUEST` (unresolved locally -> emits <=512-char `PVF`
             handoff test for independent outsiders)
           - `THESIS_PVF_TEST_CANDIDATE` (unresolved locally -> emits <=512-char
             `PVF-Test-candidate` bound to a thesis track)
      8. CommonMark-safe dynamic backtick fencing (zero Markdown breakout injection),
         duplicate-JSON-key rejection, and atomic sibling-staging output (`O_NOFOLLOW`,
         refusing to overwrite or contaminate an existing `out_dir`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pvf_gate import (  # noqa: E402
    FORBIDDEN_INVISIBLE_CHARS,
    MAX_PVF_CHARS,
    PVFRegistryGate,
    PVFSchemaError,
    PVFSprawlError,
    PVFStatement,
    _check_clean_line,
)

SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
TOKEN_RE = re.compile(r"[a-z0-9]+")
MAX_ARTIFACT_BYTES = 16 * 1024 * 1024  # 16 MiB read cap (OOM/DoS guard)
MIN_QUOTE_NONWS = 24
MIN_QUOTE_TOKENS = 3
MAX_RUBBERSTAMP_JACCARD = 0.70

VALID_POLARITIES = frozenset({"FALSIFIED", "REPLICATED", "CONFOUND_EXPOSED"})
VALID_PROVENANCE_TIERS = frozenset({
    "CLASS_0_EXECUTED",
    "TOY_SIM_ASSUMED_PREMISE",
    "PROSE_UNEXECUTED",
    "BRINE_KILLED_METRIC",
})
VALID_TARGET_RETRIEVAL = frozenset({
    "FULL_TEXT_RETRIEVED",
    "PUBLIC_SUMMARY_OR_METADATA_ONLY",
    "PAYWALLED_OR_UNRETRIEVED",
})
VALID_LOGICAL_DIRECTIONS = frozenset({
    "MODUS_TOLLENS_FALSIFIES",
    "INVERSE_REPLICATES",
})
VALID_MT_RESOLUTION_STATUSES = frozenset({
    "RESOLVED_BY_GLASS_BIIMPLICATION",
    "OPEN_OUTSIDER_TEST_REQUEST",
    "THESIS_PVF_TEST_CANDIDATE",
})
VALID_GLASS_VERDICTS = frozenset({
    "RESPONSE_SURVIVES_TWIN_REFUTED",
    "TWIN_KILLS_RESPONSE_ROUTE_TO_BRINE",
})


class CompilerError(ValueError):
    """Base error for fail-closed claim response compilation."""


class ArtifactIntegrityError(CompilerError):
    """Raised on missing file, path escape, blind-vault access, SHA mismatch, or missing quote."""


class DuplicateTargetDocumentError(CompilerError):
    """Raised when more than one response card targets the same case-folded target_doc_id."""


class LogicalPolarityError(CompilerError):
    """Raised when finding polarity contradicts target logical_direction."""


def _reject_json_constant(token: str) -> None:
    raise CompilerError(f"Non-standard JSON constant rejected: {token!r}")


def strict_json_loads(raw: str) -> Any:
    """Parse JSON while rejecting duplicate keys and non-standard NaN/Infinity constants."""
    def _no_dups(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
        obj: Dict[str, Any] = {}
        for k, v in pairs:
            if k in obj:
                raise CompilerError(f"Duplicate JSON key rejected: {k!r}")
            obj[k] = v
        return obj

    try:
        return json.loads(raw, object_pairs_hook=_no_dups, parse_constant=_reject_json_constant)
    except json.JSONDecodeError as exc:
        raise CompilerError(f"Invalid JSON input: {exc}") from exc


def _check_no_mixed_confusable_scripts(name: str, val: str) -> None:
    """Reject mixed Latin + Cyrillic/Greek prose (closes CRC-14 homoglyph Jaccard bypass)."""
    has_latin = False
    has_confusable = False
    for ch in val:
        if not ch.isalpha():
            continue
        uname = unicodedata.name(ch, "")
        if "LATIN" in uname:
            has_latin = True
        elif "CYRILLIC" in uname or "GREEK" in uname:
            has_confusable = True
        if has_latin and has_confusable:
            raise CompilerError(f"{name} contains mixed Latin + Cyrillic/Greek confusable characters")


def _check_slug(name: str, val: Any) -> str:
    if not isinstance(val, str) or not SLUG_RE.match(val):
        raise CompilerError(f"{name} must match {SLUG_RE.pattern}, got {val!r}")
    if ".." in val:
        raise CompilerError(f"{name} must not contain '..': {val!r}")
    return val


def _check_multiline_clean(name: str, val: Any, max_chars: int = 2048) -> str:
    if not isinstance(val, str):
        raise CompilerError(f"{name} must be str, got {type(val).__name__}")
    try:
        raw_bytes = val.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise CompilerError(f"{name} contains invalid Unicode surrogate/encoding") from exc
    if not val or val != val.strip():
        raise CompilerError(f"{name} must be non-empty with no leading/trailing whitespace")
    if len(val) > max_chars or len(raw_bytes) > max_chars:
        raise CompilerError(f"{name} exceeds {max_chars} chars/bytes")
    for ch in val:
        if ch in ("\n", "\t"):
            continue
        cat = unicodedata.category(ch)
        if (
            cat in ("Cc", "Cf", "Zl", "Zp", "Cs")
            or ch in FORBIDDEN_INVISIBLE_CHARS
            or ch in ("\r", "\v", "\f", "\x85", "\u2028", "\u2029")
        ):
            raise CompilerError(f"{name} contains forbidden char U+{ord(ch):04X}")
    return val


def _check_bounded_text(name: str, val: Any, max_len: int = MAX_PVF_CHARS) -> str:
    s = _check_clean_line(name, val)
    if len(s) > max_len or len(s.encode("utf-8")) > max_len:
        raise PVFSprawlError(f"{name} exceeds {max_len} chars/bytes")
    return s


def _alnum_tokens(s: str) -> Set[str]:
    return set(TOKEN_RE.findall(s.casefold()))


def _alnum_len(s: str) -> int:
    return sum(len(tok) for tok in TOKEN_RE.findall(s.casefold()))


def _nonws_len(s: str) -> int:
    return sum(1 for ch in s if not ch.isspace() and ch not in FORBIDDEN_INVISIBLE_CHARS)


def _jaccard(a: Set[str], b: Set[str]) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _check_substantive_quote(name: str, val: Any, max_chars: int = 1024) -> str:
    try:
        q = _check_multiline_clean(name, val, max_chars=max_chars)
    except CompilerError as exc:
        raise ArtifactIntegrityError(str(exc)) from exc
    if _nonws_len(q) < MIN_QUOTE_NONWS or len(_alnum_tokens(q)) < MIN_QUOTE_TOKENS:
        raise ArtifactIntegrityError(
            f"{name} must be substantive (>={MIN_QUOTE_NONWS} non-ws chars and >={MIN_QUOTE_TOKENS} tokens)"
        )
    return q


def _fenced_block(content: str, lang: str = "text") -> str:
    """CommonMark-safe dynamic backtick fence guaranteed not to break out."""
    runs = re.findall(r"`+", content)
    max_run = max((len(r) for r in runs), default=0)
    fence = "`" * max(3, max_run + 1)
    return f"{fence}{lang}\n{content}\n{fence}"


def _load_sealed_denylist(repo_root: Path) -> Tuple[List[Path], bool, int]:
    """Load every non-UNSEALED vault path from BLIND_VAULT_LEDGER.json fail-closed."""
    if repo_root.is_symlink():
        raise ArtifactIntegrityError(f"Symlink repo_root rejected: {repo_root}")
    ledger_path = repo_root / "results" / "BLIND_VAULT_LEDGER.json"
    denied: List[Path] = [ledger_path.resolve(), (repo_root / ".git").resolve()]
    if ledger_path.is_symlink():
        raise ArtifactIntegrityError(f"Symlinked BLIND_VAULT_LEDGER.json rejected: {ledger_path}")
    if not ledger_path.exists():
        return denied, False, 0
    if not ledger_path.is_file():
        raise ArtifactIntegrityError(f"BLIND_VAULT_LEDGER.json is not a regular file: {ledger_path}")
    try:
        data = strict_json_loads(ledger_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ArtifactIntegrityError(f"Failed to parse BLIND_VAULT_LEDGER.json: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("vaults"), list):
        raise ArtifactIntegrityError("BLIND_VAULT_LEDGER.json must be a JSON object with a 'vaults' list")
    vault_count = 0
    for row in data["vaults"]:
        if not isinstance(row, dict):
            raise ArtifactIntegrityError("BLIND_VAULT_LEDGER.json contains non-object vault entry")
        if row.get("state") != "UNSEALED":
            rel = row.get("path")
            if isinstance(rel, str) and rel:
                denied.append((repo_root / rel).resolve())
                vault_count += 1
    return denied, True, vault_count


def _validate_canonical_relpath(name: str, rel_path: Any, allowed_roots: Tuple[str, ...]) -> str:
    if not allowed_roots:
        raise ArtifactIntegrityError(f"{name}: allowed_roots must be non-empty (fail-closed)")
    if not isinstance(rel_path, str) or not rel_path or rel_path != rel_path.strip():
        raise ArtifactIntegrityError(f"Invalid {name}: {rel_path!r}")
    if "\x00" in rel_path or "\\" in rel_path or os.path.isabs(rel_path):
        raise ArtifactIntegrityError(f"{name} must be a canonical POSIX relative path: {rel_path!r}")
    if "//" in rel_path or rel_path.startswith("./") or rel_path.endswith("/"):
        raise ArtifactIntegrityError(f"{name} is not canonical: {rel_path!r}")
    parts = rel_path.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise ArtifactIntegrityError(f"Forbidden path segment in {name}: {rel_path!r}")
    if parts[0] not in allowed_roots:
        raise ArtifactIntegrityError(
            f"{name} must reside under allowlisted roots {allowed_roots}, got {rel_path!r}"
        )
    return rel_path


def _read_and_verify_artifact(
    repo_root: Path,
    rel_path: Any,
    expected_sha: Any,
    quote_name: str,
    quote_raw: Any,
    denied_paths: Sequence[Path],
    allowed_roots: Tuple[str, ...],
) -> Tuple[str, str, str]:
    """Single-open bounded read verifying path safety, blind-vault deny, SHA-256, and verbatim quote."""
    rel = _validate_canonical_relpath("artifact_path", rel_path, allowed_roots)
    if not isinstance(expected_sha, str) or not SHA256_RE.match(expected_sha):
        raise ArtifactIntegrityError(f"{quote_name}: sha256 must be 64 lowercase hex chars")
    quote = _check_substantive_quote(quote_name, quote_raw)

    root_resolved = repo_root.resolve()
    cur = repo_root
    for part in rel.split("/"):
        cur = cur / part
        if cur.is_symlink():
            raise ArtifactIntegrityError(f"Symlink component rejected: {cur}")
    resolved = cur.resolve()
    try:
        resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise ArtifactIntegrityError(f"Artifact escapes repo_root: {rel!r}") from exc

    for denied in denied_paths:
        if resolved == denied:
            raise ArtifactIntegrityError(f"Access denied to protected/blind-ledger file: {rel!r}")
        try:
            resolved.relative_to(denied)
            inside_denied = True
        except ValueError:
            inside_denied = False
        if inside_denied:
            raise ArtifactIntegrityError(f"Access denied inside sealed/blind-hold vault: {rel!r}")

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(resolved, flags)
    except OSError as exc:
        raise ArtifactIntegrityError(f"Cannot open artifact {rel!r}: {exc}") from exc
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ArtifactIntegrityError(f"Artifact is not a regular file: {rel!r}")
        if st.st_nlink > 1:
            raise ArtifactIntegrityError(f"Hardlinked artifact rejected (st_nlink={st.st_nlink}): {rel!r}")
        if st.st_size > MAX_ARTIFACT_BYTES:
            raise ArtifactIntegrityError(f"Artifact exceeds {MAX_ARTIFACT_BYTES} byte cap: {rel!r}")
        chunks: List[bytes] = []
        total = 0
        while True:
            buf = os.read(fd, 65536)
            if not buf:
                break
            total += len(buf)
            if total > MAX_ARTIFACT_BYTES:
                raise ArtifactIntegrityError(f"Artifact exceeded {MAX_ARTIFACT_BYTES} bytes during read: {rel!r}")
            chunks.append(buf)
        raw_bytes = b"".join(chunks)
    finally:
        os.close(fd)

    actual_sha = hashlib.sha256(raw_bytes).hexdigest()
    if actual_sha != expected_sha:
        raise ArtifactIntegrityError(
            f"SHA-256 mismatch on {rel!r} (expected {expected_sha}, actual {actual_sha})"
        )
    try:
        text = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ArtifactIntegrityError(f"Artifact is not valid UTF-8 text: {rel!r}") from exc

    if quote not in text:
        raise ArtifactIntegrityError(f"{quote_name} not found verbatim in {rel!r}")
    return rel, actual_sha, quote


def _parse_pvf(prefix: str, pvf_raw: Any) -> PVFStatement:
    if not isinstance(pvf_raw, dict):
        raise CompilerError(f"{prefix} must be a JSON object")
    stmt_id = _check_slug(f"{prefix}.statement_id", pvf_raw.get("statement_id"))
    verify_id = _check_slug(f"{prefix}.verify_id", pvf_raw.get("verify_id"))
    return PVFStatement(
        statement_id=stmt_id,
        claim=pvf_raw.get("claim"),
        verify_spec=pvf_raw.get("verify_spec"),
        verify_id=verify_id,
        kill_condition=pvf_raw.get("kill_condition"),
        cadence_regime=pvf_raw.get("cadence_regime", "PURE_MACHINE"),
        validity_margin=pvf_raw.get("validity_margin", "bounded_to_artifact_scope"),
    )


@dataclass(frozen=True)
class VerifierReceipt:
    verifier_cmd: str
    exit_code: int
    observed_output: str

    @classmethod
    def from_dict(cls, prefix: str, raw: Any) -> "VerifierReceipt":
        if not isinstance(raw, dict):
            raise CompilerError(f"{prefix}.verifier_receipt must be a JSON object")
        cmd = _check_bounded_text(f"{prefix}.verifier_receipt.verifier_cmd", raw.get("verifier_cmd"))
        ec = raw.get("exit_code")
        if type(ec) is not int:  # strict int (rejects bool!)
            raise CompilerError(f"{prefix}.verifier_receipt.exit_code must be int (not bool), got {ec!r}")
        if ec != 0:
            raise CompilerError(f"{prefix}.verifier_receipt.exit_code must be 0 for executed proof, got {ec}")
        obs = _check_multiline_clean(f"{prefix}.verifier_receipt.observed_output", raw.get("observed_output"), max_chars=1024)
        if _nonws_len(obs) < 12 or len(_alnum_tokens(obs)) < 2:
            raise CompilerError(f"{prefix}.verifier_receipt.observed_output must be substantive")
        return cls(verifier_cmd=cmd, exit_code=ec, observed_output=obs)


@dataclass(frozen=True)
class EvidenceFinding:
    finding_id: str
    polarity: str
    provenance_tier: str
    pvf: PVFStatement
    proof_artifact_path: str
    proof_artifact_sha256: str
    proof_excerpt_quote: str
    verifier_receipt: VerifierReceipt
    denominator_and_scope: str

    @classmethod
    def from_dict(
        cls,
        raw: Dict[str, Any],
        repo_root: Path,
        denied_paths: Sequence[Path],
        allowed_roots: Tuple[str, ...],
    ) -> "EvidenceFinding":
        if not isinstance(raw, dict):
            raise CompilerError("Evidence entry must be a JSON object")
        finding_id = _check_slug("finding_id", raw.get("finding_id"))
        polarity = raw.get("polarity")
        if not isinstance(polarity, str) or polarity not in VALID_POLARITIES:
            raise CompilerError(f"Invalid polarity for {finding_id}: {polarity!r}")
        tier = raw.get("provenance_tier")
        if not isinstance(tier, str) or tier not in VALID_PROVENANCE_TIERS:
            raise CompilerError(f"Invalid provenance_tier for {finding_id}: {tier!r}")

        pvf = _parse_pvf(f"{finding_id}.pvf", raw.get("pvf"))
        rel, actual_sha, quote = _read_and_verify_artifact(
            repo_root=repo_root,
            rel_path=raw.get("proof_artifact_path"),
            expected_sha=raw.get("proof_artifact_sha256"),
            quote_name=f"{finding_id}.proof_excerpt_quote",
            quote_raw=raw.get("proof_excerpt_quote"),
            denied_paths=denied_paths,
            allowed_roots=allowed_roots,
        )
        receipt = VerifierReceipt.from_dict(finding_id, raw.get("verifier_receipt"))
        scope = _check_bounded_text(f"{finding_id}.denominator_and_scope", raw.get("denominator_and_scope"))

        return cls(
            finding_id=finding_id,
            polarity=polarity,
            provenance_tier=tier,
            pvf=pvf,
            proof_artifact_path=rel,
            proof_artifact_sha256=actual_sha,
            proof_excerpt_quote=quote,
            verifier_receipt=receipt,
            denominator_and_scope=scope,
        )


@dataclass(frozen=True)
class MirrorTwinResolution:
    """Mandatory 3-way FERM End-Step Resolution for every Mirror Twin."""
    resolution_status: str
    # Branch 1: RESOLVED_BY_GLASS_BIIMPLICATION
    biimplication_chain: Optional[str] = None
    resolution_verdict: Optional[str] = None
    resolution_artifact_path: Optional[str] = None
    resolution_artifact_sha256: Optional[str] = None
    resolution_excerpt_quote: Optional[str] = None
    # Branch 2 & 3: OPEN_OUTSIDER_TEST_REQUEST | THESIS_PVF_TEST_CANDIDATE
    why_unresolved_here: Optional[str] = None
    thesis_track_id: Optional[str] = None
    next_pvf_test: Optional[PVFStatement] = None

    @classmethod
    def from_dict(
        cls,
        edge_id: str,
        raw: Any,
        repo_root: Path,
        denied_paths: Sequence[Path],
        allowed_roots: Tuple[str, ...],
    ) -> "MirrorTwinResolution":
        if not isinstance(raw, dict):
            raise CompilerError(f"{edge_id}.mirror_twin_resolution must be a JSON object")
        status = raw.get("resolution_status")
        if not isinstance(status, str) or status not in VALID_MT_RESOLUTION_STATUSES:
            raise CompilerError(
                f"{edge_id}: resolution_status must be one of {sorted(VALID_MT_RESOLUTION_STATUSES)}, got {status!r}"
            )

        if status == "RESOLVED_BY_GLASS_BIIMPLICATION":
            chain = _check_bounded_text(f"{edge_id}.biimplication_chain", raw.get("biimplication_chain"))
            verdict = raw.get("resolution_verdict")
            if not isinstance(verdict, str) or verdict not in VALID_GLASS_VERDICTS:
                raise CompilerError(
                    f"{edge_id}: resolution_verdict must be one of {sorted(VALID_GLASS_VERDICTS)}, got {verdict!r}"
                )
            rel, sha, quote = _read_and_verify_artifact(
                repo_root=repo_root,
                rel_path=raw.get("resolution_artifact_path"),
                expected_sha=raw.get("resolution_artifact_sha256"),
                quote_name=f"{edge_id}.resolution_excerpt_quote",
                quote_raw=raw.get("resolution_excerpt_quote"),
                denied_paths=denied_paths,
                allowed_roots=allowed_roots,
            )
            return cls(
                resolution_status=status,
                biimplication_chain=chain,
                resolution_verdict=verdict,
                resolution_artifact_path=rel,
                resolution_artifact_sha256=sha,
                resolution_excerpt_quote=quote,
            )

        why = _check_bounded_text(f"{edge_id}.why_unresolved_here", raw.get("why_unresolved_here"))
        if status == "OPEN_OUTSIDER_TEST_REQUEST":
            pvf = _parse_pvf(f"{edge_id}.outsider_pvf", raw.get("outsider_pvf"))
            return cls(
                resolution_status=status,
                why_unresolved_here=why,
                next_pvf_test=pvf,
            )

        # THESIS_PVF_TEST_CANDIDATE
        track = _check_slug(f"{edge_id}.thesis_track_id", raw.get("thesis_track_id"))
        pvf = _parse_pvf(f"{edge_id}.candidate_pvf", raw.get("candidate_pvf"))
        return cls(
            resolution_status=status,
            why_unresolved_here=why,
            thesis_track_id=track,
            next_pvf_test=pvf,
        )


@dataclass(frozen=True)
class TargetClaimEdge:
    edge_id: str
    target_doc_id: str
    target_citation: str
    target_retrieval_status: str
    target_artifact_path: Optional[str]
    target_artifact_sha256: Optional[str]
    target_premise_excerpt: Optional[str]
    logical_direction: str
    target_premise: str
    implication_link: str
    linked_finding_id: str
    mirror_twin_defense: str
    mirror_twin_kill_test: str
    resolution: MirrorTwinResolution

    @classmethod
    def from_dict(
        cls,
        raw: Dict[str, Any],
        repo_root: Path,
        denied_paths: Sequence[Path],
        allowed_roots: Tuple[str, ...],
    ) -> "TargetClaimEdge":
        if not isinstance(raw, dict):
            raise CompilerError("Target claim edge must be a JSON object")
        edge_id = _check_slug("edge_id", raw.get("edge_id"))
        target_doc_id = _check_slug("target_doc_id", raw.get("target_doc_id"))
        target_citation = _check_bounded_text(f"{edge_id}.target_citation", raw.get("target_citation"))
        retrieval = raw.get("target_retrieval_status")
        if not isinstance(retrieval, str) or retrieval not in VALID_TARGET_RETRIEVAL:
            raise CompilerError(f"{edge_id}: invalid target_retrieval_status {retrieval!r}")

        t_path: Optional[str] = None
        t_sha: Optional[str] = None
        t_quote: Optional[str] = None
        if retrieval == "FULL_TEXT_RETRIEVED":
            t_path, t_sha, t_quote = _read_and_verify_artifact(
                repo_root=repo_root,
                rel_path=raw.get("target_artifact_path"),
                expected_sha=raw.get("target_artifact_sha256"),
                quote_name=f"{edge_id}.target_premise_excerpt",
                quote_raw=raw.get("target_premise_excerpt"),
                denied_paths=denied_paths,
                allowed_roots=allowed_roots,
            )

        direction = raw.get("logical_direction")
        if not isinstance(direction, str) or direction not in VALID_LOGICAL_DIRECTIONS:
            raise CompilerError(f"{edge_id}: invalid logical_direction {direction!r}")
        premise = _check_bounded_text(f"{edge_id}.target_premise", raw.get("target_premise"))
        implication = _check_bounded_text(f"{edge_id}.implication_link", raw.get("implication_link"))
        finding_id = _check_slug("linked_finding_id", raw.get("linked_finding_id"))
        mt_defense = _check_bounded_text(f"{edge_id}.mirror_twin_defense", raw.get("mirror_twin_defense"))
        mt_kill = _check_bounded_text(f"{edge_id}.mirror_twin_kill_test", raw.get("mirror_twin_kill_test"))

        _check_no_mixed_confusable_scripts(f"{edge_id}.target_premise", premise)
        _check_no_mixed_confusable_scripts(f"{edge_id}.implication_link", implication)
        _check_no_mixed_confusable_scripts(f"{edge_id}.mirror_twin_defense", mt_defense)
        _check_no_mixed_confusable_scripts(f"{edge_id}.mirror_twin_kill_test", mt_kill)

        if _alnum_len(mt_defense) < 24 or len(_alnum_tokens(mt_defense)) < 5:
            raise CompilerError(f"{edge_id}: mirror_twin_defense must have >=24 alnum chars and >=5 tokens")
        if _alnum_len(mt_kill) < 16 or len(_alnum_tokens(mt_kill)) < 4:
            raise CompilerError(f"{edge_id}: mirror_twin_kill_test must have >=16 alnum chars and >=4 tokens")

        mt_toks = _alnum_tokens(mt_defense)
        for other_name, other_val in (
            ("implication_link", implication),
            ("target_premise", premise),
            ("mirror_twin_kill_test", mt_kill),
        ):
            if _jaccard(mt_toks, _alnum_tokens(other_val)) >= MAX_RUBBERSTAMP_JACCARD:
                raise CompilerError(
                    f"{edge_id}: mirror_twin_defense fails anti-rubber-stamp similarity check vs {other_name}"
                )

        resolution = MirrorTwinResolution.from_dict(
            edge_id=edge_id,
            raw=raw.get("mirror_twin_resolution"),
            repo_root=repo_root,
            denied_paths=denied_paths,
            allowed_roots=allowed_roots,
        )

        return cls(
            edge_id=edge_id,
            target_doc_id=target_doc_id,
            target_citation=target_citation,
            target_retrieval_status=retrieval,
            target_artifact_path=t_path,
            target_artifact_sha256=t_sha,
            target_premise_excerpt=t_quote,
            logical_direction=direction,
            target_premise=premise,
            implication_link=implication,
            linked_finding_id=finding_id,
            mirror_twin_defense=mt_defense,
            mirror_twin_kill_test=mt_kill,
            resolution=resolution,
        )


def _check_direction_matches_polarity(edge: TargetClaimEdge, finding: EvidenceFinding) -> None:
    if edge.logical_direction == "MODUS_TOLLENS_FALSIFIES":
        if finding.polarity not in ("FALSIFIED", "CONFOUND_EXPOSED"):
            raise LogicalPolarityError(
                f"{edge.edge_id}: MODUS_TOLLENS_FALSIFIES requires FALSIFIED/CONFOUND_EXPOSED, got {finding.polarity}"
            )
    elif edge.logical_direction == "INVERSE_REPLICATES":
        if finding.polarity != "REPLICATED":
            raise LogicalPolarityError(
                f"{edge.edge_id}: INVERSE_REPLICATES requires REPLICATED, got {finding.polarity}"
            )
    if _jaccard(_alnum_tokens(edge.mirror_twin_defense), _alnum_tokens(finding.pvf.claim)) >= MAX_RUBBERSTAMP_JACCARD:
        raise CompilerError(
            f"{edge.edge_id}: mirror_twin_defense fails anti-rubber-stamp similarity check vs finding.pvf.claim"
        )
    if _jaccard(_alnum_tokens(edge.mirror_twin_kill_test), _alnum_tokens(finding.pvf.kill_condition)) >= MAX_RUBBERSTAMP_JACCARD:
        raise CompilerError(
            f"{edge.edge_id}: mirror_twin_kill_test fails anti-rubber-stamp similarity check vs finding.pvf.kill_condition"
        )
    if (
        edge.resolution.resolution_status == "RESOLVED_BY_GLASS_BIIMPLICATION"
        and edge.resolution.resolution_artifact_sha256 == finding.proof_artifact_sha256
    ):
        raise ArtifactIntegrityError(
            f"{edge.edge_id}: circular glass biimplication rejected (resolution artifact SHA-256 == proof artifact SHA-256)"
        )


def _render_resolution_section(res: MirrorTwinResolution) -> str:
    if res.resolution_status == "RESOLVED_BY_GLASS_BIIMPLICATION":
        return (
            f"## End-Step FERM Mirror-Twin Resolution (`RESOLVED_BY_GLASS_BIIMPLICATION`)\n\n"
            f"- **Outcome:** `{res.resolution_verdict}`\n"
            f"- **Counterfactual `T<->T / F<->F` Glass Chain:** {res.biimplication_chain}\n"
            f"- **Verified Glass Artifact:** `{res.resolution_artifact_path}` (SHA-256 `{res.resolution_artifact_sha256}`)\n"
            f"- **Verbatim Glass Excerpt:**\n\n"
            f"{_fenced_block(res.resolution_excerpt_quote or '', 'text')}\n"
        )
    if res.resolution_status == "OPEN_OUTSIDER_TEST_REQUEST":
        assert res.next_pvf_test is not None
        return (
            f"## End-Step FERM Mirror-Twin Resolution (`OPEN_OUTSIDER_TEST_REQUEST`)\n\n"
            f"- **Why unresolved inside our current bubble:** {res.why_unresolved_here}\n"
            f"- **Actionable Outsider PVF Test (`{res.next_pvf_test.char_count}/{MAX_PVF_CHARS}` chars, sha256 `{res.next_pvf_test.content_sha256()}`):**\n\n"
            f"{_fenced_block(res.next_pvf_test.render(), 'text')}\n"
        )
    assert res.next_pvf_test is not None
    return (
        f"## End-Step FERM Mirror-Twin Resolution (`THESIS_PVF_TEST_CANDIDATE`)\n\n"
        f"- **Target Thesis Track:** `{res.thesis_track_id}`\n"
        f"- **Why unresolved inside our current bubble:** {res.why_unresolved_here}\n"
        f"- **Proposed `PVF-Test-candidate` (`{res.next_pvf_test.char_count}/{MAX_PVF_CHARS}` chars, sha256 `{res.next_pvf_test.content_sha256()}`):**\n\n"
        f"{_fenced_block(res.next_pvf_test.render(), 'text')}\n"
    )


def _render_response_md(edge: TargetClaimEdge, finding: EvidenceFinding, card_status: str) -> str:
    verb = (
        "Falsification / Confound Response"
        if edge.logical_direction == "MODUS_TOLLENS_FALSIFIES"
        else "Independent Replication Response"
    )
    if card_status == "KILLED_BY_MIRROR_TWIN_BRINE":
        banner = (
            "> **STATUS: `KILLED_BY_MIRROR_TWIN_BRINE`** — End-step glass bi-implication proved the Mirror Twin kills this response card. Archived as negative evidence; DO NOT cite as refutation.\n"
        )
    elif card_status == "READY_CLASS0_VERIFIED":
        banner = (
            "> **STATUS: `READY_CLASS0_VERIFIED`** — Both evidence (`CLASS_0_EXECUTED`) and local target document (`FULL_TEXT_RETRIEVED`) SHA-256 verified.\n"
        )
    else:
        banner = (
            f"> **STATUS: `{card_status}`** — Evidence is `CLASS_0_EXECUTED`, but target retrieval is `{edge.target_retrieval_status}`. Verify exact target full text before external submission.\n"
        )

    target_grounding = ""
    if edge.target_artifact_path and edge.target_premise_excerpt:
        target_grounding = (
            f"- **Verified target full-text artifact:** `{edge.target_artifact_path}` (SHA-256 `{edge.target_artifact_sha256}`)\n"
            f"- **Verbatim target premise excerpt:**\n\n"
            f"{_fenced_block(edge.target_premise_excerpt, 'text')}\n\n"
        )

    repro_block = (
        f"CMD: {finding.verifier_receipt.verifier_cmd}\n"
        f"EXIT: {finding.verifier_receipt.exit_code}\n"
        f"OUTPUT:\n{finding.verifier_receipt.observed_output}"
    )

    return (
        f"# Minimal Viable {verb}: `{edge.target_doc_id}`\n\n"
        f"{banner}\n"
        f"- **Edge ID:** `{edge.edge_id}` · **Finding ID:** `{finding.finding_id}` (`{finding.polarity}` / `{finding.provenance_tier}`)\n"
        f"- **Target Document:** {edge.target_citation} (`{edge.target_retrieval_status}`)\n"
        f"- **Paired Mirror Twin:** [`{edge.target_doc_id}__MIRROR_TWIN.md`]({edge.target_doc_id}__MIRROR_TWIN.md)\n\n"
        f"## 1. Single PVF Statement (`{finding.pvf.char_count}/{MAX_PVF_CHARS}` chars, sha256 `{finding.pvf.content_sha256()}`)\n\n"
        f"{_fenced_block(finding.pvf.render(), 'text')}\n\n"
        f"## 2. Target Load-Bearing Premise & Logical Link (`{edge.logical_direction}`)\n\n"
        f"- **Stated target premise:** {edge.target_premise}\n"
        f"- **Why this single finding impacts the target:** {edge.implication_link}\n\n"
        f"{target_grounding}"
        f"## 3. Executed `CLASS_0` Proof & Verbatim Excerpt\n\n"
        f"- **Artifact path:** `{finding.proof_artifact_path}`\n"
        f"- **Artifact SHA-256 (verified live):** `{finding.proof_artifact_sha256}`\n"
        f"- **Verbatim excerpt from artifact:**\n\n"
        f"{_fenced_block(finding.proof_excerpt_quote, 'text')}\n\n"
        f"## 4. Verification / Reproduction Log\n\n"
        f"{_fenced_block(repro_block, 'text')}\n\n"
        f"## 5. Denominator, Scope & Non-Claims\n\n"
        f"- **Scope boundary:** {finding.denominator_and_scope}\n"
        f"- **Epistemic rule:** `certifies_zero_unknowns: false`. Always inspect paired Mirror Twin & End-Step Resolution.\n\n"
        f"{_render_resolution_section(edge.resolution)}"
    )


def _render_mirror_twin_md(edge: TargetClaimEdge, finding: EvidenceFinding, card_status: str) -> str:
    return (
        f"# Adversarial Mirror-Twin Defense of Target: `{edge.target_doc_id}`\n\n"
        f"- **Prosecuting Response Card:** [`{edge.target_doc_id}__RESPONSE.md`]({edge.target_doc_id}__RESPONSE.md) (`{card_status}`)\n"
        f"- **Edge ID:** `{edge.edge_id}` · **Finding ID:** `{finding.finding_id}`\n"
        f"- **Target Document:** {edge.target_citation} (`{edge.target_retrieval_status}`)\n\n"
        f"## 1. Strongest Case That Our Response Card Fails (Target Survives)\n\n"
        f"{edge.mirror_twin_defense}\n\n"
        f"## 2. Exact Kill Test Against Our Own Response Card\n\n"
        f"- **Kill criterion (routes our response card to `BRINE`):** {edge.mirror_twin_kill_test}\n\n"
        f"## 3. Denominator & Retrieval-Scope Audit\n\n"
        f"- **Our finding's declared scope:** {finding.denominator_and_scope}\n"
        f"- **Target retrieval status:** `{edge.target_retrieval_status}` "
        f"({'SHA-256 verified local full text' if edge.target_retrieval_status == 'FULL_TEXT_RETRIEVED' else 'WARNING: target full text unverified — strawman risk active'}).\n"
        f"- **Epistemic posture:** `ASSUME_NOTHING`, `certifies_zero_unknowns: false`.\n\n"
        f"{_render_resolution_section(edge.resolution)}"
    )


def _write_exclusive_nofollow(path: Path, text: str) -> str:
    raw = text.encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags, 0o644)
    try:
        view = memoryview(raw)
        written = 0
        while written < len(raw):
            n = os.write(fd, view[written:])
            if n <= 0:
                raise OSError(f"Short write stalled on {path}")
            written += n
    finally:
        os.close(fd)
    return hashlib.sha256(raw).hexdigest()


def _check_not_denied(resolved: Path, denied_paths: Sequence[Path], label: str) -> None:
    for denied in denied_paths:
        if resolved == denied:
            raise ArtifactIntegrityError(f"{label} targets protected/blind-ledger path: {resolved}")
        try:
            resolved.relative_to(denied)
            inside = True
        except ValueError:
            inside = False
        if inside:
            raise ArtifactIntegrityError(f"{label} lies inside sealed/blind-hold vault: {resolved}")


def _check_out_dir_clean(out_dir: Path, denied_paths: Sequence[Path]) -> None:
    """Reject symlinks along absolute out_dir ancestry, existing out_dir, or sealed vault targets."""
    if out_dir.is_symlink() or out_dir.exists():
        raise CompilerError(
            f"out_dir already exists or is a symlink (refusing stale-card contamination / clobber): {out_dir}"
        )
    abs_out = out_dir if out_dir.is_absolute() else (Path.cwd() / out_dir)
    parent = abs_out.parent
    cur = Path("/")
    for part in parent.parts:
        if part in ("", "/"):
            continue
        cur = cur / part
        if cur.is_symlink():
            raise CompilerError(f"Symlink ancestor rejected for out_dir: {cur}")
    _check_not_denied(parent.resolve() / abs_out.name, denied_paths, "out_dir")


def _read_bounded_cli_json(path: Path, denied_paths: Sequence[Path], label: str) -> Any:
    if "\x00" in str(path):
        raise CompilerError(f"{label} contains NUL byte")
    if path.is_symlink():
        raise ArtifactIntegrityError(f"{label} symlink rejected: {path}")
    resolved = path.resolve()
    _check_not_denied(resolved, denied_paths, label)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(resolved, flags)
    except OSError as exc:
        raise ArtifactIntegrityError(f"Cannot open {label} {path}: {exc}") from exc
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink > 1:
            raise ArtifactIntegrityError(f"{label} must be a non-hardlinked regular file: {path}")
        if st.st_size > MAX_ARTIFACT_BYTES:
            raise ArtifactIntegrityError(f"{label} exceeds {MAX_ARTIFACT_BYTES} byte cap: {path}")
        chunks: List[bytes] = []
        total = 0
        while True:
            buf = os.read(fd, 65536)
            if not buf:
                break
            total += len(buf)
            if total > MAX_ARTIFACT_BYTES:
                raise ArtifactIntegrityError(f"{label} exceeded {MAX_ARTIFACT_BYTES} byte cap")
            chunks.append(buf)
        raw = b"".join(chunks).decode("utf-8", errors="strict")
    finally:
        os.close(fd)
    return strict_json_loads(raw)


def compile_response_cards(
    evidence_raw: Sequence[Dict[str, Any]],
    edges_raw: Sequence[Dict[str, Any]],
    repo_root: Path,
    out_dir: Path,
    seal_readonly: bool = False,
    allowed_roots: Tuple[str, ...] = ("results",),
    verifier_registry: Optional[PVFRegistryGate] = None,
) -> Dict[str, Any]:
    if not isinstance(evidence_raw, list) or not isinstance(edges_raw, list):
        raise CompilerError("evidence and edges inputs must be JSON lists")
    if not edges_raw:
        raise CompilerError("target_claims must contain at least one edge")

    denied_paths, ledger_loaded, denied_vault_count = _load_sealed_denylist(repo_root)
    _check_out_dir_clean(out_dir, denied_paths)

    findings: Dict[str, EvidenceFinding] = {}
    seen_finding_cf: Set[str] = set()
    for row in evidence_raw:
        ef = EvidenceFinding.from_dict(row, repo_root=repo_root, denied_paths=denied_paths, allowed_roots=allowed_roots)
        cf = ef.finding_id.casefold()
        if cf in seen_finding_cf:
            raise CompilerError(f"Duplicate finding_id (case-folded): {ef.finding_id}")
        seen_finding_cf.add(cf)
        findings[ef.finding_id] = ef

    seen_edge_cf: Set[str] = set()
    seen_target_cf: Set[str] = set()
    edges: List[TargetClaimEdge] = []
    for row in edges_raw:
        edge = TargetClaimEdge.from_dict(row, repo_root=repo_root, denied_paths=denied_paths, allowed_roots=allowed_roots)
        ecf = edge.edge_id.casefold()
        tcf = edge.target_doc_id.casefold()
        if ecf in seen_edge_cf:
            raise CompilerError(f"Duplicate edge_id (case-folded): {edge.edge_id}")
        if tcf in seen_target_cf:
            raise DuplicateTargetDocumentError(
                f"1-per-document rule violated (case-folded): duplicate target_doc_id {edge.target_doc_id!r}"
            )
        if edge.linked_finding_id not in findings:
            raise CompilerError(f"{edge.edge_id}: unknown linked_finding_id {edge.linked_finding_id!r}")
        _check_direction_matches_polarity(edge, findings[edge.linked_finding_id])
        seen_edge_cf.add(ecf)
        seen_target_cf.add(tcf)
        edges.append(edge)

    # Atomic sibling staging directory (zero partial writes on error!)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    staging_dir = out_dir.parent / f".staging_{out_dir.name}_{os.getpid()}_{secrets.token_hex(4)}"
    staging_dir.mkdir(mode=0o755, exist_ok=False)
    try:
        cards_dir = staging_dir / "cards"
        cards_dir.mkdir(mode=0o755, exist_ok=False)

        records: List[Dict[str, Any]] = []
        emitted_digests: Dict[str, str] = {}
        counts = {
            "ready_class0_verified": 0,
            "staged_pending_target_full_text": 0,
            "killed_by_mirror_twin_brine": 0,
            "blocked_non_class0": 0,
            "resolution_glass_biimplication": 0,
            "resolution_open_outsider_test": 0,
            "resolution_thesis_pvf_candidate": 0,
        }

        for edge in sorted(edges, key=lambda e: e.edge_id):
            finding = findings[edge.linked_finding_id]

            # Optional live PVFRegistryGate verification for CLASS_0_EXECUTED findings
            live_gate_result: Optional[Dict[str, Any]] = None
            if finding.provenance_tier == "CLASS_0_EXECUTED" and verifier_registry is not None:
                live_gate_result = verifier_registry.evaluate(finding.pvf)
                if not (live_gate_result.get("admitted") is True and live_gate_result.get("passed") is True):
                    counts["blocked_non_class0"] += 1
                    records.append({
                        "edge_id": edge.edge_id,
                        "target_doc_id": edge.target_doc_id,
                        "linked_finding_id": finding.finding_id,
                        "polarity": finding.polarity,
                        "provenance_tier": finding.provenance_tier,
                        "card_status": "BLOCKED_LIVE_VERIFIER_FAILED",
                        "live_gate_result": live_gate_result,
                        "emitted_files": [],
                    })
                    continue

            if finding.provenance_tier != "CLASS_0_EXECUTED":
                status = f"BLOCKED_{finding.provenance_tier}"
                counts["blocked_non_class0"] += 1
                records.append({
                    "edge_id": edge.edge_id,
                    "target_doc_id": edge.target_doc_id,
                    "linked_finding_id": finding.finding_id,
                    "polarity": finding.polarity,
                    "provenance_tier": finding.provenance_tier,
                    "target_retrieval_status": edge.target_retrieval_status,
                    "logical_direction": edge.logical_direction,
                    "card_status": status,
                    "emitted_files": [],
                    "block_reason": f"Fail-closed anti-laundering gate: provenance_tier={finding.provenance_tier} != CLASS_0_EXECUTED",
                })
                continue

            if (
                edge.resolution.resolution_status == "RESOLVED_BY_GLASS_BIIMPLICATION"
                and edge.resolution.resolution_verdict == "TWIN_KILLS_RESPONSE_ROUTE_TO_BRINE"
            ):
                status = "KILLED_BY_MIRROR_TWIN_BRINE"
                counts["killed_by_mirror_twin_brine"] += 1
            elif edge.target_retrieval_status == "FULL_TEXT_RETRIEVED":
                status = "READY_CLASS0_VERIFIED"
                counts["ready_class0_verified"] += 1
            else:
                status = "STAGED_PENDING_TARGET_FULL_TEXT"
                counts["staged_pending_target_full_text"] += 1

            if edge.resolution.resolution_status == "RESOLVED_BY_GLASS_BIIMPLICATION":
                counts["resolution_glass_biimplication"] += 1
            elif edge.resolution.resolution_status == "OPEN_OUTSIDER_TEST_REQUEST":
                counts["resolution_open_outsider_test"] += 1
            else:
                counts["resolution_thesis_pvf_candidate"] += 1

            resp_rel = f"cards/{edge.target_doc_id}__RESPONSE.md"
            mt_rel = f"cards/{edge.target_doc_id}__MIRROR_TWIN.md"
            resp_sha = _write_exclusive_nofollow(staging_dir / resp_rel, _render_response_md(edge, finding, status))
            mt_sha = _write_exclusive_nofollow(staging_dir / mt_rel, _render_mirror_twin_md(edge, finding, status))
            emitted_digests[resp_rel] = resp_sha
            emitted_digests[mt_rel] = mt_sha

            res_summary: Dict[str, Any] = {"resolution_status": edge.resolution.resolution_status}
            if edge.resolution.resolution_status == "RESOLVED_BY_GLASS_BIIMPLICATION":
                res_summary["resolution_verdict"] = edge.resolution.resolution_verdict
                res_summary["resolution_artifact_path"] = edge.resolution.resolution_artifact_path
                res_summary["resolution_artifact_sha256"] = edge.resolution.resolution_artifact_sha256
            else:
                assert edge.resolution.next_pvf_test is not None
                res_summary["next_pvf_statement_id"] = edge.resolution.next_pvf_test.statement_id
                res_summary["next_pvf_char_count"] = edge.resolution.next_pvf_test.char_count
                res_summary["next_pvf_sha256_16"] = edge.resolution.next_pvf_test.content_sha256()
                if edge.resolution.thesis_track_id:
                    res_summary["thesis_track_id"] = edge.resolution.thesis_track_id

            rec: Dict[str, Any] = {
                "edge_id": edge.edge_id,
                "target_doc_id": edge.target_doc_id,
                "target_citation": edge.target_citation,
                "linked_finding_id": finding.finding_id,
                "polarity": finding.polarity,
                "provenance_tier": finding.provenance_tier,
                "target_retrieval_status": edge.target_retrieval_status,
                "logical_direction": edge.logical_direction,
                "card_status": status,
                "pvf_statement_id": finding.pvf.statement_id,
                "pvf_char_count": finding.pvf.char_count,
                "pvf_sha256_16": finding.pvf.content_sha256(),
                "proof_artifact_path": finding.proof_artifact_path,
                "proof_artifact_sha256": finding.proof_artifact_sha256,
                "mirror_twin_resolution": res_summary,
                "emitted_files": [resp_rel, mt_rel],
                "emitted_sha256": {resp_rel: resp_sha, mt_rel: mt_sha},
            }
            if edge.target_artifact_path:
                rec["target_artifact_path"] = edge.target_artifact_path
                rec["target_artifact_sha256"] = edge.target_artifact_sha256
            if live_gate_result is not None:
                rec["live_gate_result"] = live_gate_result
            records.append(rec)

        manifest = {
            "schema": "minimal_viable_response_cards_v3",
            "certifies_zero_unknowns": False,
            "ferm_end_of_experiment_gate": True,
            "vault_ledger_loaded": ledger_loaded,
            "denied_vault_count": denied_vault_count,
            "rules_enforced": [
                "pvf_512_char_and_utf8_byte_cap",
                "bound_verify_id_slug_and_verifier_receipt",
                "blind_vault_ledger_sealed_path_denylist_fail_closed",
                "single_open_bounded_sha256_no_hardlink_and_substantive_quote",
                "class0_executed_only_anti_laundering_gate",
                "non_circular_glass_artifact_distinct_from_proof",
                "grounded_target_full_text_vs_public_summary_separation",
                "strict_1_response_plus_1_mirror_twin_per_casefold_target_doc_id",
                "anti_rubber_stamp_jaccard_and_homoglyph_mirror_twin_gate",
                "commonmark_dynamic_backtick_fencing",
                "mandatory_3way_ferm_mirror_twin_end_step_resolution",
                "atomic_staging_dir_no_symlink_clobber_and_0555_sealed_dirs",
            ],
            "counts": {
                "total_edges": len(edges),
                **counts,
            },
            "records": records,
        }
        manifest_rel = "COMPILE_MANIFEST.json"
        manifest_sha = _write_exclusive_nofollow(
            staging_dir / manifest_rel,
            json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        )
        emitted_digests[manifest_rel] = manifest_sha

        sha_lines = [f"{emitted_digests[rel]}  {rel}" for rel in sorted(emitted_digests)]
        _write_exclusive_nofollow(staging_dir / "SHA256SUMS.txt", "\n".join(sha_lines) + "\n")

        if seal_readonly:
            for rel in emitted_digests:
                os.chmod(staging_dir / rel, 0o444)
            os.chmod(staging_dir / "SHA256SUMS.txt", 0o444)
            os.chmod(cards_dir, 0o555)
            os.chmod(staging_dir, 0o555)

        os.rename(staging_dir, out_dir)
    except BaseException:
        # Clean up staging directory cleanly (unlocking 0o555/0o444 if needed)
        if staging_dir.exists():
            try:
                os.chmod(staging_dir, 0o755)
            except OSError:
                pass
            for root, dirs, files in os.walk(staging_dir):
                for dname in dirs:
                    dp = Path(root) / dname
                    if not dp.is_symlink():
                        try:
                            os.chmod(dp, 0o755)
                        except OSError:
                            pass
                for fn in files:
                    p = Path(root) / fn
                    if not p.is_symlink():
                        try:
                            os.chmod(p, 0o644)
                        except OSError:
                            pass
            shutil.rmtree(staging_dir, ignore_errors=True)
        raise

    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compile deterministic Minimal Viable Response Cards + Mirror Twins (v3).")
    ap.add_argument("--evidence", type=Path, required=True, help="Path to evidence_ledger.json")
    ap.add_argument("--targets", type=Path, required=True, help="Path to target_claims.json")
    ap.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root for proof artifact paths")
    ap.add_argument("--out-dir", type=Path, required=True, help="New output directory (must not exist)")
    ap.add_argument("--seal", action="store_true", help="Lock emitted artifacts read-only (0o444 files, 0o555 dirs)")
    args = ap.parse_args(argv)

    try:
        if "\x00" in str(args.repo_root) or "\x00" in str(args.out_dir):
            raise CompilerError("CLI path contains NUL byte")
        denied_paths, _, _ = _load_sealed_denylist(args.repo_root)
        ev_doc = _read_bounded_cli_json(args.evidence, denied_paths, "--evidence")
        tg_doc = _read_bounded_cli_json(args.targets, denied_paths, "--targets")
        evidence_list = ev_doc["findings"] if isinstance(ev_doc, dict) and "findings" in ev_doc else ev_doc
        edges_list = tg_doc["edges"] if isinstance(tg_doc, dict) and "edges" in tg_doc else tg_doc

        manifest = compile_response_cards(
            evidence_raw=evidence_list,
            edges_raw=edges_list,
            repo_root=args.repo_root,
            out_dir=args.out_dir,
            seal_readonly=args.seal,
        )
    except (CompilerError, PVFSchemaError, PVFSprawlError, OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error_type": type(exc).__name__, "error": str(exc)}), file=sys.stderr)
        return 2

    print(json.dumps({
        "ok": True,
        "out_dir": str(args.out_dir),
        "counts": manifest["counts"],
        "sealed": bool(args.seal),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
