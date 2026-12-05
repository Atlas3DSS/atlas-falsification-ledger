# Study 1303B: Hostile Falsification of Minimal Viable Modular Molt / Bolt-On Transformer Trunk (Revision 2 — CEGIS v2 on 1x Tesla V100-PCIE-32GB)

**Verdict:** **0 of 5 pre-registered kill-switches pass (`H_MOLT_TAX`, `H_MOLT_CLEAVE`, `H_MOLT_TRIVIAL`, `H_MOLT_RATIO`, and `H_MOLT_HOTSWAP` are all `FALSIFIED` unconfounded).** After eliminating the v1 attention-kernel asymmetry (`[B1]`), adding two-sided linear endpoint interpolation on lengthened `>= 5.9 s` NVML inference windows (`[B2]`), fixing Panel C's spine layout with an automated renderer bounding-box audit (`[B3]`), and adding direct Top-1 routing accuracy logging (`[N3]`), all five falsifications stand cleanly on `1x` solo Tesla V100-PCIE-32GB across three seeds (`1303, 1304, 1305`):

- **Symmetric SDPA confirms real `torch.bmm` dispatch tax (`H_MOLT_RATIO` `FALSIFIED`) while clearing NVML inference energy (`H_MOLT_TAX` accuracy still `FALSIFIED`):** Putting both models on identical `F.scaled_dot_product_attention` reduces `K=4` mixed-batch latency overhead from v1's confounded `+43.34%` to an unconfounded **`+37.09 +/- 0.18%`** (`5.13 ms` vs `3.74 ms`, still well above the `+20.0%` gate), and endpoint-interpolated `1,600`-iter windows (`span_coverage_ratio = 1.0000`, `>= 100` NVML samples) drop inference energy ratio from v1's `1.362x` to **`1.2656 +/- 0.0010x`** (`<= 1.35x` pass). Modular `K=4` still trails `Mono Matched-Active` by `+13.28 pp` (`8.77%` vs `22.05%`) and `Mono Matched-Total` by `+13.61 pp` (`8.77%` vs `22.38%`), beating single shared adapter `3b` (`7.81%`) by only `+0.96 pp` static and `+1.56 pp` shifted (`< +5.0 pp`).
- **Direct Top-1 routing logs separate trunk ceiling from router spillover (`H_MOLT_CLEAVE` & `H_MOLT_HOTSWAP` `FALSIFIED`):** Even on Seed `1304` where the subspace router achieves **`99.73%` Top-1 routing accuracy** (`0.00 pp` forgetting, `0.00 pp` molt bleed), `Modular K=4` still stalls at `9.18%` vs `Mono Active 25.37%`, `K_eff(PR) = 1.963 < 2.20`, and `D2'` molt recovery `6.4%` vs `14.8%` (`43.2%`). Across all three seeds, functional `K_eff(PR) = 1.965 +/- 0.064 < 2.20`, and live molt saves `80.43%` NVML retrain energy (`1,787.1 J` vs `9,131.4 J`) yet recovers only `38.37%` mean-of-ratios (`38.44%` ratio-of-means) of monolithic `D2'` accuracy (`5.60%` vs `14.57%`) while incurring `+0.70 pp` max-domain untouched bleed (`> 0.50 pp` gate) from Seed `1305` route stealing.

**Zero-Unknowns Certification:** `certifies_zero_unknowns = false`.
**Pre-Registration & Zero-Edit Code Lock (`7/7` pre-execution files):** `PRE_REGISTERED_1303B.md` (`sha256: 8295b9ef5a1daeba47a7cadb759bdca1c964f0d5c00fc02861e31525fca81b51`) and all `6/6` Python modules in `PRE_EXECUTION_CODE_SHA256.txt` — including `plot_molt_1303b.py` — were sealed at `2026-12-05T12:08:09Z` strictly before live GPU execution (`2026-12-05T12:08:43Z` to `2026-12-05T13:01:20Z`, `3,157.034 s` total wall time on `1x` solo Tesla V100-PCIE-32GB, `external_weight_downloads = 0`, `scratch_cleaned = true`, `scratch_leftover_bytes = 0`). Frozen v1 (prior baseline artifact set) remains untouched (`15/15` hashes unchanged); zero post-execution edits were made to any `1303b` code or plotting file.

---

## 1. Summary Scorecard & Revision 2 Audit Remediation Closure

| Kill-Switch | Verdict | Binding Pre-Registered Gate | Measured Result (`n = 3` Seeds, `1x` Solo V100-32GB) | Exact Failure Clause(s) |
|---|---|---|---|---|
| **`H_MOLT_TAX`** Monolithic Parity Tax | **`FALSIFIED`** | Trail Mono Active & Total `<= 3.0 pp`; Train J, Infer J, Infer FLOPs `<= 1.35x` | Modular `K=4`: `8.77 +/- 1.03%` vs Mono Active `22.05 +/- 2.88%` (`+13.28 pp` trail) and Mono Total `22.38 +/- 1.96%` (`+13.61 pp` trail). Cost legs ALL PASS: Train J `0.773x`, Infer NVML J `1.266 +/- 0.001x`, Infer FLOPs `0.996x`. | Trails active (`13.28 pp > 3.0 pp`), trails total (`13.61 pp > 3.0 pp`). |
| **`H_MOLT_CLEAVE`** Orthogonality & Non-Interference | **`FALSIFIED`** | `D1..D3` forgetting `<= 1.5 pp` (mean & max); Functional `K_eff(PR) >= 2.20`; crypto freeze OK | Forgetting PASSES (`+0.48 +/- 0.54 pp` mean, `+0.97 +/- 1.00 pp` max vs `+8.61 pp` mono control; `3/3` SHA-256 unchanged). Functional `K_eff(PR) = 1.965 +/- 0.064`, `mu_max = 0.668` vs Welch `0.588`. | `k_eff_pr_func = 1.965 < 2.20` (shared-trunk residual-delta collapse). |
| **`H_MOLT_TRIVIAL`** Trivial Baseline Kill-Switch | **`FALSIFIED`** | Beat BOTH `3a` (Rand Trunk + MLP) and `3b` (Pretrained Trunk + Shared Adapter) by `>= +5.0 pp` on static AND shifted eval | Beats `3a` (`0.38%` static / `0.33%` shifted; `+8.38 pp` / `+7.13 pp`). Fails vs `3b` (`7.81%` static / `5.89%` shifted): margin is only `+0.96 +/- 0.96 pp` static and `+1.56 +/- 0.90 pp` shifted (`3b` beats `Modular K=4` on Seed `1305`: `7.72%` vs `7.60%`). | `static_gain_vs_3b = +0.96 pp < 5.0 pp`; `shifted_gain_vs_3b = +1.56 pp < 5.0 pp`. |
| **`H_MOLT_RATIO`** Param / Latency & K-Sweep | **`FALSIFIED`** | Per-module scalars `<= 25.0%` of trunk; `K=4` mixed-batch latency overhead `<= 20.0%` vs Mono Active | Param overhead PASSES (`8.0634%`, `145,265 / 1,801,536`). Unified-SDPA `K=4` latency overhead is `+37.09 +/- 0.18%` (`5.13 ms` vs `3.74 ms`), flat from `K=1` (`+36.64%`) to `K=6` (`+37.15%`). Unsupervised `K=4` purity averages `32.75%`. | `k4_routing_latency_overhead = +37.09% > 20.0%`. |
| **`H_MOLT_HOTSWAP`** Live Molt (`M2 -> M2'`) | **`FALSIFIED`** | `D2'` recovery `>= 95.0%` of Full Mono Retrain; `D1,3,4` mean & max bleed `<= 0.50 pp`; Molt NVML J `< 50.0%`; crypto freeze OK | Mean bleed PASSES (`+0.29 +/- 0.44 pp` vs `+18.13 pp` mono `D2'`-only FT), Energy PASSES (`1,787.1 J` vs `9,131.4 J` = `19.57%`, `80.43%` saved), Time `24.81%` (`17.56 s` vs `70.78 s`), `3/3` SHA-256 unchanged. Recovery FAILS (`5.60%` vs `14.57%` = `38.37%` mean-of-ratios / `38.44%` ratio-of-means) AND max-domain bleed FAILS (`+0.70 +/- 0.75 pp > 0.50 pp`). | `recovery_ratio = 0.3837 < 0.95`; `max_bleed = 0.700 pp > 0.50 pp`. |

**Revision 2 audit-blocker closure verification:**
- **`[B1]` Closed:** `CausalTransformerBlock.forward_attn` executes fused `F.scaled_dot_product_attention(q, k, v, is_causal=True)` across all three forward paths (`CausalTransformerBlock.forward`, `forward_trunk_with_specialist`, `ModularBoltOnModel.forward`); `causal_mask` and `masked_fill` are deleted and checked by AST unit test (`test_b1_ast_unified_sdpa_symmetry`).
- **`[B2]` Closed:** `analysis_1303b.integrate_power_window` performs exact two-sided linear endpoint interpolation at `t_start` and `t_end` (`wait_for_post_sample` guarantees right-end bracketing), and `bench_timed_iters = 1600` extends every inference benchmark window to `5.98–8.20 s` (`100–151` real `20 Hz` NVML samples; `span_coverage_ratio = 1.0` and `both_ends_bracketed = true` on `100%` of `24/24` seed-model benchmark windows).
- **`[B3]` Closed:** Panel C places all five blue accuracy labels above the blue line (`y ~ 12–16%`, completely clear of the bottom x-axis spine), verified visually and via `plot_molt_1303b.audit_figure_layout` (`n_text_text_overlaps = 0`, `n_text_spine_overlaps = 0`, `n_clipped_texts = 0`).
- **`[N1]`–`[N3]` Closed:** `PRE_REGISTERED_1303B.md` matches exact PyTorch counts (`Mono Matched-Total = 2,445,856`, `Baseline 3a = 144,881` trainable), `recovery_ratio_of_means_vs_mono_retrain = 0.384439` is logged alongside mean-of-ratios `0.383742`, and direct Top-1 routing accuracies + confusion counts are recorded across all stages.

![Study 1303B Toy Molt / Bolt-On Trunk Hostile Falsification](../figures/fig_toy_molt_bolton_1303b.png)

---

## 2. Experimental Setup, Parameter Parity & NVML Telemetry Audit

- **Hardware & Single-Tenancy:** Single solo `Tesla V100-PCIE-32GB` (single-tenant device, driver `580.196.07`, PyTorch `2.14.1+cu126`, idle `23.73 W`). Every training loop and `1,600 x 256` mixed-batch inference benchmark (`409,600` samples) is `torch.cuda.synchronize()`-bracketed under `20 Hz` `pynvml` telemetry.
- **Benchmark & Domain-Agnostic Pretraining (`D0_STRUCT`, `20,000` train / `1,000` test, `24` epochs):** Pairwise downstream operator agreement across `1,156` transitions/domain is `0.06064` (max `0.07180`, random chance `0.05882`). Pretraining exact match (vs `0.0012%` random chance):
  - `trunk_192` (frozen): `57.83 +/- 5.86%` (`64.6%, 54.4%, 54.5%`; `4,520.7 +/- 271.8 J`).
  - `mono_matched_active`: `51.17 +/- 0.49%` (`51.4%, 51.5%, 50.6%`).
  - `mono_matched_total`: `52.73 +/- 0.68%` (`52.2%, 53.5%, 52.5%`).
- **Exact Parameter, FLOP & NVML Window Telemetry Verification:**

| Model | Active / Total Scalars | Analytic Infer FLOPs / Sample | Infer Wall (s) (`1,600 x 256`) | NVML Samples (`20 Hz`) | Span Coverage / Bracketed | Mean Power (W) | Infer Energy (J) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`Modular Bolt-On (K=4)`** | `1,945,073` / `2,382,596` (`8.0634%`/mod) | `85,490,688` (`0.996x`) | `8.20 +/- 0.00` | `151, 143, 144` | `1.0000` (`3/3` True) | `194.30 +/- 0.50` | `1,592.41 +/- 3.17` (`1.266x`) |
| **`Mono Matched-Active`** | `1,949,376` / `1,949,376` (`+0.22%` act) | `85,857,792` (`1.000x`) | `5.98 +/- 0.01` | `106, 107, 100` | `1.0000` (`3/3` True) | `210.25 +/- 0.61` | `1,258.24 +/- 1.58` (`1.000x`) |
| **`Mono Matched-Total`** | `2,445,856` / `2,445,856` (`+2.65%` tot) | `107,736,832` (`1.255x`) | `6.62 +/- 0.01` | `120, 119, 117` | `1.0000` (`3/3` True) | `226.81 +/- 1.75` | `1,500.75 +/- 11.93` (`1.193x`) |

On every inference window (`Modular K=4`, `Mono Active`, `Mono Total`, and all `15` `K`-sweep runs where min sample count is `138`), `|J / (mean_power_w * wall_s) - 1.0| < 0.002`, eliminating the v1 `9%` boundary-truncation error completely.

---

## 3. Detailed Failure Mechanisms & Quantitative Evidence

### 3.1 `H_MOLT_TAX` & `H_MOLT_TRIVIAL`: Frozen Early-Layer Expressivity Ceiling

| Model | Overall Exact (%) | Mutated-Reg Acc (%) | `D1_AFFINE` (%) | `D2_RING` (%) | `D3_SBOX_BIT` (%) | `D4_CTRL_BRANCH` (%) | Train Energy (J) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Rand Trunk + MLP (3a)` | `0.38 +/- 0.27` | `—` | `—` | `—` | `—` | `—` | `—` |
| `Shared Adapter (3b Static)` | `7.81 +/- 0.08` | `—` | `4.03` | `11.07` | `8.40` | `7.73` | `6,997.8 +/- 82.4` |
| `Shared Adapter (3b Shifted best)` | `5.89 +/- 0.11` | `—` | `—` | `—` | `—` | `—` | `—` |
| **`Modular Bolt-On (K=4)`** | **`8.77 +/- 1.03`** | **`16.46 +/- 3.14`** | **`3.47 +/- 0.06`** | **`10.00 +/- 2.46`** | **`8.33 +/- 2.06`** | **`13.27 +/- 0.15`** | **`7,065.1 +/- 130.7`** |
| **`Mono Matched-Active`** | **`22.05 +/- 2.88`** | **`36.56 +/- 4.43`** | **`6.77 +/- 1.69`** | **`22.33 +/- 2.44`** | **`15.30 +/- 2.77`** | **`43.80 +/- 4.78`** | **`9,145.5 +/- 45.4`** |
| **`Mono Matched-Total`** | **`22.38 +/- 1.96`** | **`39.07 +/- 0.96`** | **`7.87 +/- 0.83`** | **`23.23 +/- 3.18`** | **`16.13 +/- 1.80`** | **`42.27 +/- 4.67`** | **`10,410.5 +/- 49.6`** |

Unfrozen monolithic models more than double modular exact match on every domain (`22.05%` and `22.38%` vs `8.77%`), with the sharpest gap on conditional branching (`D4_CTRL_BRANCH`: `43.80%` vs `13.27%`) and quadratic finite-field arithmetic (`D2_RING`: `22.33%` vs `10.00%`). Meanwhile, `Shared Adapter (3b)` (`7.81%` static, `5.89%` shifted un-adapted vs `5.05%` after `D2'` FT) stays within `0.96 pp` static and `1.56 pp` shifted of `Modular K=4` (`8.77%` static, `7.45%` post-molt), beating `Modular K=4` outright on Seed `1305` (`7.72%` vs `7.60%`). Notably, **Seed `1304` achieves `99.73%` live Top-1 routing accuracy yet still scores only `9.18%` vs `Mono Active 25.37%`**, isolating the frozen embedding + Block-0 bottleneck directly from routing noise.

### 3.2 `H_MOLT_CLEAVE`: Direct Routing Accuracy vs Functional Residual-Delta Collapse

- **Sequential forgetting leg (PASS):** Bolting `M4` onto `{M1, M2, M3}` incurs `+0.48 +/- 0.54 pp` mean forgetting (`+0.97 +/- 1.00 pp` max-domain; `0.00 pp` on Seed `1304` where routing stays `99.73%`, `+0.37 pp` on Seed `1303`, `+1.07 pp` mean / `+2.00 pp` max on Seed `1305` where `D3` Top-1 routing falls `55.5% -> 43.4%`), with `3/3` SHA-256 freeze verification. By contrast, the sequential unfrozen monolithic control drops from `11.93 +/- 1.62%` to `3.32 +/- 0.84%` (`+8.61 +/- 2.44 pp` forgetting).
- **Functional orthogonality leg (FAIL):** Across all three seeds on the `1,000`-probe shared set, permutation-invariant functional residual-delta `K_eff(PR) = 1.965 +/- 0.064` (`2.030, 1.963, 1.903`, every seed `< 2.20`), `K_eff(Shannon) = 2.596 +/- 0.072`, `mu_max = 0.668 +/- 0.035` vs Welch lower bound `0.588 +/- 0.019` (`|mu_rms - welch_at_k_eff_pr| = 0.0` to `1e-12`). Off-diagonal functional cosines range from `+0.540` to `+0.627` because all four specialists devote most of their residual norm to overriding the same frozen `D0_STRUCT` trunk prior. Secondary diagnostics: output-subspace Grassmannian `K_eff = 1.000`, routing-key Grassmannian `K_eff = 1.020`, parameter-space `K_eff = 2.160`.

### 3.3 `H_MOLT_RATIO`: Unconfounded `+37.1%` HBM Dispatch Tax & Unsupervised K-Sweep

| `K` (Unsupervised) | Exact Match (%) | Cluster Purity (%) | Functional `K_eff(PR)` | Mean Batch Latency (ms) | Latency Overhead vs Mono Active (%) | Train Energy (J) | Infer Energy (J, `1,600 x 256`) | Total Bolt-On Param Ratio (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `1` | `7.62 +/- 0.08` | `25.00` | `1.000` | `5.11` | `+36.64 +/- 0.08` | `6,909.6` | `1,567.3` | `8.06` |
| `2` | `6.46 +/- 0.90` | `32.29` | `1.536` | `5.12` | `+37.02 +/- 0.10` | `7,000.2` | `1,573.4` | `16.13` |
| `3` | `5.72 +/- 0.27` | `31.87` | `1.785` | `5.13` | `+37.06 +/- 0.13` | `7,070.3` | `1,574.1` | `24.19` |
| **`4`** | **`5.42 +/- 0.23`** | **`32.75`** | **`1.940`** | **`5.13`** | **`+37.09 +/- 0.18`** | **`6,995.9`** | **`1,569.4`** | **`32.25`** |
| `6` | `5.43 +/- 0.56` | `33.15` | `2.046` | `5.13` | `+37.15 +/- 0.17` | `6,919.8` | `1,564.0` | `48.38` |
| `Mono Active (ref)` | `22.05 +/- 2.88` | `—` | `—` | `3.74` | `0.00` | `9,145.5` | `1,258.2` | `0.00` |

With `[B1]` closed (both models executing identical fused SDPA in all 4 blocks), latency overhead drops by `~6.2 pp` relative to v1 yet still sits at **`+36.64%` (`K=1`) to `+37.15%` (`K=6`)** (`+37.09%` at `K=4`). Because `+36.64%` is already present at `K=1` while `K=1 -> K=6` adds only `+0.51 pp`, this isolates the HBM2 memory-bandwidth cost of materializing `(B=256, d, r)` per-sequence gathered weights (`W[route_ids]`) + `torch.bmm` vs a shared-weight `nn.Linear` GEMM.

Lower arithmetic intensity stalls V100 compute units on HBM fetches (`194.3 W` Modular vs `210.3 W` Mono Active), producing `+37.1%` longer wall time at `-7.6%` lower power and yielding `1.266x` total Joules (`<= 1.35x` pass, yet `+37.1% > +20.0%` latency fail). Unsupervised spherical k-means also fails to separate domains cleanly (`K=4` purity `46.94%` on Seed `1303` with `NMI = 0.213`, collapsing to `25.67%` / `25.65%` and `NMI = 0.0001` on Seeds `1304` and `1305`), driving exact match down from `7.62%` (`K=1`) to `5.42%` (`K=4`).

### 3.4 `H_MOLT_HOTSWAP`: Live Molt Recovery (`38.4%`) & Seed-1305 Route-Stealing Bleed (`+0.70 pp` Max)

| Post-Drift Adaptation Method | `D2_PRIME_DRIFT` Exact (%) | Overall `{D1,D2',D3,D4}` (%) | Untouched `D1,3,4` Bleed (pp) | NVML Retrain Energy (J) | Wall Time (s) |
|---|---:|---:|---:|---:|---:|
| **Live Molt (`M2 -> M2'`, crypto freeze `3/3`)** | **`5.60 +/- 0.98`** | **`7.45 +/- 0.99`** | **`+0.29 +/- 0.44` mean (`+0.70` max)** | **`1,787.1 +/- 21.6` (`19.57%`)** | **`17.56 +/- 0.34` (`24.81%`)** |
| **Full Monolithic Retrain (`28` ep on all 4)** | **`14.57 +/- 0.25`** | **`19.54 +/- 0.77`** | `baseline` | **`9,131.4 +/- 21.4` (`100%`)** | **`70.78 +/- 0.22` (`100%`)** |
| Warm-Start Monolithic (`14` ep on all 4) | `14.80 +/- 2.48` | `22.14 +/- 3.06` | `—` | `4,576.9 +/- 8.9` (`50.1%`) | `35.43 +/- 0.41` (`50.1%`) |
| Monolithic `D2'`-Only FT (no replay control) | `18.63 +/- 5.05` | `—` | **`+18.13 +/- 2.84` catastrophic** | `—` | `—` |

Pre-molt `D2_PRIME_DRIFT` accuracy collapsed to `3.70 +/- 1.61%` (Modular) and `3.30 +/- 0.85%` (Monolithic). Live molt verified `3/3` bit-exact SHA-256 preservation of the trunk and `M1, M3, M4` while cutting NVML energy by `80.43%` (`75.19%` wall time), yet failed **both** `D2'` recovery (`38.37%` mean-of-ratios / `38.44%` ratio-of-means vs `>= 95%` gate; warm-start monolithic hit `14.80%` `D2'` and `22.14%` overall in `4,576.9 J`) and max-domain bleed (`+0.70 +/- 0.75 pp > 0.50 pp`). Direct routing logs explain the bleed cleanly: on Seed `1304` (`99.73%` post-molt routing), bleed is exact **`0.00 pp`** across all three untouched domains; on Seed `1305` (`49.23%` post-molt routing), installing `M2'`'s shifted subspace key steals `300/1,000` `D3_SBOX_BIT` queries (`D3` routing drops `43.4% -> 33.5%`), causing `+1.50 pp` `D3` bleed (`+0.80 pp` mean).

---

## 4. Per-Seed Traceability & Engineering Takeaways

| Seed | `D0` Trunk (%) | `Mod K=4` (%) | `Mono Act` (%) | `Mono Tot` (%) | `3b Stat` (%) | `K_eff(PR)` | `D1..3` Forget (pp) | `D1..4` Route (%) | `K=4` Lat Ov (%) | Infer J Ratio | `Molt D2'` (%) | `Mono D2'` (%) | Max Bleed (pp) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `1303` | `64.6` | `9.53` | `20.55` | `23.12` | `7.83` | `2.030` | `+0.37` | `69.15` | `+37.20` | `1.2659x` | `5.9` | `14.6` | `+0.60` |
| `1304` | `54.4` | `9.18` | `25.37` | `20.15` | `7.88` | `1.963` | `+0.00` | `99.73` | `+37.19` | `1.2664x` | `6.4` | `14.8` | `+0.00` |
| `1305` | `54.5` | `7.60` | `20.23` | `23.85` | `7.72` | `1.903` | `+1.07` | `51.50` | `+36.87` | `1.2645x` | `4.5` | `14.3` | `+1.50` |

**Concrete engineering invariants verified unconfounded in Revision 2:**
1. **Frozen early layers impose a hard expressivity ceiling independent of routing:** Even at `99.73%` live routing accuracy (Seed `1304`), freezing token embeddings and Block `0` caps `Modular K=4` at `9.18%` vs `Mono Active 25.37%` and caps molt recovery at `43.2%`.
2. **Independent specialists collapse functionally onto a shared trunk-correction vector:** Without explicit orthogonality pressure or trunk alignment, conflicting domains (`0.061` op agreement) still yield `K_eff(PR) = 1.965 < 2.20` (`cos = +0.54..+0.63`).
3. **Per-sequence weight-gather `torch.bmm` carries a real `+37.1%` V100 latency tax under symmetric SDPA:** Even with identical fused attention kernels and `0.996x` analytic FLOPs, gathering per-sample weights stalls on HBM bandwidth (`+37.1%` wall time, `-7.6%` power draw, `1.266x` NVML Joules); viable modular serving requires coalesced grouped-GEMM dispatch rather than per-sequence gathers.
4. **Replacing a module's routing key without joint recalibration can steal untouched routes:** Bit-exact SHA-256 weight immutability prevents gradient interference (`0.00 pp` bleed on Seed `1304`), but if frozen stem features do not separate domains cleanly (Seed `1305`, `49.23%` routing), a fresh `M2'` key still steals `30%` of `D3` traffic (`+1.50 pp` bleed).

---

## 5. Verification & Reproducibility Audit

- **Pre-execution integrity (`7/7` pre-execution files):** `sha256sum -c PRE_EXECUTION_CODE_SHA256.txt` (`6/6` `.py`) and `sha256sum -c PRE_REGISTERED_1303B.md.sha256` (`1/1` `.md`) pass with zero post-run edits; frozen v1 (prior baseline artifact set) passes `15/15` `SHA256SUMS.txt` untouched.
- **Zero-pragma fresh-subprocess test & coverage (`test_and_coverage_1303b.json`, `10/10` tests OK, `0` mocks, `0` pragmas):**
  - Core 4 modules (`>= 95%` gate): **`99.81%` combined** (`domains_1303b.py` `99.49%`, `model_1303b.py` `99.70%`, `analysis_1303b.py` `100.00%`, `plot_molt_1303b.py` `100.00%`).
  - All 5 modules including GPU runner CPU paths: **`96.36%` combined** (`run_molt_v100_1303b.py` `89.60%`).
- **Figure audit (`figure_verify_1303b.json`):** `fig_toy_molt_bolton_1303b.png` (`4680 x 3240 px`, `300.0 DPI`, `0` PNG text chunks, `byte_identical_regen = true`, `mutated_json_reactive = true`, automated `layout_audit = 0/0/0` text-text / text-spine / clipped violations, visually verified zero overlaps).
- **Hygiene & Manifest:** Automated anti-slop linter (`0` issues), workspace leak/clutter/PNG-chunk hygiene scan (`HYGIENE_OK`), zero temporary scratch leftovers, and full `SHA256SUMS.txt` verified.
