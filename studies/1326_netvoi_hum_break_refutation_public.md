# Study 1326: Hostile Refutation of NetVoI = dU - C_attn and Scalar Hum-Break Tension T(d) = ||grad Phi(x)||, Plus Surviving Fallout

- **Verdict:** **`5/6` Naive Equation Claims REFUTED (`A`, `B`, `C`, `D`, `F`), `1/6` PARTIAL (`E`)** under pre-registered `ASSUME_FALSE` binary gates (`prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`).
- **Execution Provenance:** Pure CPU on a 16-thread CPU worker (`0 GPU`, `16 threads`, `16 GiB RAM`, `CUDA_VISIBLE_DEVICES=""`, PyTorch `2.14.1+cu126`, peak RAM `464.4 MiB`, `27m 45.9s` CPU time, `0 B` scratch leftovers). Dual byte-exact JSON replay verified (`pass1_wall_s = 64.508 s`, `pass2_wall_s = 63.279 s`, `pass1_sha256 == pass2_sha256 = c91d42e84bfd7d36f3e4c542b0c6d8c497a29b7382c16f29426909db66f0349e`).
- **Pre-Execution Integrity:** `PRE_REGISTERED_1326.md` and `PRE_EXECUTION_CODE_SHA256.txt` (`8/8` Python and Lean files) locked at `2026-12-05T19:31:46Z` before live CPU execution (`0` post-lock edits).
- **Lean 4.36.0 Formal Proofs:** `lean4/NetVoIHumBreak.lean` (`142` lines, zero Mathlib, zero `Classical.choice`, zero `Quot.sound`, zero `sorryAx`, `lake build` + `leanchecker` PASS, `#print axioms` `[propext]`-only / axiom-free across all 5 theorems `N1`, `N2a`, `N2b`, `N3`, `N4`).

---

## 1. Headline Verdict and Surviving Fallout Matrix

| Kill-Shot | Naive Claim Attacked | Gate Status | Exact Empirical Break Measured | Exact Surviving Fallout |
|---|---|---|---|---|
| **A** | Single-step `NetVoI(a) = dU(a) - C_attn(a)` | **REFUTED** | Greedy gets `0` (`100.0%` regret up to `M = 1000`) on depth-2 supermodular prerequisites; `2`-step Bellman still suffers `100.0%` regret on depth-3. | Survives at `100.0%` on additive and `100.0%` on 20 submodular coverage instances; `h`-step Bellman or prerequisite safety floor required for depth-`h` chains. |
| **B** | Monotonic attention cost `C_attn(L)` | **REFUTED** | Shannon finite-blocklength cost bends upward `4.31x` below interior optimum `L* = 64`; real Study 1299 `Qwen4-35B` `bare_1bit` (`2,620.8 J/solve`) and `4.4 KB` trace (`3,141.2 J/solve`) both lose to interior `overpruned_lt80b` (`2,361.1 J/solve`); Study 1308 Community Notes bridging adds `6.71x` latency (`z = -21.69`). | U-shaped `C_total(L)` with finite interior witness minimum `L*` on strong models; smaller `Qwen3.5-4B` still requires `4.4 KB` raw trace on multi-file tasks (`10,355.8` vs `11,771.3 J/solve`). |
| **C** | Subjective `dU_subj - C_attn` | **REFUTED** | Study 1272 adversarial sycophancy falsely flips `87.5%` (SimpleQA-500) and `84.21%` (AA-300) of right answers; Study 1275 `VL-Exec k=5` exposes `25.0%` public-to-hidden Goodhart gap (`43.48%` of public rescues fail hidden tests); Study 1308 thin-test false-green escapes reach `23.33%` / `20.00%`; bias sweep turns true NetVoI negative (`-0.1962` at `b = 3.0`). | External SQLite Verified Ledger eliminates empty false commits (`0/1,120`, `G5 SUPPORTED`) and verbal sycophancy; partial-spec execution verifiers retain a `25.0%` hidden-spec Goodhart gap. |
| **D** | Static causal proxy `NetVoI` on 92 real networks (Study 1315) | **REFUTED** | Static prefix-calibrated rate breaks (`>= 1.25x` Oracle) on `23/92` (`25.0%`) networks (`p90 = 1.65x`, `ETH_WLFI_EVENT = 4.07x`, `ETH_USD1_EVENT = 3.11x`). Unfloored causal EWMA explodes to `p90 = 13.72x` (`116.92x` on Snapshot DAOs). | Patched sliding EWMA + `0.35x` dead-man floor heals `59.3%` of total excess regret (`73.3%` on ETH, beating constant Oracle on `ETH_WLFI_EVENT` at `0.87x` and `ETH_USD1_EVENT` at `0.68x`), but pays a stationary over-polling tax on calmer networks (`41/92 = 44.6%` still `>= 1.25x`, Wilcoxon `z = -2.40`). |
| **E** | Monotonic scalar tension `T(d) = \|\|grad Phi(x)\|\|` and `d_break ~ L_max` | **PARTIAL** | Radial RMSNorm gauge invariance holds to `1.0e-6` (`ResMLP`) and `2.0e-6` (`Transformer`) at `d = 16` (`0.0%` break rate). Huang GradNorm reverses sign (`Transformer` drops `1.7894 -> 1.6929` as break rises `0% -> 17.4%`). On the 4-point `wd` stiffness ladder (`0.0 -> 0.50`), `L_max` rises `3.72x` (`0.403 -> 1.497`) while `d_break` shrinks inversely (`>40 -> 21.31 -> 12.60`, within-model `rho = 0.7917` at `wd = 0.50`). Default `wd = 0.02` `ResMLP` sat beyond `d = 16` (`gamma/L_max = 23`), keeping the composite gate `PARTIAL`. | Local margin-to-Lipschitz ratio `gamma / L_max` governs worst-case break radius once `||h||` is regularized. Study 1299 Entry-82 stopping energy localizes failures *within* each model (`Qwen4-35B` fail/pass `1.179x`, `AUROC = 0.6836`, `rho = +0.2586`; `Qwen3.5-4B` `1.036x`, `AUROC = 0.5560`), but pooling unnormalized Joules triggers a Simpson's Paradox flip (`AUROC = 0.3921`, `rho = -0.1831`). |
| **F** | Conservative scalar potential `\|\|grad Phi(x)\|\|` | **REFUTED** | Exact skew triad `J^T = -J` keeps `<x, Jx> <= 5.27e-16` and `|dPhi| <= 5.31e-9` at curl norm `4.0006`; `24` real trained Transformer `W_Q^T W_K` heads carry `48.37%` skew-symmetric curl energy (`45.07%–52.73%`). Scalar potential catches only `25%` of 4-class breaks (`0%` curl, `0%` resonance, `0%` `ker(J)`). | Helmholtz pair (`\|\|grad Phi\|\| + \|\|Omega x\|\|`) lifts recall to `75%` (still `0%` on `ker(J)` silent tampers); adding an orthogonal SHA-256 Merkle verifier catches `100%` (`100/100`) with `0%` (`0/25`) false positives on clean hum. |

![Study 1326 4-Panel Empirical Refutation and Fallout Figure](../figures/fig_netvoi_hum_break_1326.png)

---

## 2. Detailed Empirical Findings by Kill-Shot

### 2.1 Kill-Shot A: Supermodular Prerequisites vs Submodular Survival

- **Unbounded single-step regret (Lean Theorem `N1` + sweep):** With `U({a1}) = U({a2}) = 0`, `U({a1, a2}) = M`, and `c1 = c2 = 1`, greedy single-step `NetVoI` executes zero actions (`net = 0`) across `M in {10, 50, 200, 1000}`, incurring `100.0%` relative regret (`8, 48, 198, 998` lost utility). Two-step Bellman recovers `100.0%` on depth-2 chains (`0` regret) and fails completely (`100.0%` regret) on depth-3 prerequisite chains unless horizon `h >= 3`.
- **Real multi-hop anchors:** In Study 1275 FRAMES (`N = 200`), single-step BM25 retrieval (`VL-Oracle`) dropped lenient accuracy from `15.0%` (`B0`) to `11.5%`, and `VL-Noisy-10x` fell to `6.5%`. In Study 1299, `Qwen3.5-4B` on multi-file tasks scored `16.67%` under `minimal_witness_lt500b` vs `25.00%` under `noisy_raw_trace_4_12kb` (`+8.33 pp` multi-file truncation gap).
- **Exact survival boundary (Lean Theorem `N4a`):** Across 20 deterministic 6-action benchmarks, single-step `NetVoI` achieved `100.0%` of optimal utility on additive independent tasks and `100.0%` mean (`100.0%` min) on submodular coverage tasks.

### 2.2 Kill-Shot B: U-Shaped Attention and Decoding Cost

- **Shannon finite-blocklength channel (`H_src = 24 bits`, `BSC(0.08)`):** Total cost `C_read(L) + C_err(L)` reaches its strict interior minimum `2.9437` at `L* = 64` symbols; over-compressing to `L = 16` multiplies total cost by `4.31x` (`12.69`), while over-expanding to `L = 320` multiplies cost by `4.36x` (`12.80`, exact `4.3637x` `[M1]`).
- **Real Study 1299 4-arm witness byte curve:**

| Model | `bare_1bit` (`22 B`) | `overpruned_lt80b` (`44 B`) | `minimal_witness_lt500b` (`138–170 B`) | `noisy_raw_trace_4_12kb` (`4.4 KB`) | Interior U-Minimum |
|---|---:|---:|---:|---:|---|
| `Qwen4-35B-A3B-FP8` (`J/solve`) | `2,620.8` (`91.7%`) | **`2,361.1`** (`95.8%`) | `2,430.4` (`95.8%`) | `3,141.2` (`95.8%`) | **Yes (`overpruned_lt80b`)** |
| `Qwen3.5-4B` (`J/solve`) | `14,412.4` (`20.8%`, `[M1]`) | `14,668.0` (`20.8%`) | `11,771.3` (`25.0%`) | **`10,355.8`** (`29.2%`) | No (`multi_file` needs `4.4 KB`) |

- **Real Study 1308 civic friction:** Community Notes (`N = 250,000` notes) requires `6.71x` median latency for cross-partisan bridging (`7.79 hr` vs `1.16 hr` naive) with an inverted-U CRH peak at decile 6 (`quadratic_z = -21.69`); Wikipedia protection onset cuts revert churn from `68.63%` to `22.35%` (`Wilcoxon p = 1.94e-8`).

### 2.3 Kill-Shot C: Subjective dU Sycophancy and Goodhart Trap

- **Real Study 1272 sycophancy:** Adversarial critique (`B4`) falsely flipped `87.5%` of right `SimpleQA-500` answers and `84.21%` of right `AA-300` answers (`75.0%` and `50.0%` even under neutral critique), while SQLite `Verified Ledger` (`G5 SUPPORTED`) blocked `100%` of empty commits (`0/1,120`).
- **Real Study 1275 & 1308 Goodhart / thin-test escapes:** On `LiveCodeBench` (`N = 200`), `VL-Exec k=5` reached `68.0%` on public tests vs `51.0%` on hidden tests (`25.0%` public-to-hidden Goodhart gap; `43.48%` of public rescues failed hidden tests). Ungrounded `B4 k=3` burned `636,651` extra tokens for `10` right-to-wrong breaks vs `15` rescues (`McNemar p = 0.4244`). Study 1308 thin-test false-green escapes reached `23.33%` (`Qwen3.5-4B`) and `20.00%` (`Qwen4-35B-A3B-FP8`).
- **Quantitative subjective bias sweep:** As proxy bias rises from `b = 0.0` to `b = 3.0`, perceived `NetVoI` climbs monotonically (`+0.2291 -> +2.5254`) while true `NetVoI` collapses from `+0.2291` to **`-0.1962`** (`59.8%` of selected actions have negative true NetVoI).

### 2.4 Kill-Shot D: Counterfactual Proxy Collapse Across All 92 Real Networks (Study 1315)

Strict causal prefix calibration (`[0, 0.25 T]`) evaluated on held-out `[0.25 T, T]` continuous-time MSE-AoI + pulse cost across all `92` real event streams (`16` ETH, `63` Wikipedia, `13` Snapshot DAO):

| Substrate (`n`) | Static Median / p90 | Static `>= 1.25x` | EWMA-Only p90 (No Floor) | Patched Sliding+DeadMan Median / p90 | Patched Still `>= 1.25x` | Excess Regret Healed |
|---|---:|---:|---:|---:|---:|---:|
| **ALL (`92`)** | `1.08x` / `1.65x` | `23/92` (`25.0%`) | `13.72x` | `1.18x` / `2.08x` | `41/92` (`44.6%`) | **`+59.3%`** |
| **ETH (`16`)** | `1.02x` / `2.55x` | `4/16` (`25.0%`) | `1.68x` | `1.23x` / `1.80x` | `8/16` (`50.0%`) | **`+73.3%`** |
| **WIKI (`63`)** | `1.08x` / `1.62x` | `15/63` (`23.8%`) | `6.16x` | `1.23x` / `2.07x` | `29/63` (`46.0%`) | `-102.5%` (stationary tax) |
| **SNAPSHOT (`13`)** | `1.14x` / `1.80x` | `4/13` (`30.8%`) | **`116.92x`** | `0.99x` / `2.00x` | `4/13` (`30.8%`) | `-142.1%` (`9/13` beat static) |

- **Exact fallout shape:** Removing the dead-man heartbeat floor (`EWMA-Only`) is catastrophic (`13.72x` overall p90, `116.92x` on Snapshot DAOs) because quiet lulls collapse polling rates right before bursts. Adding the `0.35x` dead-man floor eliminates the `116.92x` explosion, heals `59.3%` of aggregate excess regret (`73.3%` on ETH), and beats even the constant-rate Oracle on major regime shocks (`ETH_WLFI_EVENT`: `4.07x -> 0.87x`; `ETH_USD1_EVENT`: `3.11x -> 0.68x`; `WIKI_high_burst_Bitcoin`: `2.11x -> 0.99x`; `SNAP_arbitrumfoundation.eth`: `1.89x -> 0.99x`). The residual failure is equally sharp: on stationary or sparse-burst tails (`ETH_LIQ_LIVE`: `4.47x`; `WIKI_quiet_reference_Cybernetics`: `4.12x`), adaptive EWMA chases single spikes and pays an over-polling penalty (`Wilcoxon static - patched z = -2.40`, `p = 0.0165`).

### 2.5 Kill-Shot E: Real Trained PyTorch Networks (Pure CPU) and Study 1299 Entry-82 Stopping Energy

- **Radial RMSNorm Gauge Invariance (Lean Theorem `N2b`):** Moving to `d = 16.0` along `h / ||h||` produced max logit shift `1.0e-6` (`0.0%` break) across 3 seeds of `RealSwiGLUResMLP` (`mean_val_acc = 100.0%`) and `2.0e-6` (`0.0%` break) across 3 seeds of `RealCausalTransformer` (`mean_val_acc = 15.1%`, mod-17 two-op sequence task). Euclidean distance `d` alone is gauge-blind.
- **Huang GradNorm Sign Reversal:** On `RealCausalTransformer` along `v_max`, `||grad_z KL(u || p)||_1` dropped monotonically from `1.789424` at `d = 0` to `1.692855` at `d = 16` while break rate rose from `0.0%` to `17.36%` and CE loss gradient climbed from `0.0693` to `0.1842`.
- **Inverse Lipschitz Scaling via Weight-Decay Stiffness Ladder (Lean Theorem `N2a`):** On default `wd = 0.02` `ResMLP`, large pre-norm feature radius kept `L_max = 0.45` and `gamma / L_max = 23` (beyond `d = 16`, yielding `PARTIAL` on the composite gate). The pre-registered 4-point weight-decay ladder exposes the exact inverse mechanism:

| Weight Decay | Mean `L_max = sigma_max(J)` | Mean Margin `gamma` | Predicted `gamma / L_max` | Empirical Median `d_break(v_max)` | Within-Model Spearman `rho(d_break, gamma/L_max)` |
|---:|---:|---:|---:|---:|---:|
| `0.00` | `0.4027` | `10.9935` | `27.302` | `40.000` (ceiling) | `0.0000` |
| `0.05` | `0.4913` | `10.4882` | `21.347` | `40.000` (ceiling) | `0.4093` |
| `0.20` | `0.9009` | `9.5422` | `10.591` | `21.305` | `0.5057` |
| `0.50` | `1.4974` | `8.9411` | `5.971` | **`12.604`** | **`0.7917`** |

  Shrinking pre-norm `||h||` via weight decay increases RMSNorm Jacobian stiffness `L_max` by `3.72x` (`0.4027 -> 1.4974`), which drives `d_break` downward inversely (`>40 -> 21.31 -> 12.60`), refuting `d_break ~ L_max`.

- **Entry 82 Real Stopping-Energy Audit (Study 1299, `N = 347` NVML-measured attempts):**
  - **Within `Qwen4-35B-A3B-FP8` (`n = 115`):** Failed attempts burned `2,372.93 J` (`393.7 tok`) vs `2,012.74 J` (`290.2 tok`) for passing attempts (`1.179x`, `AUROC = 0.6836`, `Spearman rho = +0.2586`), while `J/tok` stayed flat (`7.068` vs `7.161 J/tok`) — energy spikes localize over-baked generation length on failed attempts.
  - **Within `Qwen3.5-4B` (`n = 232`):** Failed attempts burned `1,252.65 J` (`315.5 tok`) vs `1,209.02 J` (`303.9 tok`) for passing attempts (`1.036x`, `AUROC = 0.5560`, `rho = +0.0787`).
  - **Pooled Simpson's Paradox (`n = 347`):** Pooling raw unnormalized Joules across both models reverses the sign to `AUROC = 0.3921` (`rho = -0.1831`) because the larger model consumes `~2x` more Joules per attempt and passes `3.8x` more often. Stopping-energy monitors must be baseline-normalized per model.
  - **Study 1308 Fleet Anchor:** `4,679 / 11,302` (`41.4%`) failed fleet jobs consumed `666,138.6` CPU-min (`34.85%` of total CPU time).

### 2.6 Kill-Shot F: Non-Conservative Helmholtz Curl and 3-Channel Detector Fallout

- **Exact Skew-Symmetric Triad (Lean Theorem `N3`):** RK4 integration of `dx/dt = J x` (`J^T = -J`) held `|<x, Jx>| <= 5.27e-16` and `|Phi(x) - Phi(x0)| <= 5.31e-9` while state phase displaced `0.7818` at curl norm `4.0006`.
- **Real Trained Transformer `W_Q^T W_K` Asymmetry:** Across all `24` trained attention heads (`3` seeds x `2` layers x `4` heads), exact Frobenius Helmholtz decomposition `A = S + Omega` measured `mean_skew_energy_frac = 48.37%` (min `45.07%`, max `52.73%`). Nearly half of real self-attention operator energy is non-conservative curl invisible to any scalar potential.
- **MVR2 Coupled Rings:** Peak amplitude reached `15.0708` at `w_in / w_out = 2.50` under linear Euler coupling drive.
- **100-Break 4-Class Detector Benchmark + 25 Clean Hum Controls (Lean Theorem `N4b`):**
  - Scalar `||grad Phi||` alone: `25/100` (`25.0%`; `25/25` radial drift, `0/25` pure curl, `0/25` resonance, `0/25` `ker(J)`).
  - Helmholtz `||grad Phi|| + ||Omega x||`: `75/100` (`75.0%`; catches drift, curl, and resonance; `0/25` `ker(J)` silent tampers).
  - Patched 3-Channel (**Helmholtz + SHA-256 Merkle Verifier**): **`100/100` (`100.0%`)** with **`0/25` (`0.0%`)** false positives on clean hum.

---

## 3. Surviving Engineering Contract (Fallout Summary)

1. **Replace single-step `NetVoI` with `h`-step Bellman lookahead + hard prerequisite floor** whenever tasks contain multi-hop or supermodular dependencies; retain single-step `NetVoI` only on verified additive/submodular independent workloads.
2. **Model `C_attn(L)` as U-shaped (`C_read + C_err`)** with a task- and model-dependent interior witness minimum `L*`, never as monotonic linear token reduction.
3. **Bind `dU` to an external verifiable oracle (`Verified Ledger`)**, never subjective agreement, and audit hidden-spec coverage to bound residual Goodhart leakage.
4. **Pair adaptive causal sliding baselines with an orthogonal dead-man heartbeat floor** to prevent catastrophic quiet-to-burst collapse (`116.92x -> 2.00x` on Snapshot DAOs), while budgeting explicitly for stationary over-polling overhead.
5. **Replace scalar `T(d) = ||grad Phi||` with a 3-channel monitor:** (i) gauge-invariant local margin-to-Lipschitz ratio `gamma / L_max` plus model-normalized stopping energy, (ii) non-conservative Helmholtz curl `||Omega x||`, and (iii) an orthogonal SHA-256 Merkle/hash verifier covering `ker(J)`.

---

## 4. Reproducibility and Audit Trail

- **Core & Plotter Strict Zero-Pragma Coverage:** `99.54%` combined (`netvoi_hum_core_1326.py`: `887/889 = 99.78%`; `plot_netvoi_hum_break_1326.py`: `193/196 = 98.47%`; `ZERO_PRAGMA_OK`; `0` AST mocks).
- **Figure Audit (`figure_audit_1326.json`):** `fig_netvoi_hum_break_1326.png` (`300 DPI`, `904,880 B`, `0` bbox overlaps, `0` PNG metadata chunks, `byte_exact_regen = true`, `mutation_reactive = true`).
- **Lean 4.36.0 (`lean_verify_1326.log`):** `NetVoIHumBreak.lean` (`142` lines), `lake build` OK, `LEANCHECKER_OK=true`, `#print axioms` strictly `[propext]` / empty.
- **Checksums:** Verify all artifacts with `sha256sum -c SHA256SUMS.txt` and pre-execution lock with `sha256sum -c PRE_EXECUTION_CODE_SHA256.txt`.
