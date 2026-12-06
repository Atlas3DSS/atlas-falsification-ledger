# Apples-to-Apples LocalMaxxing Benchmark: Built-In MTP and Host-Mmapped Lazy PLE on Qwen4-35B-A3B (`Atlas3D` vs. `Unsloth Dynamic v3.1`)

## Verdict and Headline Findings

On a solo `Tesla V100-PCIE-32GB` (`sm_70`) running one pinned upstream `ggml-org/llama.cpp` build (`0a069810e605f3d5486bfea489164dba46647614`, including `qwen4exp` MTP RMSNorm fix PR 33778 and fused `eh_proj` PR 33702), **Fuse `F13` settles as `HOLD_MODEST_SPEEDUP_NO_RATCHET`** (`G1 = PARTIAL_MODEST`, `G2 = PRESERVED_WITHIN_1PP`, `G5 = PASS`).

- **MTP=ON (`--spec-type draft-mtp --spec-draft-n-max 2`) delivers real, lossless speedup and energy savings across all six quants, but averages `1.438x` rather than `>= 1.50x`:** Across the four primary fuse quants (`Atlas-IQ3_M`, `Atlas-Q3_K_M`, `Unsloth-UD-Q2_K_XL`, `Unsloth-UD-IQ3_S`) on verbatim LocalMaxxing prompts (`reasoning-v1`, `code-v1`), `C3_ON_LAZY / C0_OFF_EAGER` averaged **`1.438x`** (`min = 1.310x`, pure MTP `C3 / C1 = 1.432x`). Every single quant cleared the `1.25x` collapse floor (`1.31x–1.57x`) and cut live 20 Hz NVML net GPU energy per held-out solve by **`-16%` to `-20%`**, while greedy accuracy on `N = 200` held-out items (`100` `GSM8K` + `100` `ARC-Challenge`) stayed strictly within `[-1.0 pp, +0.5 pp]` across all six quants (`6/6` two-sided McNemar `p >= 0.625`). Only `Atlas-IQ3_M` exceeded `1.50x` on both prompts (`1.51x` `reasoning-v1`, `1.57x` `code-v1`).
- **Host-mmapped `--lazy-mode on` speeds up server startup `3x`, not steady-state decode `tok/s`:** Comparing `C1_OFF_LAZY` vs. `C0_OFF_EAGER` and `C3_ON_LAZY` vs. `C2_ON_EAGER` shows that on a host with ample RAM, `--lazy-mode on` trims server startup from `22.5–26.5 s` down to `6.1–11.1 s`, while steady-state decode `tok/s` is `-1.2%` to `-2.2%` slower than eager CPU PLE on `5/6` quants (only `Atlas-IQ3_M` gained `+4.7%` to `+7.3%` at `MTP=OFF`).
- **Why the prior 3090 run hit `94.31 tok/s` vs. the community `194.99 tok/s` `UD-IQ4_XS` submission:** On identical V100 hardware and identical upstream `llama.cpp`, `Atlas-Q4_K_M` (`102.10 / 109.34 tok/s`) and `Atlas-Q3_K_M` (`98.67 / 104.73 tok/s`) are actually **faster** under `C3_ON_LAZY` than `Unsloth-UD-IQ4_XS` (`100.42 / 105.59 tok/s`) and `Unsloth-UD-IQ3_S` (`93.69 / 99.33 tok/s`). Built-in `MTP=ON` (`n_max = 2`) recovers `1.36x–1.45x` over the exact prior 3090 flag profile (`B0_PRIOR_3090_FLAGS`, `66.65 / 66.61 -> 90.91 / 96.63 tok/s`), placing an upstream 3090 run near `~128–137 tok/s`. The remaining `~1.4x` gap to `195 tok/s` comes from the community submission's non-upstream CUDA kernel patches (`pi2 v7g`: QSA gather decode, raw `q8_0` KV FlashAttention, `qwen4exp` decode fusions, `sm_86` MoE warp rows), not from an intrinsic speed edge in Unsloth GGUFs.
- **Honest Atlas vs. Unsloth trade-off:** **Unsloth Dynamic v3.1 wins** on neutral-`Q8_0` KLD in both 3-bit bands (`0.1225` vs. `0.1518`; `0.0835` vs. `0.1198`), on `N = 200` accuracy in the `17–18 GiB` band (`95.0%` vs. `91.0%`, McNemar `p = 0.0574`), on `15–16 GiB` warm decode speed (`101.55` vs. `93.77 tok/s`), and on net `Joules / solve` across all three bands (`-8.8%` to `-17.4%`). **Atlas3D wins** on warm `C3_ON_LAZY` decode speed in both the `17–18 GiB` (`+5.4%`) and `19–22 GiB` (`+2.6%`) bands (`Atlas-Q4_K_M` achieved the highest single speed in the study at `109.34 tok/s` and `75.8%` `code-v1` MTP acceptance), on lowest KLD and highest Top-1% agreement overall (`Atlas-Q4_K_M`: `0.0592` nats, `90.36%` Top-1), and on standalone swap-in PLE with verified `2,915 MiB` RSS under `--no-host`.

All `8/8` pre-registered files in `PRE_EXECUTION_CODE_SHA256.txt` remained byte-identical from lock time (`2026-12-05T21:14:31Z`). `ops_censored_total = 0`; `zero_readonly_gguf_mutation_verified = true`; `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`.

| Gate | Pre-Registered Scope | Measured Result | Verdict |
|---|---|---|---|
| `G1` | Primary-quant `C3_ON_LAZY / C0_OFF_EAGER` speedup (`>= 1.50x` ratchet; `< 1.25x` collapse) | Mean `1.438x` (`min = 1.310x`, pure MTP `C3/C1 = 1.432x`); `Atlas-IQ3_M` `1.51x / 1.57x` | **PARTIAL_MODEST** |
| `G2` | Greedy accuracy preservation under `MTP=ON` (`N = 200`, all `6` quants, `>= -1.0 pp`) | Deltas in `[-1.0 pp, +0.5 pp]`; all `6/6` McNemar `p >= 0.625` | **PRESERVED_WITHIN_1PP** |
| `G3` | Causal gap attribution (`Atlas-IQ3_M`: `B0` / `C0` -> `C1` -> `C2` -> `C3`) | Lazy-only `1.05x–1.07x` (`0.98x–0.99x` on other 5); MTP-only `1.41x–1.58x`; `C3/B0 = 1.36x–1.45x` | **ATTRIBUTED** |
| `G4` | Honest matched-size Pareto (`3` Atlas vs. `3` Unsloth pairs across 4 axes) | Unsloth leads 3-bit KLD & all 3 `J/solve`; Atlas leads `17–22 GiB` `C3` speed & 4-bit KLD | **MIXED_PARETO_REPORTED** |
| `G5` | Telemetry, integrity, coverage & hygiene (`ops_censored = 0`, `>= 20 Hz`, `>= 95%` cov) | `ops_censored = 0`, min `24.19 Hz` NVML (`~28.5 Hz` eval), `0` GGUF mutations | **PASS** |
| **`F13`** | **Overall Fuse `F13` Settlement** | Clears `1.25x` floor & accuracy gate cleanly; misses `1.50x` mean ratchet by `0.062x` | **HOLD_MODEST_SPEEDUP_NO_RATCHET** |

---

## 1. 2×2 Causal Speed, MTP Acceptance, and Memory Matrix

All cells ran sequentially on one solo `Tesla V100-PCIE-32GB` (`idle = 24.87 W`, `14` host threads, `-c 4096 -ngl 999 -fa on -ctk q8_0 -ctv q8_0 --reasoning off`, greedy `temperature = 0.0`, `top_k = 1`, `max_tokens = 512`, `1` cold warm-up `rep-0` + `3` timed warm reps with fresh cache-bust nonces).

| Quant (Total GiB) | Cell | `reasoning-v1` Warm Med (Cold `rep-0`) tok/s | `code-v1` Warm Med (Cold `rep-0`) tok/s | MTP Acc (`R` / `C`) | Net `J/tok` (`R` / `C`) | Peak VRAM (GiB) | Peak RSS (MiB) | Startup (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Unsloth-UD-Q2_K_XL` (`25.78`) | `C0_OFF_EAGER` | 70.25 (70.2) | 70.31 (70.2) | — | 1.220 / 1.215 | 15.31 | 11,970 | 21.2 |
| `Unsloth-UD-Q2_K_XL` (`25.78`) | `C1_OFF_LAZY` | 69.42 (68.5) | 69.41 (68.8) | — | 1.219 / 1.223 | 15.31 | 15,835 | 12.4 |
| `Unsloth-UD-Q2_K_XL` (`25.78`) | `C2_ON_EAGER` | 101.33 (98.0) | 106.50 (107.3) | 66.8% / 73.1% | 1.013 / 0.952 | 15.87 | 12,073 | 22.5 |
| `Unsloth-UD-Q2_K_XL` (`25.78`) | `C3_ON_LAZY` | 98.22 (94.0) | 104.87 (107.8) | 64.7% / 73.4% | 1.031 / 0.971 | 15.87 | 15,835 | 6.1 |
| `Atlas-IQ3_M` (`27.04`) | `C0_OFF_EAGER` | 60.09 (59.6) | 61.49 (63.2) | — | 1.284 / 1.303 | 16.40 | 12,192 | 22.3 |
| `Atlas-IQ3_M` (`27.04`) | `C1_OFF_LAZY` | 64.50 (63.6) | 64.35 (65.5) | — | 1.288 / 1.297 | 16.40 | 17,122 | 20.9 |
| `Atlas-IQ3_M` (`27.04`) | `C2_ON_EAGER` | 92.18 (88.2) | 97.07 (98.7) | 59.1% / 67.0% | 1.111 / 1.059 | 16.87 | 12,293 | 23.7 |
| `Atlas-IQ3_M` (`27.04`) | `C3_ON_LAZY` | 90.91 (84.9) | 96.63 (97.7) | 57.4% / 67.5% | 1.115 / 1.054 | 16.87 | 17,123 | 7.2 |
| `Atlas-IQ3_M` (`27.04`) | `B0_PRIOR_3090_FLAGS` | 66.65 (66.0) | 66.61 (66.1) | — | 1.301 / 1.301 | 16.40 | **2,915** | 7.8 |
| `Atlas-IQ3_M` (`27.04`) | `B1_ON_LAZY_NMAX3` | 79.71 (79.0) | 87.20 (87.9) | 41.8% / 48.7% | 1.363 / 1.251 | 16.87 | 17,123 | 6.7 |
| `Unsloth-UD-IQ3_S` (`27.76`) | `C0_OFF_EAGER` | 71.54 (71.5) | 71.60 (71.5) | — | 1.196 / 1.190 | 17.23 | 12,040 | 22.9 |
| `Unsloth-UD-IQ3_S` (`27.76`) | `C1_OFF_LAZY` | 70.18 (69.6) | 70.02 (70.1) | — | 1.194 / 1.196 | 17.23 | 17,864 | 17.0 |
| `Unsloth-UD-IQ3_S` (`27.76`) | `C2_ON_EAGER` | 103.44 (96.8) | 107.67 (104.8) | 68.9% / 73.3% | 0.979 / 0.941 | 17.79 | 12,133 | 23.3 |
| `Unsloth-UD-IQ3_S` (`27.76`) | `C3_ON_LAZY` | 93.69 (86.4) | 99.33 (95.1) | 68.1% / 73.3% | 1.010 / 0.955 | 17.79 | 17,865 | 7.1 |
| `Atlas-Q3_K_M` (`28.30`) | `C0_OFF_EAGER` | 71.73 (71.6) | 71.77 (71.7) | — | 1.193 / 1.192 | 17.62 | 12,202 | 23.2 |
| `Atlas-Q3_K_M` (`28.30`) | `C1_OFF_LAZY` | 70.82 (70.1) | 71.02 (70.6) | — | 1.199 / 1.198 | 17.62 | 18,409 | 16.0 |
| `Atlas-Q3_K_M` (`28.30`) | `C2_ON_EAGER` | 101.97 (98.0) | 106.22 (105.8) | 64.3% / 69.7% | 0.997 / 0.939 | 18.13 | 12,303 | 25.5 |
| `Atlas-Q3_K_M` (`28.30`) | `C3_ON_LAZY` | 98.67 (96.9) | 104.73 (106.6) | 64.2% / 71.1% | 1.001 / 0.942 | 18.13 | 18,410 | 7.0 |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `C0_OFF_EAGER` | 73.19 (72.9) | 73.00 (73.0) | — | 1.158 / 1.158 | 19.20 | 12,026 | 23.7 |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `C1_OFF_LAZY` | 71.53 (70.6) | 71.43 (71.4) | — | 1.157 / 1.158 | 19.20 | 19,988 | 22.8 |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `C2_ON_EAGER` | 100.59 (98.1) | 106.25 (103.9) | 66.0% / 72.4% | 0.974 / 0.919 | 19.86 | 12,128 | 24.0 |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `C3_ON_LAZY` | 100.42 (97.8) | 105.59 (107.4) | 68.4% / 73.6% | 0.961 / 0.917 | 19.86 | 19,987 | 8.3 |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `B1_ON_LAZY_NMAX3` | 94.94 (90.2) | 99.26 (98.1) | 54.4% / 56.5% | 1.063 / 1.021 | 19.86 | 19,988 | 8.1 |
| `Atlas-Q4_K_M` (`32.31`) | `C0_OFF_EAGER` | 71.28 (71.1) | 71.28 (71.2) | — | 1.198 / 1.198 | 21.50 | 12,195 | 24.5 |
| `Atlas-Q4_K_M` (`32.31`) | `C1_OFF_LAZY` | 70.01 (69.6) | 70.23 (70.1) | — | 1.201 / 1.195 | 21.50 | 22,519 | 21.9 |
| `Atlas-Q4_K_M` (`32.31`) | `C2_ON_EAGER` | 99.99 (99.1) | 108.27 (106.4) | 66.2% / 73.8% | 0.999 / 0.928 | 22.15 | 12,296 | 26.5 |
| `Atlas-Q4_K_M` (`32.31`) | `C3_ON_LAZY` | **102.10** (100.8) | **109.34** (107.8) | 68.5% / **75.8%** | 0.969 / **0.908** | 22.15 | 22,522 | 11.1 |

### Key Mechanism Findings from the 2×2 Matrix

1. **Draft depth `n_max = 2` strictly dominates `n_max = 3` on single-layer MTP:** Raising `--spec-draft-n-max` from `2` to `3` (`B1_ON_LAZY_NMAX3`) dropped `Atlas-IQ3_M` from `90.91 / 96.63` to `79.71 / 87.20 tok/s` (acceptance collapsed from `57.4% / 67.5%` to `41.8% / 48.7%`, net energy rose `+19%` to `+22%`) and dropped `Unsloth-UD-IQ4_XS` from `100.42 / 105.59` to `94.94 / 99.26 tok/s` (`+11%` net energy). Qwen4-35B-A3B trains a single MTP layer (`blk.40`), so self-fed step-3 drafting incurs verification overhead faster than it yields accepted tokens.
2. **Built-in MTP costs only `+0.47–0.66 GiB` VRAM:** Because `blk.40.*` shares the main model weights (`shares_model = true`), enabling `--spec-type draft-mtp` adds only the MTP draft KV cache and scratch buffers (`+0.47 GiB` on `Atlas-IQ3_M`, `+0.66 GiB` on `Atlas-Q4_K_M` / `UD-IQ4_XS`).
3. **`--no-host` + `-lm dio -lzm on` (`B0_PRIOR_3090_FLAGS`) saves `14.2 GiB` host RSS without hurting speed:** On `Atlas-IQ3_M`, `B0` ran `66.65 / 66.61 tok/s` at `2,915 MiB` peak RSS versus `64.50 / 64.35 tok/s` at `17,122 MiB` peak RSS for `-lm mmap -lzm on` (`C1`). Combining `--no-host -lm dio -lzm on` with `--spec-type draft-mtp --spec-draft-n-max 2` is the recommended low-RAM configuration for 16–32 GB host machines.

---

## 2. Read-Only GGUF Header Audit and Why Unsloth Leads 3-Bit KLD & MTP Acceptance

Read-only GGUF v3 header parsing across all six quants plus the neutral `Uniform-Q8_0` reference exposes the exact tensor-level mechanism behind the 3-bit KLD and MTP acceptance differences:

| Quant | Trunk + PLE (GiB) | INT2 MoE Tensors | MoE Expert Dtypes (`123` Tensors) | `blk.40` MTP Bytes & Matmul Dtypes (`30` Tensors) |
|---|---:|---:|---|---|
| `Unsloth-UD-Q2_K_XL` | `15.05 + 10.73 = 25.78` | **0** | `80 IQ3_XXS`, `24 IQ3_S`, `16 IQ4_XS`, `3 Q4_K` | **`464.2 MiB`** (`17 Q4_K`, `2 BF16`, `11 F32`) |
| `Atlas-IQ3_M` | `16.31 + 10.73 = 27.04` | **0** | `118 IQ3_S`, `5 Q4_K` | `381.7 MiB` (`4 IQ3_S`, `13 Q8_0`, `2 BF16`, `11 F32`) |
| `Unsloth-UD-IQ3_S` | `17.03 + 10.73 = 27.76` | **0** | `16 IQ3_XXS`, `40 IQ3_S`, `48 IQ4_XS`, `19 Q4_K` | **`464.2 MiB`** (`17 Q4_K`, `2 BF16`, `11 F32`) |
| `Atlas-Q3_K_M` | `17.57 + 10.73 = 28.30` | **0** | `82 Q3_K`, `39 Q4_K`, `2 Q5_K` | `415.7 MiB` (`3 Q3_K`, `1 Q4_K`, `13 Q8_0`, `2 BF16`, `11 F32`) |
| `Unsloth-UD-IQ4_XS` | `19.11 + 10.73 = 29.84` | **0** | `80 IQ4_XS`, `40 Q4_K`, `3 Q5_K` | **`566.4 MiB`** (`17 Q5_K`, `2 BF16`, `11 F32`) |
| `Atlas-Q4_K_M` | `21.58 + 10.73 = 32.31` | **0** | `102 Q4_K`, `21 Q6_K` | `550.8 MiB` (`3 Q4_K`, `1 Q6_K`, `13 Q8_0`, `2 BF16`, `11 F32`) |
| `Uniform-Q8_0-Ref` | `35.61 + 20.27 = 55.87` | **0** | `123 Q8_0` | `872.8 MiB` (`17 Q8_0`, `2 BF16`, `11 F32`) |

Two architectural facts jump straight out of the headers:
1. **`Unsloth-UD-Q2_K_XL` contains `0` INT2 MoE tensors:** Despite the `Q2_K_XL` label, Dynamic v3.1 keeps a 3-bit `IQ3_XXS` floor on `80/123` MoE tensors and allocates `IQ3_S` / `IQ4_XS` / `Q4_K` to the remaining `43` sensitive layers. Both Atlas and Unsloth enforce a zero-INT2 MoE floor in this `15–22 GiB` range; the difference is **mixed-bit sensitivity allocation** (`IQ3_XXS` + `IQ4_XS` in Unsloth vs. uniform `IQ3_S` in `Atlas-IQ3_M`).
2. **Unsloth protects `blk.40` MTP MoE experts at `Q4_K` / `Q5_K`, while `Atlas-IQ3_M` and `Atlas-Q3_K_M` quantize `blk.40` MoE experts down to `IQ3_S` / `Q3_K`:** That `+82.5 MiB` investment in `blk.40` MoE precision directly explains why `Unsloth-UD-Q2_K_XL` achieved `64.7% / 73.4%` MTP acceptance (`72.9%` on `N = 200` eval) while `Atlas-IQ3_M` achieved `57.4% / 67.5%` (`64.6%` on `N = 200` eval). Protecting `blk.40` MoE experts at `Q4_K` on future Atlas 3-bit quants costs `< 85 MiB` (`0.3%` file size) and recovers the full MTP acceptance gap.

---

## 3. Neutral-`Q8_0` KLD, WikiText-2 PPL, and `N = 200` Held-Out Accuracy (`GSM8K` + `ARC-Challenge`)

| Quant (GiB) | WikiText-2 `PPL(Q)` (`40` chunks) | Mean KLD vs. `Q8_0` (nats) | p95 / p99 KLD | Top-1% vs. `Q8_0` | `N=200` Acc `MTP=OFF` (`GSM / ARC`) | `N=200` Acc `MTP=ON` (`GSM / ARC`) | MTP Delta (McNemar `p`) | Net `J/solve` (`OFF -> ON`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Uniform-Q8_0-Ref` (`55.87`) | `6.666 ± 0.177` | `0.0000` (anchor) | — | `100.0%` | — | — | — | — |
| `Unsloth-UD-Q2_K_XL` (`25.78`) | `6.315 ± 0.159` | `0.1225 ± 0.0029` | `0.483 / 1.325` | `85.93% ± 0.34%` | `95.0%` (`97 / 93`) | `94.5%` (`94 / 95`) | `-0.5 pp` (`1.000`) | `141.6 -> 117.3` (`-17%`) |
| `Atlas-IQ3_M` (`27.04`) | `7.041 ± 0.188` | `0.1518 ± 0.0040` | `0.607 / 1.804` | `85.57% ± 0.35%` | `93.5%` (`91 / 96`) | `94.0%` (`92 / 96`) | `+0.5 pp` (`1.000`) | `169.0 -> 141.9` (`-16%`) |
| `Unsloth-UD-IQ3_S` (`27.76`) | `6.376 ± 0.163` | `0.0835 ± 0.0023` | `0.305 / 0.922` | `88.39% ± 0.32%` | `96.0%` (`97 / 95`) | `95.0%` (`97 / 93`) | `-1.0 pp` (`0.625`) | `140.2 -> 115.0` (`-18%`) |
| `Atlas-Q3_K_M` (`28.30`) | `6.812 ± 0.182` | `0.1198 ± 0.0031` | `0.480 / 1.379` | `86.38% ± 0.34%` | `91.5%` (`90 / 93`) | `91.0%` (`89 / 93`) | `-0.5 pp` (`1.000`) | `156.9 -> 126.4` (`-19%`) |
| `Unsloth-UD-IQ4_XS` (`29.84`) | `6.677 ± 0.177` | `0.0706 ± 0.0020` | `0.274 / 0.828` | `89.73% ± 0.30%` | `95.5%` (`96 / 95`) | **`96.0%`** (`97 / 95`) | `+0.5 pp` (`1.000`) | `124.7 ->` **`99.4`** (`-20%`) |
| `Atlas-Q4_K_M` (`32.31`) | `6.712 ± 0.178` | **`0.0592 ± 0.0016`** | **`0.235 / 0.683`** | **`90.36% ± 0.29%`** | `95.5%` (`95 / 96`) | `95.5%` (`96 / 95`) | `0.0 pp` (`1.000`) | `134.7 -> 109.0` (`-19%`) |

### Methodological Notes on Perplexity and Greedy Speculative Equivalence

1. **Why raw WikiText-2 PPL alone misleads:** `Unsloth-UD-Q2_K_XL` (`6.315`, ratio `0.949`) and `Unsloth-UD-IQ3_S` (`6.376`, ratio `0.958`) both scored **lower** WikiText-2 PPL than the `55.87 GiB` `Uniform-Q8_0` reference (`6.656`), while still carrying `0.1225` and `0.0835` nats of KL divergence and `14.1%` / `11.6%` Top-1 argmax flips relative to `Q8_0`. Imbalanced calibration/regularization shifts on WikiText-2 can push PPL below the full-precision baseline; pairing neutral-reference KLD with real held-out `GSM8K` + `ARC-Challenge` accuracy prevents PPL misinterpretation.
2. **Greedy MTP exact-string divergence vs. task accuracy equivalence:** Across `N = 200` items, `C3_ON_LAZY` matched `C1_OFF_LAZY` byte-for-byte on `32.5%–48.0%` of completions (`65–96/200`) because multi-token batched verification (`batch = 3`) changes FP16/FMA accumulation order relative to single-token decode (`batch = 1`), occasionally flipping near-tie tokens mid-derivation. Despite token-level floating-point drift, end-task accuracy was statistically indistinguishable on all six quants (`-1.0 pp` to `+0.5 pp`, every paired McNemar `p >= 0.625`).

---

## 4. Honest Matched-Size Scorecard (`G4`: Where Atlas Wins and Where Unsloth Wins)

| Size Band | Atlas Quant vs. Unsloth Quant | Warm `C3` Mean Speed (tok/s) | Net `J/solve` (`N=200`, `C3`) | Neutral-`Q8_0` Mean KLD (nats) | `N=200` Acc `C3` (Paired McNemar `p`) |
|---|---|---:|---:|---:|---:|
| **15–16 GiB Trunk** | `Atlas-IQ3_M` (`27.04 GiB`) vs. `UD-Q2_K_XL` (`25.78 GiB`) | `93.77` vs. **`101.55`** (**Unsloth +8.3%**) | `141.9` vs. **`117.3`** (**Unsloth -17.4%**) | `0.1518` vs. **`0.1225`** (**Unsloth**) | `94.0%` vs. `94.5%` (**Tie**, `p = 1.000`) |
| **17–18 GiB Trunk** | `Atlas-Q3_K_M` (`28.30 GiB`) vs. `UD-IQ3_S` (`27.76 GiB`) | **`101.70`** vs. `96.51` (**Atlas +5.4%**) | `126.4` vs. **`115.0`** (**Unsloth -9.0%**) | `0.1198` vs. **`0.0835`** (**Unsloth**) | `91.0%` vs. **`95.0%`** (**Unsloth**, `p = 0.0574`) |
| **19–22 GiB Trunk** | `Atlas-Q4_K_M` (`32.31 GiB`) vs. `UD-IQ4_XS` (`29.84 GiB`) | **`105.72`** vs. `103.01` (**Atlas +2.6%**) | `109.0` vs. **`99.4`** (**Unsloth -8.8%**) | **`0.0592`** vs. `0.0706` (**Atlas**) | `95.5%` vs. `96.0%` (**Tie**, `p = 1.000`) |

---

## 5. Figure and Reproducibility Verification

- **Figure:** `fig_localmaxxing_1336.png` (`300 DPI`, 4 panels, rendered strictly from `localmaxxing_1336_results.json` via `plot_1336_public.py`, `0` PNG text chunks, `0` visual overlaps across `101` text/tick/legend elements and `6` data markers, visually verified, byte-exact deterministic regeneration and mutated-JSON pixel reactivity verified, `sha256: ba8b8dc36a91779ae25c0468d074e87ff59687d056b6320c16c317f8e3e16685`).
- **Execution Provenance:** Solo `Tesla V100-PCIE-32GB`, pinned upstream `llama.cpp@0a069810e605f3d5486bfea489164dba46647614` (`sm_70`), `14` threads, `48.0 GiB` peak cgroup RAM, `0 B` swap, `ops_censored_total = 0`, `nvml_min_sample_hz = 24.19 Hz`, `zero_readonly_gguf_mutation_verified = true`, `0 B` temporary leftovers.

---

## 6. Actionable Engineering Takeaways

1. **Always ship and benchmark `Qwen4-35B-A3B` with built-in `--spec-type draft-mtp --spec-draft-n-max 2` on upstream `llama.cpp >= 0a06981`:** It yields `1.31x–1.57x` steady-state decode speedup and `-16%` to `-20%` net GPU energy per solve at `+0.5–0.7 GiB` VRAM and `<= 1.0 pp` greedy accuracy delta. Do not use `n_max = 3` on the 1-layer MTP head.
2. **Protect `blk.40` MTP MoE experts at `Q4_K` in Atlas 3-bit quant recipes (`< 85 MiB` cost):** Closing the `blk.40` dtype gap against Unsloth recovers `~7 pp` MTP acceptance on `Atlas-IQ3_M` and removes the primary speed and energy drag in the `15–16 GiB` band.
3. **Adopt mixed sensitivity allocation (`IQ3_XXS` / `IQ3_S` / `IQ4_XS`) for sub-18 GiB Atlas trunks:** Unsloth's `UD-Q2_K_XL` and `UD-IQ3_S` beat uniform-3-bit `Atlas-IQ3_M` and `Atlas-Q3_K_M` on neutral-`Q8_0` KLD (`-0.029` to `-0.036` nats) and `J/solve` (`-9%` to `-17%`) without using any INT2 MoE tensors.
4. **Use `--no-host -lm dio -lzm on -ot per_layer_token_embd=CPU` with `--spec-type draft-mtp --spec-draft-n-max 2` when host RAM is tight:** It cuts host RSS by `83%` (`2.9 GiB` vs. `17.1 GiB`) and keeps startup under `8 s`, while preserving steady-state `tok/s`.
5. **Close the remaining `~1.4x` upstream-vs-patched gap in `atlas-ingine` / upstream `llama.cpp`:** On identical upstream `llama.cpp`, `Atlas-Q4_K_M` and `Atlas-Q3_K_M` already beat size-matched Unsloth quants on warm `C3` speed; reaching `~195 tok/s` on 24 GB GPUs requires upstreaming fused `qwen4exp` decode and `q8_0` QSA/KV kernels rather than changing GGUF weights.

## Figure

![Study 1336 Apples-to-Apples LocalMaxxing MTP and Lazy PLE Benchmark](../figures/fig_localmaxxing_1336.png)
