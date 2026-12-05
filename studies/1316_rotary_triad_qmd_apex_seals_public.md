# Study 1316 Report: Reciprocating Piston MoE vs Continuous Skew-Symmetric Diad and QMD-Apex-Sealed Rotary Triad Ring

## 1. Headline Result and Verdict Table

All four pre-registered binary kill-switches (`H_ROT1` through `H_ROT4`) are **FALSIFIED** across 3 seeds (`1316`, `1317`, `1318`) on a single RTX 4090 GPU (`2,777.01 s` total wall time, `0` NVML transient polling errors, `certifies_zero_unknowns = false`). Under strict parameter parity (`<= 10.101 MB` live GPU residency), fair `D0_STRUCT` pretraining for every arm, unified fused PyTorch SDPA, and zero external teachers, continuous skew-rotor coupling neither prevents representational collapse nor breaks the depth-4 Transformer non-abelian state-tracking barrier, and every modular or rotary architecture incurs a large low-RPM latency and energy wall against a fair dense trunk.

![Study 1316 4-Panel Empirical Results](../figures/fig_rotary_triad_qmd_apex_seals_1316.png)

| Kill-Switch | Pre-Registered Gate | Measured 3-Seed Result | Verdict | Primary Breaking Cliff Exposed |
|---|---|---|---|---|
| `H_ROT1` (Anti-Equilibrium `K_eff`) | `Arm 4 > Arm 1` (3/3 seeds, 95% CI > 0) AND `Arm 3, Arm 4 >= 2.20` with zero teacher | `Arm 4 = 1.198 +/- 0.131`, `Arm 3 = 1.366 +/- 0.033`, `Arm 1 = 1.271 +/- 0.464` (diff `-0.073`, 2/3 wins) | **FALSIFIED** | Cyclic skew rotors alone collapse onto ~1 dominant chamber in layers 2–3 (`K_eff` drops further to `1.114` at `omega = 4.0`). |
| `H_ROT2` (Apex-Seal Blowby) | `Arm 3 bleed >= 2.00 pp`, `Arm 4 bleed <= 0.50 pp` (3/3), `Arm 4 D2' >= 50.0%` & `>= 0.80x Arm 3` | `Arm 3 = 2.63 +/- 0.24 pp`, `Arm 4 = 1.12 +/- 0.85 pp` (3/3 wins, `-1.51 pp`), `Arm 4 D2' = 3.87%` (`0.516x Arm 3`) | **FALSIFIED** | Trained `D0` stem compresses OOD `CALC2` into preserved tail (`clean_separation = false` in 3/3 seeds); `Arm 1` Piston MoE hits `0.31 pp`. |
| `H_ROT3` (Stateful Crossover) | Suite B `Arm 4 - Arm 1 >= +2.00 pp` (3/3) AND lower Suite B `J/solve` (3/3) | Suite B `Arm 4 = 1.64%`, `Arm 1 = 1.36%` (`+0.28 pp`, chance `1.56%`); `J/solve`: `0.3786` vs `0.6856` (3/3 lower) | **FALSIFIED** | All 5 depth-4 causal Transformers stall at exact `1.56%` `D_4 wr C_2` chance across `L = 8..64` (depth-axis rotors do not escape `TC^0`). |
| `H_ROT4` (Hardware Wall) | `Arm 4 <= +20%` latency AND `<= 1.15x` NVML Joules vs Mono & Piston (`n >= 100` NVML samples) | vs Mono: `+425.84%` / `2.180x` (Suite A), `+320.43%` / `2.355x` (Suite B); vs Piston: `-9.19%` / `0.817x` (A), `-26.91%` / `0.691x` (B); `min_n = 87` | **FALSIFIED** | Severe small-kernel launch wall vs fair dense Mono; `Arm 4` beats real zero-cache `int3` Piston MoE on latency and Joules. |

## 2. Anti-Confound and Pre-Execution Lock Verification

All seven pre-execution artifacts (`PRE_REGISTERED_1316.md` plus all six Python modules including `plot_1316.py`) were sealed at `2026-12-05T18:54:28Z` before GPU execution and verified byte-identical before and after the RTX 4090 run (`PRE_EXECUTION_CODE_SHA256.txt`).

- **Unified Fused Attention:** AST inspection of `model_1316.py` confirmed `1` shared `F.scaled_dot_product_attention` call site used by all five arms, `0` `torch.bmm` calls, `0` `masked_fill` calls, `0` `_eval_w_cache` references, and `0` `.tolist()` host synchronization calls.
- **Parameter and Live Tensor Parity:** Every arm satisfied `live_tensor_residency_bytes == persistent_storage_bytes` and `live_bytes <= Arm 0 Mono` (`10,101,248 B`): `Arm 0` (`2,525,312` params, `10.101 MB`), `Arm 1` (`2,344,493` packed params, `9.458 MB`), `Arm 2` (`2,501,520` params, `10.006 MB`), `Arm 3` (`2,420,792` params, `10.067 MB`), and `Arm 4` (`2,420,792` params, `10.067 MB`).
- **Real `int3` Runtime Bit-Unpacking:** `Arm 1` executed `2,944–3,744` real `dequantize_from_bitpack()` calls per benchmark window with zero FP32 cache and `0.00e+00` maximum difference between sparse grouped and exact masked evaluation across all 3 seeds.
- **Exact `SO(192)` Skew Orthogonality and Molt Immutability:** Both `Arm 2` and `Arm 3/4` verified `A^T = -A` (`0.0` error) and `R^T R = I`, `det(R) = +1` across all six `omega` values. All untouched cylinders, chambers, and frozen `D0` trunks passed exact SHA-256 immutability (`zero_weight_mutations = true` in 3/3 seeds).
- **Fair `D0_STRUCT` Pretraining:** Both dense `Arm 0` and the shared `Arms 1–4` trunk generalized well above the `0.0012%` 4-register chance floor: `Arm 0` averaged `51.77%` (`52.90%`, `55.00%`, `47.40%`) and the shared trunk averaged `53.73%` (`54.60%`, `55.90%`, `50.70%`).

## 3. Suite A Static Multi-Domain and Live `D2'` Molt Results

On static multi-domain execution, the unfrozen fair `D0`-pretrained `Arm 0` (Mono Dense) outperformed every frozen-trunk modular and rotary architecture by more than `8 pp` and achieved `4x–6x` lower energy per solve. Among frozen-trunk arms, `Arm 4` (QMD-Apex-Sealed Triad) beat `Arm 1` (Inline-6 Piston MoE) on pre-molt exact accuracy (`+1.66 pp`) and `J/solve` (`-34%`), while `Arm 1` achieved the lowest untouched-domain molt bleed (`0.31 pp`).

| Arm | Pre-Molt Exact Acc (%) | Post-Molt Exact Acc (%) | Preserved Bleed (pp) | `D2'` Exact Acc (%) | Suite A `J/solve` |
|---|---:|---:|---:|---:|---:|
| Arm 0 Mono Dense (retrain ref) | `16.73 +/- 1.74` | `14.13 +/- 1.36` | `1.53 +/- 2.03` | `10.43 +/- 1.10` | `0.0106` |
| Arm 1 Inline-6 Piston MoE | `6.97 +/- 0.28` | `5.05 +/- 0.24` | `0.31 +/- 0.16` | `2.77 +/- 0.76` | `0.0671` |
| Arm 2 Skew-Symmetric Diad (`K=2`) | `7.59 +/- 0.60` | `4.27 +/- 0.24` | `3.24 +/- 0.31` | `7.17 +/- 0.95` | `0.0410` |
| Arm 3 Unsealed Triad (`K=3`) | `7.17 +/- 0.29` | `4.48 +/- 0.68` | `2.63 +/- 0.24` | `7.50 +/- 2.46` | `0.0477` |
| Arm 4 QMD-Sealed Triad (`K=3`) | `8.62 +/- 0.48` | `5.48 +/- 0.17` | `1.12 +/- 0.85` | `3.87 +/- 0.15` | `0.0443` |

### Apex-Seal Stiffness vs Rank Breaking-Cliff Decomposition

Sweeping seal stiffness `alpha` (at `rank = 32`) and SVD projection rank `r` (at `alpha = 1.0`) on the post-molt `Arm 4` model isolates where the seal works and where it fails:

| Sweep Parameter | Setting | Preserved Bleed (pp) | `D2'` Exact Acc (%) | Post-Molt Acc (%) |
|---|---|---:|---:|---:|
| Seal Stiffness `alpha` (`rank = 32`) | `0%` (`alpha = 0.00`) | `3.11 +/- 0.25` | `2.77` | `3.72` |
| Seal Stiffness `alpha` (`rank = 32`) | `25%` (`alpha = 0.25`) | `3.22 +/- 0.84` | `3.03` | `3.70` |
| Seal Stiffness `alpha` (`rank = 32`) | `50%` (`alpha = 0.50`) | `3.32 +/- 0.86` | `3.13` | `3.65` |
| Seal Stiffness `alpha` (`rank = 32`) | `75%` (`alpha = 0.75`) | `2.28 +/- 0.76` | `3.73` | `4.58` |
| Seal Stiffness `alpha` (`rank = 32`) | `100%` (`alpha = 1.00`) | `1.12 +/- 0.85` | `3.87` | `5.48` |
| Orthogonal Rank `r` (`alpha = 1.0`) | `rank = 0` | `1.20 +/- 0.92` | `3.77` | `5.40` |
| Orthogonal Rank `r` (`alpha = 1.0`) | `rank = 8` | `1.17 +/- 0.81` | `3.90` | `5.46` |
| Orthogonal Rank `r` (`alpha = 1.0`) | `rank = 16` | `1.22 +/- 0.82` | `3.80` | `5.39` |
| Orthogonal Rank `r` (`alpha = 1.0`) | `rank = 32` | `1.12 +/- 0.85` | `3.87` | `5.48` |
| Orthogonal Rank `r` (`alpha = 1.0`) | `rank = 64` | `1.12 +/- 0.76` | `3.73` | `5.45` |

**Failure mechanism (`H_ROT2`):** Three effects combine. First, almost all blowby suppression (`3.32 pp -> 1.12 pp`, a `2.8x` drop from `alpha = 0%`) comes from the Room-B conformal boundary gate and orthogonal `Q_c` partition engaging above `alpha = 0.75`, whereas post-hoc SVD projection rank `r` (`0` to `64`) changes bleed by only `0.08 pp`. Second, full `D0_STRUCT` stem training compressed the unseen dialect token `CALC2` into the preserved structural manifold (`clean_separation = false` in 3/3 seeds), causing seed-to-seed residual bleed (`0.60`, `2.10`, `0.67 pp`) and partially gating out true `D2'` samples (`3.87%` vs `7.50%` unsealed). Third, `Arm 1` achieved `0.31 pp` bleed because its dedicated trained `int3` router isolated `CALC2` onto a single discrete cylinder without sharing a residual manifold.

## 4. Suite B Non-Commutative Stateful Wall and `omega` Breaking Cliff

On Suite B (`D_4 wr C_2`, `64` exact states, `10/15` strictly non-commutative generator pairs, exact 4-register chance `1.5625%`, per-slot chance `37.50%`), every architecture failed to learn above random chance at every tested length `L in {8, 16, 32, 64}`:

| Arm | Pooled Exact (%) | `L = 8` (%) | `L = 16` (%) | `L = 32` (%) | `L = 64` (%) | Pooled Slot (%) | Suite B `K_eff(PR)` | Suite A `K_eff(PR)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arm 0 Mono Dense | `1.45 +/- 0.11` | `1.23` | `1.60` | `1.40` | `1.57` | `37.43` | — | — |
| Arm 1 Piston MoE (`K=6`) | `1.36 +/- 0.25` | `1.17` | `1.43` | `1.43` | `1.40` | `37.66` | `1.271 +/- 0.464` | `4.474` |
| Arm 2 Skew Diad (`K=2`) | `1.71 +/- 0.10` | `2.17` | `1.57` | `1.57` | `1.53` | `37.63` | `1.106 +/- 0.086` | `1.645` |
| Arm 3 Unsealed Triad (`K=3`) | `1.63 +/- 0.10` | `1.77` | `1.80` | `1.73` | `1.23` | `37.49` | `1.366 +/- 0.033` | `1.823` |
| Arm 4 QMD-Sealed Triad (`K=3`) | `1.64 +/- 0.17` | `1.63` | `1.33` | `1.63` | `1.97` | `37.44` | `1.198 +/- 0.131` | `1.068` |

### Depth Profile and Angular Velocity `omega` Sweep

| `omega` (rad/layer) | Arm 4 Triad Trained Acc (%) | Arm 4 Triad `K_eff(PR)` | Arm 2 Diad Trained Acc (%) | Arm 2 Diad `K_eff(PR)` | Arm 4 Infer-Perturb Acc (%) |
|---:|---:|---:|---:|---:|---:|
| `0.00` | `1.50` | `1.382` | `1.38` | `1.196` | `1.57` |
| `0.25` | `1.70` | `1.285` | `1.71` | `1.232` | `1.58` |
| `0.50` | `1.52` | `1.394` | `1.52` | `1.023` | `1.58` |
| `1.00` | `1.44` | `1.261` | `1.62` | `1.174` | `1.64` |
| `2.00` | `1.56` | `1.201` | `1.65` | `1.046` | `1.50` |
| `4.00` | `1.50` | `1.114` | `1.45` | `1.116` | `1.53` |

**Failure mechanisms (`H_ROT1` and `H_ROT3`):**

1. **Constant-depth `TC^0` barrier:** Exact `SO(192)` skew rotors act across the 3 Transformer layers rather than recurrently along the token sequence axis (`L = 8..64`). Without sequential recurrence or intermediate state supervision, a 4-layer causal Transformer cannot evaluate nested non-abelian dihedral reflections and swaps even at `L = 8`.
2. **Depth-wise chamber collapse without external teachers:** On Suite B, `Arm 3` dropped from `K_eff = 1.815` in layer 1 to `1.065` in layer 2 and `1.217` in layer 3; `Arm 4` dropped from `1.533` in layer 1 to `1.019` in layer 2 and `1.042` in layer 3 even though `Q_c` enforced exact `0.000` off-diagonal cosine similarity. Increasing `omega` from `0.50` to `4.00` monotonically worsened collapse (`1.394 -> 1.114`). `Arm 1` Piston MoE also collapsed on 2/3 seeds (`K_eff = 1.00`, `1.01`, routing `256/256` and `252/256` tokens into a single hot cylinder despite `aux_loss_weight = 0.01`).

## 5. Hardware Efficiency Frontier and 20 Hz NVML Energy Audit

All 30 sustained mixed-batch inference windows (`5.20–5.34 s` each, `0` NVML transient errors) achieved exact `span_coverage_ratio = 1.0000`, `both_ends_bracketed = true`, and effective polling rate `16.72–22.10 Hz` (`>= 15.0 Hz`). Five of 30 windows recorded `87–99` samples (`min_n_samples = 87`, caused by `16.72 Hz * 5.20 s`), tripping the pre-registered `n >= 100` telemetry leg independently of the latency and Joule failures.

| Arm | Suite A Lat (ms) | Suite A Lat vs Mono | Suite A `J/1000` | Suite A `J` Ratio | Suite B Lat (ms) | Suite B Lat vs Mono | Suite B `J/1000` | Suite B `J` Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arm 0 Mono Dense | `2.35 +/- 0.36` | `0.00%` | `1.754 +/- 0.108` | `1.000x` | `2.33 +/- 0.07` | `0.00%` | `2.625 +/- 0.022` | `1.000x` |
| Arm 2 Skew Diad | `6.74 +/- 0.05` | `+186.8%` | `3.100 +/- 0.031` | `1.767x` | `6.29 +/- 0.19` | `+170.0%` | `4.582 +/- 0.065` | `1.746x` |
| Arm 3 Unsealed Triad | `8.22 +/- 0.40` | `+249.8%` | `3.415 +/- 0.198` | `1.947x` | `8.33 +/- 0.24` | `+257.5%` | `5.455 +/- 0.151` | `2.078x` |
| Arm 4 QMD-Sealed Triad | `12.28 +/- 1.40` | `+425.84%` | `3.813 +/- 0.146` | `2.180x` | `9.78 +/- 0.46` | `+320.43%` | `6.182 +/- 0.226` | `2.355x` |
| Arm 1 Piston MoE (`int3`) | `13.60 +/- 0.73` | `+478.7%` | `4.668 +/- 0.175` | `2.661x` | `13.47 +/- 1.18` | `+478.1%` | `9.045 +/- 0.982` | `3.446x` |

**Failure mechanism (`H_ROT4`):** At `2.5M` parameters on an RTX 4090, a dense FFN (`Arm 0`) finishes a 256-sample forward pass in `2.33–2.35 ms`. Every multi-chamber or routed variant runs into eager kernel-launch overhead: `Arm 2` pays `3x` `torch.linalg.solve` (`+170%–187%`), `Arm 3` adds a third chamber (`+250%–258%`), `Arm 4` adds Room-B apex-seal projections (`+320%–426%`, `2.18x–2.36x` Joules), and `Arm 1` pays BOTH eager PyTorch `int3` bit-unpacking (`2,944–3,744` calls/window) AND hot-cylinder overload from Top-1 collapse (`piston_max_bucket_occ = 190, 256, 252`), making `Arm 4` faster (`-9.19%` Suite A, `-26.91%` Suite B) and lower energy (`0.817x` Suite A, `0.691x` Suite B) than un-fused `int3` Piston MoE while still losing decisively to fair dense Mono.

## 6. Verification, Coverage, and Scope Limitations

- **Zero-Mock, Zero-Pragma Dual Coverage (`test_and_coverage_1316.json`):** `10/10` real CPU tests passed in fresh subprocesses with `0` mocks and `0` coverage pragmas: `98.07%` combined across the four core modules (`domains_1316.py`: `98.94%`, `model_1316.py`: `98.49%`, `analysis_1316.py`: `99.17%`, `plot_1316.py`: `95.87%`) and `96.38%` across all five Python modules including `run_4090_1316.py` (`92.21%`).
- **Figure Verification (`figure_verify_1316.json`):** `fig_rotary_triad_qmd_apex_seals_1316.png` passed exact `300.0 DPI` (`4620 x 3300 px`), `0` PNG text chunks, `0` text-text overlaps, `0` text-spine overlaps, `0` clipped texts across `113` audited text elements, byte-exact deterministic regeneration, and mutated-JSON reactivity.
- **Limitations:** First, Suite B tested constant-depth Transformers without recurrent state propagation; a sequential skew-rotor scan along the token axis (matched against a recurrent dense baseline) was outside this architecture family. Second, hardware timings reflect eager PyTorch without fused CUDA kernels for `int3` bit-unpacking, grouped MoE GEMM, or `SO(192)` Cayley solves; custom fused kernels could shift the hardware ratios at larger hidden widths. Third, `5/30` NVML windows sampled `87–99` points (`5.2 s` at `16.7–19.0 Hz`); extending windows to `6.5 s` guarantees `>= 100` samples even at `16 Hz`.
