# Study 1331 Report: Cleaved Qwen4 3-Gram PLE Bolted onto Frozen Inkling-2-Mini

- **Fuse ID:** `F8_1331_CLEAVED_QWEN4_NGRAM_BOLTED_TO_INKLING`
- **Fuse Settlement:** **`COLLAPSE_FLAT`**
- **Epistemic Prior:** `ASSUME_FALSE` (`certifies_zero_unknowns = false`)
- **Pre-Registration Lock (UTC):** `2026-12-05T21:12:21Z` (8/8 pre-execution files verified unchanged post-run)
- **Live Run Completion (UTC):** `2026-12-05T21:55:13Z` (`2,538.38 s` wall time on Tesla V100-PCIE-32GB, PyTorch `2.14.1+cu126`, FP16 base + packed NVFP4/MXFP8 MoE experts, zero base weight edits)

## 1. Executive Verdicts

Cleaving only the Layer-2 3-gram per-layer embedding (PLE) table from `Qwen4-35B-A3B-PLE-IQ4_NL.gguf` (`11,520,260,960 B`, 160,003,584 rows x 128 dims, zero Qwen4 trunk weights loaded) and bolting it onto frozen `Inkling-2-Mini-ingine` (`d_model = 2304`, `base_inkling_edits = 0`) at Layer `L = 2` produced a statistically non-zero factual NLL gain over the matched-capacity Shuffled-Row B0 control (`+0.0176 nats`, paired bootstrap 95% CI `[+0.0086, +0.0268]`, `p = 0.0000`, 27/36 wins), but missed the pre-registered `>= 0.0200 nats` kill-switch threshold by `0.0024 nats`. Under locked pre-registration rules, `H_BOLT2` is **FALSIFIED** and Fuse `F8_1331` settles as **`COLLAPSE_FLAT`**.

| Hypothesis | Pre-Registered Gate | Measured Result | Verdict |
|---|---|---|---|
| `H_BOLT1_ZERO_GRAD_BRIDGE` | `Arm1` factual gain vs `Arm0` CI95 > 0 and prose KLD <= 0.05 | `+0.0031 nats` CI95 `[-0.0017, +0.0084]` (`p = 0.1127`, 21/36 wins); prose KLD `0.0032 nats` | **FALSIFIED** |
| `H_BOLT2_REAL_BEATS_SHUFFLED_B0` (Primary Kill-Switch) | `Arm2` or `Arm3` beats BOTH `Arm4` and `Arm0` by `>= 0.0200 nats` (CI95 > 0) and prose bleed `<= +0.0200` | `Arm2` vs `Arm4`: `+0.0176 nats` CI95 `[+0.0086, +0.0268]` (`p = 0.0000`); `Arm2` vs `Arm0`: `+0.0243 nats` CI95 `[+0.0152, +0.0340]`; prose bleed `-0.0297 nats`. `Arm3` vs `Arm4`: `+0.0077 nats` CI95 `[+0.0002, +0.0145]` | **FALSIFIED** |
| `H_BOLT3_SUBWORD_PHASE_CHECK` | `Arm3` (word-boundary snap) reduces factual NLL vs `Arm2` (raw suffix) with CI95 > 0 | `-0.0100 nats` CI95 `[-0.0160, -0.0036]` (`p = 0.9988`, 11/36 wins); mid-word mismatch `13.60%` factual / `15.96%` train | **FALSIFIED** |
| `H_BOLT4_LIVE_PATCH_PEEL_OFF` | `23–65 KiB` `.pleovl` shifts targeted prompts `>= 0.05`, `0.000000` (0 bit diffs) untouched & peel-off, `base_inkling_edits == 0` | `33,328 B` (`32.55 KiB`, 64 rows), target mean shift `0.9490` (min `0.2204`, max `1.4133`), untouched `0.000000` (0 bit diffs), peel-off `0.000000` (0 bit diffs), `base_inkling_edits = 0` | **CONFIRMED** |

![Cleaved Qwen4 3-Gram PLE Bolted onto Frozen Inkling-2-Mini Results](../figures/fig_cleaved_qwen4_ngram_bolt_inkling_1331.png)

## 2. Five-Arm Quantitative Comparison

All four bridged arms (`Arm1` through `Arm4`) used identical bridge capacity (`4,720,641` trainable parameters: `2,048` Separate-Norm gain + `2,048 x 2,304` linear projection + `1` zero-init scalar gate), identical Layer-2 hook placement, identical `ridge_lambda = 1000.0`, and identical `eval_batch_size = 4` right-padded deterministic batches. Arms 2, 3, and 4 shared identical 8-epoch (`32`-step, `train_batch_size = 8`, seed `1331`) AdamW bridge-only healing schedules on `train_heal` (`n = 32`).

| Arm | Extra Params | Grad Steps | Ridge Train R2 | Final Gate | Eval Factual NLL (`n=36`) | Eval Factual PPL | Eval Prose NLL (`n=20`) | Eval Prose PPL | Prose KLD vs Arm0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Arm0_Base_Inkling` | 0 | 0 | — | — | `1.7370` | `5.612` | `2.7689` | `15.771` | `0.0000` |
| `Arm1_ClosedForm_NoHeal` | 4,720,641 | 0 | `0.8065` | `+0.2000` | `1.7339` | `5.597` | `2.7721` | `15.821` | `0.0032` |
| `Arm2_Real_RawAlign_Heal` | 4,720,641 | 32 | `0.8065` | `-0.2642` | `1.7126` | `5.482` | `2.7392` | `15.311` | `0.0076` |
| `Arm3_Real_WordAlign_Heal` | 4,720,641 | 32 | `0.7757` | `-0.2143` | `1.7226` | `5.541` | `2.7391` | `15.313` | `0.0057` |
| `Arm4_Shuffled_B0_Control` | 4,720,641 | 32 | `0.7564` | `-0.2873` | `1.7303` | `5.578` | `2.7693` | `15.769` | `0.0034` |

## 3. Mechanism & Diagnostic Findings

1. **Cross-family semantic transfer exists, but at `0.0176 nats` falls short of the `0.0200`-nat ratchet bar.** Both `Arm2` and `Arm4` reached nearly identical final training loss on `train_heal` (`1.3573` vs `1.3567`, from initial `1.6283`), confirming matched optimization capacity. On held-out `eval_factual`, the bijectively permuted random-feature control (`Arm4`) captured only `+0.0067 nats` over `Arm0` (`1.7303` vs `1.7370`) and left untouched `eval_prose` unchanged (`2.7693` vs `2.7689`, `+0.0004 nats`). The real cleaved Qwen4 PLE (`Arm2`) added `+0.0176 nats` over `Arm4` (`27/36` wins, 95% CI `[+0.0086, +0.0268]`, `p = 0.0000`), cleared the `0.0200`-nat threshold against `Arm0` (`+0.0243 nats`, `30/36` wins), and reduced untouched `eval_prose` NLL by `-0.0297 nats` (`2.7392` vs `2.7689`). Because the primary kill-switch strictly binds `Arm2` vs `Arm4` at `>= 0.0200 nats`, the experiment falsifies `H_BOLT2` without moving thresholds post hoc.
2. **Closed-form linear projection aligns representations (`R2 = 0.8065`) without delivering significant 0-grad NLL gains (`H_BOLT1`).** Predicting frozen Inkling Layer-2 residual deltas (`h_out - h_in`) from real Qwen4 PLE yielded higher closed-form train `R2` (`0.8065`) than either word-snapped PLE (`0.7757`) or shuffled rows (`0.7564`). However, adding that ridge projection directly without end-to-end gradient alignment (`Arm1`, gate `0.20` selected on `train_heal` alone) produced only `+0.0031 nats` on `eval_factual` (`95% CI [-0.0017, +0.0084]`, `p = 0.1127`), with low prose distortion (`KLD = 0.0032 nats`). Note also that gradient healing flipped the scalar gate sign (`-0.2642` for `Arm2`, `-0.2143` for `Arm3`, `-0.2873` for `Arm4`), indicating that the ridge-aligned direction needed downstream task re-orientation through Layers 3–23 (48 loop visits).
3. **Backward word-boundary snapping hurts cross-family alignment (`H_BOLT3`).** Mid-word subword phase mismatches occurred on `147 / 1,081` (`13.60%`) `eval_factual` tokens, `151 / 946` (`15.96%`) `train_heal` tokens, and `83 / 578` (`14.36%`) `eval_prose` tokens. Snapping mid-word Inkling spans backward to completed word boundaries (`Arm3`) degraded `eval_factual` NLL by `-0.0100 nats` relative to raw causal rolling suffixes (`Arm2`, 95% CI `[-0.0160, -0.0036]`, `25/36` losses for `Arm3`). Stalling the lookup mid-word discards active partial-word prefixes inside multi-token proper nouns that Qwen4's subword tokenizer actually hashed during pretraining.
4. **Live `.pleovl` overlay patching provides deterministic isolation and exact peel-off (`H_BOLT4`).** Mounted on `Arm2_Real_RawAlign_Heal` at unpadded `B = 1`, a serialized in-memory overlay covering 64 target-only rows shifted every targeted prompt while leaving untouched prompts and peel-off restores bit-identical, with zero edits to Inkling weights or the donor GGUF file on disk.

| `H_BOLT4` Check | Measured Value |
|---|---|
| Overlay size / rows / SHA-256 | `33,328 B` (`32.55 KiB`), 64 disjoint rows, `82b54aaa78f6944a803d40fcd134779280911bcbb1bf7188225623bb1a0477ea` |
| Targeted prompts (`n=6`) max abs logit diff | Mean `0.9490`, min `0.2204`, max `1.4133` (`[1.4133, 0.2204, 0.7426, 1.1278, 1.0013, 1.1885]`; `0/6` top-1 flips) |
| Untouched prompts (`n=6`) max abs logit diff | `0.000000` (`0` raw bit diffs) |
| Peel-off restore vs `Arm0` (`n=12`) | `0.000000` (`0` raw bit diffs) |
| Base Inkling full-model SHA-256 (pre == post) | `c03d024db0710b27a946173cc4fe91a787f6142d8975f725d35a58696ab88f4c` (`base_inkling_edits = 0`) |
| Cleaved donor GGUF disk integrity | `donor_ple_disk_unchanged = true` (`11,520,260,960 B`) |

## 4. Hardware Energy, Paging, and Verification Audit

All 5 sustained NVML inference windows (`>= 9.29 s`, `210–297` samples, `22.39–22.72 Hz`, `0` transient errors) achieved exact two-sided bracketing (`both_ends_bracketed = true`, `span_coverage_ratio = 1.0000`, `nvml_windows_ok = true`, raw GPU UUID omitted from JSON).

| Arm | Window (s) | Samples | Rate (Hz) | Mean Power (W) | Peak Power (W) | Latency (ms/seq) | Energy (J/seq) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Arm0_Base_Inkling` | `9.332` | 212 | `22.72` | `112.34` | `116.47` | `1,166.5` | `131.05` |
| `Arm1_ClosedForm_NoHeal` | `9.295` | 210 | `22.59` | `113.08` | `116.80` | `1,161.8` | `131.38` |
| `Arm2_Real_RawAlign_Heal` | `9.402` | 212 | `22.55` | `113.10` | `116.61` | `1,175.2` | `132.92` |
| `Arm3_Real_WordAlign_Heal` | `9.471` | 212 | `22.39` | `111.50` | `116.44` | `1,183.8` | `131.99` |
| `Arm4_Shuffled_B0_Control` | `13.181` | 297 | `22.53` | `91.94` | `113.36` | `1,647.7` | `151.48` |

- **Bridge & pager cost:** On uncontended windows (`Arm0`–`Arm3`), the Layer-2 `SeparateNormResidualBridge` added `<= 1.4%` GPU energy (`+1.87 J/seq` for `Arm2` vs `Arm0`, `+8.7 ms/seq`). Cold-plus-warm CPU `os.pread` paging across all 88 train+eval passages (`83,301` `os.pread` calls, `48,843` LRU cache hits) completed in `2.776 s` for `raw_align` (`~31.5 ms/seq` amortized) and `0.608 s` for `word_align` (warm cache).
- **Host-contention artifact on `Arm4` window:** `Arm4` ran the identical bridge tensor shape and identical `8`-sequence workload (`n_iters = 2`, `eval_batch_size = 4`), yet drew lower average GPU power (`91.94 W` vs `112.34 W`) over a longer wall span (`13.181 s` vs `9.332 s`), elevating `J/seq` to `151.48`. This reflects transient shared-host CPU contention slowing the reference PyTorch `causal_conv1d_fn` fallback, not extra FLOPs in the shuffled bridge.
- **Software & figure verification:** Dual fresh-subprocess pragma-free coverage (`test_and_coverage_1331.json`, `0` AST mocks, `ZERO_PRAGMA_OK`) measured **`96.58%`** across the 5 core modules (`ple_gguf_bridge_1331.py`: `97.52%`, `bridge_model_1331.py`: `99.14%`, `corpus_1331.py`: `100.00%`, `analysis_1331.py`: `100.00%`, `run_v100_1331.py`: `95.05%`) and **`97.83%`** on `plot_1331.py`. Figure audit (`figure_verify_1331.json`) passed with `0/0/0/0` renderer-extent overlaps on both primary and mutated payloads, `0` PNG text chunks, `300.0 DPI`, byte-exact regeneration (`dceba8d3...`), and mutated-JSON reactivity.

## 5. Scope Limits & Fuse Decision

- `certifies_zero_unknowns = false`. This test evaluated a single light healing budget (`32` passages, `32` AdamW steps, `lambda = 1000.0`, single injection layer `L = 2`) and `36` held-out factual passages without generative multi-hop QA or multi-layer bridges.
- **Decision (`F8_1331`):** Settle Fuse `F8_1331` as **`COLLAPSE_FLAT`**. Do not unlock a C++ cross-family PLE bolt-on prototype from this run. Any future revisit must pre-register a larger healing corpus and explicitly test whether the observed `+0.0176 nats` real-over-shuffled signal scales above `0.0200 nats` or saturates under higher-N evaluation.
