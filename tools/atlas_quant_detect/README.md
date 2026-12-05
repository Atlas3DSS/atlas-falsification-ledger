# Atlas Quantization-Detection CLI (`atlas_quant_detect.py`)

**License:** Apache-2.0
**Runtime Dependencies:** None (pure Python 3 standard library)
**Cryptographic Server Identity Without TEE:** `false` (`cryptographic_server_identity_without_tee = false`)
**Zero-Unknowns Certification:** `false` (`certifies_zero_unknowns = false`)

---

## 1. Overview

`atlas_quant_detect.py` is a single-file, zero-dependency Python CLI with three fail-closed subcommands:

1. `inspect`: Parses local GGUF v2/v3 headers, metadata tables, and tensor descriptors directly with Python `struct` and `hashlib`. Checks SHA-256 tamper integrity, flags sub-3-bit tensors (`Q2_K`, `Q2_0`, `Q1_0`, `IQ2_*`, `IQ1_*`, `TQ*`), enforces minimum MoE expert counts, and checks high-precision guardrail tensors (`token_embd`, `output`, router gates, norms, SSM state weights).
2. `fingerprint`: Captures a deterministic `T = 0` (`temperature = 0.0`, `top_k = 1`, `seed = 0`, `top_logprobs = 20`) next-token logprob reference profile from an OpenAI-compatible `/v1/completions` or `/v1/chat/completions` endpoint and seals it with `fingerprint_sha256`.
3. `probe`: Recomputes and verifies `fingerprint_sha256` over the loaded reference profile before opening any network connection, queries the target endpoint under identical `T = 0` settings, computes top-K KL divergence, JS divergence, max `|delta logprob|`, and top-1 flip rate, and fails closed on missing logprobs, stochastic temperature, or repeated-query jitter.

---

## 2. Usage

```sh
# 1. Inspect a local GGUF file (pure Python stdlib, zero pip installs)
python3 atlas_quant_detect.py inspect model.gguf \
  --forbid-int2 \
  --min-experts 128 \
  --require-guardrail-q8

# 2. Capture a deterministic T=0 reference fingerprint
export ATLAS_API_KEY="your-api-token"   # or OPENAI_API_KEY
python3 atlas_quant_detect.py fingerprint \
  --url http://127.0.0.1:8080 \
  --model MyModel-Q8_0 \
  --out ref_fp.json

# 3. Probe a target endpoint against the verified reference fingerprint
python3 atlas_quant_detect.py probe \
  --ref ref_fp.json \
  --url http://127.0.0.1:8080 \
  --model MyModel-Q8_0 \
  --repeat-jitter-check 2
```

---

## 3. Exit Codes

| Exit Code | Meaning | Typical Verdicts |
|---:|---|---|
| `0` | Clean pass or match | `PASS`, `FINGERPRINT_OK`, `MATCH` |
| `2` | Drift, tamper, invalid input, or policy violation | `QUANT_DRIFT_DETECTED`, `TAMPER_DETECTED`, `POLICY_VIOLATION`, `INVALID_GGUF`, `INVALID_FINGERPRINT` |
| `3` | Endpoint cannot be verified fail-closed | `UNVERIFIABLE` (missing logprobs, `temperature > 0`, HTTP error, non-deterministic jitter) |

---

## 4. Security Controls

`atlas_quant_detect.py` enforces defensive bounds for untrusted GGUF files, reference profiles, and HTTP servers:

- **URL scheme allowlist:** Only `http://` and `https://` URLs with a valid hostname and no control characters are accepted (`file://`, `ftp://`, `gopher://`, `data://`, and non-HTTP redirects fail closed before opening a connection).
- **Bounded GGUF parsing:** Explicit upper caps guard header/tensor-table bytes (`128 MiB` default, `--max-header-bytes`), string length (`16 MiB`), KV count (`65,536`), tensor count (`262,144`), tensor dimensions (`16`), array length (`1,048,576`), nested array recursion depth (`4`), and EOF seek bounds.
- **Bounded HTTP & JSON reads:** Response bodies are read with an explicit cap (`8 MiB` default, `--max-response-bytes`), local JSON inputs are bounded (`16 MiB`), and `--timeout` must be finite and within `(0, 300]` seconds.
- **Credential handling & fingerprint integrity:** Bearer tokens are read from `ATLAS_API_KEY` or `OPENAI_API_KEY` (preferring environment variables over `--api-key` to avoid exposure in process listings). `probe` recomputes `fingerprint_sha256` with constant-time comparison (`hmac.compare_digest`) before sending any HTTP request and rejects modified or unsigned profiles (`TAMPER_DETECTED` / `INVALID_FINGERPRINT`, exit `2`).

---

## 5. Limitations

Every JSON output includes `cryptographic_server_identity_without_tee = false` and `certifies_zero_unknowns = false`:

1. Trivial single-prompt text-only checks (such as `"2 + 2 ="`) frequently miss quantization swaps; calibrated multi-prompt top-K logprobs are required.
2. Endpoints that strip `logprobs`, run with `temperature > 0`, or exhibit non-deterministic batch jitter return `UNVERIFIABLE` (exit `3`) rather than a false `MATCH`.
3. Without hardware TEE attestation, behavioral logprob probing measures the serving path's output distribution on probed prompts and cannot cryptographically rule out a colluding proxy that recognizes fixed public prompts. Rotate private prompts with `--prompts-file` when auditing untrusted endpoints.

---

## 6. Running Unit Tests

```sh
python3 -B -m unittest discover -s . -p "test_*.py" -v
```

The test suite uses real local GGUF binaries and real loopback `ThreadingHTTPServer` instances with zero mocks and zero third-party packages.
