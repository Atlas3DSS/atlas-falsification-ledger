# Blackwell `sm_120` Speed x Bits x Recovery Pareto Sweep on Qwen4-35B-A3B

## Executive Summary

Across all seven bit-width points on a solo NVIDIA RTX PRO 6000 Blackwell Workstation Edition (`sm_120`, `96 GiB` VRAM) with all `256/256` routed MoE experts active and dense `Q8_0` / `F32` guardrails preserved, all three pre-registered composite hypotheses (`H1`, `H2`, `H3`) were **FALSIFIED** under strict pre-registered gates (`pareto_1253_results.json`, `0` six-gram overlap between calibration and held-out corpora, `zero_readonly_gguf_mutation_verified = true`, `certifies_zero_unknowns = false`).

The measured Pareto curve still reveals a sharp physical knee at **`Atlas-Q3_K_M` (`17.567 GiB`, `3.50` routed-MoE `bpw`)**: `287.4 J / net-verified` (`10.8x` below `Full-FP8`'s `3,105.8 J / net-verified`), `169.14 tok/s` median decode (`3.74x` faster than `Full-FP8`'s `45.21 tok/s`), `18/18` closed-book tasks passing (`16K` and `44K` needles passing), and `PPL = 7.2326` (`+2.25%` over `Atlas-Q4_K_M`). Shrinking past 3 bits to `Atlas-IQ2_XXS` (`10.826 GiB`, `2.06 bpw`, `117 IQ2_XXS + 6 Q2_K` MoE tensors) fails to speed up decode (`162.59 tok/s` vs `169.14 tok/s`), degrades held-out perplexity by `+59.63%` (`11.2909` vs `7.0731`), drops closed-book passes to `14/18` (`net_correct` `18 -> 10`, `-44.4%`), and bends `Joules / net-verified` upward by **`4.48x`** (`1,287.4 J / net-verified`) because degenerate outputs burn `2.49x` more total suite energy (`12,874.5 J` vs `5,174.0 J`) across `1.80x` fewer net-verified tasks.

![Blackwell sm_120 7-Point Speed x Bits x Recovery Pareto Figure](../figures/fig_pareto_1253.png)

## 1. Seven-Point Solo Blackwell `sm_120` Measurement Table

All seven points ran sequentially on the same solo RTX PRO 6000 Blackwell (`temperature = 0.0`, `top_k = 1`, reasoning disabled, `256/256` experts alive). `Full-FP8` ran under native `atlas-ingine` `ingine-serve` (`sm_120a`, `--max-ctx 65536 --ple-cache-mb 1024 --qsa-top-k 2048`) with isolated PyTorch FP8 perplexity; all six GGUF points ran under `llama.cpp` (`c3e91d61`, `sm_120`, AVX2-only host build, `-c 49152 -ngl 999 -fa on --jinja --no-host --load-mode dio --lazy-mode on --cache-ram 0 --no-cache-idle-slots --ctx-checkpoints 0 -ot per_layer_token_embd=CPU`) paired with read-only split `PLE-IQ4_NL` (`10.729 GiB` host-lazy, `0 B` VRAM) and optional `MTP-Q8_0` (`0.72 GiB`).

| Point | MoE `bpw` | Size (`GiB`) | Zero `INT2` | Held-Out `PPL` (`n=9`) | `pp` (`tok/s`) | Base `tg` Med (`tok/s`) | `+MTP` `tg` Med / Warm `rep-2` (`tok/s`) | Base Pass (`/18`) | `16K`/`44K` Needles | Base Total `J` | Base `J / net` | `+VL` `J / net` | Proc VRAM (`GiB`) | Host RSS (`GiB`) |
|---|---:|---:|:---:|---:|---:|---:|---:|:---:|:---:|---:|---:|---:|---:|---:|
| `Full-FP8` (`ingine`) | `8.00` | `56.034` | Yes | `10.0382 +/- 0.4479`* | `616.4` | `45.21` | `n/a` | `18/18` | `1/1`, `1/1` | `55,904.4` | `3,105.8` | `3,451.1` | `36.83` | `2.29` |
| `Atlas-Q4_K_M` | `4.50` | `21.582` | Yes | `7.0731 +/- 0.3734` | `9,412.9` | `171.85` | `78.40` / `167.82` | `18/18` | `1/1`, `1/1` | `13,590.0`** | `755.0`** | `954.7` | `22.62` | `1.65` |
| `Atlas-IQ4_XS` | `4.25` | `19.267` | Yes | `7.1773 +/- 0.3787` | `9,675.1` | `165.05` | `125.29` / `188.73` | `18/18` | `1/1`, `1/1` | `5,720.4` | `317.8` | `427.6` | `20.39` | `1.65` |
| **`Atlas-Q3_K_M` (`b*`)** | **`3.50`** | **`17.567`** | **Yes** | **`7.2326 +/- 0.3827`** | **`9,262.0`** | **`169.14`** | **`102.55` / `185.14`** | **`18/18`** | **`1/1`, `1/1`** | **`5,174.0`** | **`287.4`** | **`384.6`** | **`18.73`** | **`1.69`** |
| `Atlas-IQ3_M` | `3.30` | `16.309` | Yes | `7.4657 +/- 0.3981` | `8,786.9` | `173.86` | `73.43` / `181.93` | `18/18` | `1/1`, `1/1` | `5,520.7` | `306.7` | `451.5` | `17.51` | `1.68` |
| `Atlas-IQ3_XXS` | `3.06` | `14.621` | Yes | `8.1178 +/- 0.4453` | `8,827.5` | `163.04` | `80.78` / `167.66` | `18/18` | `1/1`, `1/1` | `6,263.6` | `348.0` | `401.3` | `15.82` | `1.68` |
| `Atlas-IQ2_XXS` | `2.06` | `10.826` | No (`INT2`) | `11.2909 +/- 0.6497` | `9,466.8` | `162.59` | `108.02` / `195.67` | `14/18` | `1/1`, `1/1` | `12,874.5` | `1,287.4` | `1,533.7` | `12.10` | `1.77` |

\* **Non-matched PPL window convention on `Full-FP8`:** `llama-perplexity -c 512` scores only the second `256` tokens of each `512`-token chunk conditioned on the first `256` tokens, whereas the isolated PyTorch `Full-FP8` script averaged cross-entropy over all `511` positions (`1..511`, including unconditioned cold-start prefixes). The six GGUF points (`7.0731 -> 11.2909`) are apples-to-apples under identical `llama-perplexity -c 512` (`9` disjoint chunks, `0` NaN/Inf).

\*\* **Cold lazy-PLE confound on `Atlas-Q4_K_M`:** `Atlas-Q4_K_M` was the first GGUF point run on cold storage cache under `--lazy-mode on`. Its `16K` needle TTFT was `13.57 s` (`elapsed = 88.78 s`, `146.4 W` mean GPU power) vs `1.77-1.91 s` (`elapsed = 16.58-23.13 s`, `280.7-344.2 W`) on warm Points `3-6`, and its `llama-perplexity` pass time dropped from `76.86 s/pass` on `Atlas-Q4_K_M` to `1.23 s/pass` once `PLE-IQ4_NL` pages were cached. On warm cache, `Atlas-Q4_K_M` shares the same `~300 J / net` trough (`2.06 J/gen-tok` steady-state, within `3%` of `Atlas-Q3_K_M`'s `2.07 J/gen-tok`).

## 2. Pre-Registered Verdicts and Exact Failure Shapes

### `H1` (3-4 Bit Pareto Knee `b*(tau)` vs Sub-3-Bit Cliff): **FALSIFIED** (4/6 sub-clauses met; 2 missed)

Four core physical predictions of `H1` held:
1. `beats_fp8_in_3_4_bit = true`: every 3-4 bit GGUF point matched `Full-FP8`'s `18/18` closed-book accuracy (`16K`/`44K` needles passing) at `4.1x-10.8x` lower `Joules / net-verified` (`287.4-755.0 J` vs `3,105.8 J`).
2. `iq2_ppl_degraded_ge_15pct = true`: `Atlas-IQ2_XXS` PPL jumped `+59.63%` over `Atlas-Q4_K_M` (`11.2909` vs `7.0731`; `Atlas-IQ3_XXS` at `3.06 bpw` already degraded `+14.77%` to `8.1178`).
3. `iq2_energy_bent_upward = true`: `Atlas-IQ2_XXS` bent `Joules / net-verified` upward `4.48x` above the `Atlas-Q3_K_M` knee (`1,287.4 J` vs `287.4 J`) even on warm disk cache (`16K` TTFT `1.77 s`, `44K` TTFT `4.94 s`).
4. `all_256_experts_alive = true`: every GGUF header verified `min_moe_expert_count = 256` across all `123` routed-MoE tensors (`41` blocks).

Strict `H1` was falsified on two pre-registered sub-clauses:
1. **Functional cliff missed the `-25%` gate by 1 task (`iq2_pass_degraded_ge_25pct = false`):** `Atlas-IQ2_XXS` scored `14/18` (`-22.2%` vs `18/18`, threshold `<= 13/18`). Preserving `Q8_0` dense attention/SSM/shared-expert/embedding guardrails, `F32` routers, and `PLE-IQ4_NL` kept `6/6` factual queries and both `16K`/`44K` passkey needles intact even at `2.06 bpw`. All four failures concentrated in strict code and schema synthesis:
   - `eval_rpn` (`python`): hallucinated nonexistent `operator.floz` (`AttributeError: module 'operator' has no attribute 'floz'`).
   - `longest_palindrome` (`python`): wrong dynamic-programming logic (`AssertionError`).
   - `json_metrics_row` and `json_tool_frame` (`raw JSON`): broken strict JSON output formatting.
   These four broken responses expanded total closed-book suite runtime to `70.92 s` (`12,874.5 J`, vs `16.58 s` / `5,174.0 J` on `Atlas-Q3_K_M`), driving the `4.48x` `J / net-verified` spike.
2. **Dual NVML hardware-counter vs trapezoidal-integral parity exceeded `5.0%` (`dual_nvml_parity_le_5pct = false`, max gap `8.54%`):** `nvmlDeviceGetTotalEnergyConsumption` vs `~20 Hz` power-integral relative differences were `8.54%` (`Full-FP8`), `6.41%` (`Atlas-Q3_K_M`), `6.12%` (`Atlas-IQ3_M`), `5.19%` (`Atlas-IQ3_XXS`), `4.58%` (`Atlas-IQ4_XS`), `4.36%` (`Atlas-Q4_K_M`), and `0.85%` (`Atlas-IQ2_XXS`). Because the Blackwell hardware energy accumulator updates at coarse `~1 s` internal cadence while instantaneous power steps sharply across short `16-23 s` bursts, the trapezoidal integral systematically overshot the hardware accumulator by `5.2%-6.4%` on short warm GGUF bursts and `8.54%` on `Full-FP8` step transitions. Both instruments agree on the exact knee ordering (`Atlas-Q3_K_M` lowest under both: `287.4 J/net` hardware counter vs `307.1 J/net` trapezoidal).

### `H2` (`+MTP-Q8_0` Speculative Speedup `>= 1.25x` on 3-4 Bit): **FALSIFIED**

Under the pre-registered median-of-3 throughput metric, enabling `--spec-type draft-mtp --model-draft Qwen4-35B-A3B-MTP-Q8_0.gguf` slowed decode on `6/6` GGUF points (`0.422x-0.759x`), raised `Joules / generated token` by `1.143x-1.521x`, and consumed `+0.923-1.158 GiB` extra VRAM (with `0` Python+JSON regression delta across all 6 points).

Per-repeat traces (`rep-0`, `rep-1`, `rep-2`) isolate two distinct effects:
1. **Cold lazy-PLE amplification:** Base faulted cold `PLE-IQ4_NL` rows only on `rep-0` (`17.1-30.5 tok/s`) before reaching steady state on `rep-1` and `rep-2` (`162.6-174.8 tok/s`), so the median-of-3 landed on steady state. `+MTP-Q8_0` spawned a fresh server process whose draft proposals touched extra PLE rows across both `rep-0` (`14.0-24.9 tok/s`) and `rep-1` (`73.4-125.3 tok/s`), pushing the median-of-3 onto the half-warm `rep-1`.
2. **Warm steady-state ceiling still misses `1.25x`:** On warm `rep-2`, `+MTP-Q8_0` reached `167.82 tok/s` (`0.96x` vs Base `rep-2` `174.74`) on `Atlas-Q4_K_M`, `188.73` (`1.14x` vs `165.05`) on `Atlas-IQ4_XS`, `185.14` (`1.07x` vs `172.31`) on `Atlas-Q3_K_M`, `181.93` (`1.05x` vs `173.86`) on `Atlas-IQ3_M`, `167.66` (`1.03x` vs `163.04`) on `Atlas-IQ3_XXS`, and `195.67` (`1.20x` vs `162.59`) on `Atlas-IQ2_XXS`. Even excluding cold-start page faults completely, `MTP-Q8_0` delivered `0.96x-1.14x` across the 3-4 bit range on `sm_120` — below the pre-registered `1.25x` bar — because base `3B`-active MoE decode already runs near `170 tok/s` (`~5.9 ms/tok`), leaving narrow headroom over draft+verify launch cost.

### `H3` (External Verified Ledger Recovery vs Cut-4a Generic Decoy): **FALSIFIED**

Hard safety invariants held across all seven bit-widths:
- **Fail-closed negative controls (`28/28`, `100%`):** across all seven points (`4` absent/forbidden keys per point), `0` receipts leaked, `28/28` queries were rejected by the SQLite SHA-256 hash-chained ledger, and `28/28` responses abstained cleanly.
- **Monotonic commit-or-keep (`0` regressions):** no passing Base task was overwritten by a failing retry.
- **Native `atlas-ingine` `qsa_widen` on `Full-FP8`:** `status = 200`, `committed = true`, `attempts = 1`, `widen_fires = 0`, `final_budget_tokens = 128`, verified SHA-256 `head_root`.

However, `H3`'s recovery-lift claim failed on the only point with Base failures (`Atlas-IQ2_XXS`, `4` failed tasks; Points `1-6` scored `18/18` with `0` retry attempts):
- **Structured Verified Ledger retry recovered `2/4`** (`eval_rpn`, `json_metrics_row`; failed `longest_palindrome`, `json_tool_frame`).
- **Matched-budget Cut-4a generic retry ("previous response did not pass validation, try again") recovered `3/4`** (`eval_rpn`, `longest_palindrome`, `json_tool_frame`; failed `json_metrics_row`), outperforming structured verifier feedback `3` vs `2`.
- **Energy did not recover below the knee:** adding the external recovery pass on `Atlas-IQ2_XXS` raised `net_correct` from `10 -> 14` (`16/18`), but total combined energy rose to `1,533.7 J / net-verified` (`5.34x` above `Atlas-Q3_K_M`'s `287.4 J / net-verified`).
- **Protocol frame emission varied non-monotonically across bit-widths:** out of `8` positive ledger-grounding prompts, exact `CALL_LEDGER{"key": "..."}END_CALL` frames were emitted `3/8` (`Full-FP8`), `3/8` (`Atlas-Q4_K_M`), `5/8` (`Atlas-IQ4_XS`), `5/8` (`Atlas-Q3_K_M`), `2/8` (`Atlas-IQ3_M`), `7/8` (`Atlas-IQ3_XXS`), and `5/8` (`Atlas-IQ2_XXS`). Whenever a valid frame was emitted, grounding succeeded `100%` (`30/30`).

## 3. Layer-2 Bubble-Edge Radar (`TW1`-`TW4`)

All four tripwires fired on the live `7 x 18 = 126` outcome table, each isolating a concrete mechanism (`certifies_zero_unknowns = false`, `absence_of_alarm_is_not_proof_of_completeness = true`):

| Tripwire | Status | Key Statistic | Concrete Mechanism Identified |
|---|---|---|---|
| `TW1` Good-Turing | `OPEN_FRONTIER` | `n=126`, `s=37`, `n1=14`, missing mass `11.11% > 5%`, `Chao1 >= 59.8` | 18-task closed-book suite leaves unseen failure modes unmeasured. |
| `TW2` Neptune Residuals | `NEPTUNE_RESIDUAL_DETECTED` | `effective_moe_bpw` `kruskal_H = 24.59`, `p = 0.002375 < 0.0025`; lag-1 `r = 0.483` | Non-linear failure onset at `2.06 bpw` (`Atlas-IQ2_XXS`) after flat `18/18` plateau. |
| `TW3` Variance Excess | `HIDDEN_STATE_SUSPECTED` | `var_ratio = 239.29`, `chi2 = 3,350.1`, `p = 0.0` (`sigma0 = 5.0 tok/s`) | Cold-to-warm `--lazy-mode on` `PLE-IQ4_NL` page-fault transient across repeats `0-2`. |
| `TW4` Instrument Disagreement | `INSTRUMENT_DISAGREEMENT` | `2/7` disagreements (`28.6%`), `kappa = 0.364`, `0.0%` false-green rate | `Full-FP8` (different PyTorch PPL window) and `Atlas-IQ3_XXS` (`PPL +14.8%` warning before functional break at `18/18`). |

## 4. Verification, Artifact Provenance, and Coverage

- **Pre-registration integrity:** `PRE_REGISTERED_1253.md` was SHA-256 sealed (`62dad0772cb13b3a...`) prior to code execution and remained byte-identical post-run.
- **Read-only GGUF integrity:** all four audited trunks (`Atlas-Q4_K_M`, `Atlas-IQ4_XS`, `Atlas-Q3_K_M`, `Atlas-IQ3_M`) plus `PLE-IQ4_NL` and `MTP-Q8_0` were opened strictly read-only, pinned to the published `SHA256SUMS.txt` digests, and verified unchanged pre- and post-sweep via exact `(st_size, st_mtime_ns)` signatures (`zero_readonly_gguf_mutation_verified = true`, `mtime` unchanged since `2026-12-04 12:18-13:37` prior to sweep start).
- **Cliff quant provenance:** `Atlas-IQ3_XXS` (`14.621 GiB`, `120 IQ3_XXS + 3 Q3_K`, `256/256` experts, `0 INT2`, SHA-256 `919e00f8...`) and `Atlas-IQ2_XXS` (`10.826 GiB`, `117 IQ2_XXS + 6 Q2_K`, `256/256` experts, SHA-256 `175aba2b...`) were quantized from lossless BF16 using the identical open calibration imatrix and dense `Q8_0`/`F32` guardrails (with explicit non-`IQ*` overrides on the `19` non-imatrix `output_hc`/`blk.40` tensors and lossless `BF16` copy on `blk.1.ple_conv1d.weight`, the sole imatrix-size mismatch across `911` tensors).
- **Strict zero-pragma zero-mock CPU coverage (`python_coverage.log`):** all five `.py` files verified `0` `pragma: no cover` comments via Python `tokenize`; strict clean-subprocess coverage cleared `>= 90.0%` on every target module (`build_eval_corpus_1253.py: 44/45 (97.8%)`, `pareto_sweep_1253.py: 848/919 (92.3%)`, `plot_pareto_1253.py: 197/201 (98.0%)`).
- **Figure verification (`fig_pareto_1253.png`):** `5880 x 3480 px` (`300 DPI`, `990,188` bytes), `0` bounding-box overlaps across annotations/titles/legends/ticks, pixel-exact deterministic regeneration across two runs (`60c903dc...`), mutated-JSON reactivity verified, and `0` metadata leaks (`{"Software": "Matplotlib"}`).

## 5. Engineering Takeaways

1. **Deploy `Atlas-Q3_K_M` (`17.57 GiB`) or `Atlas-IQ3_M` (`16.31 GiB`) on Blackwell `sm_120`; stop before `INT2`.** Both deliver `18/18` closed-book passes, `169-174 tok/s` warm decode, `17.5-18.7 GiB` process VRAM, and `287-307 J / net-verified` (`10x` below `Full-FP8`). Crossing into `Atlas-IQ2_XXS` (`2.06 bpw`) saves `3.8-6.7 GiB` VRAM while delivering zero decode speedup (`162.6 tok/s`), `+59.6%` PPL degradation, and `4.48x` worse energy per net-verified task (`1,287.4 J/net`).
2. **Dense `Q8_0` guardrails and `PLE-IQ4_NL` mask memory loss but not algorithmic/schema drift.** Even at `2.06 bpw`, `6/6` factual queries and both `16K`/`44K` needles survived intact while Python symbol synthesis (`operator.floz`) and strict JSON syntax broke first. Perplexity (`+14.8%` at `Atlas-IQ3_XXS`, `+59.6%` at `Atlas-IQ2_XXS`) warned one bit-width earlier than the 18-task functional cliff.
3. **Do not enable `MTP-Q8_0` speculative decode by default on fast Blackwell `sm_120` GGUFs without warming PLE and verifying acceptance gain.** Under `--lazy-mode on`, `MTP-Q8_0` paid severe cold-PLE penalties (`0.42x-0.76x` median), and even on warm `rep-2` topped out at `0.96x-1.20x` at `+1.0 GiB` VRAM cost.
4. **Separate cold-start I/O from compute in lazy-PLE benchmarks.** One uncached `--lazy-mode on` run inflated `Atlas-Q4_K_M` suite energy `2.6x` (`755.0 J/net` vs `287.4 J/net` warm) and triggered `TW3` (`var_ratio = 239.3x`). Always run an untimed PLE warm-up pass before energy/latency sweeps whenever `--lazy-mode on` reads split embeddings from spinning media.
5. **External retries are not a substitute for staying above the 3-bit knee.** Verified Ledger enforced `100%` fail-closed rejection (`28/28`) and `0` monotonic regressions, but on `Atlas-IQ2_XXS` structured error feedback trailed a matched-budget generic retry (`2/4` vs `3/4`) and pushed energy to `1,533.7 J/net` (`5.34x` worse than running `Atlas-Q3_K_M` directly).
