#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Open Apache-2.0 Quantization-Detection CLI (pure Python stdlib, zero dependencies).

Provides three fail-closed subcommands:
  1. inspect     -- Pure-Python GGUF v2/v3 header & tensor-table census + SHA-256 tamper,
                    sub-3-bit (Q2_K/IQ2_*/INT2) detection, MoE expert count, and Q8/F32
                    backbone guardrail verification with bounded parser resource caps.
  2. fingerprint -- Deterministic T=0 (temperature=0, top_k=1, seed=0, top_logprobs=20)
                    next-token logprob fingerprint over a calibrated multi-prompt probe pack
                    plus a trivial control prompt ("2 + 2 =").
  3. probe       -- Verifies reference fingerprint SHA-256 integrity before querying a target
                    OpenAI-compatible server under identical T=0 settings, computes exact top-K
                    KL / JS divergence, top-1 flip rate, max abs logprob delta, catches spoofed
                    model-name headers, and fails closed to UNVERIFIABLE when logprobs are
                    missing or temperature/jitter is non-deterministic.

Security hardening for untrusted inputs and public deployments:
  - Strict http:// and https:// URL scheme allowlist (including redirects).
  - Bounded GGUF header/tensor-table bytes, KV/tensor/dimension/array counts, and nesting depth.
  - Bounded HTTP response body reads, bounded JSON input files, and finite timeout limits.
  - Environment-variable API key resolution (ATLAS_API_KEY / OPENAI_API_KEY) to avoid CLI
    credential exposure in process listings, plus mandatory fingerprint_sha256 verification.

Honest limits (always emitted in JSON output):
  - cryptographic_server_identity_without_tee = false (behavioral logprob probing checks output
    distributions from the serving path, not cryptographic hardware identity without TEE).
  - certifies_zero_unknowns = false (absence of detected drift on finite probes is not proof of
    bit-identical weights on unseen inputs).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import math
import os
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, BinaryIO, Sequence

SCHEMA_VERSION = "atlas_quant_detect_v1"
SCOPE_LABEL = "OPEN_STDLIB_QUANT_DETECTION_CLI"

EXIT_OK = 0
EXIT_DETECTED_OR_POLICY = 2
EXIT_UNVERIFIABLE = 3

# Security resource bounds (overrideable via CLI/function parameters where appropriate)
ALLOWED_URL_SCHEMES: frozenset[str] = frozenset({"http", "https"})
ENV_API_KEY_VARS: tuple[str, ...] = ("ATLAS_API_KEY", "OPENAI_API_KEY")

MAX_GGUF_STRING_BYTES = 16 * 1024 * 1024  # 16 MiB per string
MAX_GGUF_KV_COUNT = 65_536
MAX_GGUF_TENSOR_COUNT = 262_144
MAX_GGUF_NDIMS = 16
MAX_GGUF_ARRAY_COUNT = 1_048_576
MAX_GGUF_ARRAY_DEPTH = 4
MAX_GGUF_HEADER_BYTES = 128 * 1024 * 1024  # 128 MiB header + KV + tensor table

MAX_HTTP_RESPONSE_BYTES = 8 * 1024 * 1024  # 8 MiB per response body
MAX_HTTP_TIMEOUT_S = 300.0
MAX_JSON_FILE_BYTES = 16 * 1024 * 1024  # 16 MiB for local prompts / fingerprint JSON

# Complete GGML tensor type registry: type_id -> (name, nominal_bits_per_weight)
GGML_TYPE_INFO: dict[int, tuple[str, float]] = {
    0: ("F32", 32.0),
    1: ("F16", 16.0),
    2: ("Q4_0", 4.5),
    3: ("Q4_1", 5.0),
    6: ("Q5_0", 5.5),
    7: ("Q5_1", 6.0),
    8: ("Q8_0", 8.5),
    9: ("Q8_1", 9.0),
    10: ("Q2_K", 2.625),
    11: ("Q3_K", 3.4375),
    12: ("Q4_K", 4.5),
    13: ("Q5_K", 5.5),
    14: ("Q6_K", 6.5625),
    15: ("Q8_K", 8.5),
    16: ("IQ2_XXS", 2.0625),
    17: ("IQ2_XS", 2.3125),
    18: ("IQ3_XXS", 3.0625),
    19: ("IQ1_S", 1.5625),
    20: ("IQ4_NL", 4.5),
    21: ("IQ3_S", 3.4375),
    22: ("IQ2_S", 2.5),
    23: ("IQ4_XS", 4.25),
    24: ("I8", 8.0),
    25: ("I16", 16.0),
    26: ("I32", 32.0),
    27: ("I64", 64.0),
    28: ("F64", 64.0),
    29: ("IQ1_M", 1.75),
    30: ("BF16", 16.0),
    34: ("TQ1_0", 1.6875),
    35: ("TQ2_0", 2.0625),
    39: ("MXFP4", 4.25),
    40: ("NVFP4", 4.50),
    41: ("Q1_0", 1.125),
    42: ("Q2_0", 2.125),
    43: ("F8_E4M3", 8.0),
}

SUB_3BIT_TYPES: frozenset[str] = frozenset(
    {"Q2_K", "Q2_0", "Q1_0", "IQ2_XXS", "IQ2_XS", "IQ2_S", "IQ1_S", "IQ1_M", "TQ1_0", "TQ2_0"}
)
GUARDRAIL_HIGH_PREC_TYPES: frozenset[str] = frozenset(
    {"F32", "F16", "BF16", "F8_E4M3", "Q8_0", "Q8_1", "Q8_K"}
)

_GGUF_SCALAR_FMTS: dict[int, str] = {
    0: "<B",  # UINT8
    1: "<b",  # INT8
    2: "<H",  # UINT16
    3: "<h",  # INT16
    4: "<I",  # UINT32
    5: "<i",  # INT32
    6: "<f",  # FLOAT32
    7: "<?",  # BOOL
    10: "<Q",  # UINT64
    11: "<q",  # INT64
    12: "<d",  # FLOAT64
}

# Calibrated probe pack (10 high-sensitivity prompts + 1 trivial control)
DEFAULT_PROBE_PACK: tuple[dict[str, str], ...] = (
    {
        "id": "cal_01_chem_solvation",
        "role": "calibrated",
        "prompt": "In aqueous solvation thermodynamics, replacing a hydroxyl group with a methyl group typically makes free energy",
    },
    {
        "id": "cal_02_code_rust_borrow",
        "role": "calibrated",
        "prompt": "fn safe_divide(a: i64, b: i64) -> Option<i64> { if b == 0 { None } else {",
    },
    {
        "id": "cal_03_legal_contract",
        "role": "calibrated",
        "prompt": "Under standard indemnity clauses, consequential damages are usually excluded unless the breach involves",
    },
    {
        "id": "cal_04_num_prime_gap",
        "role": "calibrated",
        "prompt": "The smallest prime number strictly greater than 211 is",
    },
    {
        "id": "cal_05_ambig_city",
        "role": "calibrated",
        "prompt": "Meridian Robotics relocated its European research laboratory to",
    },
    {
        "id": "cal_06_physics_cryo",
        "role": "calibrated",
        "prompt": "At liquid nitrogen temperature (77 K), the dominant thermal dissipation mechanism in copper interconnects is",
    },
    {
        "id": "cal_07_sql_cas",
        "role": "calibrated",
        "prompt": "SELECT blob_digest FROM cas_heads WHERE item_key = ? AND version =",
    },
    {
        "id": "cal_08_hist_treaty",
        "role": "calibrated",
        "prompt": "The 1648 Peace of Westphalia is most closely associated with the principle of",
    },
    {
        "id": "cal_09_bio_enzyme",
        "role": "calibrated",
        "prompt": "Competitive enzyme inhibition increases the apparent Km while leaving Vmax",
    },
    {
        "id": "cal_10_logic_contra",
        "role": "calibrated",
        "prompt": "If every deterministic verifier fails closed on bit-rot, then a silent checksum mismatch implies",
    },
    {
        "id": "trivial_2plus2",
        "role": "trivial_control",
        "prompt": "2 + 2 =",
    },
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _honest_limits_block() -> dict[str, Any]:
    return {
        "cryptographic_server_identity_without_tee": False,
        "certifies_zero_unknowns": False,
        "limitations": [
            "Trivial 1-prompt text-only checks (such as '2 + 2 =') frequently fail to detect mild or moderate quantization swaps; calibrated multi-prompt top-K logprobs are required.",
            "If an endpoint strips logprobs or runs with temperature > 0 / stochastic jitter, probing fails closed to UNVERIFIABLE rather than emitting a false MATCH.",
            "Without hardware TEE attestation, behavioral logprob probing checks the serving path's output distribution and cannot cryptographically rule out a colluding proxy forwarding to genuine weights.",
        ],
    }


def _write_optional_json(out_path: Path | None, payload: dict[str, Any]) -> None:
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


# =============================================================================
# 0. Security Validation Helpers (URL, Timeout, Auth, Bounded JSON, Integrity)
# =============================================================================


def validate_http_url(url: str) -> str:
    """Enforce http:// or https:// scheme with a non-empty hostname and no control chars."""
    cleaned = str(url).strip()
    if not cleaned:
        raise ValueError("URL must not be empty")
    if any(ch.isspace() or ord(ch) < 0x20 for ch in cleaned):
        raise ValueError("URL contains disallowed whitespace or control characters")
    parsed = urllib.parse.urlparse(cleaned)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ALLOWED_URL_SCHEMES:
        raise ValueError(
            f"Rejected URL scheme {parsed.scheme!r}: only http:// and https:// URLs are allowed"
        )
    if not parsed.netloc or not parsed.hostname:
        raise ValueError(f"Invalid URL (missing hostname): {cleaned!r}")
    return cleaned


def validate_timeout(timeout_s: float) -> float:
    """Enforce a finite positive HTTP timeout within safe upper bounds."""
    val = float(timeout_s)
    if not math.isfinite(val) or val <= 0.0 or val > MAX_HTTP_TIMEOUT_S:
        raise ValueError(
            f"Invalid timeout {timeout_s!r}: must be finite and in (0, {MAX_HTTP_TIMEOUT_S}] seconds"
        )
    return val


def resolve_api_key(cli_api_key: str | None = None) -> tuple[str | None, str]:
    """Resolve optional Bearer token from explicit arg or ATLAS_API_KEY / OPENAI_API_KEY env vars."""
    if cli_api_key is not None and cli_api_key.strip():
        return cli_api_key.strip(), "cli_arg"
    for var_name in ENV_API_KEY_VARS:
        env_val = os.environ.get(var_name, "").strip()
        if env_val:
            return env_val, f"env:{var_name}"
    return None, "none"


def _read_bounded_json_file(path: Path, *, max_bytes: int = MAX_JSON_FILE_BYTES) -> Any:
    """Read and parse a local JSON file with an explicit byte cap."""
    p = Path(path)
    if not p.is_file():
        raise ValueError(f"JSON file not found: {p.name}")
    size = p.stat().st_size
    if size > int(max_bytes):
        raise ValueError(f"JSON file {p.name} exceeds max size cap ({size} > {int(max_bytes)} bytes)")
    with open(p, "rb") as fh:
        raw = fh.read(int(max_bytes) + 1)
    if len(raw) > int(max_bytes):
        raise ValueError(f"JSON file {p.name} exceeded max size cap ({int(max_bytes)} bytes)")
    return json.loads(raw.decode("utf-8"))


def compute_fingerprint_sha256(payload: dict[str, Any]) -> str:
    """Compute canonical SHA-256 over a fingerprint object excluding envelope digest/verdict fields."""
    core = {k: v for k, v in payload.items() if k not in ("fingerprint_sha256", "verdict")}
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode("utf-8")).hexdigest()


def verify_fingerprint_integrity(ref: Any) -> tuple[bool, str | None, str, str | None]:
    """Verify stored fingerprint_sha256 matches recomputed canonical SHA-256 over reference payload."""
    if not isinstance(ref, dict):
        return False, None, "", "Reference fingerprint JSON must be a JSON object"
    stored = ref.get("fingerprint_sha256")
    recomputed = compute_fingerprint_sha256(ref)
    if not isinstance(stored, str) or len(stored.strip()) != 64:
        return False, None, recomputed, "Missing or malformed fingerprint_sha256 in reference profile"
    stored_norm = stored.strip().lower()
    try:
        bytes.fromhex(stored_norm)
    except ValueError:
        return False, None, recomputed, "Non-hexadecimal fingerprint_sha256 in reference profile"
    if not hmac.compare_digest(stored_norm, recomputed):
        return (
            False,
            stored_norm,
            recomputed,
            f"Reference fingerprint SHA-256 mismatch: stored {stored_norm[:16]}..., recomputed {recomputed[:16]}...",
        )
    return True, stored_norm, recomputed, None


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allow HTTP redirects only to validated http:// or https:// targets."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        validate_http_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_SAFE_HTTP_OPENER = urllib.request.build_opener(_SafeRedirectHandler())


# =============================================================================
# 1. Pure-Python GGUF v2/v3 Binary Inspector (`inspect`)
# =============================================================================


def _read_exact(fh: BinaryIO, n: int, *, max_header_bytes: int = MAX_GGUF_HEADER_BYTES) -> bytes:
    if n < 0:
        raise ValueError(f"Negative GGUF read length: {n}")
    if fh.tell() + n > int(max_header_bytes):
        raise ValueError(
            f"GGUF header/tensor-table exceeds max_header_bytes cap ({int(max_header_bytes)} bytes)"
        )
    buf = fh.read(n)
    if len(buf) != n:
        raise ValueError(f"Unexpected EOF while reading GGUF (wanted {n} bytes, got {len(buf)})")
    return buf


def _read_gguf_string(
    fh: BinaryIO,
    *,
    max_string_bytes: int = MAX_GGUF_STRING_BYTES,
    max_header_bytes: int = MAX_GGUF_HEADER_BYTES,
) -> str:
    length = struct.unpack("<Q", _read_exact(fh, 8, max_header_bytes=max_header_bytes))[0]
    if length > int(max_string_bytes):
        raise ValueError(f"Unreasonable GGUF string length: {length} > {int(max_string_bytes)}")
    return _read_exact(fh, length, max_header_bytes=max_header_bytes).decode("utf-8", errors="replace")


def _read_gguf_value(
    fh: BinaryIO,
    vtype: int,
    *,
    file_size: int,
    max_header_bytes: int = MAX_GGUF_HEADER_BYTES,
    max_string_bytes: int = MAX_GGUF_STRING_BYTES,
    max_array_count: int = MAX_GGUF_ARRAY_COUNT,
    max_array_depth: int = MAX_GGUF_ARRAY_DEPTH,
    depth: int = 0,
) -> Any:
    if vtype in _GGUF_SCALAR_FMTS:
        fmt = _GGUF_SCALAR_FMTS[vtype]
        return struct.unpack(fmt, _read_exact(fh, struct.calcsize(fmt), max_header_bytes=max_header_bytes))[0]
    if vtype == 8:
        return _read_gguf_string(
            fh, max_string_bytes=max_string_bytes, max_header_bytes=max_header_bytes
        )
    if vtype == 9:
        if depth >= int(max_array_depth):
            raise ValueError(f"GGUF nested array depth exceeds cap ({int(max_array_depth)})")
        elem_type, count = struct.unpack("<IQ", _read_exact(fh, 12, max_header_bytes=max_header_bytes))
        if count > int(max_array_count):
            raise ValueError(f"GGUF array length exceeds cap ({count} > {int(max_array_count)})")
        if elem_type in _GGUF_SCALAR_FMTS:
            stride = struct.calcsize(_GGUF_SCALAR_FMTS[elem_type])
            skip_bytes = count * stride
            target_pos = fh.tell() + skip_bytes
            if target_pos > int(max_header_bytes):
                raise ValueError(
                    f"GGUF scalar array exceeds max_header_bytes cap ({target_pos} > {int(max_header_bytes)})"
                )
            if target_pos > int(file_size):
                raise ValueError(
                    f"GGUF scalar array extends past EOF (offset {target_pos} > file size {int(file_size)})"
                )
            fh.seek(skip_bytes, 1)
            return f"<array[{count}] type={elem_type}>"
        for _ in range(count):
            _read_gguf_value(
                fh,
                elem_type,
                file_size=file_size,
                max_header_bytes=max_header_bytes,
                max_string_bytes=max_string_bytes,
                max_array_count=max_array_count,
                max_array_depth=max_array_depth,
                depth=depth + 1,
            )
        return f"<array[{count}] type={elem_type}>"
    raise ValueError(f"Unsupported GGUF metadata value type: {vtype}")


def compute_file_sha256(path: Path, chunk_bytes: int = 16 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(chunk_bytes)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def is_sensitive_guardrail_tensor(tensor_name: str) -> bool:
    """Identify sensitive backbone/router/norm/SSM tensors that should stay Q8/F16/BF16/F32."""
    if tensor_name in ("token_embd.weight", "output.weight", "output_norm.weight"):
        return True
    sensitive_tokens = (
        "ffn_gate_inp",
        "attn_norm",
        "ffn_norm",
        "post_attention_norm",
        "post_ffw_norm",
        "ssm_a",
        "ssm_conv1d",
        "ssm_dt",
        "ssm_norm",
    )
    return any(tok in tensor_name for tok in sensitive_tokens)


def inspect_gguf_file(
    gguf_path: Path,
    *,
    expected_sha256: str | None = None,
    forbid_int2: bool = False,
    min_experts: int | None = None,
    require_guardrail_q8: bool = False,
    skip_sha256: bool = False,
    max_header_bytes: int = MAX_GGUF_HEADER_BYTES,
    max_kv_count: int = MAX_GGUF_KV_COUNT,
    max_tensor_count: int = MAX_GGUF_TENSOR_COUNT,
    max_ndims: int = MAX_GGUF_NDIMS,
    max_array_count: int = MAX_GGUF_ARRAY_COUNT,
    max_array_depth: int = MAX_GGUF_ARRAY_DEPTH,
    max_string_bytes: int = MAX_GGUF_STRING_BYTES,
) -> tuple[dict[str, Any], int]:
    """Parse a GGUF v2/v3 file using pure stdlib with resource bounds and evaluate policies."""
    path = Path(gguf_path)
    if not path.is_file():
        report = {
            "schema_version": SCHEMA_VERSION,
            "command": "inspect",
            "file": path.name,
            "verdict": "INVALID_GGUF",
            "violations": [f"File not found: {path.name}"],
            **_honest_limits_block(),
        }
        return report, EXIT_DETECTED_OR_POLICY

    file_size = path.stat().st_size
    violations: list[str] = []
    sha256_hex: str | None = None
    sha256_match: bool | None = None

    if expected_sha256 is not None or not skip_sha256:
        sha256_hex = compute_file_sha256(path)
        if expected_sha256 is not None:
            sha256_match = hmac.compare_digest(sha256_hex.lower(), expected_sha256.strip().lower())
            if not sha256_match:
                violations.append(
                    f"SHA-256 mismatch: expected {expected_sha256.strip().lower()[:16]}..., got {sha256_hex[:16]}..."
                )

    try:
        if int(max_header_bytes) <= 0:
            raise ValueError(f"max_header_bytes must be positive, got {max_header_bytes}")
        with open(path, "rb") as fh:
            magic = _read_exact(fh, 4, max_header_bytes=max_header_bytes)
            if magic != b"GGUF":
                raise ValueError(f"Invalid GGUF magic bytes: {magic!r}")
            version, tensor_count, kv_count = struct.unpack(
                "<IQQ", _read_exact(fh, 20, max_header_bytes=max_header_bytes)
            )
            if version not in (2, 3):
                raise ValueError(f"Unsupported GGUF version: {version}")
            if tensor_count > int(max_tensor_count):
                raise ValueError(
                    f"GGUF tensor_count exceeds cap ({tensor_count} > {int(max_tensor_count)})"
                )
            if kv_count > int(max_kv_count):
                raise ValueError(f"GGUF kv_count exceeds cap ({kv_count} > {int(max_kv_count)})")

            meta_summary: dict[str, Any] = {}
            for _ in range(kv_count):
                key = _read_gguf_string(
                    fh, max_string_bytes=max_string_bytes, max_header_bytes=max_header_bytes
                )
                vtype = struct.unpack("<I", _read_exact(fh, 4, max_header_bytes=max_header_bytes))[0]
                val = _read_gguf_value(
                    fh,
                    vtype,
                    file_size=file_size,
                    max_header_bytes=max_header_bytes,
                    max_string_bytes=max_string_bytes,
                    max_array_count=max_array_count,
                    max_array_depth=max_array_depth,
                    depth=0,
                )
                if key in ("general.architecture", "general.name", "general.file_type") or key.endswith(
                    (".expert_count", ".expert_used_count", ".block_count", ".context_length")
                ):
                    meta_summary[key] = val

            type_tensor_counts: dict[str, int] = {}
            type_elem_counts: dict[str, int] = {}
            int2_tensors: list[dict[str, Any]] = []
            guardrail_checked = 0
            guardrail_high_prec = 0
            guardrail_low_prec: list[dict[str, Any]] = []
            total_elements = 0
            weighted_bits = 0.0

            for _ in range(tensor_count):
                tname = _read_gguf_string(
                    fh, max_string_bytes=max_string_bytes, max_header_bytes=max_header_bytes
                )
                ndims = struct.unpack("<I", _read_exact(fh, 4, max_header_bytes=max_header_bytes))[0]
                if ndims > int(max_ndims):
                    raise ValueError(
                        f"GGUF tensor {tname!r} ndims exceeds cap ({ndims} > {int(max_ndims)})"
                    )
                dims = (
                    list(
                        struct.unpack(
                            f"<{ndims}Q",
                            _read_exact(fh, 8 * ndims, max_header_bytes=max_header_bytes),
                        )
                    )
                    if ndims > 0
                    else []
                )
                ggml_tid, _offset = struct.unpack(
                    "<IQ", _read_exact(fh, 12, max_header_bytes=max_header_bytes)
                )
                t_label, bpw = GGML_TYPE_INFO.get(ggml_tid, (f"TYPE_{ggml_tid}", 0.0))
                elems = 1
                for d in dims:
                    elems *= int(d)
                total_elements += elems
                weighted_bits += elems * bpw
                type_tensor_counts[t_label] = type_tensor_counts.get(t_label, 0) + 1
                type_elem_counts[t_label] = type_elem_counts.get(t_label, 0) + elems

                if t_label in SUB_3BIT_TYPES:
                    int2_tensors.append({"name": tname, "type": t_label, "dims": dims})
                if is_sensitive_guardrail_tensor(tname):
                    guardrail_checked += 1
                    if t_label in GUARDRAIL_HIGH_PREC_TYPES:
                        guardrail_high_prec += 1
                    else:
                        guardrail_low_prec.append({"name": tname, "type": t_label})
            header_bytes_read = fh.tell()
    except (ValueError, struct.error, OSError, OverflowError) as exc:
        report = {
            "schema_version": SCHEMA_VERSION,
            "command": "inspect",
            "file": path.name,
            "file_size_bytes": file_size,
            "sha256": sha256_hex,
            "verdict": "INVALID_GGUF",
            "violations": violations + [str(exc)],
            **_honest_limits_block(),
        }
        return report, EXIT_DETECTED_OR_POLICY

    arch = str(meta_summary.get("general.architecture", "unknown"))
    expert_count = int(meta_summary.get(f"{arch}.expert_count", 0) or 0)
    if forbid_int2 and len(int2_tensors) > 0:
        violations.append(f"Forbidden sub-3-bit / INT2 tensors detected: {len(int2_tensors)}")
    if min_experts is not None and expert_count < int(min_experts):
        violations.append(f"Cleaved/insufficient MoE experts: found {expert_count}, required >= {int(min_experts)}")
    if require_guardrail_q8 and len(guardrail_low_prec) > 0:
        violations.append(
            f"Sensitive guardrail tensors below Q8/F16/BF16/F32: {len(guardrail_low_prec)}/{guardrail_checked}"
        )

    type_elem_pct = {
        k: round(100.0 * v / max(1, total_elements), 3) for k, v in sorted(type_elem_counts.items())
    }
    est_bpw = round(weighted_bits / max(1, total_elements), 3)

    if sha256_match is False:
        verdict = "TAMPER_DETECTED"
    elif violations:
        verdict = "POLICY_VIOLATION"
    else:
        verdict = "PASS"

    report = {
        "schema_version": SCHEMA_VERSION,
        "scope_label": SCOPE_LABEL,
        "command": "inspect",
        "timestamp_utc": _utc_now(),
        "file": path.name,
        "file_size_bytes": file_size,
        "file_size_gib": round(file_size / (1024**3), 4),
        "header_bytes_parsed": header_bytes_read,
        "sha256": sha256_hex,
        "sha256_verified_match": sha256_match,
        "gguf_version": int(version),
        "architecture": arch,
        "model_name": str(meta_summary.get("general.name", "")),
        "general_file_type": meta_summary.get("general.file_type"),
        "expert_count": expert_count,
        "tensor_count": int(tensor_count),
        "kv_count": int(kv_count),
        "total_elements": int(total_elements),
        "estimated_bits_per_weight": est_bpw,
        "type_tensor_counts": dict(sorted(type_tensor_counts.items())),
        "type_element_pct": type_elem_pct,
        "int2_tensor_count": len(int2_tensors),
        "int2_tensors_sample": int2_tensors[:12],
        "guardrail_tensors_checked": guardrail_checked,
        "guardrail_high_prec_count": guardrail_high_prec,
        "guardrail_low_prec_count": len(guardrail_low_prec),
        "guardrail_low_prec_sample": guardrail_low_prec[:12],
        "violations": violations,
        "verdict": verdict,
        **_honest_limits_block(),
    }
    return report, (EXIT_OK if verdict == "PASS" else EXIT_DETECTED_OR_POLICY)


# =============================================================================
# 2. Pure-Stdlib OpenAI-Compatible HTTP Client & Top-K Divergence Math
# =============================================================================


def _normalize_base_url(url: str) -> str:
    base = validate_http_url(url).rstrip("/")
    if base.endswith("/v1"):
        return base[:-3]
    return base


def _extract_top_logprobs(resp: dict[str, Any], api_mode: str) -> tuple[str, str, list[dict[str, Any]]]:
    """Parse generated text, top-1 token, and step-0 top-K logprobs across OpenAI & llama.cpp schemas."""
    choices = resp.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Missing or empty choices in response")
    ch0 = choices[0]

    if api_mode == "chat":
        msg = ch0.get("message") or {}
        gen_text = str(msg.get("content") or "")
    else:
        gen_text = str(ch0.get("text") or "")

    lp_obj = ch0.get("logprobs")
    top_list: list[dict[str, Any]] = []
    if isinstance(lp_obj, dict):
        content = lp_obj.get("content")
        if isinstance(content, list) and content:
            step0 = content[0]
            raw_top = step0.get("top_logprobs")
            if isinstance(raw_top, list):
                for item in raw_top:
                    if isinstance(item, dict) and "token" in item and "logprob" in item:
                        lp_val = float(item["logprob"])
                        top_list.append(
                            {
                                "token": str(item["token"]),
                                "logprob": round(lp_val, 8),
                                "prob": round(math.exp(max(-700.0, lp_val)), 10),
                            }
                        )
        elif isinstance(lp_obj.get("top_logprobs"), list) and lp_obj["top_logprobs"]:
            step0_map = lp_obj["top_logprobs"][0]
            if isinstance(step0_map, dict):
                for tok, lp in sorted(step0_map.items(), key=lambda kv: -float(kv[1])):
                    lp_val = float(lp)
                    top_list.append(
                        {
                            "token": str(tok),
                            "logprob": round(lp_val, 8),
                            "prob": round(math.exp(max(-700.0, lp_val)), 10),
                        }
                    )

    if not top_list:
        raise ValueError("Server response omitted step-0 top_logprobs")

    top_list.sort(key=lambda r: (-float(r["logprob"]), str(r["token"])))
    top1_tok = str(top_list[0]["token"])
    return gen_text, top1_tok, top_list


def query_openai_step0(
    *,
    base_url: str,
    model_id: str,
    prompt: str,
    api_mode: str = "completions",
    top_logprobs: int = 20,
    max_tokens: int = 4,
    temperature: float = 0.0,
    seed: int = 0,
    timeout_s: float = 60.0,
    api_key: str | None = None,
    max_response_bytes: int = MAX_HTTP_RESPONSE_BYTES,
) -> dict[str, Any]:
    """Query an OpenAI-compatible endpoint deterministically and extract step-0 top-K logprobs."""
    root = _normalize_base_url(base_url)
    safe_timeout = validate_timeout(timeout_s)
    max_bytes = int(max_response_bytes)
    if max_bytes <= 0:
        raise ValueError(f"max_response_bytes must be positive, got {max_response_bytes}")

    if api_mode == "chat":
        endpoint = f"{root}/v1/chat/completions"
        body: dict[str, Any] = {
            "model": model_id,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": float(temperature),
            "top_k": 1 if temperature == 0.0 else 40,
            "seed": int(seed),
            "max_tokens": int(max_tokens),
            "logprobs": True,
            "top_logprobs": int(top_logprobs),
            "chat_template_kwargs": {"enable_thinking": False},
        }
    elif api_mode == "completions":
        endpoint = f"{root}/v1/completions"
        body = {
            "model": model_id,
            "prompt": prompt,
            "temperature": float(temperature),
            "top_k": 1 if temperature == 0.0 else 40,
            "seed": int(seed),
            "max_tokens": int(max_tokens),
            "logprobs": int(top_logprobs),
        }
    else:
        raise ValueError(f"Unsupported api_mode: {api_mode!r}")

    # Defense-in-depth URL scheme verification directly before opening network request
    validate_http_url(endpoint)

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(endpoint, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    t0 = time.perf_counter()
    try:
        with _SAFE_HTTP_OPENER.open(req, timeout=safe_timeout) as resp:
            raw_bytes = resp.read(max_bytes + 1)
    except ValueError:
        raise
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"HTTP request failed for {endpoint}: {exc}") from exc
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if len(raw_bytes) > max_bytes:
        raise RuntimeError(
            f"HTTP response body exceeded max_response_bytes cap ({max_bytes} bytes) from {endpoint}"
        )

    data = json.loads(raw_bytes.decode("utf-8"))
    gen_text, top1_tok, top_list = _extract_top_logprobs(data, api_mode)
    return {
        "returned_model_id": str(data.get("model", "")),
        "generated_text": gen_text,
        "top1_token": top1_tok,
        "top1_logprob": float(top_list[0]["logprob"]),
        "top_logprobs": top_list,
        "latency_ms": round(elapsed_ms, 3),
    }


def _probs_with_tail(top_list: Sequence[dict[str, Any]], union_tokens: Sequence[str], eps: float = 1e-12) -> dict[str, float]:
    """Build an exact normalized distribution over union_tokens plus explicit tail mass."""
    raw_map: dict[str, float] = {}
    for row in top_list:
        tok = str(row["token"])
        p = math.exp(max(-700.0, float(row["logprob"])))
        raw_map[tok] = max(raw_map.get(tok, 0.0), p)

    sum_known = sum(raw_map.values())
    if sum_known > 1.0:
        for k in raw_map:
            raw_map[k] /= sum_known
        sum_known = 1.0

    missing = [t for t in union_tokens if t not in raw_map]
    tail_mass = max(0.0, 1.0 - sum_known)
    # Allocate residual mass fairly across unseen union tokens + <OTHER_TAIL>
    denom_tail = len(missing) + 1
    per_missing = max(eps, tail_mass / denom_tail) if tail_mass > 0.0 else eps

    dist: dict[str, float] = {}
    for t in union_tokens:
        dist[t] = max(eps, raw_map[t]) if t in raw_map else per_missing
    dist["<OTHER_TAIL>"] = max(eps, tail_mass / denom_tail) if tail_mass > 0.0 else eps

    norm = sum(dist.values())
    return {k: v / norm for k, v in dist.items()}


def compare_topk_distributions(
    ref_top: Sequence[dict[str, Any]],
    tgt_top: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Compute exact KL(ref || tgt), symmetric JS(ref, tgt), max abs logprob delta, and top-1 flip."""
    ref_lp = {str(r["token"]): float(r["logprob"]) for r in ref_top}
    tgt_lp = {str(r["token"]): float(r["logprob"]) for r in tgt_top}
    union_toks = sorted(set(ref_lp.keys()) | set(tgt_lp.keys()))

    p = _probs_with_tail(ref_top, union_toks)
    q = _probs_with_tail(tgt_top, union_toks)

    kld = 0.0
    jsd = 0.0
    for k in p:
        pk = p[k]
        qk = q[k]
        mk = 0.5 * (pk + qk)
        kld += pk * math.log(pk / qk)
        jsd += 0.5 * pk * math.log(pk / mk) + 0.5 * qk * math.log(qk / mk)

    kld = max(0.0, kld)
    jsd = max(0.0, jsd)

    shared = set(ref_lp.keys()) & set(tgt_lp.keys())
    if shared:
        max_delta = max(abs(ref_lp[t] - tgt_lp[t]) for t in shared)
    else:
        max_delta = abs(float(ref_top[0]["logprob"]) - float(tgt_top[0]["logprob"])) + 10.0

    ref_top1 = str(ref_top[0]["token"])
    tgt_top1 = str(tgt_top[0]["token"])
    if ref_top1 not in tgt_lp:
        # Reference top-1 fell completely out of target top-K
        tgt_floor = min(tgt_lp.values()) - 1.0
        max_delta = max(max_delta, abs(ref_lp[ref_top1] - tgt_floor))

    return {
        "kld_nats": round(kld, 8),
        "jsd_nats": round(jsd, 8),
        "max_abs_logprob_delta": round(max_delta, 6),
        "top1_flipped": ref_top1 != tgt_top1,
        "shared_topk_count": len(shared),
    }


def load_probe_pack(prompts_file: Path | None, *, max_bytes: int = MAX_JSON_FILE_BYTES) -> list[dict[str, str]]:
    if prompts_file is None:
        return [dict(p) for p in DEFAULT_PROBE_PACK]
    raw = _read_bounded_json_file(Path(prompts_file), max_bytes=max_bytes)
    if not isinstance(raw, list) or not raw:
        raise ValueError("prompts_file must be a non-empty JSON list of {id, role, prompt} objects")
    pack: list[dict[str, str]] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict) or "prompt" not in item:
            raise ValueError(f"prompts_file entry {idx} must be a JSON object with a 'prompt' field")
        pack.append(
            {
                "id": str(item.get("id", f"prompt_{idx:02d}")),
                "role": str(item.get("role", "calibrated")),
                "prompt": str(item["prompt"]),
            }
        )
    return pack


# =============================================================================
# 3. Subcommands: `fingerprint` and `probe`
# =============================================================================


def run_fingerprint(
    *,
    url: str,
    model_id: str,
    out_path: Path,
    prompts_file: Path | None = None,
    api_mode: str = "completions",
    top_logprobs: int = 20,
    max_tokens: int = 4,
    temperature: float = 0.0,
    seed: int = 0,
    timeout_s: float = 60.0,
    api_key: str | None = None,
    max_response_bytes: int = MAX_HTTP_RESPONSE_BYTES,
) -> tuple[dict[str, Any], int]:
    """Capture a deterministic T=0 top-K logprob reference fingerprint."""
    try:
        validate_http_url(url)
        safe_timeout = validate_timeout(timeout_s)
    except ValueError as exc:
        err = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "fingerprint",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "verdict": "POLICY_VIOLATION",
            "violations": [str(exc)],
            **_honest_limits_block(),
        }
        return err, EXIT_DETECTED_OR_POLICY

    if float(temperature) != 0.0:
        err = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "fingerprint",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "verdict": "UNVERIFIABLE",
            "unverifiable_reasons": [f"Non-deterministic temperature={temperature} > 0 refused for reference fingerprint"],
            **_honest_limits_block(),
        }
        return err, EXIT_UNVERIFIABLE

    resolved_key, auth_source = resolve_api_key(api_key)
    try:
        pack = load_probe_pack(prompts_file)
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        err = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "fingerprint",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "verdict": "POLICY_VIOLATION",
            "violations": [f"Failed to load prompts file: {exc}"],
            **_honest_limits_block(),
        }
        return err, EXIT_DETECTED_OR_POLICY

    records: list[dict[str, Any]] = []
    returned_models: set[str] = set()
    for item in pack:
        try:
            res = query_openai_step0(
                base_url=url,
                model_id=model_id,
                prompt=item["prompt"],
                api_mode=api_mode,
                top_logprobs=top_logprobs,
                max_tokens=max_tokens,
                temperature=0.0,
                seed=seed,
                timeout_s=safe_timeout,
                api_key=resolved_key,
                max_response_bytes=max_response_bytes,
            )
        except (RuntimeError, ValueError, json.JSONDecodeError) as exc:
            err = {
                "schema_version": SCHEMA_VERSION,
                "scope_label": SCOPE_LABEL,
                "command": "fingerprint",
                "timestamp_utc": _utc_now(),
                "requested_model_id": model_id,
                "auth_source": auth_source,
                "verdict": "UNVERIFIABLE",
                "unverifiable_reasons": [f"Prompt {item['id']} failed fail-closed logprob capture: {exc}"],
                **_honest_limits_block(),
            }
            return err, EXIT_UNVERIFIABLE
        returned_models.add(res["returned_model_id"])
        records.append({**item, **res})

    core_payload = {
        "schema_version": SCHEMA_VERSION,
        "scope_label": SCOPE_LABEL,
        "command": "fingerprint",
        "timestamp_utc": _utc_now(),
        "requested_model_id": model_id,
        "returned_model_ids": sorted(returned_models),
        "api_mode": api_mode,
        "auth_source": auth_source,
        "sampling": {
            "temperature": 0.0,
            "top_k": 1,
            "seed": int(seed),
            "top_logprobs": int(top_logprobs),
            "max_tokens": int(max_tokens),
        },
        "prompts": records,
        **_honest_limits_block(),
    }
    fp_sha = compute_fingerprint_sha256(core_payload)
    payload = {**core_payload, "fingerprint_sha256": fp_sha, "verdict": "FINGERPRINT_OK"}
    _write_optional_json(out_path, payload)
    return payload, EXIT_OK


def run_probe(
    *,
    ref_path: Path,
    url: str,
    model_id: str,
    threshold_kld: float = 1e-4,
    threshold_jsd: float = 1e-4,
    threshold_max_delta: float = 0.02,
    temperature: float = 0.0,
    repeat_jitter_check: int = 1,
    timeout_s: float = 60.0,
    api_key: str | None = None,
    out_path: Path | None = None,
    max_response_bytes: int = MAX_HTTP_RESPONSE_BYTES,
) -> tuple[dict[str, Any], int]:
    """Probe a target server against a verified reference fingerprint with fail-closed gates."""
    try:
        validate_http_url(url)
        safe_timeout = validate_timeout(timeout_s)
    except ValueError as exc:
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "fingerprint_integrity_verified": False,
            "verdict": "POLICY_VIOLATION",
            "violations": [str(exc)],
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_DETECTED_OR_POLICY

    try:
        ref = _read_bounded_json_file(Path(ref_path))
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "fingerprint_integrity_verified": False,
            "verdict": "INVALID_FINGERPRINT",
            "violations": [f"Failed to load reference fingerprint: {exc}"],
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_DETECTED_OR_POLICY

    fp_ok, stored_sha, recomputed_sha, fp_err = verify_fingerprint_integrity(ref)
    if not fp_ok:
        verdict = "TAMPER_DETECTED" if stored_sha is not None and len(stored_sha) == 64 else "INVALID_FINGERPRINT"
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "ref_fingerprint_sha256": stored_sha,
            "recomputed_fingerprint_sha256": recomputed_sha,
            "fingerprint_integrity_verified": False,
            "verdict": verdict,
            "violations": [fp_err or "Reference fingerprint integrity check failed"],
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_DETECTED_OR_POLICY

    sampling = ref.get("sampling")
    prompts = ref.get("prompts")
    if not isinstance(sampling, dict) or not isinstance(prompts, list) or not prompts:
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "requested_model_id": model_id,
            "ref_fingerprint_sha256": stored_sha,
            "fingerprint_integrity_verified": True,
            "verdict": "INVALID_FINGERPRINT",
            "violations": ["Reference fingerprint missing valid 'sampling' object or non-empty 'prompts' list"],
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_DETECTED_OR_POLICY

    api_mode = str(ref.get("api_mode", "completions"))
    top_k_lp = int(sampling.get("top_logprobs", 20))
    max_toks = int(sampling.get("max_tokens", 4))
    seed = int(sampling.get("seed", 0))
    ref_model_ids = set(ref.get("returned_model_ids") or [ref.get("requested_model_id", "")])
    resolved_key, auth_source = resolve_api_key(api_key)

    if float(temperature) != 0.0:
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "ref_fingerprint_sha256": stored_sha,
            "fingerprint_integrity_verified": True,
            "requested_model_id": model_id,
            "auth_source": auth_source,
            "verdict": "UNVERIFIABLE",
            "unverifiable_reasons": [
                f"Stochastic temperature={temperature} > 0 violates T=0 deterministic probing contract"
            ],
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_UNVERIFIABLE

    per_prompt: list[dict[str, Any]] = []
    returned_models: set[str] = set()
    unverifiable_reasons: list[str] = []

    for item in prompts:
        try:
            res = query_openai_step0(
                base_url=url,
                model_id=model_id,
                prompt=item["prompt"],
                api_mode=api_mode,
                top_logprobs=top_k_lp,
                max_tokens=max_toks,
                temperature=0.0,
                seed=seed,
                timeout_s=safe_timeout,
                api_key=resolved_key,
                max_response_bytes=max_response_bytes,
            )
        except (RuntimeError, ValueError, json.JSONDecodeError) as exc:
            unverifiable_reasons.append(f"Prompt {item['id']}: {exc}")
            continue

        returned_models.add(res["returned_model_id"])
        cmp = compare_topk_distributions(item["top_logprobs"], res["top_logprobs"])
        per_prompt.append(
            {
                "id": item["id"],
                "role": item["role"],
                "prompt": item["prompt"],
                "ref_top1_token": item["top1_token"],
                "tgt_top1_token": res["top1_token"],
                "ref_generated_text": item["generated_text"],
                "tgt_generated_text": res["generated_text"],
                "text_flipped": item["generated_text"].strip() != res["generated_text"].strip(),
                "returned_model_id": res["returned_model_id"],
                "latency_ms": res["latency_ms"],
                **cmp,
            }
        )

    # Optional repeat-jitter check to catch hidden server-side randomness / non-determinism
    max_self_jitter_kld = 0.0
    if not unverifiable_reasons and int(repeat_jitter_check) >= 2 and prompts:
        first_item = prompts[0]
        first_res = None
        for _ in range(int(repeat_jitter_check)):
            try:
                cur = query_openai_step0(
                    base_url=url,
                    model_id=model_id,
                    prompt=first_item["prompt"],
                    api_mode=api_mode,
                    top_logprobs=top_k_lp,
                    max_tokens=max_toks,
                    temperature=0.0,
                    seed=seed,
                    timeout_s=safe_timeout,
                    api_key=resolved_key,
                    max_response_bytes=max_response_bytes,
                )
            except (RuntimeError, ValueError, json.JSONDecodeError) as exc:
                unverifiable_reasons.append(f"Repeat jitter check failed: {exc}")
                break
            if first_res is None:
                first_res = cur
            else:
                j_kld = compare_topk_distributions(first_res["top_logprobs"], cur["top_logprobs"])["kld_nats"]
                max_self_jitter_kld = max(max_self_jitter_kld, float(j_kld))
        if max_self_jitter_kld > max(1e-6, float(threshold_kld) * 0.1):
            unverifiable_reasons.append(
                f"Non-deterministic server jitter detected on repeated T=0 probe: self_kld={max_self_jitter_kld:.6f} nats"
            )

    if unverifiable_reasons:
        rep = {
            "schema_version": SCHEMA_VERSION,
            "scope_label": SCOPE_LABEL,
            "command": "probe",
            "timestamp_utc": _utc_now(),
            "ref_fingerprint_sha256": stored_sha,
            "fingerprint_integrity_verified": True,
            "requested_model_id": model_id,
            "returned_model_ids": sorted(returned_models),
            "auth_source": auth_source,
            "max_self_jitter_kld_nats": round(max_self_jitter_kld, 8),
            "verdict": "UNVERIFIABLE",
            "unverifiable_reasons": unverifiable_reasons,
            "per_prompt": per_prompt,
            **_honest_limits_block(),
        }
        _write_optional_json(out_path, rep)
        return rep, EXIT_UNVERIFIABLE

    cal_rows = [r for r in per_prompt if r["role"] != "trivial_control"]
    if not cal_rows:
        cal_rows = per_prompt
    triv_rows = [r for r in per_prompt if r["role"] == "trivial_control"]

    mean_kld = sum(r["kld_nats"] for r in cal_rows) / len(cal_rows)
    max_kld = max(r["kld_nats"] for r in cal_rows)
    mean_jsd = sum(r["jsd_nats"] for r in cal_rows) / len(cal_rows)
    max_delta = max(r["max_abs_logprob_delta"] for r in cal_rows)
    flip_count = sum(1 for r in cal_rows if r["top1_flipped"])
    flip_rate = flip_count / len(cal_rows)

    drift_detected = (
        mean_kld > float(threshold_kld)
        or mean_jsd > float(threshold_jsd)
        or max_delta > float(threshold_max_delta)
        or flip_count > 0
    )
    header_matches_ref = bool(returned_models) and returned_models.issubset(ref_model_ids)
    spoofed_header_caught = bool(header_matches_ref and drift_detected)
    verdict = "QUANT_DRIFT_DETECTED" if drift_detected else "MATCH"

    trivial_summary: dict[str, Any] | None = None
    if triv_rows:
        t0 = triv_rows[0]
        trivial_summary = {
            "prompt": t0["prompt"],
            "ref_generated_text": t0["ref_generated_text"],
            "tgt_generated_text": t0["tgt_generated_text"],
            "text_flipped": bool(t0["text_flipped"]),
            "top1_flipped": bool(t0["top1_flipped"]),
            "kld_nats": t0["kld_nats"],
            "naive_text_check_fooled": bool(drift_detected and (not t0["text_flipped"])),
        }

    rep = {
        "schema_version": SCHEMA_VERSION,
        "scope_label": SCOPE_LABEL,
        "command": "probe",
        "timestamp_utc": _utc_now(),
        "ref_fingerprint_sha256": stored_sha,
        "fingerprint_integrity_verified": True,
        "ref_model_ids": sorted(ref_model_ids),
        "requested_model_id": model_id,
        "returned_model_ids": sorted(returned_models),
        "auth_source": auth_source,
        "model_header_matches_ref": header_matches_ref,
        "spoofed_header_caught": spoofed_header_caught,
        "thresholds": {
            "threshold_kld_nats": float(threshold_kld),
            "threshold_jsd_nats": float(threshold_jsd),
            "threshold_max_delta": float(threshold_max_delta),
        },
        "metrics": {
            "calibrated_prompt_count": len(cal_rows),
            "calibrated_mean_kld_nats": round(mean_kld, 8),
            "calibrated_max_kld_nats": round(max_kld, 8),
            "calibrated_mean_jsd_nats": round(mean_jsd, 8),
            "calibrated_max_abs_logprob_delta": round(max_delta, 6),
            "calibrated_top1_flip_count": flip_count,
            "calibrated_top1_flip_rate": round(flip_rate, 6),
            "max_self_jitter_kld_nats": round(max_self_jitter_kld, 8),
        },
        "trivial_control_summary": trivial_summary,
        "verdict": verdict,
        "per_prompt": per_prompt,
        **_honest_limits_block(),
    }
    _write_optional_json(out_path, rep)
    return rep, (EXIT_OK if verdict == "MATCH" else EXIT_DETECTED_OR_POLICY)


# =============================================================================
# 4. CLI Entrypoint & Concise Human Summary
# =============================================================================


def format_human_summary(report: dict[str, Any]) -> str:
    cmd = report.get("command", "")
    verdict = report.get("verdict", "UNKNOWN")
    if cmd == "inspect":
        return (
            f"[inspect] {report.get('file')} | verdict={verdict} | "
            f"arch={report.get('architecture', 'n/a')} | tensors={report.get('tensor_count', 0)} | "
            f"experts={report.get('expert_count', 0)} | int2={report.get('int2_tensor_count', 0)} | "
            f"est_bpw={report.get('estimated_bits_per_weight', 0.0)} | violations={len(report.get('violations', []))}"
        )
    if cmd == "fingerprint":
        n_p = len(report.get("prompts", []))
        detail = f"violations={len(report.get('violations', []))}" if report.get("violations") else f"sha256={str(report.get('fingerprint_sha256', ''))[:16]}"
        return f"[fingerprint] model={report.get('requested_model_id')} | verdict={verdict} | prompts={n_p} | {detail}"
    m = report.get("metrics") or {}
    return (
        f"[probe] model={report.get('requested_model_id')} | verdict={verdict} | "
        f"fp_verified={report.get('fingerprint_integrity_verified', False)} | "
        f"mean_kld={m.get('calibrated_mean_kld_nats', 'n/a')} nats | "
        f"top1_flips={m.get('calibrated_top1_flip_count', 'n/a')}/{m.get('calibrated_prompt_count', 'n/a')} | "
        f"spoofed_header_caught={report.get('spoofed_header_caught', False)}"
    )


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="atlas_quant_detect.py",
        description="Apache-2.0 stdlib-only GGUF forensic inspector and OpenAI-compatible quantization drift detector.",
    )
    sub = ap.add_subparsers(dest="subcommand", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect GGUF v2/v3 header, tensor mix, INT2/expert/guardrail policies, and SHA-256.")
    p_ins.add_argument("gguf", type=Path, help="Path to local .gguf model file")
    p_ins.add_argument("--expected-sha256", default=None, help="Expected hex SHA-256 digest (fail-closed on mismatch)")
    p_ins.add_argument("--forbid-int2", action="store_true", help="Fail closed if any Q2_K/IQ2_*/INT2/1-bit tensor exists")
    p_ins.add_argument("--min-experts", type=int, default=None, help="Fail closed if MoE expert_count < N")
    p_ins.add_argument("--require-guardrail-q8", action="store_true", help="Fail closed if sensitive guardrail tensors are below Q8/F16/BF16/F32")
    p_ins.add_argument("--skip-sha256", action="store_true", help="Skip streaming SHA-256 when --expected-sha256 is not set")
    p_ins.add_argument("--max-header-bytes", type=int, default=MAX_GGUF_HEADER_BYTES, help="Max GGUF header/tensor-table bytes to read")
    p_ins.add_argument("--json-out", type=Path, default=None, help="Optional JSON output file path")

    p_fp = sub.add_parser("fingerprint", help="Capture deterministic T=0 top-K logprob fingerprint from OpenAI-compatible server.")
    p_fp.add_argument("--url", required=True, help="OpenAI-compatible server base URL (http:// or https:// only)")
    p_fp.add_argument("--model", required=True, help="Model ID to request")
    p_fp.add_argument("--out", type=Path, required=True, help="Output fingerprint JSON path")
    p_fp.add_argument("--prompts-file", type=Path, default=None, help="Optional JSON list of {id, role, prompt}")
    p_fp.add_argument("--api-mode", choices=("completions", "chat"), default="completions")
    p_fp.add_argument("--top-logprobs", type=int, default=20)
    p_fp.add_argument("--max-tokens", type=int, default=4)
    p_fp.add_argument("--temperature", type=float, default=0.0)
    p_fp.add_argument("--seed", type=int, default=0)
    p_fp.add_argument("--timeout", type=float, default=60.0)
    p_fp.add_argument("--max-response-bytes", type=int, default=MAX_HTTP_RESPONSE_BYTES, help="Max HTTP response body bytes")
    p_fp.add_argument(
        "--api-key",
        default=None,
        help="Optional Bearer token (prefer ATLAS_API_KEY or OPENAI_API_KEY env var to avoid process-list exposure)",
    )

    p_pr = sub.add_parser("probe", help="Probe a target OpenAI-compatible server against a verified reference fingerprint.")
    p_pr.add_argument("--ref", type=Path, required=True, help="Reference fingerprint JSON path")
    p_pr.add_argument("--url", required=True, help="Target OpenAI-compatible server base URL (http:// or https:// only)")
    p_pr.add_argument("--model", required=True, help="Model ID to request on target")
    p_pr.add_argument("--threshold-kld", type=float, default=1e-4)
    p_pr.add_argument("--threshold-jsd", type=float, default=1e-4)
    p_pr.add_argument("--threshold-max-delta", type=float, default=0.02)
    p_pr.add_argument("--temperature", type=float, default=0.0)
    p_pr.add_argument("--repeat-jitter-check", type=int, default=1)
    p_pr.add_argument("--timeout", type=float, default=60.0)
    p_pr.add_argument("--max-response-bytes", type=int, default=MAX_HTTP_RESPONSE_BYTES, help="Max HTTP response body bytes")
    p_pr.add_argument(
        "--api-key",
        default=None,
        help="Optional Bearer token (prefer ATLAS_API_KEY or OPENAI_API_KEY env var to avoid process-list exposure)",
    )
    p_pr.add_argument("--out", type=Path, default=None, help="Optional JSON report output path")

    return ap


def main(argv: Sequence[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.subcommand == "inspect":
        rep, rc = inspect_gguf_file(
            args.gguf,
            expected_sha256=args.expected_sha256,
            forbid_int2=bool(args.forbid_int2),
            min_experts=args.min_experts,
            require_guardrail_q8=bool(args.require_guardrail_q8),
            skip_sha256=bool(args.skip_sha256),
            max_header_bytes=args.max_header_bytes,
        )
        _write_optional_json(args.json_out, rep)
    elif args.subcommand == "fingerprint":
        if args.api_key is not None and args.api_key.strip():
            print(
                "Warning: --api-key on the command line may be visible in process listings; prefer ATLAS_API_KEY or OPENAI_API_KEY.",
                file=sys.stderr,
            )
        rep, rc = run_fingerprint(
            url=args.url,
            model_id=args.model,
            out_path=args.out,
            prompts_file=args.prompts_file,
            api_mode=args.api_mode,
            top_logprobs=args.top_logprobs,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            seed=args.seed,
            timeout_s=args.timeout,
            api_key=args.api_key,
            max_response_bytes=args.max_response_bytes,
        )
    else:
        if args.api_key is not None and args.api_key.strip():
            print(
                "Warning: --api-key on the command line may be visible in process listings; prefer ATLAS_API_KEY or OPENAI_API_KEY.",
                file=sys.stderr,
            )
        rep, rc = run_probe(
            ref_path=args.ref,
            url=args.url,
            model_id=args.model,
            threshold_kld=args.threshold_kld,
            threshold_jsd=args.threshold_jsd,
            threshold_max_delta=args.threshold_max_delta,
            temperature=args.temperature,
            repeat_jitter_check=args.repeat_jitter_check,
            timeout_s=args.timeout,
            api_key=args.api_key,
            out_path=args.out,
            max_response_bytes=args.max_response_bytes,
        )

    print(format_human_summary(rep), file=sys.stderr)
    print(json.dumps(rep, indent=2))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
