# Study 1335 (Fuse F12): Cross-Model PLOVL01 Live Disk-Paged N-Gram and PLE Overlay Proof Beyond Qwen4-35B-A3B

**Hardware (Live Runs):** `1x Tesla V100-PCIE-32GB (SM70)`, driver `580.196.07`, solo single-tenant execution (`349.07 s` total wall time, `0 B` remote scratch retained).
**Three-Family Cross-Model Scope:**
1. **Family 1 — Alibaba `Qwen4-35B-A3B-FP8` (`qwen4exp`, Read-Only Anchor):** Study 1283 `r4` (`results_live_ple_overlay_1283_r4.json`, `sha256: 22b4a3e7...`), 1-layer hashed 2-/3-gram PLE (`160,003,584` rows × `128` dim, `19.60 GiB` mmap) on `ingine-serve` (`sm_70`).
2. **Family 2 — Google `Gemma-4-E2B-it` (`gemma4_text`, Full Live End-to-End Model on `1x V100-32GB`):** `google/gemma-4-E2B-it` rev `4adf15748de9e1a0097b6274cee9c15836c41c37` (`model.safetensors`, `10,246,621,918 B` / `9.54 GiB`, `sha256: 2db5482b20d746879bb3ef79b5203e9075a2e2b98f54ec7c2f281c1477ddc550`), 35-layer unigram Per-Layer Embeddings (`262,144 × 35 = 9,175,040` logical `256`-dim rows, `4.375 GiB` offloaded off VRAM onto read-only `O_RDONLY` mmap), deterministic FP32 trunk, full `262,144`-vocab FP32 logit audit.
3. **Family 3 — DeepSeek `DeepSeek-V4.1-Flash-1017` (`deepseek_v41`, Live V100 Real `189.1 GiB` Engram Shards, `0 B` Download):** Already-cached `model-00047-of-00048.safetensors` (`101.54 GB` / `94.56 GiB`, Layer 1, `384,006,168` rows) and `model-00048-of-00048.safetensors` (`101.54 GB` / `94.56 GiB`, Layer 14, `384,016,682` rows) in `F8_E4M3` + `F8_E8M0` block-32 format (`183.11 GiB` raw table mmap), running exact reference `NgramHashState` (`99,092` compressed vocab, 2-/3-/4-grams, `24` hash columns/layer) and real-weight `layers.1.engram` & `layers.14.engram` gated residual modules on V100. Full 40-layer trunk (`476 GB` total) exceeds `1x 32 GB V100` and is explicitly out of single-GPU trunk scope.

**Non-Certification Scope:** `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`.

---

## 1. Headline Results and Fuse F12 Settlement (`5/5 Confirmed` -> `UP_RATCHET_ONE_RUNG`)

Live execution on `1x Tesla V100-PCIE-32GB` confirms all five pre-registered kill-switches (`5/5 CONFIRMED`), demonstrating that the `PLOVL01` disk-paged overlay wire format, read-only mmap paging, active-eviction zero-contamination isolation, and bit-exact peel-off restore generalize cleanly beyond `Qwen4-35B-A3B` across both Google `Gemma-4` (`35`-layer unigram PLE, full model) and DeepSeek `DeepSeek-V4.1` (`2`-layer `183.1 GiB` FP8+E8M0 4-gram Engram shards):

| Kill-Switch | Verdict | Quantitative Evidence | Mechanism / Finding |
|---|---|---|---|
| **`H_GEMMA4_LIVE_OVERLAY`** (Fuse `F12` Primary Full-Model Proof) | **CONFIRMED** | `base_ple_edits = 0` and pre/post `model.safetensors` SHA-256 identical (`2db5482b...`). Disk-paged PLE matched in-VRAM BF16 PLE with **`0 / 262,144`** diffs (`max_abs_diff = 0.0`) while reclaiming **`4.3829 GiB` VRAM** (`8.5016 GiB` vs `12.8845 GiB`). `step3_8edits` (`280` rows, `288,984 B`) shifted `M1..M8` by **`0.2044 nats`** (`> 0.10` gate); surgical `layers 0..4` (`40` rows, `41,304 B`) shifted by **`0.2509 nats`**; **`0 / 2,097,152`** held-out diffs across all steps; peel-off restored **`0 / 4,194,304`** diffs (`16/16` exact text). | The exact `PLOVL01` contract (`ple_head_dim = 256`, `row_idx = token_id * 35 + layer_idx`) drops cleanly onto Gemma-4's 35-layer PLE without modifying base weights or losing bit-exact determinism. Early layers `0..4` (`14.3%` depth, `7x` smaller binary) carry larger per-row logit leverage than uniform 35-layer swaps. |
| **`H_GEMMA4_EVICTION_PARITY`** (Active Disk-Paged LRU Parity) | **CONFIRMED** | Tight `1 MiB` LRU drawer (`1,024` slots) drove **`15,181` real active evictions** (`3,176` warmup, `9,056` patched, `15,181` total; `560` overlay hits, `14,875` hits, `16,205` misses) and matched the `64 MiB` (`0`-eviction) drawer with **`0 / 4,194,304`** differing FP32 logits both patched and peeled-off. | Checking the immutable `PLOVL01` snapshot strictly ahead of the LRU cache guarantees zero cache contamination across arbitrary eviction pressure. |
| **`H_DEEPSEEK_V41_ENGRAM_SHARDS`** (Third-Family `189.1 GiB` Engram Proof) | **CONFIRMED** | On real cached `model-00047` & `model-00048` (`384.0M` rows/layer, `183.11 GiB` FP8+E8M0 mmap): `base_ple_edits = 0`, pre/post shard header and patched-row raw byte SHA-256 identical; `step3_8edits` (`384` rows across Layers 1 & 14, `396,336 B`) shifted `M1..M8` cascaded residuals by **`204.66` mean L2**; `0` held-out diffs across all steps; `1 MiB` LRU drove **`22,176` active evictions** with **`0` diffs** patched and peeled-off; peel-off restored **`0 / 327,680`** elements. | Proves `PLOVL01` (`dim = 256`) generalizes to block-scaled `F8_E4M3` + `F8_E8M0` multi-layer (`[1, 14]`) 4-gram Engram tables without modifying 100 GB shards. |
| **`H_COLLISION_BOUNDARIES`** (Cross-Family Collision Quantification) | **CONFIRMED** | (1) **Gemma-4 unigram polysemy:** patching `" Mercury"` (`50144`) shifted distinct-context thermometer prompt by **`0.1639 nats` KLD** (`> 0.10`), and patching single digit `'3'` (`236800`) shifted both `"port 443"` (`0.4927 nats`) and `"port 8443"` (`0.1431 nats`); (2) **DeepSeek-V4.1:** `"port 443"` vs `"port 8443"` shared **`0/48`** rows (3-digit BPE eliminates Qwen4's digit-trigram bug), while `"port 443"` vs `"PORT 443"` collided **`48/48` (`100%`)** via compressed-vocab case normalization and the 4-token suffix pair (`"Alpha..."` vs `"Beta..."`) collided **`48/48` (`100%`)**. | Each PLE/Engram indexing scheme trades one structural collision mode for another (`n = 1` unigram -> context-blind polysemy; `n = 2, 3` -> 3-token digit suffix; `n = 2, 3, 4` compressed -> case-norm + 4-token suffix). Canonical mutable numeric state remains strictly the domain of an external Verified Ledger. |
| **`H_PLOVL01_UNIVERSAL_WIRE`** (Wire & Security Parity) | **CONFIRMED** | **`11/11`** exported `.pleovl` files (`5` Gemma-4, `6` DeepSeek-V4.1, all `dim = 256`) matched exact formula `24 + N * (8 + 4 * dim)` and passed Study 1293's unmodified `atlas_ple_overlay.py inspect --json` (`sha256: 3307179a...`); **`7/7`** fail-closed negative security probes (`bad_magic`, `wrong_dim`, `duplicate_row_idx`, `oob_row_idx`, `nan_f32`, `nan_bf16`, `oversize_64mib`) rejected cleanly. | A single `24`-byte `PLOVL01` binary header serves `Qwen4` (`dim = 128`), `Gemma-4` (`dim = 256`), and `DeepSeek-V4.1` (`dim = 256`) with zero schema changes. |

![Study 1335 Three-Family Cross-Model PLOVL01 Results](../figures/fig_cross_model_plovl01_ngram_1335.png)

---

## 2. Three-Family Cross-Model Architecture Matrix

| Property | Family 1: `Qwen4-35B-A3B-FP8` (Study 1283 `r4` Anchor) | Family 2: `google/gemma-4-E2B-it` (**Live Full Model**) | Family 3: `DeepSeek-V4.1-Flash-1017` (**Live Real Shards**) |
|---|---|---|---|
| **Architecture & Scope** | `qwen4exp`, 40-layer MoE (`ingine-serve`, V100) | `gemma4_text`, 35-layer dense (`Gemma4ForCausalLM` FP32, V100) | `deepseek_v41`, `layers.1.engram` + `layers.14.engram` on V100 (`476 GB` full trunk `> 32 GB` V100) |
| **PLE / Engram Layers & Order** | Layer `[2]`, hashed `n = 2, 3` (`16` heads) | Layers `[0..34]` (`35` layers), unigram `n = 1` | Layers `[1, 14]` (`2` layers), hashed `n = 2, 3, 4` (`24` cols/layer) |
| **Row Dim & Disk Table Size** | `128` dim, `160.0M` rows (`19.60 GiB` FP8 mmap) | `256` dim, `9.18M` logical rows (`4.375 GiB` BF16 mmap) | `256` dim, `384.0M` rows/layer (`183.11 GiB` FP8+E8M0 mmap) |
| **8-Edit `PLOVL01` Patch Size** | `128` rows -> `66,584 B` (`65.0 KiB`) | `280` rows -> `288,984 B` (`282.2 KiB`); L0..4: `41,304 B` (`40.3 KiB`) | `384` rows (2 layers) -> `396,336 B` (`387.0 KiB`) |
| **Base Weight Immutability** | `0` edits (`33/33` `.safetensors` SHA-256 identical) | `0` edits (`model.safetensors` `10.25 GB` SHA-256 identical) | `0` edits (both `101.5 GB` shard headers & patched-row raw bytes identical) |
| **Targeted Activation Shift** | `1.0284 nats` KLD (unrelated control: `0.9518 nats`) | `0.2044 nats` KLD (L0..4: `0.2509`; unrelated: `0.3881 nats`) | `204.66` cascaded residual L2 shift (`step3_8edits`) |
| **Untouched Held-Out Diffs** | `0 / 1,986,560` logits (`0.0` KLD) | `0 / 2,097,152` logits (`0.0` KLD, all `6` steps) | `0 / 163,840` residual elements (all `4` steps) |
| **Bit-Exact Peel-Off Diffs** | `0 / 3,973,120` logits (`16/16` text) | `0 / 4,194,304` logits (`16/16` text) | `0 / 327,680` residual elements |
| **`1 MiB` Active Eviction Parity** | `39,277` evicts (`0` patched / `0` peeled diffs) | `15,181` evicts (`0` patched / `0` peeled diffs) | `22,176` evicts (`0` patched / `0` peeled diffs) |
| **Structural Collision Boundary** | `100%` (`16/16`) 3-token digit suffix (`"443"` == `"8443"`) | Context-blind unigram polysemy (`"Mercury"` `0.1639 nats`) & digit `'3'` (`0.4927` / `0.1431 nats`) | `0/48` on `"443"` vs `"8443"`; `48/48` (`100%`) case norm (`"port 443"` == `"PORT 443"`) & `48/48` 4-token suffix |
| **Measured NVML Energy (`20 Hz`)** | See Study 1283 `r4` (`11.57` / `23.57 GiB` VRAM) | `123.11 s`, `7,483.1 J`, `60.78 W` mean, `13,887.8 MiB` peak VRAM (`4.3829 GiB` reclaimed) | `174.37 s`, `6,447.0 J`, `36.97 W` mean, `1,879.8 MiB` peak VRAM |

---

## 3. Gemma-4 Progressive Overlay Expansion and Layer-Band Attribution

| Step | Patched Prompts / Layers | Overlay Rows | Exact `.pleovl` Size (`24 + N*1032`) | Patched Mean KLD (Min / Max, nats) | Fixed Held-Out (`H1..H8`) Diffs | All-Panel (`16` Prompts) Diffs & Text Match |
|---|---|---:|---:|---:|---:|---:|
| `step1_2edits` (`M1..M2`) | `2` / all `35` layers | `70` | `72,264 B` | `0.0421` (`0.0049` / `0.0793`) | `0 / 2,097,152` | `524,287 / 4,194,304` (`16/16`) |
| `step2_4edits` (`M1..M4`) | `4` / all `35` layers | `140` | `144,504 B` | `0.2885` (`0.0049` / `1.0465`) | `0 / 2,097,152` | `1,048,570 / 4,194,304` (`15/16`) |
| `step3_8edits` (`M1..M8`) | `8` / all `35` layers | `280` | `288,984 B` | **`0.2044`** (`0.0006` / `1.0465`) | `0 / 2,097,152` | `2,097,144 / 4,194,304` (`14/16`) |
| `step3b_layerband_0_4` (`M1..M8`) | `8` / layers `0..4` only | `40` | `41,304 B` | **`0.2509`** (`0.0002` / `1.3640`) | `0 / 2,097,152` | `2,097,142 / 4,194,304` (`14/16`) |
| `step4_unrelated_donor_control` | `8` / all `35` layers | `280` | `288,984 B` | `0.3881` (`0.0058` / `2.0711`) | `0 / 2,097,152` | `2,097,150 / 4,194,304` (`14/16`) |
| `step5_peeled_off` | `0` (overlay cleared) | `0` | `0 B` | **`0.0000`** (`0.0000` / `0.0000`) | **`0 / 2,097,152`** | **`0 / 4,194,304` (`16/16`)** |

Two empirical findings match and refine Study 1283:
1. **Unrelated-donor control (`0.3881 nats` > `0.2044 nats`):** Just as on `Qwen4-35B-A3B` (`0.9518` vs `1.0284 nats`), replacing entity PLE rows with syntactically distant donor rows (`" because"`, `" although"`, etc.) produces a *larger* KLD shift than same-category entity swaps because zero-gradient PLE row replacement perturbs residual routing activation rather than performing verified factual editing.
2. **Early-layer PLE leverage (`step3b_layerband_0_4`):** Patching only layers `0..4` (`40` rows, `40.3 KiB` / `41,304 B`, `7x` smaller than all-35-layer `282.2 KiB` / `288,984 B`) produced `0.2509 nats` mean KLD (`max 1.3640 nats`) vs `0.2044 nats` across all 35 layers because early-layer PLE injections propagate through 30 downstream self-attention layers while mismatching untouched upper-layer PLE keys.

---

## 4. External Runtime and Baseline Comparisons (Hardware and Workload Differences Labeled)

| Baseline / System | Model & PLE/Engram Table | Runtime & Hardware | Live Disk-Paged Overlay Support | Measured Isolation & Peel-Off | Source |
|---|---|---|---|---|---|
| **`atlas-ingine` (`ingine-serve`, Study 1283 `r4`)** | `Qwen4-35B-A3B-FP8` (`19.60 GiB` Layer-2 PLE, `dim=128`) | Native C++/CUDA `sm_70` (`1x Tesla V100-PCIE-32GB`, `--ple-cache-mb 1|256`) | Native `PLOVL01` HTTP/CLI + startup `--ple-overlay` | `0` base edits, `0 / 1.99M` held-out diffs, `0 / 3.97M` peel-off diffs, `39,277` evicts | Study 1283 public anchor (`PR 149`) |
| **Upstream `llama.cpp` (`Atlas3D/Qwen4-35B-A3B-GGUF`)** | `Qwen4-35B-A3B` consumer GGUF packs (`Atlas-Q4_K_M` `22.64 GiB` / `Atlas-IQ3_M` `9.61 GiB` with split host-resident PLE) | `llama-server` (`--lazy-mode` host-mmapped PLE, separate consumer setup) | Static read-only split PLE mmap only (no live `PLOVL01` hot-swap/peel-off API) | N/A (no runtime overlay API) | Study 1283 public anchor (`PR 149`) (`[A2]`) |
| **Upstream `vLLM` / `transformers` (`Gemma4ForCausalLM`)** | `google/gemma-4-E2B-it` (`4.375 GiB` 35-layer PLE, `dim=256`) | Standard PyTorch / vLLM GPU-resident `nn.Embedding` (`12.8845 GiB` FP32 VRAM) | No disk-paged `PLOVL01` overlay or active LRU eviction (weights held in VRAM) | Study 1335 baseline equivalence: `0 / 262,144` diffs vs disk-paged `DiskPagedRowStore` | Study 1335 direct V100 measurement |
| **Study 1335 `DiskPagedRowStore` + `PLOVL01`** | `Gemma-4-E2B-it` (`4.375 GiB` PLE) & `DeepSeek-V4.1-Flash-1017` (`183.11 GiB` Engram) | Read-only `O_RDONLY` mmap + bounded LRU + `PLOVL01` (`dim=256`, `1x Tesla V100-PCIE-32GB`) | Live `PLOVL01` hot-swap, `atlas_ple_overlay.py inspect` compatible, `O(1)` peel-off | `0` base edits, `0` held-out diffs, `0` peel-off diffs, `15,181` & `22,176` evicts | Study 1335 (`results_1335.json`) |

Note on external runtime comparisons: Project Maya and StrataEngine do not publish live disk-paged `PLOVL01` n-gram/PLE overlay or bit-exact peel-off measurements for `Gemma-4` or `DeepSeek-V4.1`; Study 1335 therefore compares directly against Study 1283 `r4` (`atlas-ingine` C++), upstream `llama.cpp` split-PLE serving, and standard GPU-resident PyTorch `transformers` execution on identical V100 hardware.

---

## 5. Verification Provenance, Retention Policy, and Limitations

- **Pre-Execution Zero-Edit Integrity & Coverage:** All five pre-execution files (`PRE_REGISTERED_1335.md`, `core_1335.py`, `plot_1335.py`, `runner_1335.py`, `test_1335.py`) were locked in `PRE_REGISTERED_1335.md.sha256` and `PRE_EXECUTION_CODE_SHA256.txt` at `2026-12-05T21:12:03Z` (`LOCK_TIME_1335.txt`) prior to V100 launch (`PRE_EXEC_SHA256_VERIFY_OK` logged at `2026-12-05T21:12:20Z`) and remained byte-identical through figure rendering and sealing. Strict AST + `trace` coverage reached `97.37%` combined (`core_1335.py`: `97.28%`, `runner_1335.py`: `96.72%`, `plot_1335.py`: `98.79%`) with `0` mock violations and `0` `# pragma: no cover` lines.
- **Public-Safe Hygiene & Figure Verification:** `results_1335.json` and `REPORT_1335.md` omit raw hardware GPU UUIDs (`0` GPU-UUID regex matches across all workspace files). `fig_cross_model_plovl01_ngram_1335.png` (`4980 x 3600 px`, `300.0 x 300.0 DPI`, `0` PNG metadata chunks) passed `plot_1335.py --verify` (`0` text-text, `0` text-spine, `0` text-legend, `0` title-legend, and `0` clipping overlaps, byte-exact regen `e965b75d...`, mutated-JSON reactive) and direct visual inspection.
- **Weight Retention Policy Compliance:** `DeepSeek-V4.1-Flash-1017` used the already-cached shards with `0 B` downloaded; `google/gemma-4-E2B-it` (`model.safetensors`, `10,246,621,918 B` / `9.54 GiB`, rev `4adf15748de9e1a0097b6274cee9c15836c41c37`, `sha256: 2db5482b...`) was cached once in the canonical HF cache with zero copies and is scheduled for local eviction after independent audit closure.
- **Limitations:** (1) `DeepSeek-V4.1-Flash-1017` full 40-layer trunk (`476 GB`) cannot fit on `1x 32 GB V100`, so Family 3 validates the real-weight `layers.1.engram` & `layers.14.engram` modules and real `183.11 GiB` FP8+E8M0 shards rather than full-model final-vocabulary logits; (2) `Gemma-4-E2B-it` ran via Python `DiskPagedRowStore` rather than a compiled C++ `ingine-serve` backend, so throughput benchmarking is left to native C++ integration; (3) zero-gradient donor swaps prove reversible activation routing, not canonical factual storage (which requires an external Verified Ledger to avoid all three structural collision classes).
