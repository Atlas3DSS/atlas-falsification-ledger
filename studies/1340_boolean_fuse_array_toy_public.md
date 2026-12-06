# Composable Boolean Fuse-Array Toy (`AND`, `OR`, `XOR`, `NOT`, `k-of-n`): Empirical Bounding Wins and Four Hostile Break Modes

**Pre-Registered Summary (`3 CONFIRMED`, `1 COLLAPSE_FLAT`):** Executed on pure multi-seed CPU telemetry (`full` scale, zero GPU usage), the Boolean Fuse-Array Toy confirms exponential noisy-`AND` collapse `B1` (`m=14, p=0.05` drops to `50.55%`, max theory error `0.0178`), split crisp+`k-of-n` survival (`>= 99.70%`, false-green `<= 0.03%`), `XOR` confound catching `B2` (`94.46%` at `2.25%` FP vs `2.90%` single-axis), `3` orthogonal `OR` completeness `B3` (`100.00%` vs `14.80%` correlated), and `NOT` canary stub rejection `B4` (`100.00%`).

Hostile breaks shatter static Boolean assumptions as predicted: `Break 1` noisy-`AND` flood (`m=32, p=0.10`) leaves `3.45%` valid survival; `Break 2` dual-correlated confound drops `XOR` to `3.10%`; `Break 3` correlated `OR-16` catches only `14.80%` nullspace defects; `Break 4` out-of-basis semantic defects hit `0.00%` across all static arrays. `certifies_zero_unknowns = false`.

Lock `PRE_REGISTERED_1340.md` SHA-256: `a55418f54ac9...`. Fuse pin SHA-256: `c72fd9ed45ad...`.

![Boolean Fuse-Array Bounding Wins and Four Break Modes](../figures/fig_boolean_fuse_array_toy_1340.png)

---

## 1. Pre-Registered Verdict Matrix (`B1`–`B4`)

| Statement | Pre-Registered Kill-Switch Bound | Measured Bounding Win | Measured Hostile Break | Verdict |
|---|---|---|---|---|
| `B1` (`AND` Cliff & Split) | Theo err `< 0.03`, `m=14,p=0.05 < 50%`, split surv `>= 95%`, FG `<= 2%` | `m=14,p=0.05`: `50.55%`, split min `99.70%` (FG `0.03%`) | `m=32, p=0.10` survival `3.45%` | **COLLAPSE_FLAT** |
| `B2` (`XOR` Hidden Cow) | `XOR >= 85%` (`<= 5%` FP), single-axis `<= 30%`, dual-corr `<= 10%` | `XOR`: `94.46%` (`2.25%` FP) vs max single `2.90%` | Dual-correlated `XOR`: `3.10%` | **CONFIRMED** |
| `B3` (`OR` Orth vs Corr) | `OR-16 corr <= 35%`, `OR-3 orth >= 99%`, OOB `0.0%` | `OR-3 orth`: `100.00%` (clean FP `0.00%`) | `OR-16 corr`: `14.80%`; OOB `0.00%` | **CONFIRMED** |
| `B4` (`NOT` Canary & Map) | `100%` stub catch, `100%` sound pass, `4` breaks mapped | `100.00%` stubs (`150`), `100.00%` sound (`150`) | Canary-overfit stub caveat (`=True`) | **CONFIRMED** |

---

## 2. Detailed Measurements Across `B1`–`B4`

### `B1`: Split Crisp-`AND` (`m_crisp=4`) + Quorum `k-of-n` (`k=10, n=15`) vs Pure Noisy `AND`

| Noise Rate $p$ | Pure `AND` (`m=14`) Emp | Pure `AND` (`m=14`) Theo $(1-p)^{14}$ | Pure `AND` (`m=32`) Emp | Split Crisp+`k/n` Survival | Split Crisp+`k/n` False-Green |
|---:|---:|---:|---:|---:|---:|
| `0.00` | `100.00%` | `100.00%` | `100.00%` | `100.00%` | `0.00%` |
| `0.01` | `86.10%` | `86.87%` | `71.47%` | `100.00%` | `0.00%` |
| `0.05` | `50.55%` | `48.77%` | `18.98%` | `100.00%` | `0.03%` |
| `0.10` | `23.45%` | `22.88%` | `3.45%` | `99.70%` | `0.00%` |

### `B2`: `XOR(Proxy_A, Proxy_B)` Across Five Hidden-Assumption Regimes & Dual-Correlated Bypass

| Regime (`N = 1000` each) | Single-Axis `A` Catch (`<=5%` FP) | Single-Axis `B` Catch (`<=5%` FP) | `XOR(A, B)` Catch |
|---|---:|---:|---:|
| `goodhart_split` | `1.90%` | `2.10%` | `94.20%` |
| `token_vs_joule_inversion` | `1.80%` | `2.20%` | `93.90%` |
| `id_vs_ood_drift` | `2.90%` | `2.20%` | `95.70%` |
| `shuffled_b0_mimic` | `2.50%` | `2.40%` | `93.90%` |
| `simpson_reversal` | `1.50%` | `2.20%` | `94.60%` |
| **Hostile Break 2 (`dual_correlated_confound`)** | `n/a` | `n/a` | **`3.10%`** |

### `B4`: Unified Four-Break-Mode Boundary Map

| Break Mode | Mechanism | Measured Vulnerability Rate | Mitigation Regime & Rate |
|---|---|---:|---|
| `Break1_Noisy_AND_Flood` | Naive AND array of m=32 noisy fuses at p=0.10 | `3.45%` (`valid_survival_rate`) | Split crisp+k-of-n: `99.70%` |
| `Break2_Dual_Correlated_XOR` | Correlated shift moves Proxy A and B together (A XOR B == 0) | `3.10%` (`confound_catch_rate`) | XOR independent pair: `94.46%` |
| `Break3_Correlated_OR_Nullspace` | 16 correlated fuses fail on nullspace blindspot attacks | `14.80%` (`nullspace_catch_rate`) | 3 orthogonal basis fuses: `100.00%` |
| `Break4_Out_of_Basis_Semantic` | Semantic defect strictly orthogonal to all encoded Boolean coordinates | `0.00%` (`static_boolean_catch_rate`) | In-basis canary soundness: `100.00%` |

---

## 3. Scope, Limitations, and Reproduction Hygiene

1. **Scope Limit:** All regimes evaluate explicit synthetic Boolean streams and linear subspace vectors over pinned seeds; domain-specific LLM semantic monitors remain bounded by `Break 4` whenever target defects lie outside encoded basis features.
2. **Canary Limitation Caveat (`ASSUME_FALSE`):** `NotCanaryFuse` guarantees `100.00%` detection of non-adaptive broken stubs (`dead_always_true`, `loosened_threshold`, `empty_noop_pass`), while a canary-aware stub overfitting `canary_lie` (`=True`) requires rotating private canary seeds.
3. **Pre-Lock Chronology & Strict Verification:** Figure `fig_boolean_fuse_array_toy_1340.png` (`4620x2940`, `300 DPI`, `matplotlib 3.11.2`, `freetype 2.14.3`) passed zero-overlap (`0`), zero-chunk (`0`), byte-exact regen (`True`), and mutated-JSON reactivity (`True`). Strict pragma-free zero-mock coverage passes `>= 95.0%` across all modules: library `100.00%`, runner `96.79%`, plotter `96.86%`, report `100.00%`.
