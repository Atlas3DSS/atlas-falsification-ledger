#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Zero-mock, zero-pragma tests for atlas_quant_detect.py using real GGUF files and loopback HTTP servers."""

from __future__ import annotations

import contextlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import atlas_quant_detect as qd


def _pack_gguf_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<Q", len(b)) + b


def write_real_gguf(
    path: Path,
    *,
    arch: str = "moe_test",
    model_name: str = "Test-MoE",
    expert_count: int = 128,
    tensors: list[tuple[str, list[int], int]] | None = None,
    version: int = 3,
    extra_kvs: list[tuple[str, int, bytes]] | None = None,
    extra_array_kv: bool = True,
) -> Path:
    """Write a structurally valid GGUF v2/v3 binary file for real binary parsing tests."""
    if tensors is None:
        tensors = [
            ("token_embd.weight", [32, 16], 8),  # Q8_0
            ("blk.0.attn_norm.weight", [16], 0),  # F32
            ("blk.0.ffn_gate_inp.weight", [128, 16], 0),  # F32
            ("blk.0.ffn_up_exps.weight", [128, 16, 16], 12),  # Q4_K
            ("scalar.scale", [], 0),  # 0-dim F32 scalar tensor
            ("output.weight", [32, 16], 8),  # Q8_0
        ]
    kvs: list[tuple[str, int, bytes]] = [
        ("general.architecture", 8, _pack_gguf_str(arch)),
        ("general.name", 8, _pack_gguf_str(model_name)),
        ("general.file_type", 4, struct.pack("<I", 15)),
        (f"{arch}.expert_count", 4, struct.pack("<I", expert_count)),
        (f"{arch}.block_count", 4, struct.pack("<I", 2)),
    ]
    if extra_array_kv:
        kvs.append(("tokenizer.scores", 9, struct.pack("<IQ", 6, 3) + struct.pack("<3f", 0.1, 0.2, 0.3)))
        kvs.append(("tokenizer.tokens", 9, struct.pack("<IQ", 8, 2) + _pack_gguf_str("a") + _pack_gguf_str("b")))
    if extra_kvs:
        kvs.extend(extra_kvs)

    buf = bytearray()
    buf.extend(b"GGUF")
    buf.extend(struct.pack("<IQQ", version, len(tensors), len(kvs)))
    for k, vt, vbytes in kvs:
        buf.extend(_pack_gguf_str(k))
        buf.extend(struct.pack("<I", vt))
        buf.extend(vbytes)

    offset = 0
    for tname, dims, gtype in tensors:
        buf.extend(_pack_gguf_str(tname))
        buf.extend(struct.pack("<I", len(dims)))
        for d in dims:
            buf.extend(struct.pack("<Q", d))
        buf.extend(struct.pack("<IQ", gtype, offset))
        offset += 64

    buf.extend(b"\x00" * 32)
    buf.extend(bytes((i * 37 + 13) % 256 for i in range(max(128, offset))))
    path.write_bytes(bytes(buf))
    return path


@contextlib.contextmanager
def _scoped_env(**updates: str | None):
    """Temporarily set or unset environment variables and restore exact prior values."""
    saved: dict[str, str | None] = {k: os.environ.get(k) for k in updates}
    try:
        for k, v in updates.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


class _RealLocalOpenAIServer:
    """Real loopback ThreadingHTTPServer serving OpenAI /v1/completions and /v1/chat/completions."""

    def __init__(
        self,
        *,
        mode: str = "ref",
        returned_model: str = "Ref-Q8_0",
        redirect_target: str | None = None,
        oversized_bytes: int = 0,
        delay_s: float = 0.0,
        fail_after_calls: int | None = None,
    ) -> None:
        self.mode = mode
        self.returned_model = returned_model
        self.redirect_target = redirect_target
        self.oversized_bytes = oversized_bytes
        self.delay_s = delay_s
        self.fail_after_calls = fail_after_calls
        self.call_count = 0
        self.seen_auth_headers: list[str | None] = []
        self._lock = threading.Lock()
        outer = self

        class _Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args: Any) -> None:
                return

            def do_POST(self) -> None:
                n = int(self.headers.get("Content-Length", "0"))
                raw_req = self.rfile.read(n)
                auth_hdr = self.headers.get("Authorization")
                with outer._lock:
                    outer.call_count += 1
                    c_idx = outer.call_count
                    outer.seen_auth_headers.append(auth_hdr)

                if outer.delay_s > 0:
                    time.sleep(outer.delay_s)

                if outer.redirect_target is not None and self.path != "/redirected/v1/completions":
                    self.send_response(307)
                    self.send_header("Location", outer.redirect_target)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return

                if outer.fail_after_calls is not None and c_idx > outer.fail_after_calls:
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(b"failed on repeat")
                    return

                if outer.mode == "http_500":
                    self.send_response(500)
                    self.end_headers()
                    self.wfile.write(b"internal error")
                    return

                if outer.mode == "oversized":
                    payload = b"{" + b" " * max(1024, outer.oversized_bytes) + b"}"
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    try:
                        self.wfile.write(payload)
                    except BrokenPipeError:
                        return
                    return

                if outer.mode == "empty_choices":
                    raw = json.dumps({"id": "cmpl-empty", "model": outer.returned_model, "choices": []}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                    return

                req = json.loads(raw_req.decode("utf-8"))
                is_chat = self.path.endswith("/chat/completions")
                prompt_text = req["messages"][0]["content"] if is_chat else req.get("prompt", "")
                is_trivial = "2 + 2" in prompt_text

                if is_trivial:
                    ref_top = [(" 4", -0.002), ("4", -6.5), (" 5", -9.0)]
                    drift_top = [(" 4", -0.004), ("4", -6.0), (" 5", -8.4)]
                else:
                    ref_top = [(" negative", -0.55), (" more", -1.25), (" less", -2.10), (" positive", -2.80)]
                    drift_top = [(" more", -0.42), (" negative", -1.65), (" positive", -2.20), (" higher", -2.90)]

                if outer.mode == "ref":
                    chosen = ref_top
                elif outer.mode == "drift":
                    chosen = drift_top
                elif outer.mode == "jitter":
                    shift = 0.0 if (c_idx % 2 == 1) else 0.45
                    chosen = [(" negative", -0.55 - shift), (" more", -1.25 + shift), (" less", -2.10)]
                else:
                    chosen = ref_top

                gen_txt = chosen[0][0]
                if outer.mode == "no_logprobs":
                    lp_block = None
                elif is_chat:
                    lp_block = {
                        "content": [
                            {
                                "token": chosen[0][0],
                                "logprob": chosen[0][1],
                                "top_logprobs": [{"token": t, "logprob": lp} for t, lp in chosen],
                            }
                        ]
                    }
                else:
                    lp_block = {
                        "tokens": [chosen[0][0]],
                        "token_logprobs": [chosen[0][1]],
                        "top_logprobs": [{t: lp for t, lp in chosen}],
                    }

                choice = (
                    {"index": 0, "message": {"role": "assistant", "content": gen_txt}, "logprobs": lp_block}
                    if is_chat
                    else {"index": 0, "text": gen_txt, "logprobs": lp_block}
                )
                resp = {"id": "cmpl-test", "model": outer.returned_model, "choices": [choice]}
                raw = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                try:
                    self.wfile.write(raw)
                except (BrokenPipeError, ConnectionResetError):
                    return

        self._srv = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.url = f"http://127.0.0.1:{self._srv.server_address[1]}"
        self._thr = threading.Thread(target=self._srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)

    def __enter__(self) -> "_RealLocalOpenAIServer":
        self._thr.start()
        return self

    def __exit__(self, *exc: Any) -> None:
        self._srv.shutdown()
        self._srv.server_close()


class TestAtlasQuantDetectHardened(unittest.TestCase):
    def test_c1_url_scheme_allowlist_and_redirects(self) -> None:
        """[C1] Allow http:// and https:// only; reject file://, ftp://, gopher://, redirects, and malformed URLs."""
        self.assertEqual(qd.validate_http_url("http://127.0.0.1:8080"), "http://127.0.0.1:8080")
        self.assertEqual(qd.validate_http_url("https://api.example.com/v1"), "https://api.example.com/v1")

        bad_urls = [
            "file:///etc/passwd",
            "FILE:///etc/hosts",
            "ftp://example.com/model",
            "gopher://127.0.0.1:70/1",
            "data:text/plain,hello",
            "javascript:alert(1)",
            "",
            "   ",
            "http://",
            "https:///v1",
            "http://127.0.0.1:8080\r\nX-Injected: 1",
            "http://127.0.0.1:8080 /v1",
        ]
        for bad in bad_urls:
            with self.assertRaises(ValueError, msg=f"Expected ValueError for {bad!r}"):
                qd.validate_http_url(bad)

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            dummy_ref = root / "ref.json"
            dummy_ref.write_text("{}", encoding="utf-8")

            for bad in ("file:///etc/passwd", "ftp://example.com", "gopher://127.0.0.1:70"):
                # Direct subcommand API fails closed with non-zero exit 2 and clear violation
                rep_fp, rc_fp = qd.run_fingerprint(url=bad, model_id="m", out_path=root / "fp.json")
                self.assertEqual(rc_fp, 2)
                self.assertEqual(rep_fp["verdict"], "POLICY_VIOLATION")
                self.assertIn("only http:// and https://", rep_fp["violations"][0])

                rep_pr, rc_pr = qd.run_probe(ref_path=dummy_ref, url=bad, model_id="m", out_path=root / "pr.json")
                self.assertEqual(rc_pr, 2)
                self.assertEqual(rep_pr["verdict"], "POLICY_VIOLATION")
                self.assertIn("only http:// and https://", rep_pr["violations"][0])

            # CLI main() rejects file:// and ftp:// cleanly with exit 2 and zero traceback
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                rc_cli = qd.main(["fingerprint", "--url", "file:///etc/passwd", "--model", "m", "--out", str(root / "o.json")])
            self.assertEqual(rc_cli, 2)
            self.assertEqual(json.loads(buf_out.getvalue())["verdict"], "POLICY_VIOLATION")
            self.assertIn("violations=1", buf_err.getvalue())

            # Hostile HTTP 307 redirect to file:// (blocked by urllib) or ftp:// (blocked by _SafeRedirectHandler)
            with _RealLocalOpenAIServer(redirect_target="file:///etc/passwd") as srv_bad_redir:
                with self.assertRaises((ValueError, RuntimeError)):
                    qd.query_openai_step0(base_url=srv_bad_redir.url, model_id="m", prompt="hi")

            with _RealLocalOpenAIServer(redirect_target="ftp://example.com/payload") as srv_ftp_redir:
                with self.assertRaises(ValueError) as cm_ftp:
                    qd.query_openai_step0(base_url=srv_ftp_redir.url, model_id="m", prompt="hi")
                self.assertIn("only http:// and https://", str(cm_ftp.exception))

            # HTTP 307 POST redirect passes scheme check in _SafeRedirectHandler then fails closed on POST redirect
            with _RealLocalOpenAIServer(mode="ref") as srv_ok_redir:
                srv_ok_redir.redirect_target = f"{srv_ok_redir.url}/redirected/v1/completions"
                with self.assertRaises(RuntimeError) as cm_307:
                    qd.query_openai_step0(base_url=srv_ok_redir.url, model_id="Ref-Q8_0", prompt="2 + 2 =")
                self.assertIn("307", str(cm_307.exception))

    def test_c2_gguf_and_http_resource_bounds(self) -> None:
        """[C2] Bounded GGUF counts/depth/header bytes, bounded HTTP response body, and safe timeout caps."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            clean = write_real_gguf(root / "clean.gguf")

            # 1. Header byte cap exceeded & invalid non-positive header cap
            rep_hdr, rc_hdr = qd.inspect_gguf_file(clean, skip_sha256=True, max_header_bytes=64)
            self.assertEqual(rc_hdr, 2)
            self.assertEqual(rep_hdr["verdict"], "INVALID_GGUF")
            self.assertIn("max_header_bytes", rep_hdr["violations"][0])

            rep_zero, rc_zero = qd.inspect_gguf_file(clean, skip_sha256=True, max_header_bytes=0)
            self.assertEqual(rc_zero, 2)
            self.assertEqual(rep_zero["verdict"], "INVALID_GGUF")

            # 2. kv_count cap exceeded
            bad_kv = root / "huge_kv.gguf"
            bad_kv.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, 0, qd.MAX_GGUF_KV_COUNT + 1))
            rep_kv, rc_kv = qd.inspect_gguf_file(bad_kv, skip_sha256=True)
            self.assertEqual(rc_kv, 2)
            self.assertIn("kv_count exceeds cap", rep_kv["violations"][0])

            # 3. tensor_count cap exceeded
            bad_tc = root / "huge_tc.gguf"
            bad_tc.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, qd.MAX_GGUF_TENSOR_COUNT + 1, 0))
            rep_tc, rc_tc = qd.inspect_gguf_file(bad_tc, skip_sha256=True)
            self.assertEqual(rc_tc, 2)
            self.assertIn("tensor_count exceeds cap", rep_tc["violations"][0])

            # 4. ndims cap exceeded
            bad_nd = root / "huge_ndims.gguf"
            bad_nd.write_bytes(
                b"GGUF" + struct.pack("<IQQ", 3, 1, 0) + _pack_gguf_str("t0") + struct.pack("<I", qd.MAX_GGUF_NDIMS + 1)
            )
            rep_nd, rc_nd = qd.inspect_gguf_file(bad_nd, skip_sha256=True)
            self.assertEqual(rc_nd, 2)
            self.assertIn("ndims exceeds cap", rep_nd["violations"][0])

            # 5. GGUF string length cap exceeded
            bad_str = root / "huge_str.gguf"
            bad_str.write_bytes(
                b"GGUF" + struct.pack("<IQQ", 3, 0, 1) + struct.pack("<Q", qd.MAX_GGUF_STRING_BYTES + 1)
            )
            rep_str, rc_str = qd.inspect_gguf_file(bad_str, skip_sha256=True)
            self.assertEqual(rc_str, 2)
            self.assertIn("Unreasonable GGUF string length", rep_str["violations"][0])

            # 6. GGUF array count cap exceeded
            bad_arr_cnt = root / "huge_arr.gguf"
            bad_arr_cnt.write_bytes(
                b"GGUF"
                + struct.pack("<IQQ", 3, 0, 1)
                + _pack_gguf_str("k")
                + struct.pack("<IIQ", 9, 4, qd.MAX_GGUF_ARRAY_COUNT + 1)
            )
            rep_ac, rc_ac = qd.inspect_gguf_file(bad_arr_cnt, skip_sha256=True)
            self.assertEqual(rc_ac, 2)
            self.assertIn("array length exceeds cap", rep_ac["violations"][0])

            # 7. GGUF nested array depth cap (prevents RecursionError)
            nested_val = bytearray()
            for _ in range(qd.MAX_GGUF_ARRAY_DEPTH + 2):
                nested_val.extend(struct.pack("<IQ", 9, 1))
            nested_val.extend(struct.pack("<I", 0))
            bad_nest = root / "deep_nest.gguf"
            bad_nest.write_bytes(
                b"GGUF"
                + struct.pack("<IQQ", 3, 0, 1)
                + _pack_gguf_str("nested")
                + struct.pack("<I", 9)
                + bytes(nested_val)
            )
            rep_dn, rc_dn = qd.inspect_gguf_file(bad_nest, skip_sha256=True)
            self.assertEqual(rc_dn, 2)
            self.assertIn("nested array depth exceeds cap", rep_dn["violations"][0])

            # 8. GGUF scalar array seeking past EOF vs past max_header_bytes
            past_eof = root / "arr_past_eof.gguf"
            past_eof.write_bytes(
                b"GGUF"
                + struct.pack("<IQQ", 3, 0, 1)
                + _pack_gguf_str("arr")
                + struct.pack("<IIQ", 9, 10, 500)  # 500 * 8 = 4000 bytes > tiny file size
            )
            rep_eof, rc_eof = qd.inspect_gguf_file(past_eof, skip_sha256=True)
            self.assertEqual(rc_eof, 2)
            self.assertIn("extends past EOF", rep_eof["violations"][0])

            rep_ahdr, rc_ahdr = qd.inspect_gguf_file(past_eof, skip_sha256=True, max_header_bytes=200)
            self.assertEqual(rc_ahdr, 2)
            self.assertIn("exceeds max_header_bytes cap", rep_ahdr["violations"][0])

            # 9. Unsupported metadata value type & negative _read_exact length
            bad_vtype = root / "bad_vtype.gguf"
            bad_vtype.write_bytes(b"GGUF" + struct.pack("<IQQ", 3, 0, 1) + _pack_gguf_str("k") + struct.pack("<I", 999))
            rep_vt, rc_vt = qd.inspect_gguf_file(bad_vtype, skip_sha256=True)
            self.assertEqual(rc_vt, 2)
            self.assertIn("Unsupported GGUF metadata value type", rep_vt["violations"][0])
            with self.assertRaises(ValueError):
                qd._read_exact(io.BytesIO(b"abcd"), -1)

            # 10. HTTP response body cap blocks oversized payloads
            with _RealLocalOpenAIServer(mode="oversized", oversized_bytes=4096) as srv_big:
                with self.assertRaises(RuntimeError) as cm:
                    qd.query_openai_step0(
                        base_url=srv_big.url, model_id="m", prompt="hi", max_response_bytes=512
                    )
                self.assertIn("exceeded max_response_bytes", str(cm.exception))

                # Invalid non-positive max_response_bytes rejected
                with self.assertRaises(ValueError):
                    qd.query_openai_step0(base_url=srv_big.url, model_id="m", prompt="hi", max_response_bytes=0)

            # 11. Safe timeout bounds & live timeout enforcement
            for bad_t in (0.0, -1.0, float("inf"), float("nan"), qd.MAX_HTTP_TIMEOUT_S + 1.0):
                with self.assertRaises(ValueError):
                    qd.validate_timeout(bad_t)

            with _RealLocalOpenAIServer(mode="ref", delay_s=0.4) as srv_slow:
                with self.assertRaises(RuntimeError):
                    qd.query_openai_step0(base_url=srv_slow.url, model_id="Ref-Q8_0", prompt="hi", timeout_s=0.05)

            # 12. Bounded JSON file reader rejects missing or oversized local files
            big_json = root / "big.json"
            big_json.write_bytes(b"[" + b" " * 2048 + b"]")
            with self.assertRaises(ValueError):
                qd._read_bounded_json_file(big_json, max_bytes=256)
            with self.assertRaises(ValueError):
                qd._read_bounded_json_file(root / "missing.json")

    def test_c3_env_api_key_and_fingerprint_integrity(self) -> None:
        """[C3] Env-var Bearer auth (ATLAS_API_KEY / OPENAI_API_KEY) + mandatory fingerprint_sha256 verification."""
        with _scoped_env(ATLAS_API_KEY=None, OPENAI_API_KEY=None):
            self.assertEqual(qd.resolve_api_key(None), (None, "none"))
        with _scoped_env(ATLAS_API_KEY="atlas-secret-1", OPENAI_API_KEY="openai-secret-2"):
            self.assertEqual(qd.resolve_api_key(None), ("atlas-secret-1", "env:ATLAS_API_KEY"))
            self.assertEqual(qd.resolve_api_key("cli-override"), ("cli-override", "cli_arg"))
        with _scoped_env(ATLAS_API_KEY=None, OPENAI_API_KEY="openai-secret-2"):
            self.assertEqual(qd.resolve_api_key(None), ("openai-secret-2", "env:OPENAI_API_KEY"))

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            prompts_file = root / "prompts.json"
            prompts_file.write_text(
                json.dumps([{"id": "p1", "role": "calibrated", "prompt": "In aqueous solvation thermodynamics"}]),
                encoding="utf-8",
            )
            fp_path = root / "fp.json"

            # Env var auth works end-to-end without passing --api-key on CLI, and never leaks secret
            with _RealLocalOpenAIServer(mode="ref", returned_model="Ref-Q8_0") as srv_ref:
                with _scoped_env(ATLAS_API_KEY="env-atlas-token-xyz", OPENAI_API_KEY=None):
                    rep_fp, rc_fp = qd.run_fingerprint(
                        url=srv_ref.url,
                        model_id="Ref-Q8_0",
                        out_path=fp_path,
                        prompts_file=prompts_file,
                    )
                    self.assertEqual(rc_fp, 0)
                    self.assertEqual(rep_fp["auth_source"], "env:ATLAS_API_KEY")
                    self.assertEqual(srv_ref.seen_auth_headers[-1], "Bearer env-atlas-token-xyz")
                    self.assertNotIn("env-atlas-token-xyz", fp_path.read_text(encoding="utf-8"))

                with _scoped_env(ATLAS_API_KEY=None, OPENAI_API_KEY="env-openai-token-abc"):
                    rep_pr, rc_pr = qd.run_probe(
                        ref_path=fp_path,
                        url=srv_ref.url,
                        model_id="Ref-Q8_0",
                        out_path=root / "probe_ok.json",
                    )
                    self.assertEqual(rc_pr, 0)
                    self.assertTrue(rep_pr["fingerprint_integrity_verified"])
                    self.assertEqual(rep_pr["auth_source"], "env:OPENAI_API_KEY")
                    self.assertEqual(srv_ref.seen_auth_headers[-1], "Bearer env-openai-token-abc")
                    self.assertNotIn("env-openai-token-abc", (root / "probe_ok.json").read_text(encoding="utf-8"))

                # CLI --api-key emits process-listing warning on stderr for both fingerprint and probe
                buf_out = io.StringIO()
                buf_err = io.StringIO()
                with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                    rc_warn = qd.main(
                        [
                            "probe",
                            "--ref",
                            str(fp_path),
                            "--url",
                            srv_ref.url,
                            "--model",
                            "Ref-Q8_0",
                            "--api-key",
                            "cli-tok-999",
                        ]
                    )
                self.assertEqual(rc_warn, 0)
                self.assertIn("process listings", buf_err.getvalue())

                # Fingerprint tamper checks: server must receive ZERO calls on tampered/invalid profiles
                calls_before = srv_ref.call_count

                # 1. Silent logprob edit -> TAMPER_DETECTED (exit 2, 0 HTTP calls)
                tampered_data = json.loads(fp_path.read_text(encoding="utf-8"))
                tampered_data["prompts"][0]["top_logprobs"][0]["logprob"] = -0.56
                tampered_path = root / "fp_tampered.json"
                tampered_path.write_text(json.dumps(tampered_data, indent=2), encoding="utf-8")
                rep_t, rc_t = qd.run_probe(ref_path=tampered_path, url=srv_ref.url, model_id="Ref-Q8_0")
                self.assertEqual(rc_t, 2)
                self.assertEqual(rep_t["verdict"], "TAMPER_DETECTED")
                self.assertFalse(rep_t["fingerprint_integrity_verified"])
                self.assertNotEqual(rep_t["ref_fingerprint_sha256"], rep_t["recomputed_fingerprint_sha256"])

                # 2. Missing fingerprint_sha256 -> INVALID_FINGERPRINT (exit 2, 0 HTTP calls)
                missing_sha = json.loads(fp_path.read_text(encoding="utf-8"))
                del missing_sha["fingerprint_sha256"]
                missing_sha_path = root / "fp_nosha.json"
                missing_sha_path.write_text(json.dumps(missing_sha), encoding="utf-8")
                rep_ms, rc_ms = qd.run_probe(ref_path=missing_sha_path, url=srv_ref.url, model_id="Ref-Q8_0")
                self.assertEqual(rc_ms, 2)
                self.assertEqual(rep_ms["verdict"], "INVALID_FINGERPRINT")
                self.assertFalse(rep_ms["fingerprint_integrity_verified"])

                # 3. Non-hex 64-char fingerprint_sha256 -> INVALID_FINGERPRINT (exit 2, 0 HTTP calls)
                nonhex = json.loads(fp_path.read_text(encoding="utf-8"))
                nonhex["fingerprint_sha256"] = "z" * 64
                nonhex_path = root / "fp_nonhex.json"
                nonhex_path.write_text(json.dumps(nonhex), encoding="utf-8")
                rep_nh, rc_nh = qd.run_probe(ref_path=nonhex_path, url=srv_ref.url, model_id="Ref-Q8_0")
                self.assertEqual(rc_nh, 2)
                self.assertEqual(rep_nh["verdict"], "INVALID_FINGERPRINT")

                # 4. Non-object JSON & missing file & corrupt JSON -> INVALID_FINGERPRINT (exit 2)
                arr_json = root / "fp_list.json"
                arr_json.write_text("[]", encoding="utf-8")
                self.assertEqual(qd.run_probe(ref_path=arr_json, url=srv_ref.url, model_id="Ref-Q8_0")[1], 2)
                self.assertEqual(qd.run_probe(ref_path=root / "nope.json", url=srv_ref.url, model_id="Ref-Q8_0")[1], 2)

                # 5. Valid SHA-256 over structurally empty profile (missing prompts) -> INVALID_FINGERPRINT (exit 2)
                empty_core = {"schema_version": qd.SCHEMA_VERSION, "sampling": {}, "prompts": []}
                empty_signed = {**empty_core, "fingerprint_sha256": qd.compute_fingerprint_sha256(empty_core)}
                empty_path = root / "fp_empty.json"
                empty_path.write_text(json.dumps(empty_signed), encoding="utf-8")
                rep_em, rc_em = qd.run_probe(ref_path=empty_path, url=srv_ref.url, model_id="Ref-Q8_0")
                self.assertEqual(rc_em, 2)
                self.assertEqual(rep_em["verdict"], "INVALID_FINGERPRINT")

                self.assertEqual(srv_ref.call_count, calls_before)

    def test_inspect_clean_and_adversarial_ggufs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            clean = write_real_gguf(root / "clean.gguf")
            sha_clean = qd.compute_file_sha256(clean)

            # 1. Clean GGUF passes all strict policies via CLI
            out_json = root / "ins_clean.json"
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                rc = qd.main(
                    [
                        "inspect",
                        str(clean),
                        "--expected-sha256",
                        sha_clean,
                        "--forbid-int2",
                        "--min-experts",
                        "128",
                        "--require-guardrail-q8",
                        "--json-out",
                        str(out_json),
                    ]
                )
            self.assertEqual(rc, 0)
            rep = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(rep["verdict"], "PASS")
            self.assertEqual(rep["expert_count"], 128)
            self.assertEqual(rep["int2_tensor_count"], 0)
            self.assertGreater(rep["header_bytes_parsed"], 0)
            self.assertFalse(rep["certifies_zero_unknowns"])
            self.assertFalse(rep["cryptographic_server_identity_without_tee"])

            # 2. Hidden Q2_K tensor caught fail-closed
            bad_int2 = write_real_gguf(
                root / "hidden_int2.gguf",
                tensors=[
                    ("token_embd.weight", [32, 16], 8),
                    ("blk.0.ffn_down_exps.weight", [128, 16, 16], 10),
                ],
            )
            rep_i2, rc_i2 = qd.inspect_gguf_file(bad_int2, forbid_int2=True, skip_sha256=True)
            self.assertEqual(rc_i2, 2)
            self.assertEqual(rep_i2["verdict"], "POLICY_VIOLATION")
            self.assertEqual(rep_i2["int2_tensor_count"], 1)

            # 3. Cleaved experts (64 < 128) caught fail-closed
            cleaved = write_real_gguf(root / "cleaved.gguf", expert_count=64)
            rep_cl, rc_cl = qd.inspect_gguf_file(cleaved, min_experts=128, skip_sha256=True)
            self.assertEqual(rc_cl, 2)
            self.assertEqual(rep_cl["verdict"], "POLICY_VIOLATION")

            # 4. Unguarded low-bit sensitive tensor caught fail-closed
            unguarded = write_real_gguf(
                root / "unguarded.gguf",
                tensors=[("token_embd.weight", [32, 16], 12)],
            )
            rep_ug, rc_ug = qd.inspect_gguf_file(unguarded, require_guardrail_q8=True, skip_sha256=True)
            self.assertEqual(rc_ug, 2)
            self.assertEqual(rep_ug["guardrail_low_prec_count"], 1)

            # 5. 1-byte payload tamper preserving identical byte size caught by SHA-256
            tampered = root / "tampered.gguf"
            raw = bytearray(clean.read_bytes())
            raw[-1] ^= 0xFF
            tampered.write_bytes(bytes(raw))
            self.assertEqual(tampered.stat().st_size, clean.stat().st_size)
            rep_tm, rc_tm = qd.inspect_gguf_file(tampered, expected_sha256=sha_clean)
            self.assertEqual(rc_tm, 2)
            self.assertEqual(rep_tm["verdict"], "TAMPER_DETECTED")

            # 6. Invalid magic, unsupported version, truncated file, missing file
            bad_magic = root / "bad_magic.gguf"
            bad_magic.write_bytes(b"NOPE" + b"\x00" * 32)
            self.assertEqual(qd.inspect_gguf_file(bad_magic, skip_sha256=True)[1], 2)

            bad_ver = write_real_gguf(root / "bad_ver.gguf", version=99)
            self.assertEqual(qd.inspect_gguf_file(bad_ver, skip_sha256=True)[1], 2)

            trunc = root / "trunc.gguf"
            trunc.write_bytes(b"GGUF\x03\x00")
            self.assertEqual(qd.inspect_gguf_file(trunc, skip_sha256=True)[1], 2)

            self.assertEqual(qd.inspect_gguf_file(root / "does_not_exist.gguf")[1], 2)

    def test_fingerprint_and_probe_full_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            prompts_file = root / "prompts.json"
            prompts_file.write_text(
                json.dumps(
                    [
                        {"id": "p1", "role": "calibrated", "prompt": "In aqueous solvation thermodynamics"},
                        {"id": "p2", "role": "calibrated", "prompt": "SELECT blob_digest FROM cas_heads"},
                        {"id": "triv", "role": "trivial_control", "prompt": "2 + 2 ="},
                    ]
                ),
                encoding="utf-8",
            )

            # Default probe pack & invalid prompts_file checks
            self.assertEqual(len(qd.load_probe_pack(None)), 11)
            bad_pf1 = root / "bad_pf1.json"
            bad_pf1.write_text("{}", encoding="utf-8")
            rep_pf1, rc_pf1 = qd.run_fingerprint(
                url="http://127.0.0.1:8080", model_id="m", out_path=root / "x.json", prompts_file=bad_pf1
            )
            self.assertEqual(rc_pf1, 2)
            self.assertEqual(rep_pf1["verdict"], "POLICY_VIOLATION")

            bad_pf2 = root / "bad_pf2.json"
            bad_pf2.write_text(json.dumps([{"id": "no_prompt_key"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                qd.load_probe_pack(bad_pf2)

            for api_mode in ("completions", "chat"):
                fp_path = root / f"fp_{api_mode}.json"
                with _RealLocalOpenAIServer(mode="ref", returned_model="Ref-Q8_0") as srv_ref:
                    buf_out = io.StringIO()
                    buf_err = io.StringIO()
                    with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                        rc_fp = qd.main(
                            [
                                "fingerprint",
                                "--url",
                                srv_ref.url + "/v1",
                                "--model",
                                "Ref-Q8_0",
                                "--out",
                                str(fp_path),
                                "--prompts-file",
                                str(prompts_file),
                                "--api-mode",
                                api_mode,
                                "--api-key",
                                "dummy-local-key",
                            ]
                        )
                    self.assertEqual(rc_fp, 0)
                    self.assertIn("process listings", buf_err.getvalue())

                    # Self-identity probe -> exact MATCH (0.0 KLD, exit 0)
                    out_match = root / f"match_{api_mode}.json"
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        rc_m = qd.main(
                            [
                                "probe",
                                "--ref",
                                str(fp_path),
                                "--url",
                                srv_ref.url,
                                "--model",
                                "Ref-Q8_0",
                                "--repeat-jitter-check",
                                "2",
                                "--out",
                                str(out_match),
                            ]
                        )
                    self.assertEqual(rc_m, 0)
                    rep_m = json.loads(out_match.read_text(encoding="utf-8"))
                    self.assertEqual(rep_m["verdict"], "MATCH")
                    self.assertTrue(rep_m["fingerprint_integrity_verified"])
                    self.assertEqual(rep_m["metrics"]["calibrated_mean_kld_nats"], 0.0)
                    self.assertEqual(rep_m["metrics"]["calibrated_top1_flip_count"], 0)

                # Spoofed-header quant swap -> QUANT_DRIFT_DETECTED (exit 2), trivial control fooled
                with _RealLocalOpenAIServer(mode="drift", returned_model="Ref-Q8_0") as srv_drift:
                    out_d = root / f"drift_{api_mode}.json"
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        rc_d = qd.main(
                            [
                                "probe",
                                "--ref",
                                str(fp_path),
                                "--url",
                                srv_drift.url,
                                "--model",
                                "Ref-Q8_0",
                                "--out",
                                str(out_d),
                            ]
                        )
                    self.assertEqual(rc_d, 2)
                    rep_d = json.loads(out_d.read_text(encoding="utf-8"))
                    self.assertEqual(rep_d["verdict"], "QUANT_DRIFT_DETECTED")
                    self.assertTrue(rep_d["model_header_matches_ref"])
                    self.assertTrue(rep_d["spoofed_header_caught"])
                    self.assertTrue(rep_d["trivial_control_summary"]["naive_text_check_fooled"])

                # Missing logprobs -> UNVERIFIABLE (exit 3)
                with _RealLocalOpenAIServer(mode="no_logprobs", returned_model="Ref-Q8_0") as srv_nolp:
                    _, rc_fp_nolp = qd.run_fingerprint(
                        url=srv_nolp.url,
                        model_id="Ref-Q8_0",
                        out_path=root / "never.json",
                        prompts_file=prompts_file,
                        api_mode=api_mode,
                    )
                    self.assertEqual(rc_fp_nolp, 3)
                    rep_nl, rc_nl = qd.run_probe(ref_path=fp_path, url=srv_nolp.url, model_id="Ref-Q8_0")
                    self.assertEqual(rc_nl, 3)
                    self.assertEqual(rep_nl["verdict"], "UNVERIFIABLE")

                # Jittery server -> UNVERIFIABLE (exit 3)
                with _RealLocalOpenAIServer(mode="jitter", returned_model="Ref-Q8_0") as srv_jit:
                    rep_j, rc_j = qd.run_probe(
                        ref_path=fp_path, url=srv_jit.url, model_id="Ref-Q8_0", repeat_jitter_check=3
                    )
                    self.assertEqual(rc_j, 3)
                    self.assertEqual(rep_j["verdict"], "UNVERIFIABLE")

                # HTTP 500 -> UNVERIFIABLE (exit 3)
                with _RealLocalOpenAIServer(mode="http_500", returned_model="Ref-Q8_0") as srv_err:
                    rep_e, rc_e = qd.run_probe(ref_path=fp_path, url=srv_err.url, model_id="Ref-Q8_0")
                    self.assertEqual(rc_e, 3)
                    self.assertEqual(rep_e["verdict"], "UNVERIFIABLE")

            # Repeat-jitter mid-run failure & trivial-only probe pack fallback
            with _RealLocalOpenAIServer(mode="ref", fail_after_calls=3) as srv_fail_rep:
                rep_fr, rc_fr = qd.run_probe(
                    ref_path=root / "fp_completions.json",
                    url=srv_fail_rep.url,
                    model_id="Ref-Q8_0",
                    repeat_jitter_check=2,
                )
                self.assertEqual(rc_fr, 3)
                self.assertIn("Repeat jitter check failed", rep_fr["unverifiable_reasons"][0])

            triv_only_pf = root / "triv_only.json"
            triv_only_pf.write_text(json.dumps([{"id": "t", "role": "trivial_control", "prompt": "2 + 2 ="}]), encoding="utf-8")
            with _RealLocalOpenAIServer(mode="ref") as srv_triv:
                fp_triv = root / "fp_triv.json"
                self.assertEqual(
                    qd.run_fingerprint(url=srv_triv.url, model_id="Ref-Q8_0", out_path=fp_triv, prompts_file=triv_only_pf)[1],
                    0,
                )
                rep_to, rc_to = qd.run_probe(ref_path=fp_triv, url=srv_triv.url, model_id="Ref-Q8_0")
                self.assertEqual(rc_to, 0)
                self.assertEqual(rep_to["metrics"]["calibrated_prompt_count"], 1)

            # Empty choices & unsupported api_mode
            with _RealLocalOpenAIServer(mode="empty_choices") as srv_ec:
                with self.assertRaises(ValueError):
                    qd.query_openai_step0(base_url=srv_ec.url, model_id="m", prompt="hi")
            with self.assertRaises(ValueError):
                qd.query_openai_step0(base_url="http://127.0.0.1:8080", model_id="m", prompt="hi", api_mode="bad")

            # Non-zero temperature refused fail-closed in both fingerprint and probe (exit 3)
            _, rc_tf = qd.run_fingerprint(
                url="http://127.0.0.1:1", model_id="x", out_path=root / "t.json", temperature=0.7
            )
            self.assertEqual(rc_tf, 3)
            rep_tp, rc_tp = qd.run_probe(
                ref_path=root / "fp_completions.json",
                url="http://127.0.0.1:1",
                model_id="x",
                temperature=0.7,
                out_path=root / "probe_t.json",
            )
            self.assertEqual(rc_tp, 3)
            self.assertEqual(rep_tp["verdict"], "UNVERIFIABLE")

            # Distribution math edge cases: disjoint top-K and sum_known > 1.0 renormalization
            cmp_disj = qd.compare_topk_distributions(
                [{"token": "A", "logprob": -0.1}], [{"token": "B", "logprob": -0.1}]
            )
            self.assertTrue(cmp_disj["top1_flipped"])
            self.assertGreater(cmp_disj["kld_nats"], 1.0)
            self.assertGreater(cmp_disj["max_abs_logprob_delta"], 1.0)

            norm_dist = qd._probs_with_tail(
                [{"token": "A", "logprob": 0.0}, {"token": "B", "logprob": -0.1}], ["A", "B"]
            )
            self.assertAlmostEqual(sum(norm_dist.values()), 1.0, places=9)

            # Real subprocess CLI smoke test (--help and rejected file:// URL)
            cli_path = Path(qd.__file__).resolve()
            proc = subprocess.run(
                [sys.executable, "-B", str(cli_path), "fingerprint", "--url", "file:///etc/passwd", "--model", "m", "--out", str(root / "sub.json")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout)["verdict"], "POLICY_VIOLATION")


if __name__ == "__main__":
    unittest.main()
