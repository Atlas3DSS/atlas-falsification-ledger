# Study 1310: Two-Sided Anytime Loop and Cleave Curve on Live V100 vs Real Trajectories

## Executive Summary and Pre-Registered Binary Verdicts

This report evaluates four pre-registered falsification hypotheses (`prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`) comparing controlled live GPU benchmarks (`SYNTHETIC_CONTROLLED_V100`) against read-only SHA-256-pinned production trajectories (`AUDITED_REAL_TRAJECTORY_ANCHOR`: Study 1275, Study 1299, Study 1267C). All live runs executed on a single `Tesla V100-PCIE-32GB` (driver `580.196.07`, seed `13102026`, greedy `T = 0.0`, `enable_thinking = false`, 20 Hz NVML trapezoidal Joule integration, total wall `2025.6 s`, zero new model downloads, zero disk weight writes).

| Hypothesis | Provenance Scope | Binary Verdict | Primary Measured Anchor |
|---|---|---|---|
| `F_LOOP_OPT1` | `SYNTHETIC_CONTROLLED_V100` | **FALSIFIED** | Soluble gain `+1.25 pp`, `L*_acc = 2`, entropy-gated `2.904` vs uniform-fixed `1.715` vs uniform-verifier `1.839` solves/kJ, `AUROC = 0.5104` |
| `F_LOOP_OPT2` | `SYNTHETIC_CONTROLLED_V100` | **FALSIFIED** | Verifier minus closed-loop at `L = 8`: `3.75 pp` (McNemar `p = 0.250000`), DPI-impossible `L = 8` acc `0.00%`, flips `3`, SNARK-Kill regressions `0` |
| `F_LOOP_OPT3` | `SYNTHETIC_CONTROLLED_V100` | **FALSIFIED** | OOD drop `d = 0 -> 4` at `c = 0%`: `50.00 pp`, cleave drop `0% -> 75%`: `10.00 pp`, `AUROC = 0.9573`, cliff SFG cut `100.00%`, `c = 0%` SFG `0.83%` |
| `F_SYNTH_VS_REAL` | `SYNTHETIC_CONTROLLED_V100` vs `AUDITED_REAL_TRAJECTORY_ANCHOR` | **CONFIRMED** | Transfer `T1=true`, `T2=true` (`L*_marg` synth `2` vs real `2`), `T3=true`; `3/3` real discrepancies exposed |

## 1. Rising Optimum `I_up(L)` and Entropy-Gated Selective Looping (`SYNTHETIC_CONTROLLED_V100`)

Each live model evaluated `52` deterministic state-tracking tasks (16 easy depth-1, 24 hard depth-4..6, 12 missing-fact DPI-impossible) across loop budgets `L in [1, 2, 3, 4, 6, 8]`. Pre-registered fixed entropy thresholds were `tau_low = 0.15 bits` and `tau_high = 2.0 bits` with zero verifier peeking prior to gating.

| Model (`SYNTHETIC_CONTROLLED_V100`) | Soluble `L=1` Acc | Soluble `L=8` Verifier Acc | Gain (`pp`) | `L*_acc` | `L*_up` (Energy) | `L*_marg` | `AUROC(H_1 -> err)` | EG vs U-Fixed vs U-Ver (`solves/kJ` at `L*_acc`) | EG Retention |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-0.8B | 35.00% | 35.00% | +0.00 | 1 | 1 | 1 | 0.8477 | 5.967 vs 5.967 vs 5.967 | 100.00% |
| Qwen3.5-4B | 30.00% | 32.50% | +2.50 | 2 | 2 | 2 | 0.1604 | 2.077 vs 1.183 vs 1.261 | 92.31% |
| Pooled (Qwen3.5-4B + 0.8B) | 32.50% | 33.75% | +1.25 | 2 | 2 | 2 | 0.5104 | 2.904 vs 1.715 vs 1.839 | 96.30% |

### Pooled Loop Budget Trajectory Across `L in {1, 2, 3, 4, 6, 8}` (`SYNTHETIC_CONTROLLED_V100`)

| `L` | Soluble Verifier Acc | Soluble Closed-Loop Acc | DPI-Impossible Closed Acc | Uniform-Fixed (`solves/kJ`) | Uniform-Verifier (`solves/kJ`) | Entropy-Gated (`solves/kJ`) | Entropy-Gated Solves |
|---|---|---|---|---|---|---|---|
| 1 | 32.50% | 32.50% | 0.00% | 3.334 | 3.334 | 3.334 | 26/104 |
| 2 | 33.75% | 33.75% | 0.00% | 1.715 | 1.839 | 2.904 | 26/104 |
| 3 | 33.75% | 33.75% | 0.00% | 1.138 | 1.257 | 2.571 | 26/104 |
| 4 | 33.75% | 31.25% | 0.00% | 0.790 | 0.954 | 2.306 | 26/104 |
| 6 | 33.75% | 32.50% | 0.00% | 0.546 | 0.643 | 1.912 | 26/104 |
| 8 | 33.75% | 30.00% | 0.00% | 0.377 | 0.485 | 1.633 | 26/104 |

## 2. Closed-Loop Decay `I_down(L_stale)`, DPI Wall, and SNARK-Kill Rollback (`SYNTHETIC_CONTROLLED_V100`)

| Model (`SYNTHETIC_CONTROLLED_V100`) | Closed Peak `L*_cl` (Acc) | Delta Past Peak (`pp`) | Decay Slope (`/step`) | Empirical Half-Life | Right-to-Wrong Flips (`any` / `L=8`) | DPI-Impossible `L=1 -> L=8` | Verifier Minus Closed `L=8` (`pp`, McNemar `p`) | SNARK-Kill Regressions |
|---|---|---|---|---|---|---|---|---|
| Qwen3.5-0.8B | `L=1` (35.00%) | 0.00 | 0.0000 | none (no decay) | 0 / 0 (of 14) | 0.00% -> 0.00% | 0.00 (`p=1.000000`) | 0 |
| Qwen3.5-4B | `L=2` (32.50%) | -7.50 | -0.0071 | 15.85 steps | 3 / 2 (of 12) | 0.00% -> 0.00% | 7.50 (`p=0.250000`) | 0 |
| Pooled (Qwen3.5-4B + 0.8B) | `L=2` (33.75%) | -3.75 | -0.0036 | 35.31 steps | 3 / 2 (of 26) | 0.00% -> 0.00% | 3.75 (`p=0.250000`) | 0 |

## 3. In-Memory Capacity Cleaving by OOD Cliff `I_down(d_OOD)` and Detected Erasure (`SYNTHETIC_CONTROLLED_V100`)

Text-decoder SwiGLU MLP projections (`gate_proj`, `up_proj`, `down_proj`) were sliced monotonically in GPU RAM (`0%`, `25%`, `50%`, `75%`, preserving exact multiples of 128 channels and zero disk writes) across `60` deterministic tasks per cleave level (`12` per `d_OOD in 0..4`). Detected Erasure triggered when `parse_ok == false` or `H_ans >= 1.0 bits` or `margin < 0.35`.

| Model (`SYNTHETIC_CONTROLLED_V100`) | Cleave | Active MLP Dim | Raw Acc | Mean `H_ans` (bits) | Erasure Rate | Silent FG Rate | Total `kJ` | `solves/kJ` |
|---|---|---|---|---|---|---|---|---|
| Qwen3.5-0.8B | 0% | 3584 | 0.00% | 2.855 | 98.33% | 1.67% | 0.9785 | 0.000 |
| Qwen3.5-0.8B | 25% | 2688 | 0.00% | 0.321 | 100.00% | 0.00% | 2.6183 | 0.000 |
| Qwen3.5-0.8B | 50% | 1792 | 0.00% | 1.746 | 100.00% | 0.00% | 2.5650 | 0.000 |
| Qwen3.5-0.8B | 75% | 896 | 0.00% | 0.461 | 100.00% | 0.00% | 2.5343 | 0.000 |
| Qwen3.5-4B | 0% | 9216 | 20.00% | 2.501 | 80.00% | 0.00% | 2.6715 | 4.492 |
| Qwen3.5-4B | 25% | 6912 | 0.00% | 2.923 | 100.00% | 0.00% | 3.2808 | 0.000 |
| Qwen3.5-4B | 50% | 4608 | 0.00% | 0.743 | 100.00% | 0.00% | 6.0952 | 0.000 |
| Qwen3.5-4B | 75% | 2304 | 0.00% | 3.501 | 100.00% | 0.00% | 5.6159 | 0.000 |

### Pooled OOD Distance Ladder at `c = 0%` vs `c = 50%` (`SYNTHETIC_CONTROLLED_V100`)

| `d_OOD` | `c=0%` Raw Acc | `c=0%` Mean `H_ans` (bits) | `c=0%` Erasure Rate | `c=0%` Silent FG Rate | `c=50%` Raw Acc | `c=50%` Silent FG Rate |
|---|---|---|---|---|---|---|
| 0 | 50.00% | 0.937 | 45.83% | 4.17% | 0.00% | 0.00% |
| 1 | 0.00% | 3.273 | 100.00% | 0.00% | 0.00% | 0.00% |
| 2 | 0.00% | 3.221 | 100.00% | 0.00% | 0.00% | 0.00% |
| 3 | 0.00% | 3.276 | 100.00% | 0.00% | 0.00% | 0.00% |
| 4 | 0.00% | 2.685 | 100.00% | 0.00% | 0.00% | 0.00% |

Pooled `c = 0%` Spearman rank correlation `rho(d_OOD, H_ans) = 0.3000`, pooled `AUROC(H_ans -> error) = 0.9573`, in-domain (`d = 0, c = 0%`) solve retention `100.00%`, and cliff-regime relative Silent FG reduction `100.00%`.

## 4. Synthetic-to-Real Structural Transfer vs Discrepancy Audit (`SYNTHETIC_CONTROLLED_V100` vs `AUDITED_REAL_TRAJECTORY_ANCHOR`)

Loop indexing is aligned uniformly as total passes `L = 1 + k_retries` so Study 1275 `k = 0..5` maps directly to `L = 1..6`. Every synthetic metric is paired beside its SHA-256-pinned real anchor.

| Dimension | Study 1310 (`SYNTHETIC_CONTROLLED_V100`) | Real Audited Anchor (`AUDITED_REAL_TRAJECTORY_ANCHOR`) | Structural Classification |
|---|---|---|---|
| Verifier vs Closed-Loop Sign (`T1`) | Verifier minus closed `L = 8`: `3.75 pp` (`3` closed flips) | Study 1275 (`n = 200`): VL-Exec `k = 5` `+13.00 pp` vs B4 `k = 3` `+2.50 pp` (`10` false flips, public `-4.50 pp` `k = 1 -> 3`) | TRANSFER_MATCH |
| Rising Peak Marginal Step `L*_marg` (`T2`) | Pooled `L*_marg = 2` | Study 1275 VL-Exec `L*_marg = 2` (`k = 1`, `+8.00 pp`) | TRANSFER_MATCH |
| Monotonic Zero Regressions (`T3`) | `0` regressions | Study 1275 `0`, Study 1299 `0`, Study 1267C `0` | TRANSFER_MATCH |
| Goodhart Hidden-Test Overfitting (`D1`) | `0.00%` (exact deterministic oracle) | Study 1275: `25.00%` public-pass-to-hidden-fail (`43.48%` of public rescues overfit hidden tests) | REAL_WORLD_DISCREPANCY |
| Witness Truncation Break (`D2`) | `false` (concise `<200 B` step witness) | Study 1299 (`n = 192`): `MULTI_FILE_TRUNCATION_BREAK` on `qwen3_5_4b` (`noisy_raw_trace_4_12kb` beats `<500 B` witness) | REAL_WORLD_DISCREPANCY |
| Thin-Test Silent Escape (`D3`) | `0.00%` once verified | Study 1267C (`n = 60`): `20.00%` to `23.33%` silent false-green escape rate across models | REAL_WORLD_DISCREPANCY |

## 5. Scope Limitations and Hardware Accounting

Controlled synthetic tasks isolate exact step-level mutual information, logit entropy calibration, and in-memory SwiGLU MLP capacity cleaving under clean deterministic oracles. As exposed by `D1` through `D3`, synthetic exact-oracle curves strictly upper-bound production software reliability because real workloads introduce partial-test Goodhart overfitting, cross-file witness truncation, and thin-test silent escapes. All real anchors were read strictly read-only and SHA-256 verified against `DATA_PROVENANCE_1310.json`.
