# Empirical Human Attention-Hazard and Short-Form Retention Falsification (CEGIS v2)

## Summary

Under an `ASSUME_FALSE` prior (`certifies_zero_unknowns = false`), we tested the short-form attention-decay theory behind video-first README onboarding across `2,556,874` real human short-video viewing events from the public `KuaiRand-Pure` dataset (`1,407,735` organic recommendation exposures and `1,149,139` unbiased random exposures; CC BY-SA 4.0, upstream MD5 verified), five pinned external attention literature anchors, and three machine-checked Lean `4.36.0` theorems (`AttentionHazard.lean`, `136` lines, zero Mathlib, `[propext]`-only).

CEGIS v2 replaces point-clamped `0ms` densities with exact interval-censored bin log-likelihoods (`[0.0, 0.1)s` with `S(0) = 1`) and a Two-Part Hurdle (`p_0` exact-`0ms` share + continuous survival on `play_time_ms > 0`), anchors `H_ATTN5` directly to the model-free Lean Theorem T3 empirical break-even threshold while explicitly labeling all scenario inputs as illustrative, enforces automated text-vs-data visual occlusion checking on the `300-DPI` 4-panel figure, and plots external anchors in native dual units (`%` and `seconds`).

Five core empirical findings hold cleanly across all `2.56M` interactions:

1. **Organic viewing is a two-part hurdle (`13.07%` unplayed `0ms` card skips + non-monotonic `[1, 2)s` cliff) (`H_ATTN1`, `HURDLE_NON_MONOTONIC_CLIFF_MIXED_ALL`):** Organic FYP contains `183,984` exact `play_time_ms == 0` rows (`13.07%`) vs `7,712` (`0.67%`) on Random exposure. Under single-component exact interval-censored MLE over all rows, Organic Weibull (`k = 0.438`) beats Exponential by `+1,677,517` AIC and beats single-component Log-Normal by `+102,256` AIC solely because a single continuous Log-Normal cannot absorb a `13.07%` atom at `0ms`. Separating exact `0ms` impressions into a Two-Part Hurdle recovers the true played-session shape (`play_time_ms > 0`): **Hurdle Log-Normal beats Hurdle Weibull by `+228,985` AIC on Organic** (`sigma = 1.773`, median `10.14s`; beats single-component Organic Weibull by `+136,420` AIC in joint likelihood) and beats Weibull by **`+560,607` AIC on Random** (`sigma = 1.113`, median `2.89s`), matching the empirical `[1, 2)s` hazard peak (`18.37%/s` organic, `42.12%/s` random).
2. **Naive goldfish-brain constant decay is falsified (`H_ATTN2`, `CONFIRMED_GOLDFISH_FALSIFIED`):** Instantaneous exit hazard drops `8.79x` (`95% CI [8.74, 8.86]`; `6.50x` on `play_time_ms > 0`) between `0-3s` and `15-30s` on Organic feeds, and `7.93x` (`95% CI [7.85, 8.01]`; `7.87x` on `play_time_ms > 0`) on Random exposure. On videos `>= 15s`, clearing `10s` lifts completion probability `2.45x` on Organic (`13.13% -> 32.14%`) and `7.64x` on Random (`2.49% -> 19.00%`). Viewers who survive the initial screening cliff stay.
3. **Algorithmic pre-selection drives most apparent feed retention (`H_ATTN3`, `SELECTION_CONFOUND_CONFIRMED`):** Organic FYP curation inflates `S(10s)` `3.07x` (`39.82%` vs `12.95%` random), completion `4.60x` (`15.26%` vs `3.32%`), and median watch `2.37x` (`5.03s` vs `2.12s`), while cutting `<3s` exit by `22.26pp` (`40.76%` vs `63.01%`; on played-only sessions `31.85%` vs `62.76%`, a `30.91pp` gap). Cold repository visitors sit closer to uncurated exposure than to a personalized feed.
4. **Duration compression trades information transfer for completion rate (`H_ATTN4`, `DURATION_TRADEOFF_CONFIRMED`):** Organic completion drops `18.70pp` from `<10s` (`35.12%`) to `35-65s` (`16.42%`) and `8.38%` at `>65s`, while mean watch time rises from `6.50s` (`<10s`) to `18.42s` (`35-65s`) and `32.10s` (`>65s`; median `4.73s -> 5.72s`).
5. **Video-always-beats-text is falsified by a model-free empirical break-even margin (`H_ATTN5`, `VIDEO_ALWAYS_BEATS_TEXT_FALSIFIED`):** Cold uncurated `<3s` exit is `63.01%` overall (`61.67%-63.43%` across all five duration strata; `64.79%` `AD`, `63.00%` `NORMAL`). By Lean Theorem T3, **any zero-scroll 1-line CLI with screening exit `< 63.01%` strictly beats cold uncurated video**, holding across the entire tested `[10%, 55%]` CLI screening sweep without relying on any assumed constant. Illustrative scroll-gated scenario grids (explicitly marked non-empirical) confirm that pairing a zero-scroll 1-line CLI beside a fast-opening `<= 60s` visual demo dominates scroll-buried prose while eliminating slow-video bounce risk.

## Falsification Matrix (`H_ATTN1`-`H_ATTN5`)

| Hypothesis | Verdict | Organic Feed (`n = 1,407,735`; `13.07%` `0ms`) | Random Exposure (`n = 1,149,139`; `0.67%` `0ms`) | Engineering Implication |
|---|---|---|---|---|
| `H_ATTN1` 0-3s Cliff & Two-Part Hurdle | `HURDLE_NON_MONOTONIC_CLIFF_MIXED_ALL` | All-row Int-MLE: Weib `k=0.438` beats LN (`-102.3k` AIC due to `0ms` atom); **Hurdle (`play>0`)**: LN beats Weib by `+229.0k` AIC (`sigma=1.773`), peak `[1,2)s` | All-row Int-MLE: LN beats Weib by `+505.0k` AIC; **Hurdle (`play>0`)**: LN beats Weib by `+560.6k` AIC (`sigma=1.113`), peak `[1,2)s` | Unplayed `0ms` card skips and `[1,2)s` played exits are distinct regimes; first `1-2s` frame drives survival. |
| `H_ATTN2` Post-Hook Flattening | `CONFIRMED_GOLDFISH_FALSIFIED` | `HR(0-3s/15-30s) = 8.79x` `[8.74, 8.86]` (`6.50x` played-only); `P(comp\|t>10s)` lift `2.45x` (`13.1%->32.1%`) | `HR = 7.93x` `[7.85, 8.01]` (`7.87x` played-only); `P(comp\|t>10s)` lift `7.64x` (`2.5%->19.0%`) | Attention is two-regime (screen then engage), not constant decay. |
| `H_ATTN3` Selection Confound | `SELECTION_CONFOUND_CONFIRMED` | `S(10s) = 39.82%`, `<3s` exit `40.76%` (`31.85%` played-only), median `5.03s`, comp `15.26%` | `S(10s) = 12.95%`, `<3s` exit `63.01%` (`62.76%` played-only), median `2.12s`, comp `3.32%` | FYP curation inflates `S(10s)` `3.07x` and completion `4.60x`; design onboarding for cold bounce. |
| `H_ATTN4` Duration Tradeoff | `DURATION_TRADEOFF_CONFIRMED` | Comp `35.1%` (`<10s`) -> `16.4%` (`35-65s`); median `4.73s -> 5.72s`, mean `6.50s -> 18.42s` | Comp `11.9%` (`<10s`) -> `3.3%` (`35-65s`); mean `4.06s -> 6.69s` | Ultra-short `<10s` clips inflate completion % at the cost of total information transfer. |
| `H_ATTN5` Video-vs-Text Break-Even | `VIDEO_ALWAYS_BEATS_TEXT_FALSIFIED` | Empirical `<3s` exit `40.76%` (beats illustrative scroll-prose proxy `60.1%` scenario) | Empirical `<3s` exit `63.01%` exceeds entire `10%-55%` zero-scroll CLI sweep across all 5 duration bins | Co-locate a zero-scroll 1-line CLI directly beside a fast-opening `<= 60s` visual demo. |

![Empirical Human Attention-Hazard and Short-Form Retention Falsification CEGIS v2](../figures/attention_hazard_empirical_1325b.png)

## Formal Lean 4.36.0 Theorems (`AttentionHazard.lean`)

All three algebraic theorems are proved in `136` lines of standalone Lean `4.36.0` with zero Mathlib, verified by `lake build`, `leanchecker AttentionHazard`, and `CheckAxioms.lean` (`[propext]` only; zero `Classical.choice`, zero `Quot.sound`, zero `sorryAx`):

- **Theorem T1 (`negative_aging_increases_post_hook_survival`):** Strictly decreasing discrete hazard `h_2 < h_1` (`a_2 * d_1 < a_1 * d_2`) implies post-hook retention `s_2 / d_2` strictly exceeds initial screening retention `s_1 / d_1` and unconditional two-window completion `(s_1 * s_2) / (d_1 * d_2)`.
- **Theorem T2 (`scroll_gate_compounding_loss`):** Placing `k` scroll gates with sub-unit retention `r / d` (`0 < r < d`) strictly compounds survival decay `S(k + 1) < S(k)` and forces `S(k) < 1` for all `k >= 1`.
- **Theorem T3 (`zero_scroll_routing_dominance_iff`):** Zero-scroll top-line routing `(D - h_hook) / D` strictly dominates scroll-gated prose `(D - h_scroll) * (D - h_prose) / D^2` if and only if `h_hook * D + h_scroll * h_prose < (h_scroll + h_prose) * D`, paired with integer witnesses for both regimes.

## Exact Interval-Censored MLE vs Two-Part Hurdle (`KuaiRand-Pure`)

### Organic Recommendation Feed (`N = 1,407,735`; exact `0ms`: `183,984` = `13.07%`; played `>0ms`: `1,223,751`)

| Estimator Scope | Model | Key Parameters | Log-Likelihood | AIC | `Delta AIC` vs Best in Scope |
|---|---|---|---:|---:|---:|
| All-Valid Interval MLE | Weibull | `k = 0.438, lambda = 15.28s` | `-6,931,420.8` | `13,862,845.6` | `0.0` (single-component) |
| All-Valid Interval MLE | Log-Normal | `mu = 1.636, sigma = 2.737` | `-6,982,548.6` | `13,965,101.1` | `+102,255.5` |
| All-Valid Interval MLE | Exponential | `k = 1.000, lambda = 26.13s` | `-7,770,180.2` | `15,540,362.4` | `+1,677,516.8` |
| Two-Part Hurdle (Joint) | **Hurdle Log-Normal** | `p0 = 13.07%`, `mu = 2.317, sigma = 1.773` (`med = 10.14s`) | `-6,863,209.8` | **`13,726,425.6`** | **`0.0` (overall best)** |
| Two-Part Hurdle (Joint) | Hurdle Weibull | `p0 = 13.07%`, `k = 0.598, lambda = 23.44s` | `-6,977,702.2` | `13,955,410.3` | `+228,984.8` |
| Two-Part Hurdle (Joint) | Hurdle Exponential | `p0 = 13.07%`, `k = 1.000, lambda = 30.89s` | `-7,276,693.7` | `14,553,391.3` | `+826,965.8` |

### Unbiased Random-Exposure Feed (`N = 1,149,139`; exact `0ms`: `7,712` = `0.67%`; played `>0ms`: `1,141,427`)

| Estimator Scope | Model | Key Parameters | Log-Likelihood | AIC | `Delta AIC` vs Best in Scope |
|---|---|---|---:|---:|---:|
| All-Valid Interval MLE | Log-Normal | `mu = 1.038, sigma = 1.152` (`med = 2.82s`) | `-5,390,922.4` | `10,781,848.9` | `0.0` |
| All-Valid Interval MLE | Weibull | `k = 0.716, lambda = 5.22s` | `-5,643,440.6` | `11,286,885.2` | `+505,036.3` |
| All-Valid Interval MLE | Exponential | `k = 1.000, lambda = 6.98s` | `-5,821,092.4` | `11,642,186.9` | `+860,338.0` |
| Two-Part Hurdle (Joint) | **Hurdle Log-Normal** | `p0 = 0.67%`, `mu = 1.062, sigma = 1.113` (`med = 2.89s`) | `-5,387,208.7` | **`10,774,423.3`** | **`0.0` (overall best)** |
| Two-Part Hurdle (Joint) | Hurdle Weibull | `p0 = 0.67%`, `k = 0.723, lambda = 5.30s` | `-5,667,512.4` | `11,335,030.8` | `+560,607.5` |
| Two-Part Hurdle (Joint) | Hurdle Exponential | `p0 = 0.67%`, `k = 1.000, lambda = 7.03s` | `-5,834,546.6` | `11,669,097.1` | `+894,673.8` |

## Duration Stratification and External Anchors

| Duration Bin | Org `N` | Org Comp | Org `<3s` Exit | Org Med / Mean Watch | Rnd `N` | Rnd Comp | Rnd `<3s` Exit | Rnd Med / Mean Watch |
|---|---:|---:|---:|---|---:|---:|---:|---|
| `<10s` | `65,285` | `35.12%` | `41.11%` | `4.73s / 6.50s` | `41,555` | `11.95%` | `61.83%` | `2.22s / 4.06s` |
| `10-20s` | `200,294` | `26.12%` | `42.99%` | `4.25s / 8.57s` | `147,008` | `8.45%` | `61.67%` | `2.20s / 4.79s` |
| `20-35s` | `164,922` | `24.42%` | `40.71%` | `5.04s / 13.20s` | `120,100` | `5.34%` | `62.72%` | `2.12s / 5.57s` |
| `35-65s` | `215,962` | `16.42%` | `39.95%` | `5.72s / 18.42s` | `168,761` | `3.34%` | `63.03%` | `2.10s / 6.69s` |
| `>65s` | `761,272` | `8.38%` | `40.38%` | `5.18s / 32.10s` | `671,715` | `1.29%` | `63.43%` | `2.10s / 8.09s` |

### Scope-Separated Published External Literature Anchors

- **Liu, White & Dumais (SIGIR 2010, Microsoft Research, `https://doi.org/10.1145/1835449.1835513`):** `98.5%` of web pages exhibit Weibull `k < 1` (desktop web dwell logs).
- **Nielsen Norman Group (`130,000+` fixations, `120` users, `2018`, `https://www.nngroup.com/articles/scrolling-and-attention/`):** `57%` of total *page-viewing time* falls above the fold (down from `80%` in `2010`) and `74%` within the first two screenfuls. This is an eye-tracking viewing-time share, not a measured visitor scroll-dropout probability; applying `0.57^k` (`h_scroll_proxy = 0.43`) together with illustrative prose/CLI hazards (`h_prose = 0.30`, `h_cli = 0.25`) in `H_ATTN5`'s scenario grid is explicitly labeled non-empirical (`empirical_measurement = false`).
- **Gloria Mark (UC Irvine field studies, `2004/2012/2023`, `https://www.apa.org/news/podcasts/speaking-of-psychology/attention-spans`):** mean single-screen attention declined `150s -> 75s -> 47s` (recent median `40s`).
- **Guo, Kim & Rubin (MIT/edX, ACM L@S 2014, `6.9M` sessions, `https://doi.org/10.1145/2556325.2566239`):** median lecture engagement plateaus at `<= 6` minutes.
- **Wistia State of Video Report (`2023/2024`, `https://wistia.com/learn/marketing/video-marketing-statistics`) and Vidyard Video in Business Benchmark Report (`2023/2024`, `https://www.vidyard.com/business-video-benchmarks/`):** `70-75%` completion at `30s`, `60-62%` at `60s`, and `45-50%` at `120s` on self-selected marketing landing pages.

## Verification, Data Retention, and Hygiene

- **Dataset Provenance and Retention:** `KuaiRand-Pure.tar.gz` (`47,432,272` bytes, CC BY-SA 4.0, `https://zenodo.org/records/10439422/files/KuaiRand-Pure.tar.gz`) verified upstream MD5 `0820331067a3784d9691136f772b35a7` and `SHA-256 = c814bf6f3624c0cfae83c57de3df26b2ed206e5c57bab4c4dcbfabbabe20cbf0`; `28,874` organic and `36,920` random zero-duration rows were skipped transparently. The raw downloaded archive was deleted immediately after sealing summary JSON (`0 B` temporary leftovers).
- **Pre-Registration and Byte-Exact Replay:** All `9` locked files in `PRE_EXECUTION_CODE_SHA256.txt` (`LOCK_TIME_1325B.txt = 2026-12-05T19:19:08Z`) verified pre-run and post-run. Dual CPU execution (`10.47s` and `10.45s`, `0` GPU) yielded byte-identical `attention_hazard_results_1325b.json` (`SHA-256 = b58d2fcda2dc46127b690f5dab9b29b3749b78342852eeee69a8757efb7aaaa7`).
- **Coverage and Zero-Occlusion Figure Audit:** Strict pragma-free zero-mock coverage achieved `97.6%` (`443/454`) on `attention_hazard_falsification_1325b.py` and `98.4%` (`246/250`) on `plot_attention_hazard_1325b.py` (`0` pragmas, `0` AST mocks). `attention_hazard_empirical_1325b.png` (`300 DPI`, `4` panels, `SHA-256 = 75bea06e25a7d142b435d85e8ad9ff7f4c455d217c94ad4a87ee2f20f0595a1b`) verified `0` `tEXt`/`zTXt`/`iTXt` chunks, `0` text-vs-text/legend/curve/marker/bar overlaps (`checks_text_vs_data = true`), byte-exact PNG regeneration, and mutated-JSON reactivity.
- **Hygiene and Prose Audits:** Passed `audit_hygiene` (`HYGIENE_OK`, `0` clutter, `0` leaks, `ZERO_PRAGMA_OK`) and `deslop_linter` (`DESLOP_LINT_PASS`, `0` issues).
