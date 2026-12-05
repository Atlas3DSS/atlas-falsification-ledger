# Study 1312b (CEGIS v2): Fair D0-Pretrained Baselines, Zero-Leakage Judo Pivot, and Real-Dequant No-Prose Router Trunk

## Headline Verdicts and Epistemic Scope

- **Schema / Source SHA-256:** `judo_pivot_noprose_router_1312b_v2` / `fac0b1488d98d90b833ff4d6a6aeb521ee2b042b01b39cd39850f02aa7e38e59`
- **Prior / Certification Boundary:** `ASSUME_FALSE` / `certifies_zero_unknowns = false`
- **Hardware / Runtime:** `Tesla V100-PCIE-32GB` (`driver 580.196.07`), `n_seeds = 3` (`1312, 1313, 1314`), total wall time `5575.04 s`.
- **`H_JUDO_PIVOT` (Train-Calibrated Shared Pivot Room):** **`FALSIFIED`** (failed clauses: `clause_2_gain_vs_3b(static=1.20pp,shifted=2.36pp); clause_3_molt_recovery(mean_ratio=0.552,rom=0.559)`).
- **`H_NOPROSE_ROUTER` (Supervised-Distilled `int3` Real-Dequant Grouped MoE):** **`FALSIFIED`** (failed clauses: `clause_2_fair_acc_molt(trail=2.56pp,rec=0.661/0.672,bleed=0.00pp,moltE=0.117x); clause_3_real_dequant_speed(latV=42.4pct,latA=57.1pct,jV=0.708x,jA=0.825x)`).
- **`H_NOPROSE_ROUTER_INT2` (Supervised-Distilled `int2` Real-Dequant Grouped MoE):** **`FALSIFIED`** (failed clauses: `clause_2_fair_acc_molt(trail=2.83pp,rec=0.636/0.645,bleed=0.00pp,moltE=0.112x); clause_3_real_dequant_speed(latV=24.1pct,latA=37.0pct,jV=0.674x,jA=0.786x)`).
- **`H_NOPROSE_ROUTER_UNSUP` (Genuine Zero-Label Unsupervised `int3` Real-Dequant Grouped MoE):** **`FALSIFIED`** (failed clauses: `clause_2_fair_acc_molt(trail=2.49pp,rec=0.330/0.284,bleed=0.00pp,moltE=0.117x); clause_3_real_dequant_speed(latV=43.0pct,latA=57.8pct,jV=0.766x,jA=0.893x)`).

## Anti-Confound Remediation Gates (`B1`-`B4`, `C1`-`C3`)

| Gate | Passed | Verified Evidence |
|---|---|---|
| `G1_AST_SDPA_NO_BMM_NO_CACHE_NO_SYNC` (`B4`) | `True` | `sdpa_sites=6`, `torch_bmm=0`, `masked_fill=0`, `eval_w_cache_refs=0`, `bincount_tolist_sync=0` |
| `G2_NVML_BOUNDARY_INTEGRITY` (`C3`) | `True` | `windows=24`, `min_wall=5.5961 s`, `min_samples=101`, `max_boundary_err=0.003310` |
| `G3_DATA_HYGIENE_B2_B3` (`B2`, `B3`) | `True` | `stratified_linear_probe_balanced=True` (`500`/class), `judo_train_cal_disjoint_from_test=True` (`0` prompt overlap) |

## 1. Fair `D0_STRUCT`-Pretrained Baselines vs Modular Architectures (`B1`, `B4`)

Every monolithic baseline (`Mono Matched-Active`, `Mono Matched-VRAM`, `Mono Matched-FLOPs`) is pretrained for `24` epochs on `D0_STRUCT` (`20,000` samples, `lr = 1.5e-3`) prior to `28`-epoch downstream fine-tuning (`lr = 8.0e-4`). Each quantized No-Prose MoE executes on-the-fly `dequantize_from_bitpack()` on every forward pass with `0 B` FP32 weight cache.

| Architecture | Static `D1..D4` (%) | Post-Molt `D2'` (%) | Live GPU Bytes | Persistent Bytes | Mixed-Batch Latency (ms) | Infer Energy (mJ/sample) | Min Runtime Dequant Calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Mono Matched-Active` (`D0`-pre) | `23.75 +/- 4.16` | `15.63 +/- 3.79` | `7797504` | `7797504` | `3.7678` | `3.078681` | `0` |
| `Mono Matched-VRAM` (`D0`-pre) | `19.89 +/- 3.25` | `12.10 +/- 4.58` | `9783424` | `9783424` | `4.1587` | `3.588733` | `0` |
| `Mono Matched-FLOPs` (`D0`-pre) | `22.87 +/- 5.32` | `17.27` | `3231232` | `3231232` | `2.3258` | `1.510515` | `0` |
| `Shared Adapter 3b` | `8.57 +/- 1.45` | `N/A` (shifted overall `6.70 +/- 0.95`) | — | — | — | — | `0` |
| `Naive Bolt-On K=4` | `9.38 +/- 3.07` | `N/A` | — | — | `14.8078` | — | `0` |
| `Judo Pivot K=4` (train-cal) | `9.77 +/- 2.29` | `8.73 +/- 3.31` | — | — | `19.4173` | — | `0` |
| `No-Prose MoE int3` (Sup-Distill) | `17.33 +/- 0.56` | `8.13 +/- 3.59` | `9415680` | `9415680` | `5.9205 +/- 0.0644` | `2.541016 +/- 0.049039` | `10800` |
| `No-Prose MoE int2` (Sup-Distill) | `17.07 +/- 1.08` | `7.80 +/- 3.65` | `9374656` | `9374656` | `5.1621 +/- 0.2311` | `2.420050 +/- 0.024964` | `10800` |
| `No-Prose MoE unsup_int3` (Zero-Label) | `17.40 +/- 0.52` | `3.43 +/- 0.91` | `9415440` | `9415440` | `5.9444 +/- 0.3805` | `2.748169 +/- 0.235677` | `9600` |

## 2. `H_JUDO_PIVOT`: Train-Calibrated Shared Pivot Room (`B3`)

| Metric | Value (3-Seed Mean +/- Std) | Gate Threshold | Status |
|---|---:|---:|---|
| Post-Pivot Functional `K_eff(PR)` (held-out `probe_x`) | `3.1322 +/- 0.1512` (vs Naive `1.9525 +/- 0.4505`) | `>= 2.80` & `> Naive` | `True` |
| Raw-Trunk Diagnostic `K_eff(PR)` / Post-Pivot `mu_max` | `1.6487 +/- 0.0828` / `0.3264 +/- 0.0313` | Diagnostic | `disjoint=True` |
| Gain vs `Shared Adapter 3b` Static / Shifted (pp) | `+1.20` / `+2.36` | `>= +5.00 pp` both | `False` |
| `D2'` Molt Recovery vs `Mono Active` (Mean-Ratio / Ratio-Means) | `0.5522` / `0.5586` | `>= 0.80` both | `False` |
| Untouched `D1,3,4` Bleed Mean / Max (pp) & Crypto Freeze | `-0.2889` / `-0.2333` (`freeze=True`) | `<= 0.50` / `<= 1.00` | `True` |
| Incremental Molt NVML Energy Ratio vs `Mono Active` | `0.2378 +/- 0.0071x` | `< 0.50x` | `True` |
| Static Subspace Top-1 Routing Accuracy (%) | `58.43 +/- 3.52` | Diagnostic | `—` |

## 3. Router Separation: Supervised-Distilled vs Genuine Zero-Label Unsupervised (`B2`, `C1`)

Supervised-distilled routers (`int3`, `int2`) receive teacher routing logits derived from domain IDs and are strictly labeled **Distilled-Router Purity**. Only `Naive Frozen D0` and `No-Prose unsup_int3` (`UnsupervisedTeacher` with `n_routes = 0`, zero domain labels) report **True Unsupervised Purity**.

| Router Trunk | Supervision Label | k-Means Purity (%) | k-Means NMI | Direct / Slot Top-1 (%) | Stratified Linear Probe (%) | `D2' -> D2-Slot` Routing (Mean; Per-Seed) |
|---|---|---:|---:|---:|---:|---|
| `Naive Frozen D0` | `True Unsupervised Purity` | `27.77 +/- 1.45` | `0.0075 +/- 0.0088` | `N/A` | `82.48 +/- 15.79` | `N/A` |
| `No-Prose int3` | `Distilled-Router Purity` | `100.00 +/- 0.00` | `1.0000 +/- 0.0000` | `100.00 +/- 0.00` | `100.00 +/- 0.00` | `65.67%` (`88.00%, 73.30%, 35.70%`) |
| `No-Prose int2` | `Distilled-Router Purity` | `100.00 +/- 0.00` | `1.0000 +/- 0.0000` | `100.00 +/- 0.00` | `100.00 +/- 0.00` | `55.77%` (`98.20%, 45.10%, 24.00%`) |
| `No-Prose unsup_int3` | `True Unsupervised Purity` | `94.07 +/- 6.28` | `0.8980 +/- 0.0690` | `92.53 +/- 6.79` | `100.00 +/- 0.00` | `8.80%` (`0.00%, 11.90%, 14.50%`) |

## 4. Real-Dequant Speed, Inference Energy (vs ALL 3 Mono Baselines), and Upfront vs Molt Energy (`B1`, `B4`)

| Variant | Trail vs `Mono VRAM` (pp) | `D2'` Rec (Mean/RoM) | Untouched Bleed (pp) | Lat Ovh vs `VRAM` / `Active` / `FLOPs` (%) | Infer J Ratio vs `VRAM` / `Active` / `FLOPs` | Incr. Molt J Ratio vs `VRAM` | Total Upfront J (`Variant` vs `Mono VRAM`, Ratio) | Router Bytes Ratio vs Teacher |
|---|---:|---:|---:|---|---|---|---:|---:|
| `No-Prose int3` | `+2.56` | `0.6608` / `0.6722` | `0.0000` (max `0.0000`) | `+42.37%` / `+57.14%` / `+154.56%` | `0.7081x` / `0.8254x` / `1.6822x` | `0.1168x` | `52569.1 J` vs `16065.0 J` (`3.273x`) | `0.487%` |
| `No-Prose int2` | `+2.83` | `0.6363` / `0.6446` | `0.0000` (max `0.0000`) | `+24.14%` / `+37.02%` / `+121.95%` | `0.6743x` / `0.7861x` / `1.6022x` | `0.1123x` | `52330.0 J` vs `16065.0 J` (`3.258x`) | `0.391%` |
| `No-Prose unsup_int3` | `+2.49` | `0.3296` / `0.2837` | `0.0000` (max `0.0000`) | `+42.96%` / `+57.80%` / `+155.59%` | `0.7658x` / `0.8926x` / `1.8194x` | `0.1168x` | `52328.2 J` vs `16065.0 J` (`3.258x`) | `0.486%` |

## 5. Per-Seed Evidence Ledger

| Seed | `Mono Active` Static/D2' (%) | `Mono VRAM` Static/D2' (%) | `Judo` `K_eff` / Static / D2' | `int3` Static / D2' / `D2'`-Rt | `int2` Static / D2' / `D2'`-Rt | `unsup_int3` Pur / Static / D2' |
|---:|---:|---:|---:|---:|---:|---:|
| `1312` | `28.55` / `19.80` | `23.52` / `17.10` | `3.058` / `12.40%` / `12.50%` | `17.10%` / `12.00%` / `88.00%` | `17.77%` / `12.00%` / `98.20%` | `96.88%` / `17.85%` / `2.40%` |
| `1313` | `21.30` / `14.70` | `17.25` / `11.10` | `3.306` / `8.60%` / `6.30%` | `16.93%` / `7.50%` / `73.30%` | `15.82%` / `6.00%` / `45.10%` | `86.88%` / `17.52%` / `3.80%` |
| `1314` | `21.40` / `12.40` | `18.90` / `8.10` | `3.033` / `8.30%` / `7.40%` | `17.97%` / `4.90%` / `35.70%` | `17.60%` / `5.40%` / `24.00%` | `98.45%` / `16.83%` / `4.10%` |

## 6. Limitations and Scope

- All tasks run on the synthetic 4-domain `Z_17` register-machine benchmark plus `D2_PRIME_DRIFT` (`3` seeds); no generalization to natural-language pretrained LLMs is claimed without a separate real-corpus study.
- Total upfront training energy for the No-Prose pipeline includes dense teacher training, router distillation, `D0` specialist base pretraining, and 4 domain specialists; amortization against monolithic retraining depends on the number of live domain molts required in deployment.
- Bit-packing and runtime dequantization use portable PyTorch `uint8` shifts and FP16 group scales on Tesla V100 rather than custom fused Tensor Core INT3/INT2 CUDA kernels; latency reflects actual portable Python/CUDA bit-unpacking overhead.
