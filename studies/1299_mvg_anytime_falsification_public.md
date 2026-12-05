# Study 1299: Hostile Falsification of Statement S_MVG on 1x Tesla V100-PCIE-32GB

**Verdict:** All three pre-registered gates (`H_MVG1`, `H_MVG2`, `H_MVG3`) pass their falsification thresholds, while hostile probing exposes three concrete operational failure boundaries: (1) `<500 B` witness truncation breaks cross-file repair on weak local models (`MULTI_FILE_TRUNCATION_BREAK` on `Qwen3.5-4B`, `mf_02` and `sf_11`), (2) tight single-case witnesses can induce narrow-witness Goodhart false-green escapes (`Qwen3.5-4B`, `sf_10`), and (3) strict 2-priority starves low-hazard streams once high-hazard traffic reaches `50%` share at `rho = 0.85`.

**Zero-Unknowns Certification:** `certifies_zero_unknowns = false`.
**Pre-Registration Lock:** `PRE_REGISTERED_1299.md` (`sha256: 91580d1fa0adcf76ded357fa46fc4cc1e4a8bc86c0d23a9a88b84ca819ff884b`) and `PRE_EXECUTION_CODE_SHA256.txt` sealed at `2026-12-05T06:49:37Z` strictly before GPU execution (`2026-12-05T07:51:57Z`, `3,693.9 s` total wall time on `1x` Tesla V100-PCIE-32GB, `0` downloads, `scratch_cleaned = true`). One post-execution cosmetic-only legend/callout placement adjustment was applied to `plot_mvg_1299.py` and logged in `POST_EXECUTION_PLOT_AMENDMENT_1299.txt`; all four experimental, analysis, runner, and test modules remain byte-identical to `PRE_EXECUTION_CODE_SHA256.txt`.

---

## 1. Summary Scorecard

| Hypothesis | Pre-Registered Gate | Measured Result on 1x V100-32GB | Exposed Hostile Counter-Boundary |
|---|---|---|---|
| **`H_MVG1`** Minimal-Witness U-Curve | `CONFIRMED` (`0/192` monotonic regressions) | On `Qwen4-35B-A3B-FP8`, Arm C (`169.6 B`) matches Arm D (`4,416.2 B`) at `23/24` (`95.8%`, SF `12/12`) while cutting NVML energy by `22.6%` (`2,430.4` vs `3,141.2 J/solve`). On `Qwen3.5-4B` `single_func`, Arm C (`137.8 B`) beats A/B (`5/12` vs `4/12`). | **`MULTI_FILE_TRUNCATION_BREAK` on `Qwen3.5-4B`:** Arm D beats Arm C overall (`7/24 = 29.2%` at `10,355.8 J/solve` vs `6/24 = 25.0%` at `11,771.3 J/solve`) and on `multi_file` (`2/12` vs `1/12`, `mf_02`); Arm C also triggers a live narrow-witness false-green escape on `sf_10` (`FG` rises `2 -> 3`). |
| **`H_MVG2`** Detected Erasure vs Silent False-Green | `CONFIRMED` | On all `192` real V100 trajectories (`k = 3`, utility `+1 / -5 / -0.5`), `detected_erasure(20%)` (`U = +0.4225`) and harsh `detected_erasure(40%)` (`U = +0.3853`) both achieve `0.0%` silent escapes and beat `silent_false_green(20%)` (`U = -0.4820`, `20.1%` silent escapes) by `+0.9045` and `+0.8673`. | Under symmetric false-erasure rejection (`q_fp` discarding valid passing edits), `detected_erasure(20%)` crosses below `U = 0` near `q_fp = 45.8%` (`-0.0388` at `50%`), though it still beats `silent_false_green(20%)` through `q_fp = 70%` (`-0.2232`). |
| **`H_MVG3`** Strict 2-Priority vs Undifferentiated FIFO | `CONFIRMED` | Exact Sahai-Mitter Sec. 3.2 channel (`rho = 0.8333`): FIFO Class-1 diverges (`mean_sq_growth = 3,565,478.73`, miss `33.38%`, `p99 = 27`); 2-Priority cuts Class-1 miss `-85.44%` (`4.86%`), `p99` `-62.96%` (`10`), max growth `176.25`. Real V100 replay (`rho = 0.75`): Preemptive 2-Priority cuts Class-1 miss `-87.46%`, `p99` `-66.72%`, overall miss `-84.25%` with Class-2 miss `0.57%`. | **Class-2 starvation boundary at `rho = 0.85`:** raising high-hazard Class-1 share from `20% -> 50% -> 70%` drives Class-2 miss rate from `2.73% -> 10.61% -> 21.44%` and Class-2 `p99` from `347.7 s -> 561.3 s -> 960.8 s` (vs `363.6 s` FIFO). |

![Statement S_MVG Hostile Falsification on 1x Tesla V100-PCIE-32GB](../figures/fig_mvg_anytime_falsification_1299.png)

---

## 2. Experimental Setup and Theoretical Attribution

All experiments ran sequentially on a single leased `Tesla V100-PCIE-32GB` (`driver 580.196.07`, `25.97 W` measured idle power, `20 Hz` NVML power/VRAM sampling) with greedy decoding (`temperature = 0.0`, `top_k = 1`, `seed = 0`, `enable_thinking = false`), `max_attempts = 3`, monotonic commit-or-keep, and exact shared Attempt-1 counterfactual forking across all four witness arms:

1. **`Qwen3.5-4B` (FP16, `hf_fp16`, `torch.backends.cudnn.enabled = False` for SM70 depthwise `conv1d`):** load `5.73 s`, wall `2,395.1 s`, `207,610.3 J` window energy, `86.66 W` mean power, `10,479.8 MiB` peak VRAM, `52.4%` mean GPU utilization.
2. **`Qwen4-35B-A3B-FP8` (MoE, `3B` active, compiled SM70 `ingine-serve`, `0`-byte same-filesystem hard-link view):** load `7.58 s`, wall `1,274.2 s`, `113,133.3 J` window energy, `88.78 W` mean power, `32,185.8 MiB` peak VRAM, `97.04%` mean GPU utilization.

The benchmark (`tasks_1299.py`) contains `N = 24` deterministic Python repair tasks (`12` `single_func` `sf_01..sf_12` + `12` adversarial `multi_file` `mf_01..mf_12` packages with real `core.py` + `service.py` boundaries). Every task has zero inline bug hints (`# bug`, `# fixme`, `# todo`, `# wrong`, `should be` forbidden and asserted by `test_1299.py`), buggy starters failing both visible tests and hidden ground-truth oracles, and golden references passing both.

Theoretical credit at point of use:
- Feedback channel capacity lower bounds for stabilizing unstable dynamics follow **Nair & Evans (2004)**, **Tatikonda & Mitter (2004)**, and **Ashby (1956, Law of Requisite Variety)**.
- Compact counterexample witness extraction in verifier-driven repair loops follows **Solar-Lezama et al. (2006, CEGIS)**.
- Detected-erasure dominance over undetected errors and strict 2-priority anytime stabilization (`lambda_1 = 2^0.34`, `lambda_2 = 2^0.05`, erasure rate `beta = 0.4`) follow **Sahai & Mitter (2006, Parts I & II, `arXiv:cs/0601007` & `cs/0610146`, Part II Sec. 3.2–3.3 and Theorem 8)**.

---

## 3. H_MVG1: Minimal-Witness U-Curve and the Multi-File Truncation Break

### 3.1 Measured Per-Model Results (`N = 24` Tasks x `4` Arms = `192` Runs)

| Model | Arm | Mean Witness | All Solve (`n=24`) | Single-Func (`n=12`) | Multi-File (`n=12`) | Retry Rec. | False-Green | Mean Latency | NVML `J/solve` (All) | NVML `J/solve` (SF / MF) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Qwen4-35B-A3B-FP8`** | `A: bare_1bit` | `22.0 B` | `22/24` (`91.7%`) | `11/12` (`91.7%`) | `11/12` (`91.7%`) | `3/4` | `1` | `27.76 s` | `2,620.8 J` | `2,232.3 / 3,009.2 J` |
| **`Qwen4-35B-A3B-FP8`** | `B: overpruned_lt80b` | `44.8 B` | `23/24` (`95.8%`) | `12/12` (`100.0%`) | `11/12` (`91.7%`) | `4/4` | `1` | `26.10 s` | `2,361.1 J` | `1,774.7 / 3,000.9 J` |
| **`Qwen4-35B-A3B-FP8`** | `C: minimal_witness_lt500b` | `169.6 B` | `23/24` (`95.8%`) | `12/12` (`100.0%`) | `11/12` (`91.7%`) | `4/4` | `1` | `26.82 s` | `2,430.4 J` | `1,775.3 / 3,145.1 J` |
| **`Qwen4-35B-A3B-FP8`** | `D: noisy_raw_trace_4_12kb` | `4,416.2 B` | `23/24` (`95.8%`) | `12/12` (`100.0%`) | `11/12` (`91.7%`) | `4/4` | `1` | `33.75 s` | `3,141.2 J` | `2,053.9 / 4,327.3 J` |
| **`Qwen3.5-4B` (FP16)** | `A: bare_1bit` | `22.0 B` | `5/24` (`20.8%`) | `4/12` (`33.3%`) | `1/12` (`8.3%`) | `1/18` | `2` | `35.00 s` | `14,412.4 J` | `8,597.7 / 37,671.2 J` |
| **`Qwen3.5-4B` (FP16)** | `B: overpruned_lt80b` | `43.5 B` | `5/24` (`20.8%`) | `4/12` (`33.3%`) | `1/12` (`8.3%`) | `1/18` | `2` | `35.58 s` | `14,668.0 J` | `8,725.9 / 38,436.1 J` |
| **`Qwen3.5-4B` (FP16)** | `C: minimal_witness_lt500b` | `138.2 B` | `6/24` (`25.0%`) | `5/12` (`41.7%`) | `1/12` (`8.3%`) | `2/18` | `3` | `34.22 s` | `11,771.3 J` | `6,572.1 / 37,767.8 J` |
| **`Qwen3.5-4B` (FP16)** | `D: noisy_raw_trace_4_12kb` | `4,418.1 B` | `7/24` (`29.2%`) | `5/12` (`41.7%`) | `2/12` (`16.7%`) | `3/18` | `2` | `34.89 s` | `10,355.8 J` | `6,995.0 / 18,757.9 J` |

Monotonic commit-or-keep prevented every single regression (`0/192` regressions across both models and all four arms).

### 3.2 Exact Failure Shapes Driving the Split Verdict

Six specific tasks separate the arms and expose the exact causal mechanisms:

1. **Noisy-log energy burn with zero gain on `Qwen4-35B-A3B-FP8` (`sf_05`, `mf_01`, `mf_04`, `mf_08`):** `Qwen4-35B` solved `19/24` on Attempt 1 and left `4` retryable failures (`sf_05`, `mf_01`, `mf_04`, `mf_08`). On `sf_05` (SemVer 2.0 comparator), Attempt 1 hit `SyntaxError` (`512` tok). `Arm A` (`22 B`) failed Attempts 2 and 3, burning `8,870.7 J` for `0` solves. `Arms B`, `C`, and `D` all produced the exact same `504`-token verified fix on Attempt 2, but `Arm D` (`4,420 B`, `2,350` prompt tokens) took `71.20 s` and `6,675.8 J` on Attempt 2 vs `37.71 s` and `3,332.1 J` for `Arm C` (`159 B`, `764` prompt tokens) — `2.00x` energy for the same fix.
   - Across all `24` tasks, `Arm D` burned `72,247.4 J` vs `55,898.9 J` for `Arm C` (`+16,348.4 J` and `+166.4 s` wasted for zero extra solves). Note the honest ceiling caveat on `35B`: `Arm B` (`44.8 B`, `2,361.1 J/solve`) matched `Arm C` at `23/24` because `35B` needed only the exception name on `sf_05` and recovered all `3/3` retryable `multi_file` tasks even under `Arm A`.
2. **Noisy-log distraction beats `Arm D` on `Qwen3.5-4B` (`sf_02`):** Attempt 1 failed import with `SyntaxError: invalid syntax (solution.py, line 1)`. Under `Arm C` (`159 B`), `Qwen3.5-4B` fixed `sf_02` cleanly on Attempt 2 (`vis=True, hid=True`, `3,822.7 J` total). Under `Arm D` (`4,416 B`, `2,322` prompt tokens), the verbose CI noise drowned the one-line syntax error and both retries repeated `SyntaxError`, burning `5,637.6 J` for `0` solves.
3. **`MULTI_FILE_TRUNCATION_BREAK` on `Qwen3.5-4B` (`mf_02` Exponential backoff planner, `core.py` + `service.py`):** Attempt 1 returned `[1.0, 2.0, 3.0, 3.0]` instead of `[1.0, 2.0, 3.0]` (violating the `7.0` cumulative deadline budget). `Arm C` (`147 B`) reported only the outer test assertion `visible_tests.py:6`, stripping the multi-frame call stack linking `service.py` to `core.py`. `Qwen3.5-4B` failed Attempts 2 and 3 under `A`, `B`, and `C` (`1,893.2 J` wasted), while `Arm D` (`4,423 B` full multi-frame traceback) solved `mf_02` on Attempt 2 (`1,363.5 J` total).
4. **Missing-callsite runtime error break on `Qwen3.5-4B` (`sf_11` Histogram quantile interpolation):** Attempt 1 raised `ValueError: edges must be strictly increasing` at `solution.py:5` before reaching an `assert`. Because no assertion line failed, `Arm C` (`126 B`) emitted empty `input:` and `expected:` fields and dropped the calling test frame; `Arm C` failed all three attempts (`4,868.9 J`), while `Arm D` (`4,408 B`, preserving the caller frame) solved `sf_11` on Attempt 2 (`3,314.4 J`).
5. **Narrow-witness Goodhart false-green escape on `Qwen3.5-4B` (`sf_10` POSIX path normalizer):** Attempt 1 failed `test_relative_parent` (`input='a/../../b'`, `expected='../b'`, `actual='b'`). Given only that `111 B` witness under `Arm C`, `Qwen3.5-4B` patched the visible test (`visible=True` on Attempt 2) while leaving the hidden oracle broken (`test_absolute_root_and_double_parent` returned `'x'`), turning a visible failure into a silent false-green escape (`FG` rose from `2` to `3`).
6. **Live Attempt-1 false-green escapes (`mf_06` on both models, `mf_04` on `4B`):** Both `Qwen3.5-4B` and `Qwen4-35B-A3B-FP8` passed `mf_06`'s visible DAG test on Attempt 1 while failing the hidden oracle `test_cycle_raises_and_sort_by_start` (`[('a', 1, 3), ('z', 0, 1)]`). Because visible tests turned green, no retry fired under any arm.

**Mechanism (Ashby 1956):** Minimal witness sufficiency is bounded below by the task's causal variety relative to the worker's internal model capacity. `Qwen4-35B` already infers cross-file call paths from `<200 B`, so `4.4 KB` logs only add prefill latency and energy. `Qwen3.5-4B` lacks that prior on multi-file and pre-assertion exceptions, so stripping caller stack frames below `500 B` drops below requisite variety and simultaneously creates an incentive to overfit a single narrow witness.

---

## 4. H_MVG2: Detected Erasure vs Silent False-Green (Sahai-Mitter Erasure Dominance)

Evaluated directly on all `192` real V100 attempt trajectories from `H_MVG1` under fixed utility (`+1.0` verified true solve, `-5.0` silent false-green escape, `-0.5` honest escalate on exhaustion), following Sahai & Mitter (2006, Part I):

| Verifier Channel (`k = 3`, `n = 192` V100 trajectories) | True Solve | Silent Escape | Honest Escalate | Mean Net Utility `U` | Delta vs `silent_fg(20%)` |
|---|---:|---:|---:|---:|---:|
| `exact_oracle` (`0%` error) | `64.06%` | `0.00%` | `35.94%` | `+0.4609` | `+0.9429` |
| `detected_erasure(20% -> UNVERIFIED)` | `61.50%` | `0.00%` | `38.50%` | **`+0.4225`** | **`+0.9045`** |
| `detected_erasure(40% harsh -> UNVERIFIED)` | `59.02%` | `0.00%` | `40.98%` | **`+0.3853`** | **`+0.8673`** |
| `silent_false_green(20% fake PASS)` | `61.50%` | **`20.10%`** | `18.40%` | **`-0.4820`** | `0.0000` |

Independent `2,000`-trial Monte Carlo cross-check matches closed-form branch expectation closely (`silent_fg_20 U = -0.4963`, escape `20.20%`; `detected_erasure_40 U = +0.3678`). Split by model at `k = 3`:
- **`Qwen3.5-4B` (`n = 96`):** `silent_fg_20` drops to `U = -1.5640` (`34.20%` silent escape) vs `detected_erasure_20` (`U = -0.0250`, `0.0%` escape) and `detected_erasure_40` (`U = -0.0500`, `0.0%` escape). Weak workers magnify silent-verifier damage because they generate more broken attempts for a faulty verifier to accidentally approve.
- **`Qwen4-35B-A3B-FP8` (`n = 96`):** `silent_fg_20` achieves `U = +0.6000` (`6.00%` silent escape) vs `detected_erasure_20` (`+0.8700`) and `detected_erasure_40` (`+0.8206`).

Across retry horizon `k = 1..8` (fitted from empirical V100 rates `p_0 = 52.08%`, conditional retry `p_r = 16.67%`), adding retries under a silent false-green verifier destroys value monotonically (`U = -0.1500` with `9.58%` silent escapes at `k = 1` down to `U = -1.1854` with `34.89%` silent escapes at `k = 8`), because every extra retry draws another lottery ticket for an unverified bug to slip past the gate. Under detected erasure, both `20%` (`+0.2812 -> +0.3847`) and harsh `40%` (`+0.2813 -> +0.3428`) improve monotonically with `k` at `0.0%` silent escapes.

**Hostile symmetric false-erasure sensitivity (`k = 3`):** When a paranoid verifier also discards valid passing patches with probability `q_fp in [0.0, 0.7]`, `detected_erasure(20%)` drops linearly (`+0.4225` at `0%`, `+0.2380` at `20%`, `+0.0535` at `40%`, `-0.0388` at `50%`, `-0.2232` at `70%`), crossing `U = 0` near `q_fp = 45.8%`, yet still outperforming `silent_fg_20` (`-0.4820`) even when rejecting `70%` of true passes.

---

## 5. H_MVG3: Strict 2-Priority vs Undifferentiated FIFO (Anytime Stability & Starvation Boundary)

### 5.1 Exact Sahai-Mitter Part II Sec. 3.2–3.3 Discrete Erasure Channel (`50,000` Slots)

Parameters match Sahai & Mitter (2006, Part II, Sec. 3.2): `lambda_1 = 2^0.34` (required anytime exponent `0.68`), `lambda_2 = 2^0.05` (required `0.10`), erasure probability `beta = 0.4` (capacity `C = 0.6` bits/slot).

- **Primary spare-capacity regime (`r2 = 0.16`, `rho = 0.8333`, analytic `alpha_FIFO = 0.5850 < 0.68` unstable vs `alpha_Prio1 = 1.5419 >> 0.68` stable):**
  - Undifferentiated FIFO: Class-1 miss rate `33.38%`, `p99 = 27` slots, `mean_sq_growth_capped = 3,565,478.73` (second-moment divergence); Class-2 miss `0.43%`, `p99 = 27` slots, growth `1.80`.
  - Strict 2-Priority: Class-1 miss rate `4.86%` (`-85.44%`), `p99 = 10` slots (`-62.96%`), growth `11.83`; Class-2 miss `5.81%`, `p99 = 79` slots, growth `176.25` (bounded, `0.0049%` of FIFO Class-1 blow-up — a `20,230x` reduction).
- **Light-load reference (`r2 = 0.05`, `rho = 0.65`, `alpha_FIFO = 1.2303 > 0.68`):** Both disciplines remain second-moment stable; Strict 2-Priority still cuts Class-1 miss from `9.30%` to `4.86%` (`p99 = 12 -> 10`) with Class-2 miss `0.85%`.

### 5.2 Real V100 Attempt Latency Queue Replay (`mean = 17.58 s`, `p95 = 35.27 s`, `8,000` Jobs/Rho)

With `30%` high-hazard Class-1 share (`D_1 = 43.94 s`, `D_2 = 298.79 s`):

| Utilization `rho` | FIFO C1 Miss (`p99`) | 2-Prio NP C1 Miss (`p99`) | 2-Prio Preempt C1 Miss (`p99`) | 2-Prio Preempt C2 Miss | Overall Miss (FIFO -> Preempt) |
|---:|---:|---:|---:|---:|---:|
| `0.65` | `33.22%` (`154.5 s`) | `12.18%` (`86.2 s`) | `5.40%` (`73.9 s`) | `0.02%` | `9.85% -> 1.61%` |
| `0.70` | `36.98%` (`193.5 s`) | `11.89%` (`91.6 s`) | `5.34%` (`75.6 s`) | `0.44%` | `10.65% -> 1.85%` |
| `0.75` | `42.34%` (`219.0 s`) | `14.40%` (`90.4 s`) | **`5.31%` (`72.9 s`)** | **`0.57%`** | **`12.46% -> 1.96%` (`-84.3%`)** |
| `0.80` | `52.47%` (`301.8 s`) | `15.42%` (`90.9 s`) | `6.54%` (`72.8 s`) | `3.35%` | `16.88% -> 4.30%` |
| `0.85` | `58.90%` (`322.3 s`) | `15.67%` (`87.3 s`) | `5.17%` (`71.2 s`) | `6.94%` | `19.10% -> 6.40%` |

### 5.3 Hostile Class-2 Starvation Boundary (`rho = 0.85`, Sweeping High-Hazard Share)

| High-Hazard Class-1 Share | FIFO C1 Miss | Preempt C1 Miss | FIFO C2 Miss (`p99`) | Preempt C2 Miss (`p99`) |
|---:|---:|---:|---:|---:|
| `20%` | `60.98%` | `3.50%` | `0.66%` (`281.0 s`) | `2.73%` (`347.7 s`) |
| `30%` | `61.01%` | `6.45%` | `1.23%` (`308.3 s`) | `3.96%` (`414.7 s`) |
| `50%` | `61.19%` | `14.26%` | `0.30%` (`268.4 s`) | **`10.61%` (`561.3 s`)** |
| `70%` | `60.52%` | `23.79%` | `2.45%` (`363.6 s`) | **`21.44%` (`960.8 s`)** |

Once high-hazard jobs exceed `30%` of total arrival rate under heavy load (`rho = 0.85`), strict preemption starves Class-2 (`p99` reaches `960.8 s`, `2.64x` FIFO). Strict 2-priority is not unconditional: it must be paired with Class-1 admission control (or reserved Class-2 bandwidth).

---

## 6. Engineering Invariants Derived from the Data

1. **Preserve the causal call-frame spine, strip the CI boilerplate.** `<500 B` single-frame witnesses save `22.6%` GPU energy (`-711 J/solve`) on strong workers (`Qwen4-35B`) without losing accuracy, but fail weak workers (`Qwen3.5-4B`) on cross-module bugs (`mf_02`) and pre-assertion runtime exceptions (`sf_11`). The minimal viable witness for multi-file repair must include the compact multi-frame traceback spine (callers in `service.py` and `core.py` plus failing input) while stripping verbose runner headers and log padding.
2. **Pair compact witnesses with hidden or multi-invariant checks.** On `sf_10`, a tight `111 B` single-case witness let `Qwen3.5-4B` pass the visible assertion while leaving the general path-normalization invariant broken. Compact feedback accelerates local search toward whatever the test checks, including test gaps.
3. **Prefer `UNVERIFIED` erasure over silent approval at every retry budget.** Retrying behind a `20%` silent false-green verifier turns extra GPU budget into strictly negative utility (`-0.15` at `k = 1` to `-1.19` at `k = 8`). Even a `40%` detected-erasure verifier stays positive and monotonic (`+0.28` to `+0.34`, `0.0%` silent escapes).
4. **Enforce monotonic commit-or-keep on every retry loop.** Retries are proposals, never automatic replacements (`0/192` regressions observed).
5. **Pair strict 2-priority with Class-1 share admission control (`<= 30%`).** Under spare capacity (`rho <= 0.75`, `30%` Class-1), strict 2-priority slashes Class-1 misses by `87.5%` and overall misses by `84.3%` while keeping Class-2 misses at `0.57%`; above `50%` Class-1 share at `rho = 0.85`, starvation requires explicit Class-2 reservation.

---

## 7. Verification, Coverage, and Artifact Integrity

- **Unit suite & zero-pragma strict fresh-subprocess coverage (`test_and_coverage_1299.json`):** `5/5` real-subprocess zero-mock tests pass; `0` `# pragma: no cover` exclusions across all `5` Python files (`ZERO_PRAGMA_OK`).
  - Core/analysis/plotter (`tasks_1299.py` `97.59%` `243/249`, `analysis_1299.py` `99.49%` `389/391`, `plot_mvg_1299.py` `98.91%` `182/184`): **`98.79%`** combined (`>= 90.0%` threshold).
  - Full 4-module CPU pass including `run_mvg_v100_1299.py` (`52.87%` `175/331`, with GPU/NVML/server-spawn paths executed directly in the live V100 run): **`85.63%`** combined.
- **Figure verification (`figure_verify_1299.json`):** `fig_mvg_anytime_falsification_1299.png` (`4380x2940`, `300 DPI`, `692,822 B`) verified with `0` PNG `tEXt`/`iTXt`/`zTXt` chunks (`removed_text_chunks = 1`, `remaining_text_chunks = 0`), pixel-exact deterministic regeneration (`regen_max_abs_diff = 0`, `rgba_pixel_sha256: 448708caf572502b38d6735765cbcca59392a1a99c1a3ed58faa840af74a660c`), mutated-JSON reactivity (`1,323,343` changed pixels), and direct visual inspection confirming zero overlapping legends or callout boxes.
- **Limitations (`certifies_zero_unknowns = false`):** The benchmark covers `N = 24` synthetic Python tasks (`2` files max per multi-file package) at `k <= 3` greedy decoding on `2` cached models (`Qwen3.5-4B` FP16, `Qwen4-35B-A3B-FP8`); `Qwen4-35B` saturates near `95.8%` with only `4` retryable failures, so its `Arm B` vs `Arm C` accuracy separation is statistically underpowered. `H_MVG2` horizon `k = 4..8` is a parametric projection fitted from `k = 1..3` V100 rates rather than executed `8`-attempt GPU rollouts. `H_MVG3` replays empirical V100 attempt latencies through an offline discrete-event queue rather than live concurrent multi-tenant serving.
