# Study 1341 (Fuse F17): Lyra Twin-Candle Zero-Point Replication

## Executive Verdict

- **Fuse ID:** `F17_1341_LYRA_TWIN_CANDLE_ZERO_POINT` (prior: `ASSUME_FALSE`, `certifies_zero_unknowns: false`)
- **Settlement:** **`COLLAPSE_FLAT`** (primary binary outcome: **`NOT_UP_HOLD_OR_COLLAPSE`**)
- **Conjunctive Gate Summary (Both Twins Required for UP):** `G1_HELMHOLTZ_CURL=PASS`, `G2_RADIAL_INVARIANCE=FAIL`, `G3_WIDTH_NORM_ANISOTROPY_PARITY=FAIL`, `G4_HP1_VS_STOPPING_AND_ENERGY=PASS`
- **Failed Gates:** `G2_RADIAL_INVARIANCE, G3_WIDTH_NORM_ANISOTROPY_PARITY` | **Collapse Triggers:** `smollm2_360m:G3_aniso_ratio_outside_0p5_2p0, pythia_410m_deduped:G2_radial_flip_gt_0pct, pythia_410m_deduped:G3_aniso_ratio_outside_0p5_2p0`
- **Hardware & Hygiene:** `NVIDIA GeForce RTX 4090` (driver `616.92`, runtime dtype `bfloat16`, raw GPU UUID redacted: `True`, cold/warm idle `5.657 W` / `23.550 W`, ephemeral weights retained on exit: `0 B`).
- **Corpus Provenance:** Exact 32-prefix Study 1333 corpus (`sha256 = 725bb3323bb490da9e29dd454d3d31ba5a8e90af218bc693d1d039e39664a42d`, `matches_study_1333 = true`).

## 1. Specimen Geometry, Width-Normalized Anisotropy, and Radial Gauge

| Specimen | Role | Params | `d` | Head Aniso Med (`x`) | Head Med / `sqrt(d)` (Ratio vs Lyra) | Mid Aniso Med (`x`) | Mid Med / `sqrt(d)` (Ratio vs Lyra) | Radial Flips (`%`) | Radial Max Shift |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Lyra-326M-Instruct` | `reference_candle` | 326,160,384 | 1024 | 94.28 | 2.946 (1.00x) | 47.75 | 1.492 (1.00x) | 0.00% | 0.125000 |
| `SmolLM2-360M` | `twin_rmsnorm_swiglu_gqa` | 361,821,120 | 960 | 44.99 | 1.452 (0.49x) | 27.69 | 0.894 (0.60x) | 0.00% | 0.179688 |
| `pythia-410m-deduped` | `twin_layernorm_gelu_parallel` | 405,334,016 | 1024 | 83.12 | 2.597 (0.88x) | 23.01 | 0.719 (0.48x) | 6.25% | 0.062500 |

## 2. Real `W_Q^T W_K` Helmholtz Curl and 3-Channel Break Detection

| Specimen | Attn Layers / Heads | Mean Curl Energy (`%`) | Curl Range (`%`) | Scalar Catch (`%`) | Helmholtz Catch (`%`) | 3-Channel Catch (`%`) | Clean-Hum FP (`%`) | Huang Reversal (`%`) |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `Lyra-326M-Instruct` | 24 / 384 | 46.03% | 4.33%-50.60% | 25.0% | 75.0% | 100.0% | 0.00% | 37.50% |
| `SmolLM2-360M` | 32 / 480 | 47.07% | 13.94%-63.81% | 25.0% | 75.0% | 100.0% | 0.00% | 78.12% |
| `pythia-410m-deduped` | 24 / 384 | 47.42% | 10.18%-56.34% | 25.0% | 75.0% | 100.0% | 0.00% | 62.50% |

## 3. Zero-Decode `H(p1)` vs Stopping Energy and NVML Energy Accounting

| Specimen | `H(p1)` AUROC | Stopping-Energy AUROC | `H(p1) - Stop` | Boundary-KLD AUROC | Gen Tokens | Net `J/tok` (vs Lyra) | Arm NVML (`Hz`) | Transient Errors | Weight SHA / Toggle-OFF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Lyra-326M-Instruct` | 0.6823 | 0.5000 | +0.1823 | 0.3542 | 581 | 1.1436 (1.00x) | 23.61 | 0 | PASS / PASS |
| `SmolLM2-360M` | 0.9010 | 0.7135 | +0.1875 | 0.6198 | 1024 | 1.4516 (1.27x) | 24.33 | 0 | PASS / PASS |
| `pythia-410m-deduped` | 0.5781 | 0.3229 | +0.2552 | 0.5156 | 1024 | 0.8011 (0.70x) | 24.11 | 0 | PASS / PASS |

- **Simpson Audit:** pooled unnormalized stopping-energy AUROC = `0.4983`, pooled within-model z-scored AUROC = `0.5098`, mean within-model AUROC = `0.5121`.

## 4. Per-Twin Conjunctive Gate Audit (`G1..G4` and Collapse Boundaries)

| Twin Specimen | `G1` Curl & 3-Ch | `G2` Radial | `G3` Width-Norm Aniso | `G4` `H(p1)` & Energy | Collapse Flags |
|---|---|---|---|---|---|
| `SmolLM2-360M` | PASS | FAIL | FAIL | PASS | `G3_aniso_ratio_outside_0p5_2p0` |
| `pythia-410m-deduped` | PASS | FAIL | FAIL | PASS | `G2_radial_flip_gt_0pct, G3_aniso_ratio_outside_0p5_2p0` |

## 5. Scope, Integrity, and Upstream Credits

1. **Zero-Mutation Verification:** All three specimens ran under identical pre/post chunked parameter SHA-256 checks (`Lyra-326M-Instruct` used temporary zero-mutation FP32-upcast `RMSNorm` hooks during mid-layer autograd) and zero-diff toggle-OFF hook identity verification.
2. **Weight Retention Compliance:** All three checkpoints were staged ephemerally and deleted unconditionally on exit (`ephemeral_weights_retained_bytes = 0`).
3. **Scope Boundary:** Results cover `32` deterministic prefixes (`max_new_tokens = 32`) on three clean small pretrained/instruct checkpoints (`326M` to `410M`) and do not certify untested architectures or larger scales (`certifies_zero_unknowns = false`).
4. **Upstream Credits:** `luka0x12/Lyra-326M-Instruct` (Lyra authors), `HuggingFaceTB/SmolLM2-360M` (Hugging Face SmolLM team, Apache-2.0), and `EleutherAI/pythia-410m-deduped` (EleutherAI, Apache-2.0).

## Figure

![Study 1341 Lyra Twin-Candle Zero-Point Replication](../figures/fig_lyra_twin_candle_1341.png)
