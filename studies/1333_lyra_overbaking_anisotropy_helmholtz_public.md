# Real-Weight Overbaking Anisotropy, Helmholtz Curl, Entry-82 KPE Localization, and Units of Lyra (Study 1333)

**Fuse Settlement (`F10_1333_F3V2_LYRA_OVERBAKING_ANISOTROPY_HELMHOLTZ`):** `COLLAPSE_FLAT`
**Prior:** `ASSUME_FALSE` | **Zero-Unknowns Certification:** `certifies_zero_unknowns = false`
**Authoritative Execution:** Run 2 (isolated V100 run, exit `0`, `1x Tesla V100-PCIE-32GB`, FP16, `820.09 s` active measurement across 6 checkpoints, `57,390.95 J` total net NVML energy, strict RFC 8259 JSON with `0` non-finite entries).

---

## 1. Executive Summary and Kill-Switch Verdicts

Across 6 real pretrained, SFT, and RLVR checkpoints spanning the Study 1238 Overbaking Spectrum (`32` fixed prompts per model, `192` prompt evaluations, `136` full-attention layers, `2,688` attention heads, `600` real-weight injected breaks plus `150` clean-hum controls, and continuous 20 Hz NVML metering), two geometric hypotheses confirmed and one localization hypothesis falsified, settling Fuse `F10_1333` to `COLLAPSE_FLAT`.

| Hypothesis | Pre-Registered Gate | Observed Value | Verdict |
|---|---|---|---|
| `H_1333_1_ANISOTROPY` | Overbaked mean break anisotropy >= `5.0x`, relative ratio vs `1.0 Lyra` >= `2.0x`, radial shift <= `0.05` (`0%` break) | Head mean `613.34x`, mid mean `913.26x`, mid ratio vs `1.0 Lyra` `7.47x`, stiffness ratio `7.86x`, Spearman vs rung `+0.638` (head) / `+0.754` (mid), max radial shift `0.0195` (`0.0%` break) | `CONFIRMED` |
| `H_1333_2_HELMHOLTZ_MERKLE` | Mean real `W_Q^T W_K` skew energy >= `25%`, 3-channel catch >= `95%`, gain over scalar >= `50 pp`, clean-hum FP <= `1%` | Mean skew `46.38%` across `2,688` heads, Huang sign reversal `59.89%`, Scalar `25.0%` vs Helmholtz `75.0%` vs Helmholtz+Merkle `100.0%` (`+75.0 pp`), clean-hum FP `0.0%` | `CONFIRMED` |
| `H_1333_3_KPE_LOCALIZATION` | Stopping energy or boundary-KLD beats random (`AUROC >= 0.55`) and beats single-pass Shannon entropy baseline `H(p1)` | Stopping energy `0.5382`, boundary-KLD `0.4375`, combined `0.4722` vs single-pass entropy baseline `0.7673` (loses on `6/6` models) | `FALSIFIED` |
| `H_1333_4_LYRA_TAX_AND_INTEGRITY` | `6/6` weight SHA-256 unchanged, `6/6` toggle-OFF bitwise exact (`0.0` FP64 KLD), min arm NVML >= `15.0 Hz`, valid `1.0 Lyra` candle | `6/6` weight SHA-256 identical, `6/6` toggle-OFF `0` uint16 diffs and `0.0` KLD, min arm NVML `18.49 Hz` (`0` transient errors), candle `292.13 J` | `PASS` |
| `F10_1333_SETTLEMENT` | Disjunctive collapse if overbaked anisotropy < `2x` Lyra OR Entry-82 fails to beat random/entropy baselines | `H_1333_3` falsified (`0.5382 < 0.55` and `< 0.7673`) -> `collapse_flat_triggered = true`, `up_ratchet_eligible = false` | `COLLAPSE_FLAT` |

**Core engineering takeaway:** Real Transformer weights exhibit `> 118x` break-radius anisotropy at both the output head and middle residual stream, `43.4%–48.1%` non-conservative `W_Q^T W_K` Helmholtz curl energy across every architecture tested, and `100%` break recall under 3-channel Helmholtz plus SHA-256 Merkle verification versus `25%` for scalar radial norms. However, Entry-82 stopping energy and boundary-KLD spikes fail as KPE curvature localizers (`0.5382` and `0.4375` mean AUROC) because all three overbaked models saturate the 32-token cap on `32/32` prompts, erasing stopping-energy variance while burning `6.56–12.36 Units of Lyra` per suite. A single forward-pass Shannon entropy read `H(p1)` localizes top-quartile stiffness at `0.635–0.870` AUROC (`0.7673` mean) with zero autoregressive decode cost.

![Study 1333 four-panel summary](../figures/fig_lyra_overbaking_anisotropy_1333.png)

---

## 2. Real-Weight Anisotropy, Width Deconfounding, and Slice Divergence

All six checkpoints were evaluated on the identical 32-prompt deterministic corpus (`corpus_fingerprint = 725bb3323bb490da9e29dd454d3d31ba5a8e90af218bc693d1d039e39664a42d`: `16` `factual_structured` and `16` `reasoning_boundary`). At each prompt, exact FP32 top-16 Jacobian SVD (`L_max`, `kappa_spec`, `eff_rank`), HVP top-16 cross-entropy Hessian `lambda_max`, exact radial RMSNorm gauge shift at `d = 16 ||h||`, head break-radius bisection (`v_margin`, `v_max`, and `8` isotropic directions), and mid-layer multi-block break-radius bisection (`v_mid_margin` and `4` isotropic directions) were measured.

| Checkpoint (Rung) | Params | `d` | Head Aniso Mean / Med (`x`) | Head Aniso / `sqrt(d)` | Mid Aniso Mean / Med (`x`) | Mid Aniso / `sqrt(d)` | Stiffness Mean / Med | `kappa_spec` | Radial Max Shift (`0%` brk) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Lyra-326M-Base` (`R0.0`) | 326M | 1024 | 226.66 / 95.73 | 7.08 | 138.57 / 47.39 | 4.33 | 840.56 / 281.21 | 3.28 | 0.0156 |
| `Lyra-326M-Instruct` (`R0.5`, Candle) | 326M | 1024 | 176.25 / 78.78 | 5.51 | 122.18 / 41.33 | 3.82 | 631.87 / 155.58 | 3.36 | 0.0156 |
| `Qwen2.5-0.5B` (`R1.0`) | 494M | 896 | 187.90 / 74.10 | 6.28 | 118.59 / 56.85 | 3.96 | 670.05 / 276.66 | 2.85 | 0.0195 |
| `Qwen2.5-7B-Instruct` (`R2.0`) | 7.62B | 3584 | 205.63 / 186.02 | 3.43 | 188.84 / 144.30 | 3.15 | 632.79 / 204.39 | 2.81 | 0.0176 |
| `DeepHermes-3-Llama-3-3B` (`R3.0a`) | 3.21B | 3072 | 1282.72 / 124.72 | 23.14 | 2164.16 / 73.48 | 39.05 | 5792.41 / 148.00 | 2.00 | 0.0156 |
| `Qwen3.5-4B` (`R3.0b`) | 4.21B | 2560 | 351.67 / 162.66 | 6.95 | 386.79 / 69.75 | 7.64 | 8474.90 / 181.85 | 2.79 | 0.0078 |

Four structural findings emerge from the raw distributions:

1. **Radial RMSNorm invariance holds to FP16 ULP across all `192` prompts.** Perturbing `h_final` radially by `+16 ||h||` caused `0/192` argmax flips (`0.0%`) and max logit drift `<= 0.0195` across all 6 models, confirming that scalar radial norms do not govern logit switching.
2. **Width deconfounding separates real overbaking from dimensional `sqrt(d)` scaling.** A random isotropic unit vector in `R^d` projects onto `v_margin` with expected magnitude `O(1/sqrt(d))`, which would inflate raw break anisotropy purely by width (`sqrt(3584) / sqrt(1024) = 1.87x`). Dividing by `sqrt(d)` removes that geometric confound: `Qwen2.5-7B-Instruct` actually drops below `Lyra-326M-Instruct` in width-normalized head anisotropy (`3.43x` vs `5.51x`) and mid-layer anisotropy (`3.15x` vs `3.82x`), whereas both RLVR checkpoints remain elevated above the candle (`DeepHermes-3-3B`: `23.14x` head / `39.05x` mid; `Qwen3.5-4B`: `6.95x` head / `7.64x` mid).
3. **Mean stiffness jumps are right-tail boundary cliffs, not uniform shifts.** Medians of head anisotropy rise cleanly across the ladder (`78.78x` on `1.0 Lyra` to `186.02x`, `124.72x`, and `162.66x` on the three overbaked models), while medians of relative stiffness stay in `148–204`. The `9.17x` (`DeepHermes-3-3B`) and `13.41x` (`Qwen3.5-4B`) mean stiffness spikes come from exact FP16 top-2 logit ties (`margin = 0.00000`) on reasoning-boundary prompts (`rb_15` in `DeepHermes-3-3B`, giving `22,493.3x` head and `59,194.8x` mid-layer anisotropy; `rb_16` in `Qwen3.5-4B`, giving `2,038.5x` head and `9,172.6x` mid-layer anisotropy).
4. **SFT and RLVR sharpen reasoning boundaries while flattening factual prompts.** On unbaked checkpoints, `factual_structured` and `reasoning_boundary` slices have similar median head anisotropy (`85.7x` vs `108.4x` on `Lyra-Base`, `79.9x` vs `78.8x` on `Lyra-Instruct`, `105.7x` vs `68.9x` on `Qwen2.5-0.5B`). On the three post-trained checkpoints, `reasoning_boundary` median head anisotropy rises `1.94x–4.02x` above `factual_structured` (`197.8x` vs `101.9x` on `Qwen2.5-7B-Instruct`; `261.4x` vs `65.0x` on `DeepHermes-3-3B`; `202.5x` vs `79.4x` on `Qwen3.5-4B`), and `reasoning_boundary` median stiffness jumps `2.55x–9.58x` higher (`389.9` vs `152.8`, `525.7` vs `54.9`, and `297.6` vs `100.4`).

---

## 3. Real `W_Q^T W_K` Helmholtz Curl, Huang Sign Reversal, and 3-Channel Break Detection

Using exact Gram-trace Frobenius identities (`||A||_F^2 = Tr((Q Q^T)(K K^T))` and `Tr(A^2) = Tr((K Q^T)^2)`) across every full-attention layer in all six models (`136` layers, `2,688` heads, including gated `q_proj` slicing on `Qwen3.5-4B`), non-conservative skew-symmetric curl accounts for `43.44%–48.07%` of total bilinear Frobenius energy.

| Checkpoint | Full-Attn Layers / Heads | `W_Q^T W_K` Skew Energy Mean (Range) | Huang Sign Reversal (`%`) | Scalar Catch (`%`) | Helmholtz Catch (`%`) | Helmholtz + Merkle Catch (`%`) | Clean-Hum FP (`%`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Lyra-326M-Base` | 24 / 384 | 45.94% (3.85–50.59%) | 53.12% | 25.0% | 75.0% | 100.0% | 0.0% |
| `Lyra-326M-Instruct` | 24 / 384 | 46.03% (4.33–50.60%) | 34.38% | 25.0% | 75.0% | 100.0% | 0.0% |
| `Qwen2.5-0.5B` | 24 / 336 | 47.01% (11.80–53.86%) | 65.62% | 25.0% | 75.0% | 100.0% | 0.0% |
| `Qwen2.5-7B-Instruct` | 28 / 784 | 48.07% (22.34–51.53%) | 62.50% | 25.0% | 75.0% | 100.0% | 0.0% |
| `DeepHermes-3-Llama-3-3B` | 28 / 672 | 47.78% (15.81–59.25%) | 65.62% | 25.0% | 75.0% | 100.0% | 0.0% |
| `Qwen3.5-4B` | 8 / 128 | 43.44% (7.86–48.96%) | 78.12% | 25.0% | 75.0% | 100.0% | 0.0% |

Three mechanisms hold cleanly across all six checkpoints:

1. **Attention bilinear couplings are nearly half-rotational everywhere.** Across `2,688` real heads, mean skew-symmetric curl energy is `46.38%` (`std 3.85%–6.34%`). No attention stack behaves as an approximately conservative scalar potential field.
2. **Huang KL-GradNorm reverses sign against true cross-entropy gradients most frequently under RLVR.** Stepping `alpha in {0.0, 0.5, 1.0, 1.5, 2.0}` along `v_margin` past the argmax break flips Huang `||p - 1/V||_1` downward while true CE gradient norm rises on `34.38%` of `Lyra-326M-Instruct` prompts, `53.12%–65.62%` of Base/Instruct/DeepHermes prompts, and `78.12%` of `Qwen3.5-4B` prompts (`59.89%` overall mean).
3. **Each detector channel closes a distinct blind spot.** On real checkpoint pre-norm states and real head `W_Q, W_K` operators (`100` breaks + `25` clean-hum controls per model):
   - Scalar `||grad Phi||` catches `25/25` `radial_drift` breaks and misses `75/75` norm-preserving breaks (`pure_curl`, `control_resonance`, `ker_j_tamper`).
   - Adding the Helmholtz curl operator `Omega = 0.5 (Q^T K - K^T Q)` catches `25/25` `pure_curl` and `25/25` `control_resonance` breaks (`75.0%` total) while still missing `25/25` `ker_j_tamper` breaks lying strictly in `ker(Q) intersect ker(K) intersect ker(J_K)`.
   - Adding the orthogonal SHA-256 Merkle state verifier closes `ker_j_tamper` to `25/25` (`100.0%` total recall, `0/150` false positives on clean hum across all six models).

---

## 4. Falsification of Entry-82 KPE Curvature Localization (`H_1333_3`)

Entry-82 `fail_1` proposed that autoregressive stopping-energy spikes (20 Hz NVML Joules) or control-vs-placebo boundary-KLD spikes localize top-quartile high-curvature KPE targets (top `8/32` prefixes by `stiffness_rel`) better than random (`AUROC >= 0.55`) and better than a zero-decode single-pass Shannon entropy baseline `H(p1)`. On real weights, Entry-82 fails cleanly on every checkpoint.

| Checkpoint | Finish (`length / stop`) | Stop-Energy `J` Mean +/- SD | Stop-Energy AUROC (Prec@25%) | Boundary-KLD AUROC (Prec@25%) | Combined AUROC | Entropy `H(p1)` AUROC (Prec@25%) | Entropy Spearman `rho` vs Stiffness |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Lyra-326M-Base` | `27 / 5` | `14.51 +/- 4.36 J` | 0.4948 (0.250) | 0.2708 (0.250) | 0.3073 | **0.6354** (0.500) | `+0.259` |
| `Lyra-326M-Instruct` | `8 / 24` | `9.13 +/- 5.88 J` | 0.4375 (0.125) | 0.3542 (0.250) | 0.3802 | **0.6771** (0.375) | `+0.560` |
| `Qwen2.5-0.5B` | `29 / 3` | `17.29 +/- 3.69 J` | 0.6458 (0.375) | 0.5885 (0.375) | 0.6510 | **0.8385** (0.500) | `+0.757` |
| `Qwen2.5-7B-Instruct` | `32 / 0` | `112.84 +/- 2.34 J` | 0.6562 (0.500) | 0.3906 (0.125) | 0.5781 | **0.8177** (0.500) | `+0.828` |
| `DeepHermes-3-Llama-3-3B` | `32 / 0` | `59.92 +/- 4.22 J` | 0.4948 (0.125) | 0.4375 (0.375) | 0.4010 | **0.7656** (0.625) | `+0.753` |
| `Qwen3.5-4B` | `32 / 0` | `93.45 +/- 5.46 J` | 0.5000 (0.250) | 0.5833 (0.250) | 0.5156 | **0.8698** (0.625) | `+0.730` |
| **6-Model Mean** | — | — | **0.5382** | **0.4375** | **0.4722** | **0.7673** | **`+0.648`** |

**Failure mechanism (three direct causes):**

1. **Decode length saturation collapses stopping-energy signal on overbaked models.** On `Qwen2.5-7B-Instruct`, `DeepHermes-3-3B`, and `Qwen3.5-4B`, `96/96` prompts (`32/32` each) hit the `max_new_tokens = 32` length ceiling (`0` natural EOS stops). Because every decode runs for exactly `32` tokens, per-prompt stopping energy collapses to a narrow hardware power-jitter band (`CV = 2.1%–7.0%`). Even on `Lyra-326M-Instruct`, where `24/32` prompts stopped cleanly at EOS (`CV = 64.4%`), stopping energy still scored below random (`0.4375` AUROC, Spearman `rho = -0.113`).
2. **Boundary-KLD responds to control-token format shift, not local margin fragility.** Appending a control boundary token (`<|im_end|>`, `<|eot_id|>`, `</think>`, or Lyra EOS) induces a large global distribution shift (`mean_boundary_kld = 3.65–6.51 nats`) that is uncorrelated or negatively correlated with pre-boundary stiffness (`Spearman rho = -0.276` to `+0.150`), scoring `0.4375` mean AUROC.
3. **Single-pass Shannon entropy `H(p1)` tracks stiffness directly at zero decode cost.** High next-token entropy directly compresses the top-2 logit margin `gamma = z_{y1} - z_{y2}`, which sits in the denominator of `stiffness_rel = L_max ||h|| / gamma`. Consequently `H(p1)` beats stopping energy, boundary-KLD, and their sum on `6/6` models (`+22.91` AUROC points over stopping energy, `+32.98` points over boundary-KLD) without generating a single token.
4. **Simpson's Paradox audit (`simpson_distortion_flagged = false`).** Pooling unnormalized Joules across all `192` prompts gives `0.5038` AUROC; pooling within-model z-scored Joules gives `0.5177`; mean within-model AUROC is `0.5382` (`max` discrepancy `0.0344`, confirming the falsification is not a cross-scale pooling artifact).

---

## 5. Units-of-Lyra 20 Hz NVML Accounting and Integrity Audit

Hardware metering used a single 32 GiB `Tesla V100-PCIE-32GB` (`driver 580.196.07`, `FP16`, cold idle `24.845 W`, warm idle `43.057 W`, `20.0 Hz` target polling, exact two-sided linear boundary interpolation, `0` NVML transient errors). `Lyra-326M-Instruct` establishes the `1.0 Lyra` Standard Candle (`292.13 J` net generation energy across 32 prompts, `577` generated tokens, `0.5063 J/tok`).

| Checkpoint | Gen Tokens | Gen Wall (`s`) | Gen Net (`J`) | Gen Gross (`J`) | Net `J / tok` | Mean Power (`W`) | Arm Net (`J`) | Arm NVML (`Hz`) | Units of Lyra (Total / Per-Tok) | Excess Energy Tax (`Lyra`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Lyra-326M-Base` | 920 | 13.65 | 464.45 | 803.52 | 0.5048 | 58.88 | 2013.37 | 18.49 | 1.59x / 1.00x | +0.59 |
| `Lyra-326M-Instruct` (`1.0 Lyra`) | 577 | 8.84 | 292.13 | 511.66 | 0.5063 | 57.91 | 1816.15 | 18.52 | 1.00x / 1.00x | 0.00 |
| `Qwen2.5-0.5B` | 963 | 19.16 | 553.25 | 1029.39 | 0.5745 | 53.71 | 2985.38 | 18.54 | 1.89x / 1.13x | +0.89 |
| `Qwen2.5-7B-Instruct` | 1024 | 28.76 | 3610.78 | 4325.35 | 3.5262 | 150.39 | 20391.55 | 18.58 | 12.36x / 6.96x | +11.36 |
| `DeepHermes-3-Llama-3-3B` | 1024 | 29.98 | 1917.48 | 2662.21 | 1.8725 | 88.81 | 10870.50 | 18.53 | 6.56x / 3.70x | +5.56 |
| `Qwen3.5-4B` | 1024 | 58.72 | 2990.39 | 4449.23 | 2.9203 | 75.77 | 19313.99 | 18.54 | 10.24x / 5.77x | +9.24 |

Note that `Qwen3.5-4B` ran PyTorch reference fallbacks for `causal_conv1d_fn` and `chunk_gated_delta_rule` on Volta (`sm_70`), doubling its generation wall time (`58.72 s` vs `29.98 s` for `DeepHermes-3-3B`) and inflating its per-token energy (`2.920 J/tok`, `5.77x` Lyra) relative to an optimized fused kernel; its weight geometry and Helmholtz spectra are unaffected by kernel choice.

**Cut-4b Integrity and Zero-Mutation Verification:**
- Pre- and post-evaluation streamed chunked SHA-256 weight hashes matched bit-for-bit on `6/6` models (`874d9cd06ec69f6e`, `263157f0446f35a2`, `f4cba2055cf45ff3`, `4d7520edfa6d583e`, `ed9d9c64d036fd36`, `3e3478cc50b72ab1`).
- Toggle-OFF no-op hook parity yielded `0` uint16 logit diffs and `0.0` FP64 KLD on `6/6` models.
- Pre-execution lock chronology held strictly: `LOCK_TIME_1333.txt` (`2026-12-05T21:39:16Z`) preceded Run 2 launch (`2026-12-05T21:39:31Z`) and `started_utc` (`2026-12-05T21:39:35.628770+00:00`), with `9/9` files in `PRE_EXECUTION_CODE_SHA256.txt` verified `OK` before and after execution.

---

## 6. Run-1 Numerical Invalidation and Mechanical Erratum

Run 1 (initial V100 run) exposed a raw-FP16 backward overflow in upstream `Lyra-326M` `model.py`, where `RMSNorm.forward` evaluates `x.pow(2).mean(-1).add(eps).rsqrt()` in raw FP16 without an FP32 variance upcast. On mid-layer activations (`||h_mid|| ~ 0.56`, `d = 1024`), `var^(-3/2) ~ 1.8e5 > 65,504` overflowed FP16 during `torch.autograd.grad`, producing `l_mid_margin = NaN` on `64/64` Lyra prompts (`0/128` NaNs on HuggingFace checkpoints) and collapsing `_bisect_mid_break` to its `1e-5` floor (producing spurious `127,837x` and `116,684x` Lyra mid-layer numbers that also broke Panel A linear-scale layout).

Run 1 was invalidated and replaced by Run 2 (sealed rerun) after sealing three strictly mechanical fixes before re-execution (zero changes to hypotheses, thresholds, corpus, checkpoints, or settlement rules):
1. `_compute_mid_margin_grad` falls back on non-finite FP16 mid-layer gradients to temporary zero-mutation FP32-upcast `RMSNorm` hooks with `1e-4` gradient scaling (`cosine_sim = 0.9999` vs pure FP32 on regression test) and aborts if any non-finite gradient persists.
2. `run_lyra_overbaking_v100_1333.py` enforces `allow_nan=False` strict RFC 8259 JSON serialization.
3. `plot_1333.py` renders Panel A on a logarithmic y-axis with vertical bar labels (`140` texts checked, `0` overlaps, `0` text-data collisions, `0` PNG metadata chunks, byte-exact deterministic regeneration).

---

## 7. Limitations, Scope, and Non-Claims

1. **Corpus size and decode horizon.** Measurements span `32` fixed prompts per checkpoint (`192` total) and `max_new_tokens = 32`. Longer unbounded rollouts (where overbaked models actually reach natural EOS) could restore stopping-energy variance and warrant separate testing; under bounded 32-token decode, Entry-82 stopping energy provides no localization signal.
2. **Cross-family confounding across rungs.** `Rung 0.0 -> 0.5` (`Lyra-326M-Base -> Instruct`) and `Rung 1.0 -> 2.0` (`Qwen2.5-0.5B -> 7B-Instruct`) span matched families, whereas `Rung 3.0a` (`DeepHermes-3-Llama-3-3B`) and `Rung 3.0b` (`Qwen3.5-4B`) differ in architecture and size. Width normalization (`aniso / sqrt(d)`) removes linear dimensional scaling, but matched base-vs-RLVR weight pairs at identical parameter count remain a stronger future ablation.
3. **Synthetic break injection on real weight operators.** The 4-class detector benchmark (`Scalar` vs `Helmholtz` vs `Helmholtz+Merkle`) applies structured perturbations directly to real checkpoint pre-norm activations and real head `W_Q, W_K` operators rather than live adversarial prompt attacks; its `100%` catch rate proves mathematical channel coverage under the four threat classes, not universal immunity to unknown attack classes (`certifies_zero_unknowns = false`).
4. **Hardware precision.** Execution ran in native Volta FP16 (`sm_70`); BF16 or FP32 runs may resolve the two FP16 top-2 logit ties (`rb_15` on `DeepHermes-3-3B` and `rb_16` on `Qwen3.5-4B`), moderating mean `stiffness_rel` while leaving median anisotropy and `F10_1333` settlement unchanged.

---

## 8. Reproducibility and Upstream Credits

- **Artifacts sealed in this directory:** `PRE_REGISTERED_1333.md`, `PRE_REGISTERED_1333.md.sha256`, `LOCK_TIME_1333.txt`, `PRE_EXECUTION_CODE_SHA256.txt`, `corpus_1333.py`, `nvml_1333.py`, `geometry_1333.py`, `analysis_1333.py`, `run_lyra_overbaking_v100_1333.py`, `plot_1333.py`, `test_1333.py`, `test_plot_1333.py`, `results_1333.json`, `fig_lyra_overbaking_anisotropy_1333.png`, `figure_verification_1333.log`, `deslop_lint_1333.log`, `hygiene_1333.json`, `REPORT_1333.md`, and `SHA256SUMS.txt`.
- **Upstream checkpoints evaluated (read-only, pinned commit SHAs):**
  - `luka0x12/Lyra-326M-base` (`0f82e0954e2b71ee5a8757470b2c2d1a089e35c0`) and `luka0x12/Lyra-326M-Instruct` (`8ba2e2121d517fde3a654158fd7dacfacc77229f`) — Lyra authors.
  - `Qwen/Qwen2.5-0.5B` (`060db6499f32faf8b98477b0a26969ef7d8b9987`), `Qwen/Qwen2.5-7B-Instruct` (`a09a35458c702b33eeacc393d103063234e8bc28`), and `Qwen/Qwen3.5-4B` (`851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`) — Qwen Team, Alibaba Cloud (Apache-2.0).
  - `NousResearch/DeepHermes-3-Llama-3-3B-Preview` (`586fbbaef42aaa984fd7d58d0947d18f2fd608ef`) — Nous Research (Llama-3 Community License).
