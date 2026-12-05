# OasisKV Center+Half-Radius Summaries, CUDA Overhead, and Live DFlash2 Lookahead Prefetch on Tesla V100-32GB (Combined Stage 1 and Stage 2 Falsification)

Live silicon falsification of OasisKV (`arXiv:2608.08097v2`) on 1x NVIDIA Tesla V100-PCIE-32GB (`sm_70`) across two cached 32,768-token models (`thinkingmachines/Inkling-2-Mini` BF16 NoPE with `24/24` dense-exact verification-code recall, and `Qwen/Qwen3.5-4B` FP32 partial-RoPE with `24/24` dense-exact recall) plus live `incoai/Inkling-2-Mini-DFlash2` speculative decoding (`64` decode steps across `4` unseen 32,768-token prompts, `79.69%` top-1 draft acceptance, `tau = 4.19` mean accepted tokens/step) confirms **2 of 6** strictly binary pre-registered gates (`H_OASIS3` hardware overhead and `H_OASIS4` live DFlash2 lookahead agreement) and falsifies **4 of 6** (`H_OASIS1`, `H_OASIS1b`, `H_OASIS2`, `H_OASIS5`).

Three concrete mechanisms govern deployment decisions:
1. **Universal `alpha = 0.50` fails on native blocks (`0W/24L` on both models) and loses equal-byte comparisons (`Eq3 B=32` vs `Mean B=16`) everywhere.** On NoPE `Inkling-2-Mini`, page-level `R_raw_0.50_64` gains `+0.1181` over `B_ship` (`0.8333` vs `0.7153`, `15W/0L/9T`), and reducing native-block radius weight to `alpha = 0.25` (`+0.0198`, `23W/1L`, `kld -0.0048`) or GQA-corrected `alpha_gqa` (`+0.0218`, `23W/0L/1T`, `kld -0.0053`) rescues `B = 16` cleanly. On partial-RoPE `Qwen3.5-4B`, radius-to-center standard-deviation inflation (`1.780x` at `B = 16`, `2.495x` at `B = 64`) causes even `alpha = 0.25` (`-0.0126`, `2W/22L`) and `alpha_gqa` (`-0.0064`, `7W/17L`) to trail `P_mean_16` on `32,768`-token native blocks.
2. **Real Tesla V100 CUDA overhead for `2x (c_b, r_b)` scoring is small (`0.296 ms` vs `0.200 ms` mean at `262,144` tokens `B = 64`, `1.48x` latency, `2.00x` summary VRAM = `1.56%` of full FP16 KV, `1.42%` of `20.80 ms` dense attention), and live DFlash2 lookahead delivers `96.64%` per-layer top-K agreement (`+15.45 pp` over the `81.19%` Lag-1 control, `60W/3L/1T`).** Pure lookahead `q_hat^{t+1}` (`96.64%`) outperforms stacked `max(q^t, q_hat^{t+1})` (`89.22%`) by `+7.42 pp`; combining stale `q^t` scores dilutes next-step prefetch.
3. **Capping HBM swaps at `f_HBM = 0.05` (`7` of `128` blocks/step) yields a measured `15.91x` V100 pinned-RAM to HBM2 transfer speedup (`0.343 ms` vs `5.457 ms` fetch-all) while preserving per-layer quality (`+0.0128` nats KLD, `-1.15 pp` mass), but reverses the stateless per-KV-head advantage (`0.7542` vs `0.7498` nats per-layer, `+0.0044` nats worse, `44/64` steps worse).** Independent per-KV-head top-K sets churn faster across tokens (`76.05%` vs `81.19%` Lag-1 overlap) and suffer LRU eviction lag when swap bandwidth is capped at `5%`.

`prior = ASSUME_FALSE`; `certifies_zero_unknowns = false`. Every number in this report matches the sealed execution artifact `results_1447_v100.json`. Frozen prior Stage-1 directories (prior Stage-1 artifact sets) remain untouched.

![OasisKV Combined Stage 1 and Stage 2 Falsification on 1x Tesla V100-32GB](../figures/fig_oasiskv_1447_v100.png)

---

## 1. Pre-Registered Binary Kill-Switch Verdicts

All six gates were locked in `PRE_REGISTERED_1447_V100.md` (`SHA-256 de85b6f3...`) and `PRE_EXECUTION_CODE_SHA256.txt` before GPU launch (`0` post-run edits to any pre-registered file or code module).

| Gate | Pre-Registered Binary Criterion | Key Measured Outcome (`32,768` tok, `N = 24` Stage 1, `64` live Stage 2 steps) | Verdict |
|---|---|---|---|
| `H_OASIS1` | Universal `alpha = 0.50` beats mean centroid & Quest `alpha = 1.0` on BOTH models across page `B=64`, native `B=16` (layer + KVH), needle `gold@8`, and equal-byte `B=32` vs `Mean B=16` | Fails `3/4` legs: Inkling page `B=64` passes (`+0.1181`), but Qwen page `B=64` loses (`-0.0278`), native `B=16` loses `0W/24L` on both models (`-0.0512` Inkling, `-0.0947` Qwen), and equal-byte `B=32` loses everywhere (`-0.0069` / `-0.0417` page; `-0.0289` / `-0.0832` native) | **FALSIFIED** |
| `H_OASIS1b` | Native `B = 16` rescued simultaneously on BOTH models by `P_eq3_0.25_16` OR GQA-corrected `P_eq3_gqa_16` (`CI95_lo > 0` recall and `CI95_hi < 0` KLD) | **Split by architecture:** Inkling passes BOTH (`alpha=0.25`: `+0.0198`, `kld -0.0048`; `alpha_gqa`: `+0.0218`, `kld -0.0053`, `23W/0L/1T`), while Qwen fails both (`alpha=0.25`: `-0.0126`, `kld -0.0008`; `alpha_gqa`: `-0.0064`, `kld -0.0014`) | **FALSIFIED** |
| `H_OASIS2` | RoPE vs NoPE `B=64` divergence `>= +0.030` + rotary radius > NoPE radius; Qwen `B=64->16` lifts `R_raw_0.50` (`>= +0.030` recall, `>= +0.050` gold); `per_kvhead` lowers `P_mean_16` KLD `< -0.005` on BOTH models | Fails `3/3` compound checks: Inkling-Qwen divergence is `+0.1459`, but Qwen rotary radius (`1.824`) is **half** of NoPE radius (`3.733`, ratio `0.489`); unnormalized `R_raw_0.50` drops `-0.0972` at `B=16` on Qwen; `per_kvhead` lowers KLD on both (`23/24` Inkling `-0.0083`, `24/24` Qwen `-0.0034`), missing `-0.005` magnitude on 4-KVH Qwen | **FALSIFIED** |
| `H_OASIS3` | Live V100 `2x` VRAM (`2.00 +/- 0.02`, `<= 6.25%` KV at `B=16`, `<= 1.56%` at `B=64`), `262K` scoring ratio `<= 2.25x` with `B=64 <= 1.50 ms`, online build ratio `<= 2.50x` | Passes `3/3`: exact `2.00x` VRAM (`1.56%` `B=64`, `6.25%` `B=16`), `262K B=64` `0.296 ms` vs `0.200 ms` (`1.48x`), `262K B=16` `0.862 ms` vs `0.515 ms` (`1.67x`), online build `0.317 ms` vs `0.129 ms` (`2.46x`) | **CONFIRMED_PRACTICAL** |
| `H_OASIS4` | Live DFlash2 integrity (`top1 >= 50%`, `tau >= 2.0`), per-layer top-K lookahead agreement `>= 90.0%`, and `>= +1.0 pp` lift (`CI95_lo > 0`) over Lag-1 control `q^t` | Passes `3/3`: live DFlash2 `79.69%` top-1 (`51/64`), `tau = 4.19`; lookahead agreement `96.64%` (`100.00%` accepted, `83.44%` rejected; `-2.10 pp` vs paper `98.74%`), beating Lag-1 `81.19%` by `+15.45 pp` (`CI95 [+13.31, +17.47] pp`, `60W/3L/1T`) | **CONFIRMED** |
| `H_OASIS5` | Live V100 pinned H2D `f_HBM=0.05` speedup `>= 2.00x`, LRU quality within `+0.020` KLD / `-2.0 pp` mass of `Fetch-All`, AND `per_kvhead` LRU lowers KLD `< -0.005` vs `per_layer` | Passes `2/3`: `15.91x` V100 H2D speedup (`0.343 ms` vs `5.457 ms`), `LRU-Lookahead` stays within `+0.0128` KLD and `-1.15 pp` mass of `Fetch-All` (and beats `LRU-Reactive` by `-0.0125` nats, `61/64` steps), but `per_kvhead` LRU **reverses** (`0.7542` vs `0.7498`, `+0.0044` nats worse) | **FALSIFIED** |

---

## 2. Live Model Exactness and Self-Check Provenance

Both checkpoints ran unquantized dense attention over exact `32,768`-token unseen multi-needle corpora (`SEED_PACK = 20261205`, `128` pages of `256` tokens, `4` sink + `4` recent tail pages pinned, `120` candidate pages, `24` needles placed strictly inside candidate pages `[5..122]`):

- **`Qwen/Qwen3.5-4B` (`transformers 5.21.0.dev0`, FP32 text model & FP32 KV, `8` full layers, `16Q / 4KV / 256D`, `64` rotary + `192` NoPE dims):** `max_abs_diff_vs_hf_ref = 3.05e-5`, `max_abs_diff_chunked = 6.44e-5`, `max_abs_diff_snapshot_restore = 0.0`, prefill `30.88 s`, **`24/24` dense-exact verification code recall**.
- **`thinkingmachines/Inkling-2-Mini` (BF16 GGUF, FP32 activations, `48` layer visits, `8` full visits, `24Q / 8KV / 128D`, `rope_dims = 0`):** `max_abs_diff_chunked = 1.53e-5`, tokenizer-to-GGUF vocabulary check `64/64` exact matches, prefill `932.55 s`, **`24/24` dense-exact verification code recall**.
- **`incoai/Inkling-2-Mini-DFlash2` (`5` layers, `block_size = 8`, `window = 2048`, 4-tap capture at visits `{5, 23, 41}` + final norm):** Live greedy speculative verification across `64` decode steps (`4` unseen multi-entity audit prompts x `16` measured steps + `4` horizon steps) achieved **`79.69%` top-1 token acceptance (`51/64`)** and **`tau = 4.19`** mean accepted length, matching the published `3.90–4.97` drafter profile without stubs or offline traces.

---

## 3. Stage 1 Results: Alpha Sweep, Block Scaling, and RoPE vs NoPE Geometry (`H_OASIS1`, `H_OASIS1b`, `H_OASIS2`)

### 3.1 Page-Level Scoring (`256`-Token Pages, `120` Candidate Pages, `K = 6` at `5%`)

| Arm | Inkling `recall@5%` | Inkling `kld_ph@5%` | Inkling `gold@8` | Qwen3.5-4B `recall@5%` | Qwen3.5-4B `kld_ph@5%` | Qwen3.5-4B `gold@8` |
|---|---:|---:|---:|---:|---:|---:|
| `B_ship` (`B=64` mean bg) | `0.7153` | `0.7102` | `0.8750` | `0.8611` | `0.8470` | `0.9583` |
| `M_bg_32` (`B=32` mean bg) | `0.7083` | `0.7139` | `0.8750` | `0.8542` | `0.8552` | `0.7500` |
| `M_bg_16` (`B=16` mean bg) | `0.8472` | `0.6759` | `1.0000` | `0.9236` | `0.8346` | `1.0000` |
| `R_raw_0.00_64` (center only) | `0.8056` | `0.6717` | `1.0000` | `0.8819` | `0.8354` | `1.0000` |
| `R_raw_0.25_64` | `0.8403` | `0.6717` | `1.0000` | `0.8958` | `0.8341` | `1.0000` |
| `R_raw_0.50_64` (OasisKV Eq. 3) | `0.8333` | `0.6743` | `0.9583` | `0.8333` | `0.9016` | `1.0000` |
| `R_raw_0.75_64` | `0.8056` | `0.6834` | `0.9583` | `0.8056` | `0.9285` | `1.0000` |
| `R_raw_1.00_64` (Quest bound) | `0.7431` | `0.7103` | `0.6667` | `0.8542` | `0.8718` | `1.0000` |
| `R_raw_0.50_32` (`1/32` bytes) | `0.8403` | `0.6735` | `1.0000` | `0.8819` | `0.8573` | `1.0000` |
| `R_raw_0.50_16` (`1/16` bytes) | `0.8958` | `0.6658` | `1.0000` | `0.7361` | `0.9512` | `1.0000` |
| `R_fix_0.50_64` (bg+norm) | `0.7708` | `0.6908` | `0.9583` | `0.9028` | `0.8343` | `1.0000` |
| `R_fix_0.50_16` (bg+norm) | `0.8403` | `0.6750` | `1.0000` | `0.8958` | `0.8340` | `1.0000` |
| `D_oracle` (ceiling) | `1.0000` | `0.6638` | `1.0000` | `1.0000` | `0.8293` | `1.0000` |

- **NoPE vs partial-RoPE page divergence (`+0.1459`):** On Inkling-2-Mini, `R_raw_0.50_64` beats `B_ship` by `+0.1181` (`CI95 [+0.0764, +0.1597]`, `15W/0L/9T`) and beats Quest `alpha = 1.00` by `+0.0903` (`12W/0L/12T`). On Qwen3.5-4B, unnormalized `R_raw_0.50_64` degrades `-0.0278` vs `B_ship` (`kld +0.0546` nats), and unnormalized `R_raw_0.50_16` collapses further to `0.7361` (`-0.0972` vs `B=64`) because page-level `max` over `16` small unnormalized blocks selects high-variance radius outliers. Background-subtracted `M_bg_16` (`0.9236`, `kld 0.8346`) and normalized `R_fix_0.50_64` (`0.9028`, `kld 0.8343`) avoid that failure mode completely.
- **Equal-byte fairness (`R_raw_0.50_32` vs `M_bg_16`, identical `1/32` KV bytes):** `M_bg_16` beats or matches `R_raw_0.50_32` on both models (`-0.0069` on Inkling, `-0.0417` on Qwen). At fixed index memory, halving block size beats doubling summary width per block.

### 3.2 Native-Block Scoring (`B = 16`, Last Question Token, `1,920` Candidate Blocks, `K = 96`)

| Arm (`B = 16`) | Inkling Layer `r@5%` / `kld_ph` | Inkling KVH `r@5%` / `kld_ph` | Qwen Layer `r@5%` / `kld_ph` | Qwen KVH `r@5%` / `kld_ph` |
|---|---|---|---|---|
| `P_mean_16` | `0.7212` / `0.3455` | `0.6784` / `0.3373` | `0.8672` / `0.7022` | `0.8415` / `0.6988` |
| `P_eq3_0.00_16` | `0.7384` / `0.3415` | `0.6800` / `0.3340` | `0.8678` / `0.7013` | `0.8209` / `0.6998` |
| `P_eq3_0.25_16` | `0.7410` / `0.3408` | `0.6815` / `0.3291` | `0.8545` / `0.7014` | `0.8056` / `0.7011` |
| `P_eq3_gqa_16` | `0.7430` / `0.3403` | `0.6833` / `0.3294` | `0.8608` / `0.7008` | `0.8131` / `0.6998` |
| `P_eq3_0.50_16` | `0.6701` / `0.3625` | `0.6214` / `0.3477` | `0.7725` / `0.7161` | `0.7216` / `0.7218` |
| `P_eq3_0.75_16` | `0.5656` / `0.4268` | `0.5268` / `0.4346` | `0.6493` / `0.7585` | `0.5991` / `0.7756` |
| `P_eq3_1.00_16` | `0.4700` / `0.6159` | `0.4399` / `0.6833` | `0.5202` / `0.8443` | `0.4855` / `0.8682` |
| `P_eq3_0.50_32` (`1/32` bytes) | `0.6924` / `0.3923` | `0.6197` / `0.4081` | `0.7840` / `0.7228` | `0.7290` / `0.7297` |

- **Exact geometric mechanism (`H_OASIS1b` and `H_OASIS2`):**
  1. **GQA sign cancellation and radius-to-center variance ratio:** Inkling (`G = 3`) has `mean(|qs|)/mean(qa) = 0.866`, `mean_gamma_gqa = 0.826`, and `std(qa.r)/std(qs.c) = 1.346` at `B = 16` (`1.700` at `B = 64`). Qwen3.5-4B (`G = 4`) has stronger cancellation (`0.811`, `mean_gamma_gqa = 0.819`) and larger radius variance (`1.780` at `B = 16`, `2.495` at `B = 64`). At `alpha = 0.50`, the radius term carries `0.673x` (Inkling) to `0.890x` (Qwen) the standard deviation of the directional score, pulling high-variance non-matching blocks into top-K (`0W/24L` on both models).
  2. **Why `H_OASIS2`'s rotary-radius assumption was falsified:** In Qwen3.5-4B (`rope_theta = 10,000,000`), long-wavelength rotary channels exhibit **smaller** normalized within-block spread (`norm_radius_rotary = 1.824` at `B = 64`, `1.171` at `B = 16`) than the `192` NoPE channels (`norm_radius_nope = 3.733` at `B = 64`, `2.308` at `B = 16`; ratio `0.489`, rotary share of `qa.r` = `18.9%` vs `25.0%` of dimensions). The Qwen radius failure is driven by NoPE-channel outlier spread combined with `G = 4` GQA cancellation, not high-frequency RoPE phase wrap.
  3. **Stateless per-KV-head specialization holds on both models (scaled by KV-head count):** Under `P_mean_16`, `per_kvhead` lowers per-head KLD across `23/24` probes on 8-KVH Inkling (`0.3373` vs `0.3455`, `-0.0083` nats, `CI95 [-0.0097, -0.0069]`) and `24/24` probes on 4-KVH Qwen3.5-4B (`0.6988` vs `0.7022`, `-0.0034` nats, `CI95 [-0.0041, -0.0028]`). On Inkling `P_eq3_0.25_16`, `per_kvhead` widens the gain to `-0.0116` nats (`24/24` probes lower, `0.3291` vs `0.3408`).

---

## 4. Real Tesla V100 CUDA Memory, Scoring, Build, and PCIe H2D Overhead (`H_OASIS3`, `H_OASIS5`)

All latencies are live CUDA-event medians over `50` trials (`10` warmup) on 1x Tesla V100-PCIE-32GB (`FP16` summaries and KV).

| Configuration (8 Full Layers) | `1x Mean` Median (`ms`) | `2x OasisKV` Median (`ms`) | Latency Ratio | `2x OasisKV` Per-KVH (`ms`) | Summary VRAM Ratio | OasisKV % of Full FP16 KV |
|---|---:|---:|---:|---:|---:|---:|
| Inkling `32,768` tok, `B = 64` | `0.126` | `0.204` | `1.62x` | `0.189` | `2.00x` | `1.56%` |
| Inkling `131,072` tok, `B = 64` | `0.159` | `0.210` | `1.33x` | `0.193` | `2.00x` | `1.56%` |
| Inkling `262,144` tok, `B = 64` | `0.200` | `0.296` | `1.48x` | `0.290` | `2.00x` | `1.56%` |
| Inkling `1,048,576` tok, `B = 64` | `0.518` | `0.860` | `1.66x` | `0.821` | `2.00x` | `1.56%` |
| Inkling `262,144` tok, `B = 32` | `0.303` | `0.486` | `1.60x` | `0.481` | `2.00x` | `3.12%` |
| Inkling `262,144` tok, `B = 16` | `0.515` | `0.862` | `1.67x` | `0.820` | `2.00x` | `6.25%` |
| Qwen3.5-4B `262,144` tok, `B = 64` | `0.191` | `0.274` | `1.43x` | `0.267` | `2.00x` | `1.56%` |
| Qwen3.5-4B `262,144` tok, `B = 16` | `0.502` | `0.834` | `1.66x` | `0.773` | `2.00x` | `6.25%` |

- **Scoring vs dense attention budget:** Measured single-token dense KV attention on the same V100 takes `2.661 ms` at `32,768` tokens and `20.796 ms` at `262,144` tokens. At `262,144` tokens, OasisKV `B = 64` scoring (`0.296 ms`) consumes `1.42%` of dense attention time, and `B = 16` (`0.862 ms`) consumes `4.14%`.
- **Online summary build (`4,096` new tokens -> `256` `B=16` blocks):** Mean reduction takes `0.129 ms`; `(min, max) -> (c_b, r_b)` takes `0.317 ms` (`2.46x`, clearing the `<= 2.50x` gate).
- **Real V100 pinned-RAM -> HBM2 async transfer (`8` full layers, `R = 2,048` resident tokens = `128` `B=16` blocks = `64.0 MiB` FP16 KV):**
  - `Fetch-All` (`128` blocks, `67,108,864 B`): **`5.457 ms`** median (`5.483 ms` p95, `11.45 GiB/s`).
  - `f_HBM = 0.10` (`13` blocks, `6,815,744 B`): **`0.598 ms`** median (**`9.12x`** speedup).
  - `f_HBM = 0.05` (`7` blocks, `3,670,016 B`): **`0.343 ms`** median (`0.354 ms` p95, `9.96 GiB/s`, **`15.91x`** raw H2D speedup).

---

## 5. Stage 2 Results: Live `Inkling-2-Mini` + `Inkling-2-Mini-DFlash2` Lookahead Agreement and `f_HBM = 0.05` LRU (`H_OASIS4`, `H_OASIS5`)

Across `4` unseen `32,768`-token multi-entity audit prompts x `16` greedy decode steps (`64` live steps = `512` layer-step pairs, `4,096` KV-head-step pairs, `R = 2,048` resident tokens = `128` `B=16` blocks, `f_HBM = 0.05` -> `7` blocks/step cap):

### 5.1 Live DFlash2 Top-K Agreement vs Paper's `98.74%` Claim and Lag-1 Control

| Predictor vs True Next-Token Top-128 Blocks (`q^{t+1}`) | Per-Layer Agreement | Per-KV-Head Agreement | Lift vs Lag-1 (`CI95`, `W/L/T`) |
|---|---:|---:|---|
| Lag-1 No-Lookahead Control (`q^t` alone) | `81.19%` | `76.05%` | baseline |
| Stacked Query `max(q^t, q_hat^{t+1})` | `89.22%` | `85.88%` | `+8.03 pp` `[+6.27, +9.89]` (`63/1/0`) |
| **Pure DFlash2 Lookahead (`q_hat^{t+1}`)** | **`96.64%`** | **`95.63%`** | **`+15.45 pp` `[+13.31, +17.47]` (`60/3/1`)** |
| DFlash2 Accepted Steps Only (`51/64` = `79.69%`) | `100.00%` | `100.00%` | exact query match |
| DFlash2 Rejected Steps Only (`13/64` = `20.31%`) | `83.44%` | `78.48%` | `+2.25 pp` above Lag-1 even on misses |
| Multi-step Lookahead Horizon (`h = 1 / 2 / 3 / 4`, layer) | `96.64% / 93.16% / 91.02% / 89.25%` | — | stays `~90%` 4 tokens ahead |

Two design findings emerge directly from the live drafter measurements:
1. **The `-2.10 pp` gap to OasisKV's published `98.74%` is completely accounted for by live draft rejections (`20.31%` miss rate x `16.56%` disagreement on misses = `3.36%` error).** Even when DFlash2 proposes a wrong token, its semantic token neighborhood still retains `83.44%` per-layer top-K overlap (above Lag-1's `81.19%`).
2. **Do not max-pool current and drafted scores for prefetch (`max(q^t, q_hat^{t+1}) = 89.22%` loses `7.42 pp` to `q_hat^{t+1} = 96.64%`).** Stacking `{q^t; q_hat^{t+1}}` in one target pass amortizes weight reads, but the prefetch ranker must read row `1` (`q_hat^{t+1}`) directly instead of taking the max with row `0` (`q^t`).

### 5.2 HBM-Side `f_HBM = 0.05` LRU Working Set and the Per-KV-Head Churn Reversal

| Policy (`R = 2,048` tok, `128` `B=16` blocks) | Per-Layer `mass` | Per-Layer `kld_ph` (`kld_j`) | Per-KV-Head `mass` | Per-KV-Head `kld_ph` (`kld_j`) | Actual Swap / Step |
|---|---:|---:|---:|---:|---:|
| Stateless `Fetch-All Top-K` (`128` blk/step) | `0.8012` | `0.7370` (`0.5614`) | `0.8016` | `0.7291` (`0.5541`) | `100.00%` |
| **`LRU-Lookahead (DFlash2, f_HBM = 0.05)`** | **`0.7897`** | **`0.7498`** (`0.5732`) | **`0.7804`** | **`0.7542`** (`0.5768`) | **`5.44%` / `5.46%`** |
| `LRU-Reactive (Lag-1, f_HBM = 0.05)` | `0.7789` | `0.7623` (`0.5842`) | `0.7657` | `0.7732` (`0.5929`) | `5.44%` / `5.46%` |

- **Per-layer `LRU-Lookahead (f_HBM = 0.05)` works as advertised:** At `5.44%` swap/step (`15.91x` faster H2D transfer on V100), it stays within `+0.0128` nats per-head KLD (`CI95 [+0.0094, +0.0164]`) and `-1.15 pp` mass of stateless `Fetch-All`, while cutting per-head KLD by `-0.0125` nats (`61/64` steps better) relative to reactive `LRU-Reactive (Lag-1)`.
- **Why `H_OASIS5` was falsified (Per-KV-Head LRU Churn Reversal):** Under stateless `Fetch-All`, `per_kvhead` beats `per_layer` by `-0.0079` nats (`0.7291` vs `0.7370`). Under `f_HBM = 0.05` (`7` blocks/step), `per_kvhead` **reverses and loses** by `+0.0044` nats (`0.7542` vs `0.7498`, `CI95 [+0.0019, +0.0068]`, `44/64` steps worse) and `-0.93 pp` mass (`56/64` steps worse). Because individual KV heads shift their top-K blocks faster than their layer average (`76.05%` vs `81.19%` Lag-1 overlap; `78.48%` vs `83.44%` on draft misses), a `5%` swap cap starves per-KV-head caches. On low-VRAM cards using `per_kvhead` working sets, either raise `f_HBM` to `0.10–0.15` (still `9.12x` faster than `Fetch-All` at `f_HBM = 0.10`) or keep per-layer page tables when capped at `f_HBM = 0.05`.

---

## 6. Engineering Decisions (Ship / Hold / Do Not Ship)

1. **SHIP (Stage 2 Per-Layer Async Prefetch with Pure `q_hat^{t+1}`):** Pair DFlash2 speculative verification with **pure next-token `q_hat^{t+1}`** ranking (`96.64%` agreement, `+15.45 pp` over Lag-1) and a per-layer HBM LRU at `f_HBM = 0.05` (`0.343 ms` V100 H2D vs `5.457 ms` fetch-all = `15.91x` transfer speedup, `+0.0128` nats KLD delta). Scoring overhead for `2x (c_b, r_b)` is `0.296 ms` at `262K B = 64` (`1.42%` of dense attention).
2. **SHIP SELECTIVELY (Stage 1 Radius Scoring):** Use `R_raw_0.50_64` or `R_raw_0.25_64` on **NoPE page-level** `Inkling-2-Mini` (`+0.1181` / `+0.1250` over `B_ship`), and `P_eq3_gqa_16` (`+0.0218`, `23W/0L/1T`, `kld -0.0053`) on NoPE native `B = 16`. On partial-RoPE `Qwen3.5-4B`, prefer finer **mean centroids (`M_bg_16` `0.9236` / `P_mean_16` `0.8672`)** or normalized `R_fix_0.50_64` (`0.9028`) rather than unnormalized `Eq3(0.50)`.
3. **DO NOT SHIP:**
   - Unnormalized `Eq3(alpha = 0.50)` on native `B = 16/32` blocks (`0W/24L` on both models) or `Eq3(0.50, B = 32)` in place of equal-byte `Mean(B = 16)`.
   - `max(q^t, q_hat^{t+1})` score pooling for lookahead prefetch (`-7.42 pp` below pure `q_hat^{t+1}`).
   - Independent `per_kvhead` LRU tables under a tight `f_HBM = 0.05` swap cap (`+0.0044` nats worse than per-layer LRU due to higher per-head churn).

---

## 7. Artifact Provenance and Verification Summary

- **Pre-execution seal:** `LOCK_TIME_1447_V100.txt`, `PRE_REGISTERED_1447_V100.md.sha256`, `PRE_EXECUTION_CODE_SHA256.txt` (`8/8` files verified unchanged post-run).
- **Unit tests and strict coverage:** `5/5` zero-mock unit tests OK, `COVERAGE_OK` across all `4` Python modules (`oasiskv_core_1447.py` `99.5%`, `plot_oasiskv_1447_v100.py` `97.5%`, `verify_parity_1447_v100.py` `98.8%`, `test_oasiskv_1447.py` `99.6%`), `0` coverage pragmas via `tokenize`, `0` AST mocks.
- **Figure and report checks:** `fig_oasiskv_1447_v100.png` (`4950 x 3360` at `300 DPI`, `0` overlaps, `0` PNG metadata chunks, byte-exact regeneration, mutated-JSON reactive), programmatic Report-to-JSON parity (`31/31` checks OK), `DESLOP_LINT_PASS` (`0` issues), and `SHA256SUMS.txt` sealed over the full directory.
