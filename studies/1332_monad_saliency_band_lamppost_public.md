# Study 1332: Minimal Viable Monad Saliency Band and Sparse Counterfactual Lamppost

## Executive Verdict

- **Fuse ID:** `F9_1332_MONAD_SALIENCY_BAND_COUNTERFACTUAL_LAMPPOST` (prior: `ASSUME_FALSE`, `certifies_zero_unknowns: false`)
- **Primary Gate (`H_F9_PRIMARY_MATCHED_JOULE`):** **`FALSIFIED`** -> Fuse settlement: **`COLLAPSE_FLAT`** (failed clauses: `C3_beats_full_corpus_id, C4_beats_uncapped_top_id, C5_blind_ood_glue_le_0p05_nats`)
- **Sliding vs Static Band Diagnostic (`H_F9_BAND_VS_STATIC_DIAGNOSTIC`):** **`FALSIFIED`**
- **Uncapped Top-Saliency OOD Degradation Check (`H_F9_UNCAPPED_DEGRADATION_CHECK`):** **`CONFIRMED`**
- **Hardware & Model:** `NVIDIA GeForce RTX 4090` (driver `616.92`, raw GPU UUID redacted: `True`), `luka0x12/Lyra-326M-base` rev `0f82e0954e2b` (`326,160,384` parameters, `bf16` autocast: `True`).

At a matched 20 Hz NVML energy budget of `15000.0 J` per arm across 3 seeds (`1332, 1333, 1334`), Arm 4 (`sliding_band_lamppost`) achieved held-out ID loss `2.4784 +/- 0.0146 nats` compared to `2.2252 +/- 0.0058 nats` for Arm 1 (`full_corpus`, paired delta `+0.2531 nats`, wins `0/3`) and `2.4292 +/- 0.0230 nats` for Arm 2 (`uncapped_top_saliency`, paired delta `+0.0492 nats`, wins `0/3`). On the strictly blind OOD glue suite (GSM8K + MMLU), Arm 4 shifted by `-0.0230 nats` vs Full Corpus and `+0.0541 nats` vs Frozen Base (pre-registered regression ceiling: `+0.0500 nats`).

## Experimental Setup and Provenance

- **Identical Starting Weights:** All 4 arms reset to exact `init_weights_sha256` prefix `683f7af8461315e8` before each seed (`init_parity_ok=True`).
- **Strictly Disjoint Real Open Corpora:** `ID_TRAIN` (`wikitext-2-raw-v1` train + `mbpp` train/prompt, `3837` chunks of `256` tokens), `ID_VAL_CALIB` (`119` chunks, used exclusively for Arm 4 `grad L_val` refresh), `ID_TEST` (`wikitext`: `200`, `mbpp`: `200`), and `BLIND_OOD_GLUE` (`gsm8k`: `200`, `mmlu`: `200`). Cross-split overlap count: `0`.
- **20 Hz NVML Measurement Integrity:** Max Joule relative deviation across all runs: `0.542%`, min arm wall time: `59.45 s`, min NVML samples per arm: `692`, max two-sided endpoint boundary error: `0.5817%`, NaN runs: `0`.

## Main Matched-Joule Results (3-Seed Mean +/- Std)

| Condition | ID Loss (nats) | ID WikiText | ID MBPP | Blind OOD Loss (nats) | OOD Delta vs Base | NVML Joules (J) | Wall (s) | Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Frozen Base | 2.8485 | 3.5163 | 2.1807 | 2.5254 | +0.0000 | 0.0 | 0.00 | 0 |
| Arm 1: Full Corpus | 2.2252 +/- 0.0058 | 2.8880 +/- 0.0057 | 1.5624 +/- 0.0097 | 2.6024 +/- 0.0038 | +0.0771 | 15038.5 +/- 10.8 | 62.63 | 501.7 |
| Arm 2: Uncapped Top-Saliency | 2.4292 +/- 0.0230 | 2.8718 +/- 0.0064 | 1.9865 +/- 0.0485 | 2.6184 +/- 0.0163 | +0.0930 | 15037.2 +/- 22.4 | 60.78 | 346.3 |
| Arm 3: Static Band Cap | 2.3850 +/- 0.0117 | 2.8795 +/- 0.0062 | 1.8906 +/- 0.0217 | 2.5989 +/- 0.0238 | +0.0735 | 15041.9 +/- 4.8 | 61.13 | 343.3 |
| Arm 4: Sliding Band + Sparse CF | 2.4784 +/- 0.0146 | 2.8776 +/- 0.0014 | 2.0792 +/- 0.0306 | 2.5795 +/- 0.0079 | +0.0541 | 15042.0 +/- 34.2 | 95.85 | 203.3 |

## Paired Comparisons and Sparse Counterfactual Lamppost Telemetry

| Comparison | Mean Delta (nats) | 95% Student-t CI (nats) | Seeds Better |
|---|---:|---|---:|
| Arm 4 vs Arm 1 Full Corpus (ID) | +0.2531 | [+0.2274, +0.2789] | 0/3 |
| Arm 4 vs Arm 2 Uncapped (ID) | +0.0492 | [+0.0241, +0.0743] | 0/3 |
| Arm 4 vs Arm 3 Static Band (ID) | +0.0933 | [+0.0812, +0.1054] | 0/3 |
| Arm 4 vs Arm 1 Full Corpus (Blind OOD) | -0.0230 | [-0.0346, -0.0114] | 3/3 |
| Arm 2 Uncapped vs Arm 4 (Blind OOD) | +0.0389 | [+0.0126, +0.0653] | 3/3 worse |

- **Arm 4 Counterfactual Trigger Rate (`p_trig`):** `13.95% +/- 0.75%` of scored candidates (target band `[5%, 30%]`).
- **SNARK-Kill Breakdown:** `453.0` high-loss spikes probed per seed; `209.7` SNARK-killed (`<grad L(x), grad L_val> <= 0`, kill rate `46.28%`) and `243.3` admitted with zero-waste gradient reuse.
- **Mean Probe Alignment Dot Product:** `+0.341854` across `8.3` `ID_VAL_CALIB` reference refreshes per seed.

## Pre-Registered Binary Clause Audit

| Gate | Clause | Result |
|---|---|---|
| `H_F9_PRIMARY_MATCHED_JOULE` | `C1_matched_joules_nvml` | PASS |
| `H_F9_PRIMARY_MATCHED_JOULE` | `C2_sparse_trigger_and_snark_kill` | PASS |
| `H_F9_PRIMARY_MATCHED_JOULE` | `C3_beats_full_corpus_id` | FAIL |
| `H_F9_PRIMARY_MATCHED_JOULE` | `C4_beats_uncapped_top_id` | FAIL |
| `H_F9_PRIMARY_MATCHED_JOULE` | `C5_blind_ood_glue_le_0p05_nats` | FAIL |
| `H_F9_PRIMARY_MATCHED_JOULE` | `C6_disjoint_and_init_parity` | PASS |
| `H_F9_BAND_VS_STATIC_DIAGNOSTIC` | `C1_matched_joules_nvml` | PASS |
| `H_F9_BAND_VS_STATIC_DIAGNOSTIC` | `C2_sparse_trigger_and_snark_kill` | PASS |
| `H_F9_BAND_VS_STATIC_DIAGNOSTIC` | `C5_blind_ood_glue_le_0p05_nats` | FAIL |
| `H_F9_BAND_VS_STATIC_DIAGNOSTIC` | `C6_disjoint_and_init_parity` | PASS |
| `H_F9_BAND_VS_STATIC_DIAGNOSTIC` | `D1_beats_static_band_id` | FAIL |
| `H_F9_UNCAPPED_DEGRADATION_CHECK` | `C6_disjoint_and_init_parity` | PASS |
| `H_F9_UNCAPPED_DEGRADATION_CHECK` | `U1_uncapped_ood_worse_than_static` | PASS |
| `H_F9_UNCAPPED_DEGRADATION_CHECK` | `U2_uncapped_ood_worse_than_sliding_cf` | PASS |

## Mechanism and Scope Limitations

1. **Matched-Joule Overhead Accounting:** Arm 1 (`full_corpus`) spends every Joule on direct AdamW updates, whereas Arms 2 to 4 pay real forward-scoring Joules on `pool_size = 16` candidates and Arm 4 additionally pays real backward Joules on `p_trig` spike probes plus periodic `ID_VAL_CALIB` refreshes. Any net ID gain or deficit therefore reflects true wall-energy ROI rather than step-count illusions.
2. **Single-Scale Scope:** Measurements cover pinned `luka0x12/Lyra-326M-base` at `seq_len = 256` on WikiText-2 + MBPP with GSM8K + MMLU blind OOD glue (`certifies_zero_unknowns: false`). Behavior at larger parameter scales, longer contexts, or noisy web-scrape streams requires separate prospective runs.

## Figure

![Study 1332 Matched-Joule Saliency Band and Counterfactual Lamppost Results](../figures/fig_monad_saliency_lamppost_1332.png)
