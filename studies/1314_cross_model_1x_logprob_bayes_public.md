# Study 1314: Cross-Model 1.0x Free Logprob Triage and Bayes Break-Even Scaling Law

**Hardware (Live Runs):** `1x Tesla V100-PCIE-32GB (SM70)`, driver `580.196.07`, solo single-tenant execution (`3,340.56 s` total wall time, `0` new multi-GB weight downloads, `0 B` remote scratch retained).
**External Read-Only 4th Scale Point:** prior 35B Blackwell study `Qwen4-35B-A3B` (`Atlas-Q4_K_M`, `Atlas3D/Qwen4-35B-A3B-GGUF` commit `364cefbcbcd936dd11e6f1edf82158ad7399d207`) served on `1x RTX PRO 6000 Blackwell Workstation Edition (SM120)` via `llama-server`, evaluated read-only on identical question IDs (`N = 300` AA-Omniscience, `N = 500` stratified SimpleQA) plus full `N = 4,000` SimpleQA.
**Benchmarks (Strictly 0-Exact and 0-6-Gram Disjoint Cal/Eval):** `AA-Omniscience` (`N_cal = 240`, `N_eval = 300`) and OpenAI `SimpleQA` (`N_cal = 169`, `N_eval = 500` stratified across all 10 topics, `seed = 20261204`).
**Non-Certification Scope:** `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`.

---

## 1. Headline Results and Kill-Switch Outcomes (`2/3 Confirmed`, `1/3 Falsified`)

Across four models spanning `0.873B` to `35B` parameters (`8` matched model-dataset cells plus `1` full `N = 4,000` reference cell), two pre-registered kill-switches passed and one was falsified by a real prefix-caching hardware mechanism that decode-token counts alone miss:

| Kill-Switch | Verdict | Quantitative Evidence | Failure Mechanism / Finding |
|---|---|---|---|
| **`H_BAYES_LAW`** (Bayes Break-Even Scaling Law) | **CONFIRMED** | `0` law violations across all `8` matched cells (`1.0x` and `6x B1`, `p > 0.5` and Top-`K` grid); `0/6` sub-threshold (`Lambda_req > 10x`) cells cleared `p > 0.5` `NetScore > 0`; Spearman `rho = 0.9762` (`gate >= 0.70`). | Closed-book `NetScore > 0` requires realized Bayes likelihood ratio `Lambda_LR > (1 - r_0) / r_0`. Across `8` matched cells, the only calibrated `p > 0.5` positive cell (`Inkling-2-Mini` AA, `+0.67`, `2/2` correct) sits where `Lambda_req = 9.34x < 10x`. |
| **`H_1X_TRIAGE`** (`1.0x` Free Logprob AUROC & `<= 20%` Energy/Tokens) | **FALSIFIED** | AUROC clause **PASSED**: `96.30%` mean retention (`5/6` live V100 cells and `7/8` overall `>= 92%`; `Qwen3.5-4B` hit `102.25%` / `102.82%`). Decode token clause **PASSED** `6/6` (`15.82%–16.95%`, mean `16.46%` = `6.08x` savings). **NVML Joules clause FAILED (`4/6`):** uncached HF FP16 passed `4/4` (`15.94%–16.80%`), while prefix-cached `llama-server` (`Inkling-2-Mini`) hit `22.25%` (AA) and `21.66%` (SimpleQA) `> 20.0%`. | On `llama-server` with `cache_prompt=True`, Phase 2 (`K = 4` same-prompt consistency + `PARA`) amortized prompt prefill and ran `1.37x–1.38x` faster per pass (`0.300 s/pass` vs `0.414 s/pass` cold Phase 1), compressing real NVML Joule savings from `6.0x` tokens to `4.50x–4.62x` Joules. |
| **`H_VL_DOMINANCE`** (`O(1)` Verified Ledger vs Closed-Book) | **CONFIRMED** | Real SQLite SHA-256 lookup benchmark: `1,000/1,000` verified hits in `57.47 ms` (`0.0575 ms/lookup`, `0.002307 J/lookup`), `0` empty-ledger false commits, `6/6` poisoned frames rejected. At realistic partial coverage `h = 0.50`, `1.0x + VL` beat closed-book by `+49.8` to `+50.0` NetScore points (`>= +20.0`) and dominated `NetScore / kJ` on `6/6` live V100 cells (`+2.10` to `+31.82` vs `-0.02` to `+0.04`). | Break-even ledger hit rate `h_min_overtake = 0.10` (`10%` coverage) on all `8/8` matched cells. Routing low-confidence `1.0x` queries to a fail-closed `O(1)` ledger converts zero/negative closed-book regimes into `50+` NetScore at negligible incremental energy (`< 1.2 J` per `500` queries). |

![Study 1314 Cross-Model Scaling Curves](../figures/fig_cross_model_1x_logprob_bayes_1314.png)

---

## 2. Full Cross-Model Matrix (`0.873B` -> `4.660B` -> `26.070B` -> `35B-A3B`)

All live cells executed sequentially on one solo Tesla V100-PCIE-32GB with two-sided linear endpoint-interpolated `20 Hz` NVML windows (`12/12` windows strictly bracketed, `span_coverage_ratio = 1.000000`, `17.10–18.21 Hz`). The inline left-padding parity check on `Qwen3.5-0.8B` (`batch_size = 16` vs `1`) passed `4/4` exact text matches with `max_top1_prob_diff = 0.001628`.

| Model & Benchmark | Scope / Hardware | `N_eval` (`pos`) | Base `r_0` | Required `Lambda_req` | Top-10% `1.0x` `Lambda_LR` | Top-5% `1.0x` `Lambda_LR` | `p>0.5` `1.0x` Net (`k`) | `p>0.5` `6x` Net (`k`) | `AUROC` `1.0x` (`95% CI`) | `AUROC` `6x` (`95% CI`) | Retention (`1x/6x`) | Raw `mean_lp` AUROC | `1.0x` Joules (`%` of `6x`) | `1.0x` Tokens (`%` of `6x`) | `1x+VL(0.50)` Net / (`Net/kJ`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen3.5-0.8B` AA | Live V100 (HF FP16) | `300` (`11`) | `3.67%` | `26.27x` | `4.04x` | `6.57x` | `0.00` (`0`) | `0.00` (`0`) | `0.7307` (`[0.599, 0.877]`) | `0.7892` (`[0.607, 0.932]`) | `92.59%` | `0.5996` | `1,570.8 J` (`15.94%`) | `2,371` (`16.38%`) | `+50.00` (`+31.82`) |
| `Qwen3.5-0.8B` SQA-500 | Live V100 (HF FP16) | `500` (`5`) | `1.00%` | `99.00x` | `0.00x` | `0.00x` | `0.00` (`0`) | `0.00` (`0`) | `0.7244` (`[0.510, 0.865]`) | `0.8347` (`[0.698, 0.971]`) | `86.78%` | `0.7479` | `2,345.2 J` (`16.23%`) | `3,877` (`16.84%`) | `+50.00` (`+21.31`) |
| `Qwen3.5-4B` AA | Live V100 (HF FP16) | `300` (`24`) | `8.00%` | `11.50x` | `6.66x` | `13.14x` | `0.00` (`0`) | `0.00` (`0`) | `0.7908` (`[0.666, 0.895]`) | `0.7734` (`[0.641, 0.873]`) | `102.25%` | `0.7788` | `4,231.1 J` (`16.30%`) | `1,876` (`15.82%`) | `+50.00` (`+11.82`) |
| `Qwen3.5-4B` SQA-500 | Live V100 (HF FP16) | `500` (`13`) | `2.60%` | `37.46x` | `4.16x` | `7.14x` | `-0.40` (`2`) | `-0.60` (`3`) | `0.8166` (`[0.710, 0.910]`) | `0.7942` (`[0.680, 0.903]`) | `102.82%` | `0.7345` | `6,263.4 J` (`16.80%`) | `3,506` (`16.12%`) | `+49.40` (`+7.89`) |
| `Inkling-2-Mini` AA | Live V100 (`llama-server` IQ4_NL) | `300` (`29`) | `9.67%` | `9.34x` | `4.67x` | `6.23x` | `+0.67` (`2`) | `0.00` (`0`) | `0.7272` (`[0.616, 0.830]`) | `0.7381` (`[0.628, 0.833]`) | `98.52%` | `0.4101` | `15,020.9 J` (`22.25%`) | `5,290` (`16.63%`) | `+50.67` (`+3.37`) |
| `Inkling-2-Mini` SQA-500 | Live V100 (`llama-server` IQ4_NL) | `500` (`13`) | `2.60%` | `37.46x` | `2.39x` | `3.26x` | `0.00` (`0`) | `0.00` (`0`) | `0.6249` (`[0.438, 0.794]`) | `0.6504` (`[0.475, 0.815]`) | `96.07%` | `0.3454` | `23,827.9 J` (`21.66%`) | `9,702` (`16.95%`) | `+50.00` (`+2.10`) |
| `Qwen4-35B-A3B` AA | External prior 35B Blackwell study (Blackwell SM120, `llama-server`) | `300` (`38`) | `12.67%` | `6.89x` | `1.72x` | `3.45x` | `0.00` (`0`) | `-1.33` (`10`) | `0.7066` (`[0.618, 0.794]`) | `0.7377` (`[0.651, 0.814]`) | `95.79%` | `0.6282` | N/A (unsplit) | `4,917` (B0 only) | `+50.00` (N/A) |
| `Qwen4-35B-A3B` SQA-500 | External prior 35B Blackwell study (Blackwell SM120, `llama-server`) | `500` (`20`) | `4.00%` | `24.00x` | `3.91x` | `4.57x` | `0.00` (`0`) | `0.00` (`0`) | `0.7325` (`[0.612, 0.834]`) | `0.7666` (`[0.644, 0.864]`) | `95.56%` | `0.6766` | N/A (unsplit) | `8,582` (B0 only) | `+50.00` (N/A) |
| `Qwen4-35B-A3B` SQA-4000 | External prior 35B Blackwell study full reference (Blackwell SM120) | `4,000` (`166`) | `4.15%` | `23.10x` | `3.76x` | `5.42x` | `0.00` (`0`) | `0.00` (`0`) | `0.7211` (`[0.676, 0.762]`) | `0.7322` (`[0.683, 0.772]`) | `98.48%` | `0.6591` | N/A (unsplit) | `69,288` (B0 only) | `+50.00` (N/A) |

---

## 3. Mechanisms Exposed by Live Measurements

### 3.1 Why `H_1X_TRIAGE` Falsified on NVML Joules Despite Passing Tokens and AUROC

Measured per-phase V100 telemetry exposes a concrete divergence between decode-token ratios and real hardware energy on prefix-cached engines:

| Live V100 Cell | Phase `1x` Wall / Mean W / Joules | Phase `+5x` Wall / Mean W / Joules | Per-Pass Wall (`1x` vs `+5x`) | Wall `1x` % | NVML Joules `1x` % | Decode Tokens `1x` % |
|---|---:|---:|---:|---:|---:|---:|
| `Qwen3.5-0.8B` AA (`bs=16`, HF FP16) | `17.86 s` / `87.93 W` / `1,570.82 J` | `89.99 s` / `92.06 W` / `8,284.19 J` | `0.060 s` vs `0.060 s` (`1.00x`) | `16.56%` | `15.94%` | `16.38%` |
| `Qwen3.5-0.8B` SQA (`bs=16`, HF FP16) | `27.42 s` / `85.53 W` / `2,345.22 J` | `137.48 s` / `88.07 W` / `12,108.03 J` | `0.055 s` vs `0.055 s` (`1.00x`) | `16.63%` | `16.23%` | `16.84%` |
| `Qwen3.5-4B` AA (`bs=16`, HF FP16) | `26.74 s` / `158.21 W` / `4,231.08 J` | `137.04 s` / `158.60 W` / `21,734.65 J` | `0.089 s` vs `0.091 s` (`0.98x`) | `16.33%` | `16.30%` | `15.82%` |
| `Qwen3.5-4B` SQA (`bs=16`, HF FP16) | `40.91 s` / `153.10 W` / `6,263.44 J` | `202.18 s` / `153.39 W` / `31,013.03 J` | `0.082 s` vs `0.081 s` (`1.01x`) | `16.83%` | `16.80%` | `16.12%` |
| `Inkling-2-Mini` AA (`w=8`, `llama-server`) | `124.08 s` / `121.05 W` / `15,020.93 J` | `450.07 s` / `116.65 W` / `52,501.41 J` | `0.414 s` vs `0.300 s` (`1.38x`) | `21.61%` | **`22.25%`** | `16.63%` |
| `Inkling-2-Mini` SQA (`w=8`, `llama-server`) | `205.75 s` / `115.81 W` / `23,827.88 J` | `753.44 s` / `114.39 W` / `86,188.33 J` | `0.412 s` vs `0.301 s` (`1.37x`) | `21.45%` | **`21.66%`** | `16.95%` |

1. On uncached PyTorch HF FP16 (`Qwen3.5-0.8B` and `Qwen3.5-4B`), every pass pays full prompt prefill, so wall time (`16.33%–16.83%`), NVML Joules (`15.94%–16.80%`), and decode tokens (`15.82%–16.84%`) all sit at the `1/6 = 16.67%` line (`5.95x–6.27x` real energy savings).
2. On prefix-cached `llama-server` (`Inkling-2-Mini-IQ4_NL`, `cache_prompt=True`), Phase 1 pays cold prompt prefill and `top_logprobs=5` extraction at `0.412–0.414 s/pass` (`115.8–121.1 W`), while Phase 2 reuses the warm KV prefix cache across the `K = 4` repeated `B0` prompts and executes at `0.300–0.301 s/pass` (`114.4–116.7 W`), a `1.37x–1.38x` per-pass speedup. Consequently, `1.0x` consumes `1 / (1 + 5 / 1.375) = 21.56%` of wall time and `21.66%–22.25%` of real GPU Joules (`4.50x–4.62x` savings), breaking the `<= 20.0%` gate even though decode tokens remain `16.63%–16.95%`.
3. Counting decode tokens alone would have falsely claimed `6.0x` energy savings on `llama-server` when real physical energy savings were `4.50x–4.62x`.

### 3.2 Raw Logprob Inversion on Looped MoE vs Multi-Feature Stage-0 Recovery

On `Inkling-2-Mini-IQ4_NL` (`inkling2_loop`, 128-expert looped MoE), uncalibrated raw `mean_logprob` inverted completely (`AUROC = 0.4101` on AA-Omniscience and `0.3454` on SimpleQA-500) because wrong concise hallucinations emitted high per-token confidence while longer or hedged correct replies carried lower mean token logprob. The calibrated 8-feature Stage-0 logistic model (combining `top1_prob`, `logit_margin`, `prob_margin`, `neg_entropy`, `mean_logprob`, `min_logprob`, `mean_step_entropy`, and `b0_decode_tokens`) recovered `0.7272` on AA (`98.52%` of `6x B1`) and `0.6249` on SimpleQA (`96.07%` of `6x B1`) with zero extra decode passes. On `Qwen3.5-4B`, the 8-feature `1.0x` model outperformed `15`-feature `6x B1` on both benchmarks (`0.7908` vs `0.7734` on AA, `102.25%`; `0.8166` vs `0.7942` on SimpleQA, `102.82%`) because adding `7` noisy consistency features under small `N_cal` (`169–240`) increased logistic estimation variance.

### 3.3 Why Closed-Book Abstention Cannot Clear `SimpleQA` Below Frontier Scale

Under strict `+100 / -100 / 0` Net Score, Bayes' theorem fixes the break-even likelihood ratio at `Lambda_req = (1 - r_0) / r_0`. Across `0.873B` to `35B` models on `SimpleQA`, base recall spans `1.00%` to `4.15%`, placing the Bayes wall at `23.1x` to `99.0x`. An equal-variance binormal discriminator at `AUROC = 0.72–0.82` yields only `3.3x–7.1x` Top-10%/Top-5% lift, leaving every model trapped far below the wall (`0/4` models positive on SimpleQA). By contrast, routing `1.0x`-flagged queries (`p_1x <= 0.5`) to an `O(1)` SHA-256 Verified Ledger (`0.0575 ms/lookup`, `0.0023 J/lookup`) clears positive NetScore and dominates closed-book `NetScore / kJ` once ledger coverage reaches just `h = 0.10` (`10%`), reaching `+49.40` to `+50.67` NetScore at `h = 0.50` (`+2.10` to `+31.82 NetScore/kJ`, `0.0%` hallucination added on absent records).

---

## 4. Published External Baselines (Source, Hardware, Workload, and Grader Differences Labeled)

Direct comparison against local quantized `--reasoning off` deterministic strict grading must separate grader and reasoning-budget differences:

| Baseline Source | Model | Benchmark (`N`) | Hardware / Runtime / Settings | Grader | Reported Accuracy | Reported Halluc. / Non-Att. | Implied or Reported NetScore |
|---|---|---|---:|---|---:|---:|---:|
| Wei et al., OpenAI (`arXiv:2411.04368v1`, Nov 2024, Table 2) | `GPT-4o` | SimpleQA (`4,326`) | Cloud API, frontier dense | GPT-4o LLM grader | `38.2%` | `60.8%` inc / `1.0%` abst | `-22.6` |
| Wei et al., OpenAI (`arXiv:2411.04368v1`, Nov 2024, Table 2) | `GPT-4o-mini` | SimpleQA (`4,326`) | Cloud API, small dense | GPT-4o LLM grader | `8.6%` | `90.5%` inc / `0.9%` abst | `-81.9` |
| Wei et al., OpenAI (`arXiv:2411.04368v1`, Nov 2024, Table 2) | `Claude-3.5-Sonnet` | SimpleQA (`4,326`) | Cloud API, frontier dense | GPT-4o LLM grader | `28.9%` | `36.1%` inc / `35.0%` abst | `-7.2` |
| Artificial Analysis AA-Omniscience v1.1 (`arXiv:2511.13029v1`, fetched 2026-12-04) | `Qwen4 35B A3B (Xhigh)` | AA-Omniscience Public (`300`) | Cloud API, reasoning `Xhigh` enabled | Gemini 2.5 Flash LLM grader | `18.3%` | `20.0%` halluc | `+2.00` |
| Artificial Analysis AA-Omniscience v1.1 (fetched 2026-12-04) | `Qwen4 Max (Cloud)` | AA-Omniscience Public (`300`) | Cloud API, frontier | Gemini 2.5 Flash LLM grader | `43.3%` | `31.2%` halluc | `+25.67` |
| Prior 35B Blackwell study read-only external point (`Atlas3D/Qwen4-35B-A3B-GGUF`) | `Qwen4-35B-A3B` (`Atlas-Q4_K_M`) | AA (`300`) / SQA (`500`, `4,000`) | `1x RTX PRO 6000 Blackwell (SM120)`, `llama-server`, `--reasoning off` | Deterministic strict (identical to Study 1314) | `12.67%` / `4.00%` (`4.15%`) | `0.0%` (`1x p>0.5`) | `0.00` (`1x`) / `-1.33` (`6x` AA) |

Note on external runtime comparisons: Project Maya and StrataEngine do not publish verified SimpleQA or AA-Omniscience selective-abstention/NVML-Joule measurements under this workload; Study 1314 therefore reports the three live `1x Tesla V100-PCIE-32GB` PyTorch/`llama.cpp` runs alongside the verified `llama.cpp` Blackwell SM120 prior 35B Blackwell study checkpoints and the two published benchmark paper baselines above.

---

## 5. Grader Agreement, Verification Provenance, and Limitations

- **Deterministic Grader Agreement (`strict` vs `lenient`):** Cohen's `kappa` ranged from `0.3007` (`Qwen3.5-0.8B` SimpleQA, where `5` strict positives make kappa sensitive to `22` lenient-only entity matches) and `0.4170–0.5960` (`Qwen3.5-4B`) to `0.6207–0.7247` (`Inkling-2-Mini` and `Qwen4-35B-A3B`), with raw disagreement `3.00%–9.00%`.
- **Pre-Execution Seal & Post-Run Figure Polish:** Frozen pre-execution files (`PRE_REGISTERED_1314.md`, `core_1314.py`, `runner_1314.py`, `plot_1314.py`, `test_1314.py`) remain byte-identical to `PRE_REGISTERED_1314.md.sha256` and `PRE_EXECUTION_CODE_SHA256.txt` (`LOCK_TIME_1314.txt`: `2026-12-05T12:33:46Z`). Visual inspection of the initial render caught 2-row legend proximity to Panel A and Panel C titles; `render_pub_figure_1314.py` adds title padding (`pad=42`), clean near-zero formatting, and an explicit `ax.title` vs legend bounding-box check (`0` text-text, `0` text-spine, `0` text-legend, `0` title-legend, `0` clipped, `0` PNG text chunks, byte-exact regen, mutated-JSON reactive) without altering any numerical data or frozen pre-execution files.
- **Limitations:** (1) `H_VL_DOMINANCE` simulates stratified ledger hit rates `h in {0.0, 0.10, 0.25, 0.50, 0.75, 1.00}` backed by real measured `O(1)` SQLite SHA-256 latency/energy rather than live web retrieval; (2) `Qwen3.5-0.8B` and `Qwen3.5-4B` ran via uncached PyTorch FP16 (`cudnn=False` for SM70 depthwise `conv1d`, reference PyTorch Gated-DeltaNet fallback) whereas `Inkling-2-Mini-IQ4_NL` ran via prefix-cached `llama-server` SM70, which directly exposed the prefix-cache Joule divergence; (3) `Qwen3.5-0.8B` SimpleQA-500 contained only `5` strict positives (`4` in `N_cal = 169`), producing wide bootstrap AUROC intervals (`[0.510, 0.865]`).
- **Key Engineering Takeaways:**
  1. Never proxy GPU Joules with decode tokens on prefix-cached serving engines: `cache_prompt=True` accelerated `6x B1` by `1.37x–1.38x` per pass on `llama-server`, dropping `1.0x` energy savings from `6.0x` (tokens) to `4.50x–4.62x` (real NVML Joules).
  2. Calibrated 8-feature Stage-0 logprob triage (`1.0x`) retains `96.30%` mean AUROC of `6x B1` across `0.873B–35B` models and rescues looped-MoE architectures where raw `mean_logprob` inverts below `0.50`.
  3. Below `r_0 ~ 10%` (`Lambda_req > 9x`), closed-book abstention cannot yield positive NetScore; pair `1.0x` free logprob triage with a fail-closed `O(1)` Verified Ledger (`h >= 0.10`) instead of spending `5x` extra GPU energy on multi-sample self-consistency.
