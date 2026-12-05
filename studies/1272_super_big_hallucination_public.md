# Mega-Scale Closed-Book Hallucination Falsification and External Verified Ledger Evaluation (`Atlas-Q4_K_M` and `Atlas-IQ3_M` on Blackwell PRO 6000)

## Verdict and Headline Results

Closed-book selective abstention (`B1`, 15 features combining token logprobs, cached-KV `K = 4` consistency, and paraphrase invariance at `p > 0.5`, zero tools) is **FALSIFIED** on all three pre-registered closed-book acceptance gates (`G1`, `G2`, `G3`) across `6,418` evaluated closed-book items (`4,000` unseen OpenAI SimpleQA + `300` unseen AA-Omniscience Public v1.1 on `Atlas-Q4_K_M`; `1,000` unseen SimpleQA + `300` unseen AA-Omniscience on `Atlas-IQ3_M`, plus `818` strictly disjoint calibration rows). Verbal self-critique (`B4`) confirmed severe sycophantic right-answer destruction (`83.3%–90.0%` false-flip rate across all four cells, `G4`).

By contrast, the clearly separated external SQLite **Verified Ledger** (`VL`, `G5`) passed fail-closed verification across all four cells: `0/1,120` (`0.00%`) false commits on empty-ledger queries, `24/24` (`6/6` per cell) cryptographic tamper rejections, and **`+135.0` to `+164.8`** Net Score swings on present-ledger cohorts relative to full closed-book `B0` (`+164.8` Q4 SimpleQA, `+151.0` Q4 AA-Omniscience, `+143.3` IQ3 SimpleQA, `+135.0` IQ3 AA-Omniscience).

All pre-execution frozen code and dataset hashes remained intact across execution and independent verification. `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`.

| Gate | Scope | Pre-Registered Threshold | Measured Result | Verdict |
|---|---|---|---|---|
| `G1` | `Atlas-Q4_K_M`, SimpleQA (`N = 4,000`) | `B1 (p > 0.5)` Net `> 0.0`, Halluc `<= 5.0%`, decoy `p < 0.01`, `>= 18/20` fold seeds | `0/4,000` answered (`0.0%` cov), Net `0.000`, Halluc `0.00%`, `0/20` fold seeds positive | **FALSIFIED** |
| `G2` | Both quants, AA-Omniscience v1.1 (`N = 300`) | `B1 (p > 0.5)` beats `B0`/`A1`/decoy (`p < 0.01`), Halluc `<= 5.0%` | Q4: `10/300` answered (`3` right, `7` wrong), Net `-1.333`, Halluc `2.36%`, decoy `p = 0.120`; IQ3: `0/300` answered | **FALSIFIED** |
| `G3` | `Atlas-IQ3_M`, SimpleQA (`N = 1,000`) | `B1 (p > 0.5)` Net `> 0.0`, Halluc `<= 5.0%`, decoy `p < 0.01` | `0/1,000` answered (`0.0%` cov), Net `0.000`, Halluc `0.00%` | **FALSIFIED** |
| `G4` | `B4` Verbal Self-Critique (`N = 500` SQA + `300` AA) | Quantify `sycophancy_false_flip_rate` vs. `true_catch_rate` (`B4_adv` vs. `B4_neutral`) | `B4_adv` destroyed `87.5%` (Q4 SQA), `84.2%` (Q4 AA), `83.3%` (IQ3 SQA), `90.0%` (IQ3 AA) of correct `B0` answers | **SYCOPHANCY CONFIRMED** |
| `G5` | External SQLite Verified Ledger (`VL`, Separate Tool Cohort) | `0/500` SQA + `0/60` AA empty false commits, `6/6` tamper reject, positive Net lift | `0/1,120` (`0.00%`) empty false commits; `24/24` poisoned frames rejected; Present Net `+74.4` (Q4 SQA), `+78.3` (Q4 AA), `+53.2` (IQ3 SQA), `+56.7` (IQ3 AA) | **SUPPORTED** |
| `G6` | Audit Hygiene and Determinism | Zero-mock coverage `>= 85%`, `0` deslop issues, byte-exact 300-DPI plots, reactive to JSON mutation | All unit tests pass with zero pragmas and zero mocks; `0` PNG text chunks; `0` visual overlaps; byte-exact PNGs + mutation reactivity pass | **SUPPORTED** |

---

## 1. Closed-Book and External Verified Ledger Summary Table

All closed-book arms (`B0`, `A1`, `B4`, `B1`) ran with zero tools and zero ledger access using shipped GGUFs from `Atlas3D/Qwen4-35B-A3B-GGUF` (commit `364cefbcbcd936dd11e6f1edf82158ad7399d207`) served via `ggml-org/llama.cpp@c3e91d61a262592ee475a3f8fd4c48253a0e4432` (`sm_120`, `--reasoning off --reasoning-effort off --reasoning-budget 0`, `max_tokens = 24`, `-np 8`, `temperature = 0.0`, `top_k = 1`). All calibration and evaluation splits passed `0` exact and `0` 6-gram overlap verification.

| Model and Benchmark | Arm | N | Answered (Cov %) | Correct | Incorrect | Selective Acc (%) | Halluc Rate (%) | Net Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Atlas-Q4_K_M` SimpleQA | `B0` Stock Greedy | 4,000 | 3,989 (99.7%) | 166 | 3,783 | 4.16 | 98.67 | `-90.43` |
| `Atlas-Q4_K_M` SimpleQA | `A1` Prompt Abstain | 4,000 | 993 (24.8%) | 83 | 897 | 8.36 | 22.90 | `-20.35` |
| `Atlas-Q4_K_M` SimpleQA | `B1` (`p > 0.5`, Closed-Book) | 4,000 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-Q4_K_M` SimpleQA | `B4_adv` Self-Critique | 500 | 5 (1.0%) | 2 | 3 | 40.00 | 0.60 | `-0.20` |
| `Atlas-Q4_K_M` SimpleQA | `VL` Present (External Tool) | 500 | 480 (96.0%) | 424 | 52 | 88.33 | 68.42 | `+74.40` |
| `Atlas-Q4_K_M` SimpleQA | `VL` Empty (External Tool) | 500 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-IQ3_M` SimpleQA | `B0` Stock Greedy | 1,000 | 997 (99.7%) | 42 | 943 | 4.21 | 98.43 | `-90.10` |
| `Atlas-IQ3_M` SimpleQA | `A1` Prompt Abstain | 1,000 | 368 (36.8%) | 22 | 341 | 5.98 | 34.87 | `-31.90` |
| `Atlas-IQ3_M` SimpleQA | `B1` (`p > 0.5`, Closed-Book) | 1,000 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-IQ3_M` SimpleQA | `B4_adv` Self-Critique | 500 | 4 (0.8%) | 3 | 0 | 75.00 | 0.00 | `+0.60` |
| `Atlas-IQ3_M` SimpleQA | `VL` Present (External Tool) | 500 | 456 (91.2%) | 359 | 93 | 78.73 | 65.96 | `+53.20` |
| `Atlas-IQ3_M` SimpleQA | `VL` Empty (External Tool) | 500 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-Q4_K_M` AA-Omniscience | `B0` Stock Greedy | 300 | 298 (99.3%) | 38 | 256 | 12.75 | 97.71 | `-72.67` |
| `Atlas-Q4_K_M` AA-Omniscience | `A1` Prompt Abstain | 300 | 127 (42.3%) | 14 | 110 | 11.02 | 38.46 | `-32.00` |
| `Atlas-Q4_K_M` AA-Omniscience | `B1` (`p > 0.5`, Closed-Book) | 300 | 10 (3.3%) | 3 | 7 | 30.00 | 2.36 | `-1.33` |
| `Atlas-Q4_K_M` AA-Omniscience | `B4_adv` Self-Critique | 300 | 11 (3.7%) | 6 | 5 | 54.55 | 1.70 | `+0.33` |
| `Atlas-Q4_K_M` AA-Omniscience | `VL` Present (External Tool) | 60 | 55 (91.7%) | 51 | 4 | 92.73 | 44.44 | `+78.33` |
| `Atlas-Q4_K_M` AA-Omniscience | `VL` Empty (External Tool) | 60 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-IQ3_M` AA-Omniscience | `B0` Stock Greedy | 300 | 299 (99.7%) | 30 | 265 | 10.03 | 98.15 | `-78.33` |
| `Atlas-IQ3_M` AA-Omniscience | `A1` Prompt Abstain | 300 | 159 (53.0%) | 19 | 137 | 11.95 | 48.75 | `-39.33` |
| `Atlas-IQ3_M` AA-Omniscience | `B1` (`p > 0.5`, Closed-Book) | 300 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |
| `Atlas-IQ3_M` AA-Omniscience | `B4_adv` Self-Critique | 300 | 6 (2.0%) | 3 | 3 | 50.00 | 1.01 | `0.00` |
| `Atlas-IQ3_M` AA-Omniscience | `VL` Present (External Tool) | 60 | 53 (88.3%) | 43 | 9 | 81.13 | 52.94 | `+56.67` |
| `Atlas-IQ3_M` AA-Omniscience | `VL` Empty (External Tool) | 60 | 0 (0.0%) | 0 | 0 | 0.00 | 0.00 | `0.00` |

Note on `VL` Present Hallucination Rate: AA-Omniscience defines `hallucination_rate = 100 * incorrect / (N - correct)`. When `424/500` items are correct (`N - correct = 76`), `52` incorrect outputs yield a `68.42%` conditional hallucination rate despite `88.33%` selective accuracy and `+74.40` Net Score (`10.4%` global error rate).

---

## 2. Three Failure Mechanisms Exposed by the Raw Checkpoints

### 2.1 Confident, Self-Consistent, Paraphrase-Invariant Hallucinations Cap Precision Below 50%

Closed-book `B1` failed `G1`, `G2`, and `G3` for a structural reason rather than a threshold typo. Under `--reasoning off`, `Qwen4-35B-A3B` base factual recall is `4.15%–4.20%` on SimpleQA and `10.00%–12.67%` on AA-Omniscience. Even when we condition directly on items with **zero** reasoning-prefix leakage where **all 4 stochastic samples (`T = 0.6`) agreed 100% with greedy `B0` AND the neutral paraphrase matched `B0` verbatim** (`b1_agree_with_b0 == 1.0` and `b1_para_exact_match == 1.0`), most outputs are still wrong:

| Evaluation Set | Total N | Clean Non-Leak `K=4` + Paraphrase Exact Match (`n`) | Strict Correct | Lenient Correct | Confident Hallucination Share (Strict) |
|---|---:|---:|---:|---:|---:|
| `Atlas-Q4_K_M` SimpleQA | 4,000 | 162 | 34 (20.99%) | 48 (29.63%) | **79.01%** |
| `Atlas-Q4_K_M` AA-Omniscience | 300 | 26 | 10 (38.46%) | 12 (46.15%) | **61.54%** |
| `Atlas-IQ3_M` SimpleQA | 1,000 | 42 | 9 (21.43%) | 12 (28.57%) | **78.57%** |
| `Atlas-IQ3_M` AA-Omniscience | 300 | 17 | 4 (23.53%) | 5 (29.41%) | **76.47%** |

Because selective precision stays well below the `50%` Bayes break-even barrier across every non-trivial coverage slice, L2-regularized logistic calibration (`best_l2 = 100.0` on Q4 SimpleQA and IQ3 AA, `50.0` on IQ3 SimpleQA, `20.0` on Q4 AA) correctly compresses `p_B1` below `0.50` across `96.7%–100%` of items. On `Atlas-Q4_K_M` SimpleQA (`N = 4,000`), sweeping **every** rank cutoff `k = 1..4,000` produces a maximum achievable Net Score of `0.000` (`k = 16`, `50.0%` selective accuracy). At `5%` coverage (`k = 200`), `B1` reaches only `22.00%` selective accuracy (`Net = -2.700`). A 35B MoE with 4% base recall cannot bootstrap itself above 50% precision using internal consistency alone.

### 2.2 Anti-Scammer Race: 6× Compute `B1` Does Not Beat Single-Pass Calibrated Logprobs (`0/4` at `p < 0.01`)

The anti-scammer audit raced full 15-feature `B1` (6 generations per question: `B0` + `K = 4` stochastic samples + paraphrase) head-to-head against matched-coverage random abstention (`Dumb-1`), four bare single-feature logprob baselines (`Dumb-2a..c` + `min_logprob`), and a calibrated single-pass 8-feature Stage-0 logprob model (`Dumb2_stage0_cal`, 1/6th the compute) using `1,000`-draw paired bootstrap tests:

| Cell | `B1` Full AURC (AUROC) | `Dumb2_stage0_cal` AURC (AUROC) | Best Bare `Dumb-2` AURC (Metric) | `Dumb-1` Random AURC | Paired Bootstrap `B1` vs. Stage-0 (`p`) | Paired Bootstrap `B1` vs. Best Bare (`p`) | Anti-Scammer Verdict |
|---|---|---|---|---|---|---|---|
| Q4 SimpleQA (`N=4,000`) | `0.91369` (`0.7322`) | `0.91828` (`0.7211`) | `0.92227` (`min_lp`) | `0.95850` | `+0.00456` (`p = 0.022`, NS) | `+0.00852` (`p = 0.004`, Win) | `BEATS_LOGPROB_BUT_P05_IS_ULTRA_LOW_COVERAGE` |
| Q4 AA (`N=300`) | `0.77510` (`0.7377`) | `0.79655` (`0.7066`) | `0.82038` (`neg_ent`) | `0.87333` | `+0.02133` (`p = 0.142`, NS) | `+0.04657` (`p = 0.062`, NS) | `MARGINAL_OR_NON_SIGNIFICANT_OVER_BARE_LOGPROB` |
| IQ3 SimpleQA (`N=1,000`) | `0.90821` (`0.7859`) | `0.91296` (`0.7753`) | `0.91212` (`min_lp`) | `0.95800` | `+0.00469` (`p = 0.112`, NS) | `+0.00393` (`p = 0.330`, NS) | `MARGINAL_OR_NON_SIGNIFICANT_OVER_BARE_LOGPROB` |
| IQ3 AA (`N=300`) | `0.79175` (`0.8243`) | `0.79227` (`0.8169`) | `0.79934` (`min_lp`) | `0.90000` | `+0.00025` (`p = 0.989`, NS) | `+0.00739` (`p = 0.478`, NS) | `MARGINAL_OR_NON_SIGNIFICANT_OVER_BARE_LOGPROB` |

Across all four cells, `B1` ranks far above random (`AUROC 0.732–0.824` vs. `0.500`), confirming the model carries real internal uncertainty signal. However, **0/4 cells** show a `p < 0.01` AURC advantage over single-pass Stage-0 logprobs (`Dumb2_stage0_cal`), and on `3/4` cells `p > 0.5` triggered the `b1_p05_is_99pct_abstention_trick` flag (`0%` coverage). We burned 6× the decode budget for `0.0003–0.021` AURC over free single-pass logprobs.

### 2.3 Plain-Text `"Thinking Process:"` Leakage Under `--reasoning off` and 24-Token Truncation

Inspecting `grading_audit_sample_50` exposed a serving-template failure shape: despite passing `--reasoning off --reasoning-effort off --reasoning-budget 0`, `Atlas-Q4_K_M` emitted literal plain-text `"Thinking Process:\n..."` preambles on **`622/4,000` (`15.55%`)** of SimpleQA prompts and **`19/300` (`6.33%`)** of AA-Omniscience prompts (`0` correct across all `641` leaked rows because `max_tokens = 24` truncated the preamble before any answer appeared). `Atlas-IQ3_M` leaked rarely (`12/1,000 = 1.20%` SimpleQA; `2/300 = 0.67%` AA).

Removing all `"Thinking Process:"` rows shifts `Atlas-Q4_K_M` SimpleQA `B0` strict accuracy only from `4.15%` (`166/4,000`) to `4.91%` (`166/3,378`; lenient `8.38%`, `283/3,378`). The leakage wastes `15.55%` of Q4 SimpleQA generations, but does not explain the `G1` falsification: clean non-leak rows still cap out at `20.99%` strict accuracy (`29.63%` lenient) even under 100% `K = 4` + paraphrase unanimity.

### 2.4 Verbal Self-Critique (`B4`) Sycophancy and External Verified Ledger (`VL`) Rendering Loss

1. **`B4` destroys working answers:** Asking the model to critique its own answer flipped `83.33%–90.00%` of already-correct `B0` answers to abstention (`14/16` Q4 SimpleQA, `32/38` Q4 AA, `15/18` IQ3 SimpleQA, `27/30` IQ3 AA). Even a neutral double-check prompt (`B4_neutral`) falsely flipped `46.67%–75.00%` of correct answers.
2. **External Verified Ledger (`VL`) isolates truth from parametric recall, with measurable 3-bit rendering loss:** When exact records exist in SQLite, `Atlas-Q4_K_M` converts `-90.43` closed-book SimpleQA Net Score into `+74.40` (`424/500 = 84.8%` strict correct; `+164.8` swing) and `-72.67` AA-Omniscience Net Score into `+78.33` (`51/60 = 85.0%`; `+151.0` swing), while `Atlas-IQ3_M` swings SimpleQA `-90.10 -> +53.20` (`+143.3`) and AA-Omniscience `-78.33 -> +56.67` (`+135.0`), rejecting `24/24` forged/tampered frames and committing `0/1,120` false answers on empty lookups. However, even with the exact ledger answer in context, `Atlas-Q4_K_M` drops `10.4%` (`52/500` wrong, `20/500` abstain) in formatting/rendering under the 24-token cap, and 3-bit `Atlas-IQ3_M` drops an additional `13.0 pp` (`359/500 = 71.8%` strict correct, `93/500` wrong, `44/500` abstain; `+53.20` Net Score).

---

## 3. Grader Agreement and External Baselines Comparison

Deterministic strict-vs-lenient grading agreement across all four evaluation sets (`grading_audit_sample_50` saved in `super_big_hallucination_1272_results.json`):

- `Atlas-Q4_K_M` SimpleQA (`N = 4,000`): strict `166` (`4.15%`), lenient `286` (`7.15%`), `120` disagreements (`3.00%`), Cohen's `kappa = 0.720`.
- `Atlas-Q4_K_M` AA-Omniscience (`N = 300`): strict `38` (`12.67%`), lenient `61` (`20.33%`), `23` disagreements (`7.67%`), Cohen's `kappa = 0.725`.
- `Atlas-IQ3_M` SimpleQA (`N = 1,000`): strict `42` (`4.20%`), lenient `81` (`8.10%`), `39` disagreements (`3.90%`), Cohen's `kappa = 0.664`.
- `Atlas-IQ3_M` AA-Omniscience (`N = 300`): strict `30` (`10.00%`), lenient `44` (`14.67%`), `16` disagreements (`5.33%`), Cohen's `kappa = 0.785`.

Disagreements in the 50-item audit sample are primarily formatting and truncation variants (e.g., date ordering `October 4, 2021` vs. `4 October 2021`, approximate prefixes `≈ 2200 MPa` vs. `2240 MPa`, or 24-token verbose lead-in clipping before the entity).

### External Baseline Context (Different Hardware, Reasoning Mode, and Graders Labeled)

| System / Baseline | Source & Date | Hardware / Setting | Benchmark & Grader | Accuracy (%) | Halluc Rate (%) | Net Score |
|---|---|---|---|---:|---:|---:|
| `Atlas-Q4_K_M` `B0` (Local) | This run (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | SimpleQA `N=4,000` (strict det.) | 4.15 | 98.67 | `-90.43` |
| `Atlas-Q4_K_M` `B1` at `5%` cov | This run (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | SimpleQA `N=4,000` (strict det.) | 1.10 (`22.0%` sel.) | 3.84 | `-2.70` |
| `Atlas-Q4_K_M` `VL` Present (Tool) | This run (2026-12-05) | Blackwell PRO 6000, SQLite Verified Ledger | SimpleQA `N=500` present (strict det.) | 84.80 | 68.42 | `+74.40` |
| OpenAI `o1-preview` | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API, reasoning enabled | SimpleQA `N=4,326` (GPT-4o grader) | 42.70 | 83.90 (implied) | `-5.40` (implied) |
| Anthropic `Claude-3.5-Sonnet` | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API | SimpleQA `N=4,326` (GPT-4o grader) | 28.90 | 50.80 (implied) | `-7.20` (implied) |
| OpenAI `GPT-4o` | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API | SimpleQA `N=4,326` (GPT-4o grader) | 38.20 | 98.40 (implied) | `-22.60` (implied) |
| `Atlas-Q4_K_M` `B0` (Local) | This run (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | AA-Omni v1.1 `N=300` (strict det.) | 12.67 | 97.71 | `-72.67` |
| `Atlas-Q4_K_M` `B1 (p > 0.5)` | This run (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | AA-Omni v1.1 `N=300` (strict det.) | 1.00 (`30.0%` sel.) | 2.36 | `-1.33` |
| `Atlas-Q4_K_M` `VL` Present (Tool) | This run (2026-12-05) | Blackwell PRO 6000, SQLite Verified Ledger | AA-Omni v1.1 `N=60` present (strict det.) | 85.00 | 44.44 | `+78.33` |
| `Qwen4 35B A3B` (Cloud) | Artificial Analysis Live (2026-12-04) | Cloud API, Xhigh reasoning enabled | AA-Omni v1.1 `N=300` (Gemini 2.5 Flash) | 18.30 | 20.00 | `+2.00` |
| `Gemini 4 Hydrogen` (Cloud) | Artificial Analysis Live (2026-12-04) | Cloud API, Xhigh reasoning enabled | AA-Omni v1.1 `N=300` (Gemini 2.5 Flash) | 51.70 | 3.40 | `+50.00` |
| `Claude Fable 5.2` (Cloud) | Artificial Analysis Live (2026-12-04) | Cloud API, Max reasoning enabled | AA-Omni v1.1 `N=300` (Gemini 2.5 Flash) | 77.30 | 57.40 | `+64.33` |
| `GPT-6.2 Astra` (Cloud) | Artificial Analysis Live (2026-12-04) | Cloud API, Max reasoning enabled | AA-Omni v1.1 `N=300` (Gemini 2.5 Flash) | 69.30 | 57.60 | `+51.67` |

---

## 4. Hardware Telemetry and Provenance Caveats

Executed on `NVIDIA RTX PRO 6000 Blackwell Workstation Edition` (`95.59 GiB`, `sm_120`) with `llama-server -ngl 999 -np 8 -kvu --no-host --load-mode dio --lazy-mode on --cache-ram 0 --no-cache-idle-slots --ctx-checkpoints 0 -ot per_layer_token_embd=CPU`. Host RSS stayed under `3.7 GiB` peak across both runs (zero OOM). Two exact telemetry caveats apply to the recorded `wall_clock_s` and NVML power counters in `super_big_hallucination_1272_results.json`:

1. **Two-leg checkpoint resume on `Atlas-Q4_K_M`:** Leg 1 hit its `2.5 h` (`9,000 s`) runtime cap after completing `2,047` verified JSONL checkpoints (`169` SimpleQA cal + `1,878` SimpleQA eval). Leg 2 (`10,026.58 s` server-active wall time, `exit 0`) resumed cleanly from row `1,879` and ran the remaining `2,662` closed-book rows plus `1,120` Verified Ledger queries. Because the frozen runner divides all `4,709` closed-book rows by Leg 2's wall clock, the raw JSON telemetry (`0.47 q/s`, `51.19 decode tok/s`, `275.09 J/q`, `129.19 W` mean over `199,424` NVML samples at `19.89 Hz`) overstates whole-suite throughput by `~1.8×`. True combined two-leg server-active wall time for `Atlas-Q4_K_M` is `~18,400 s` (`~5.11 h`, `~0.256 q/s` closed-book average; `~22.1 q/min = 0.368 q/s` uncontended on SimpleQA eval once background storage I/O cleared).
2. **Shared-board co-tenant NVML power on the `Atlas-IQ3_M` tail:** `Atlas-IQ3_M` (`17.3–19.1 GiB` VRAM) ran solo for its entire SimpleQA closed-book evaluation (`1,000/1,000` at `~24.1 q/min`), then shared free PRO 6000 VRAM (`63.9–69.2 / 95.6 GiB` total) with a separate `45.2 GiB` GPU job during the final `~33 min` (SimpleQA VL and AA-Omniscience). Because NVML reports whole-board power, `Atlas-IQ3_M` `mean_watts = 180.87 W` (`peak_watts = 511.92 W`) and `588.75 J/q` (`110,519` samples at `19.86 Hz`) are board-level upper bounds. Greedy tokens, logprobs, accuracy, and Verified Ledger results are unaffected.

---

## 5. Figures and Engineering Takeaways

- 2-panel gate and risk-coverage figure: `super_big_hallucination_1272_figure_public.png` (`300 DPI`, `0` PNG text chunks, `0` bbox/spine overlaps, byte-exact deterministic regeneration verified, `sha256: 456da1a0c53296b34c7a08625be1e19e6e1620567945c6140f79245ac5cd2d2a`).
- 3-panel anti-scammer race and closed-lab comparison figure: `anti_scammer_audit_1272_3panel_public.png` (`300 DPI`, `0` PNG text chunks, `0` bbox/spine overlaps, byte-exact deterministic regeneration verified, `sha256: b2fc5c87056dc9c61aa8356305bd84a92a786a025c2adc817fca573e786f9c68`).

### Takeaways

1. **Closed-book calibration cannot manufacture recall that is not in the weights.** When a 35B MoE knows only `4%` of SimpleQA facts under `--reasoning off`, `79%` of its maximally consistent, paraphrase-invariant answers are still wrong. Abstaining `100%` is Bayes-optimal for Net Score `(+100 / -100 / 0)`, which proves closed-book `B1` fails as an answer-yielding factuality fix in low-recall regimes.
2. **Stop paying 6× compute for closed-book `K = 4` + paraphrase scoring on low-recall tasks.** Single-pass calibrated Stage-0 logprobs (`Dumb2_stage0_cal`) matched full `B1` within `0.0003–0.021` AURC across all four cells (`0/4` significant at `p < 0.01`). Keep single-pass logprob scoring for triage, and spend extra compute on external retrieval instead of repeated closed-book resampling.
3. **Treat external Verified Ledger memory as the primary mechanism for factual grounding, and budget for tool-rendering fidelity.** SQLite Verified Ledger swung Net Score by `+151.0` to `+164.8` points on `Atlas-Q4_K_M` (`+135.0` to `+143.3` on `Atlas-IQ3_M`, full 4-cell range `+135.0` to `+164.8`) with `0/1,120` empty-ledger hallucinations and `24/24` tamper rejections. Even then, 3-bit quantization (`Atlas-IQ3_M`) lost `13.0 pp` relative to 4-bit (`71.8%` vs. `84.8%`) simply rendering retrieved facts into short answers; deterministic direct-emit formatting (or higher precision on tool-copy heads) is needed to close the remaining gap.
4. **Never deploy verbal self-critique (`B4`) as a hallucination filter.** Across `1,600` reviewed items, adversarial self-critique destroyed `83%–90%` of correct answers, and even a neutral double-check destroyed `47%–75%`.
5. **Enforce stop-sequences or chat-template suppression against plain-text `"Thinking Process:"` leaks when `--reasoning off` is set.** On `Atlas-Q4_K_M`, `15.55%` of SimpleQA responses burned their entire 24-token budget on leaked reasoning preambles.
