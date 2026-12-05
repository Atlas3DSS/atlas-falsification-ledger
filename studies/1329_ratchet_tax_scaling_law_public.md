# Study 1329: Empirical Ratchet-Tax Scaling Law (Units of Lyra)

- **Fuse ID:** `F7_1329_RATCHET_TAX_SCALING_LAW`
- **Fuse Verdict:** **`PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP`** (Hold — do not promote `M2` one rung; level-split and within-family relational scaling hold, cross-study slope CI separation and LOSO robustness fail)
- **Epistemic Prior:** `ASSUME_FALSE`; `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`
- **Reference Unit:** `1.0 Unit of Lyra = 184.650738 J/net` (Study 1238 `Lyra-326M-Instruct` `Lyra_Online_Ledger` cold-idle-subtracted net energy on RTX 4090)
- **Execution:** Pure 16-thread CPU worker (`CUDA_VISIBLE_DEVICES=""`, zero GPU, zero mocks, zero synthetic data; dual byte-exact replay `results_sha256 == replay_sha256 == 789471248b3702403520f7d77ea4dd2e05bf72dd209633359f324d7ff254e311`, `0.4044s` / `0.3632s`)

## 1. Executive Summary

Across **18 already-audited real-hardware JSON bundles** (`70` paired end-to-end NVML energy comparisons across `14` energy studies spanning Tesla V100-PCIE-32GB, RTX 4090, and RTX PRO 6000 Blackwell, plus `1` negative-only thinking-tax study and `3` strictly separated non-energy strata), the empirical data **do not clear the pre-locked `F7_1329` up-ratchet bar** to promote a cross-study power-law slope split (`M2_boundary_split`):

1. **Primary All-Scale End-to-End NVML Fit (`n = 63` positive-tax pairs: `n_out = 5`, `n_in = 58`):** Point estimates align with `M2` (`beta_out = -0.2615 <= 0.30`, `beta_in = +0.8637 >= 0.70`, `Delta_BIC(M2 vs M0) = +81.27`, `Delta_BIC(M2 vs M1) = +22.55`), **but the 95% stratified bootstrap CIs overlap** (`beta_out` 95% CI `[-1.4689, +1.0174]`, `beta_in` 95% CI `[+0.3770, +1.0101]`; `beta_in_lo <= beta_out_hi`). Under `F7_1329`, the up-ratchet gate fails.
2. **Intercept Split Beats Slope Split (`M2a` vs `M2`):** A nested 4-parameter model with a common slope and separate intercepts (`M2a_intercept_split`) beats full 5-parameter `M2` on BIC by `+2.05` all-scale (`58.62x` lower level for out-of-weights SQLite gates; `Delta_BIC(M2a vs M1) = +24.60`) and by `+2.82` on real LLMs alone (`67.39x` level drop; `Delta_BIC(M2a vs M1) = +45.78`). Current archive power resolves a ~60x level separation, not a statistically separated cross-study slope difference.
3. **Four Confounds Exposed Under Hostile Stress Tests:**
   - **Censoring by Net Energy Savings:** Four of the `9` independent end-to-end SQLite Verified Ledger arms (`44.4%`) have negative net energy delta (`-0.69%` to `-52.16%`) because early gate rejection/abstention saves LLM tokens. Taking `log10(Delta_E)` drops those four saving arms, leaving only `n_out = 5` positive points spanning `1.01` decades (`37.7–383.8 J`).
   - **Cross-Scale Toy-Transformer Leverage & Simpson's Paradox:** Removing the `3` sub-centijoule toy-transformer arms (`Studies 1303b, 1317` at `0.0016–0.0033 J`) drops pooled real-LLM `beta_in` from `+0.8637` to **`+0.3652` (`< 0.50`, triggering `COLLAPSE_FLAT`)**. That drop is Simpson's paradox across heterogeneous multipliers (`Always_Think` `+961%` at `13–25 J` vs Study 1299 witness deltas `+2%–29%` at `2.3–2.9 kJ`): strictly inside homogeneous mechanism families, every real-LLM scaling slope stays linear to superlinear (`beta = +0.828` to `+1.605`).
   - **Compute-Boundary vs Marketing-Label Collapse:** Reclassifying LLM-coupled "Verified Ledger" recovery and prompt-injected arms (`Study 1253` `VL_LLM_Recovery`, `Study 1291` `VL_Prompt`) into `out_of_weights_gate` drives `beta_out` to **`+0.9524` (`> 0.30`)** and drops `Delta_BIC(M2 vs M1)` to `+4.39` (`< 6`), triggering hard `COLLAPSE_FLAT`. Only zero-weight-pass external gates stay $O(1)$.
   - **Measurement-Boundary Mixing Paradox:** Appending even a single deduplicated standalone SQLite lookup (`Study 1314`, `0.002307 J/lookup`) to end-to-end NVML arm deltas (`0.355–3.670 J`) introduces a `1,000x` measurement-boundary jump at low `E_base`, distorting pooled `beta_out` from `-0.2615` to **`+1.4917`** (`COLLAPSE_FLAT`).

![Study 1329 4-panel scaling law, slope uncertainty, signed fractional change, and non-energy strata](../figures/fig_ratchet_tax_scaling_law_1329.png)

## 2. Primary Model Comparison & Confound Stress-Tests

All primary fits regress `log10(Delta_E / Lyra)` on `log10(E_base / Lyra)` using per-decision / per-sample energy normalized by `184.650738 J/net` with `10,000` stratified bootstrap resamples (`seed = 1329`).

| Regime / Audit | `n` (`out`/`in`) | `beta_out` [95% CI] | `beta_in` [95% CI] | `dBIC (M2 vs M0)` | `dBIC (M2 vs M1)` | `dBIC (M2 vs M2a)` | `M2a` Level Ratio | `F7` Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Primary All-Scale E2E NVML** | `63` (`5`/`58`) | `-0.2615` `[-1.469, +1.017]` | `+0.8637` `[+0.377, +1.010]` | `+81.27` | `+22.55` | `-2.05` | `58.62x` | `PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP` |
| Real-LLM Only (excl. `1303b`/`1317`) | `60` (`5`/`55`) | `-0.2615` `[-1.469, +1.017]` | `+0.3652` `[+0.201, +0.550]` | `+47.24` | `+42.96` | `-2.82` | `67.39x` | `COLLAPSE_FLAT` (`beta_in < 0.50`) |
| Hostile Label-Broad (`1253`/`1291` as `out`) | `63` (`14`/`49`) | `+0.9524` `[+0.160, +1.864]` | `+0.8949` `[+0.376, +1.047]` | `+63.11` | `+4.39` | `-4.12` | `6.76x` | `COLLAPSE_FLAT` (`beta_out > 0.30`, `dBIC < 6`) |
| Per-Suite Unnormalized Basis | `63` (`5`/`58`) | `-0.9023` `[-5.345, +1.718]` | `+0.7882` `[+0.488, +1.052]` | `+35.26` | `+20.08` | `-2.96` | `54.62x` | `PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP` |
| Mixed Isolated SQLite Boundary (`+1` `1314`) | `64` (`6`/`58`) | `+1.4917` `[-1.288, +3.659]` | `+0.8637` `[+0.372, +1.010]` | `+83.40` | `+32.48` | `-2.95` | `129.30x` | `COLLAPSE_FLAT` (`beta_out > 0.30`) |

### Within-Hardware Confound Audit

| GPU Architecture | `n_pos` (`out`/`in`) | `beta_out` | `beta_in` | `dBIC (M2 vs M1)` | Median Frac `out` | Median Frac `in` | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| `Tesla V100-PCIE-32GB` | `44` (`4`/`40`) | `-0.2685` | `+0.9398` | `+16.61` | `+1.81%` | `+140.65%` | `PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP` |
| `NVIDIA GeForce RTX 4090` | `4` (`1`/`3`) | `N/A` | `+5.1885` | `N/A` | `+1.27%` | `+903.36%` | `INSUFFICIENT_OUT_OF_WEIGHTS_ARMS_ON_CARD` |
| `RTX PRO 6000 Blackwell` | `15` (`0`/`15`) | `N/A` | `+0.6795` | `N/A` | `N/A` | `+34.54%` | `INSUFFICIENT_OUT_OF_WEIGHTS_ARMS_ON_CARD` |

Only Tesla V100-PCIE-32GB carries `>= 2` positive end-to-end `out_of_weights_gate` arms (`n_out = 4`). Within V100 alone, `M2a` again beats `M2` (`Delta_BIC(M2a vs M1) = +18.24` vs `+16.61`), confirming the level split is not a cross-GPU hardware artifact while cross-card slope replication remains unmeasured on RTX 4090 and Blackwell.

### Leave-One-Study-Out (LOSO) Sensitivity

Dropping each study individually from the primary `n = 63` set exposes three fragility points:

- **Drop Study 1232 (`n = 59`, `n_out = 3`):** `beta_out` flips from `-0.2615` to **`+0.6237`** (`COLLAPSE_FLAT`).
- **Drop Study 1301 (`n = 57`, `n_out = 3`):** `Delta_BIC(M2 vs M1)` falls from `+22.55` to **`+5.67`** (`< 6`, `COLLAPSE_FLAT`).
- **Drop Study 1317 (`n = 61`, `n_in = 56`):** `beta_in` drops from `+0.8637` to **`+0.6583`** (`< 0.70`, `PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP`).
- All remaining `10` LOSO folds preserve `beta_out = -0.2615` to `-0.2685`, `beta_in = +0.7997` to `+0.9494`, and `Delta_BIC(M2 vs M1) = +17.83` to `+31.20`, all remaining `PARTIAL_DO_NOT_UP_RATCHET_CI_OVERLAP`.

## 3. What Survives the Hostile Refutation (Fallout)

### 3.1 Uncensored Signed Fractional Tax (`n_out = 9` vs `n_in_llm = 55`)

Evaluating `Delta_E_net / E_base` without dropping negative energy-saving arms eliminates log-censoring bias across all `9` independent end-to-end SQLite Verified Ledger arms (`16.08 J` to `4,515.72 J`, `280.8x` scale span):

| Study | Hardware | Model | Arm Pair | `E_base` (J / Lyra) | `Delta_E_net` (J) | Signed Frac |
|---|---|---|---|---:|---:|---:|
| `1238` | RTX 4090 | `Lyra-326M-Instruct` | `Lyra_Online_Ledger vs Direct_B0` | `16.082` (`0.0871`) | `-8.388` | `-52.16%` |
| `1232` | V100 | `DeepHermes-3-Llama-3-3B` | `Microscope_3Part_Ledger vs Closed_Book` | `37.693` (`0.2041`) | `+3.376` | `+8.96%` |
| `1232` | V100 | `Qwen3.5-4B` | `Microscope_3Part_Ledger vs Closed_Book` | `68.085` (`0.3687`) | `+1.815` | `+2.67%` |
| `1238` | RTX 4090 | `Qwen3.5-4B` | `Online_Bellman_3Part_Ledger vs Closed_Book` | `107.541` (`0.5824`) | `+1.367` | `+1.27%` |
| `1238` | RTX 4090 | `DeepHermes-3-Llama-3-8B` | `Online_Bellman_3Part_Ledger vs Closed_Book` | `164.500` (`0.8909`) | `-1.140` | `-0.69%` |
| `1301` | V100 | `qwen3_5_4b_fp16` | `C3(Min+SQLite_VL) vs C1(Min)` | `223.940` (`1.2128`) | `+0.355` | `+0.16%` |
| `1301` | V100 | `qwen3_5_4b_fp16` | `C4(Bloat+SQLite_VL) vs C2(Bloat)` | `383.755` (`2.0783`) | `+3.670` | `+0.96%` |
| `1301` | V100 | `qwen4_35b_fp8` | `C3(Min+SQLite_VL) vs C1(Min)` | `1515.222` (`8.2059`) | `-19.180` | `-1.27%` |
| `1301` | V100 | `qwen4_35b_fp8` | `C4(Bloat+SQLite_VL) vs C2(Bloat)` | `4515.715` (`24.4554`) | `-55.048` | `-1.22%` |

- **Out-of-weights SQLite Verified Ledger (`n = 9`):** `4/9` net energy-saving, median `+0.159%`, IQR `[-1.219%, +1.271%]`, range `[-52.158%, +8.957%]`.
- **In-weights / loop real-LLM arms (`n = 55` positive):** median `+105.011%`, IQR `[+34.177%, +326.288%]`, range `[+2.030%, +1212.422%]`.
- **Non-parametric separation:** Mann-Whitney `U = 490.0 / 495`, rank-biserial AUC `0.9899`, median difference `+104.852 pp`, `10,000`-permutation one-sided `p = 0.0001`.
- **Isolated `O(1)` SQLite Gate Benchmark (`Study 1314`, V100):** `0.002307 J/lookup` (`1.249e-5 Lyra`, `0.05747 ms/lookup`, `1.445 J` GPU idle + `0.862 J` CPU across `1,000` lookups, `0` empty false commits, `6/6` poisoned frames rejected). Applied across Study 1314's `6` live V100 cells (`4.69 J` to `50.07 J`), fractional lookup tax shrinks monotonically from `0.0492%` (`0.8B`) to `0.0046%` (`26B`).

### 3.2 Homogeneous Within-Family Scaling Slopes

Separating homogeneous mechanisms resolves the cross-study Simpson's paradox directly:

| Mechanism Family | `n` | `E_base` Span (decades) | Slope `beta` | Median Frac Tax |
|---|---:|---:|---:|---:|
| Study 1314 `6x` multi-sample probe (`0.8B -> 4B -> 26B`, V100) | `6` | `1.028` | `+0.8281` | `+504.4%` |
| Study 1310 fixed-`L=2,4,8` loops (`0.8B -> 4B`, V100) | `6` | `0.366` | `+0.9816` | `+307.1%` |
| Studies 1232+1238 `Always_Think` CoT (`3B -> 4B -> 8B`) | `4` | `0.286` | `+1.0276` | `+960.7%` |
| Study 1301 constitution prose bloat `C1-C0` & `C2-C1` (`4B -> 35B`, V100) | `4` | `0.928` | `+1.5822` | `+61.8%` |
| Study 1291 VL prompt-injected generation (`1.4B -> 4B`, V100) | `2` | `0.240` | `+1.6053` | `+169.7%` |
| Study 1253 VL LLM recovery (`7` Blackwell quants) | `7` | `1.034` | `+0.6265` | `+33.8%` |
| Study 1310 SwiGLU cleave EOS-collapse (`0.8B -> 4B`, V100) | `6` | `0.436` | `+0.1384` | `+143.6%` |
| Studies 1232+1238+1301 positive end-to-end SQLite VL gates | `5` | `1.008` | `-0.2615` | `+1.27%` |

Every homogeneous extra-pass mechanism scales near-linearly (`beta ~ 0.83–1.03`) or superlinearly (`beta ~ 1.58–1.61` on prose/prompt bloat), whereas SwiGLU cleave exhibits a flat high-tax cliff (`+143.6%` median) driven by max-token EOS failure rather than proportional scaling.

## 4. Negative-Delta Savings & Upward Inversion Cliffs

### Net Energy-Saving Arms (`7` total across audited JSONs)

In addition to the `4` net-saving SQLite Verified Ledger arms above (`1238` Lyra `-52.16%`, `1238` DeepHermes-8B `-0.69%`, `1301` Qwen4-35B `C3-C1` `-1.27%` and `C4-C2` `-1.22%`), three in-weights efficiency arms reduce energy vs dense baselines: `Study 1307` `Modular_K4_train` (`-35.75%` training energy on RTX 4090), `Study 1312b` `NoProse_INT2` (`-21.39%` on V100), and `Study 1317` `Fused_INT2 vs Mono_Active` (`-24.26%` on V100).

### Upward Energy Inversion Cliffs (`5` audited failure shapes)

1. **Study 1253 `Atlas-IQ2_XXS` Quant Cliff (Blackwell PRO 6000):** `287.44 -> 1,287.45 J/net-verified-solve` (`1.56 -> 6.97 Lyra`, **`4.479x`** upward energy bend vs `Atlas-Q3_K_M`; VL recovery spikes `959.9 -> 8,597.2 J`).
2. **Study 1310 SwiGLU Cleave EOS Collapse, `Qwen3.5-0.8B` (V100):** `0.9785 -> 2.6183 kJ` per `60` tasks (**`2.676x`**, `+167.6%`).
3. **Study 1310 SwiGLU Cleave EOS Collapse, `Qwen3.5-4B` (V100):** `2.6715 -> 6.0952 kJ` per `60` tasks (**`2.282x`**, `+128.2%`) while accuracy collapses `20.0% -> 0.0%`.
4. **Study 1305 `Flint-v1.1` Thinking-Tax Trap (V100):** `53.33%` of responses truncate before answering despite `0.885x` median net Joules vs Qwen4-35B, leaving `26.67%` vs `88.33%` coding accuracy (`REJECTED_FROM_HIVE_MIND`).
5. **Study 1314 GGUF `cache_prompt=True` Prefix-Cache Asymmetry (V100):** `Inkling-2-Mini-IQ4` `1x/6x` energy share rises to `22.25%` (`4.50x` savings) vs `16.30%` (`6.14x` savings) on uncached HF FP16 `Qwen3.5-4B`.

## 5. Strictly Separated Non-Energy Secondary Strata

None of the following unit-matched strata enter any Joule regression (`strict_unit_isolation_verified = true`):

- **Study 1315 (92 real networks, pulses/hr vs event rate):** Optimal pulse frequency scales as `beta = 0.499123` (`95% CI [0.497076, 0.500943]`, `R^2 = 0.999655`), matching the theoretical square-root boundary exponent `0.50`.
- **Study 1321b (MVR2 ablation cuts):** `5/7` structural cuts are load-bearing (`Kaleidoscope N_eff` eliminates `92.4%` ETH / `80.8%` LLM wasted pulses; dead-man heartbeat cuts silent-freeze downtime `26.3x`; bridge fuse `k=0` enforces exact `0` bleed; orthogonal Merkle/SHA-256 catches `100%` `ker(d1)` Trojans vs `0%` blindspot) while `2/7` are prunable bloat.
- **Study 1326 (3-channel Helmholtz + Merkle recall):** Scalar potential alone detects `25.0%` of break classes; adding curl reaches `75.0%`; adding the $O(1)$ SHA-256 Merkle channel reaches `100.0%` at `0.0%` FP, while sliding EWMA + dead-man heals `59.3%` of excess static-proxy regret on the 92 real networks.

## 6. Lean 4.36.0 Formal Proofs & Verification Gates

`lean4/RatchetTaxLaw.lean` (`114` lines, zero Mathlib, `lake build` + `leanchecker` PASS, `#print axioms` strictly `[propext]`-only across all four theorems) proves:

- **`r1_constant_gate_vanishing_and_crossover`:** Fractional tax `c0 / E` drops below any target `1 / K` past `E > c0 * K`, and constant `c0` strictly beats relational `alpha * E^beta` (`beta >= 1`) past `E > c0 / alpha`.
- **`r2_superlinear_cliff_unbounded_fractional_growth`:** For every superlinear exponent `beta >= 2`, fractional tax `alpha * E^(beta - 1)` exceeds any ceiling `M` once `E > M`.
- **`r3a_net_gain_breakeven` & `r3b_positive_unit_scale_invariance`:** A ratchet step lowers expected total energy iff `p * E_fail > Q * dE`, and positive unit conversion (such as Joules to Units of Lyra) preserves the exact inequality bidirectionally.

### Prescription to Settle `F7_1329` Cleanly

To resolve the remaining slope CI overlap (`beta_in_lo > beta_out_hi`) without censoring or cross-study multiplier confounding, a future controlled study must measure `>= 10` matched positive end-to-end NVML pairs spanning `>= 3` decades of base energy (`0.5B` to `35B+`) on identical GPU hardware using one fixed in-weights loop policy and one zero-weight-pass external gate, logging both isolated gate Joules and end-to-end NVML arm Joules per query.
