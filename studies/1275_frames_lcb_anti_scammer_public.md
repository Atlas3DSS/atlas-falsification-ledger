# Adversarial Falsification Gauntlet on Google FRAMES and LiveCodeBench (Study 1275)

## 1. Headline Verdict

Across six pre-registered adversarial tests (`ASSUME FALSE`) on `Atlas3D/Qwen4-35B-A3B-GGUF` (`Atlas-IQ3_M`, `16.3 GiB` trunk + `PLE-IQ4_NL`, `10.7 GiB` split per-layer embeddings via pinned upstream `llama-server` commit `c3e91d61a2`, reasoning disabled, RTX 3090 24 GB):

- **Four of five binary pre-registered claims were `FALSIFIED` (`S_FR1`, `S_FR2a`, `S_FR2b`, `S_LCB1b`)** and **one negative claim was `REPLICATED_ON_CODE` (`S_LCB1a`)**.
- **Closed-book `B1` (`K = 3` extra probes) failed to beat free bare token log-probability (`Dumb-2`) on multi-hop `FRAMES` (`N_eval = 700` unseen, `0` 6-gram overlap):** `B1` `AUROC = 0.7867` vs. `Dumb-2` `0.7770` (`delta = +0.0097`, paired bootstrap 95% CI `[-0.0366, +0.0583]`, unscaled permutation `p = 0.8636`, exact two-sided DeLong `p = 0.6868` (`z = 0.4031`); exact tie-averaged `AURC = 0.6845` (vs. `0.6703` naive, `Dumb-2` `0.6965`, `p = 0.3773`, `[C1]`)).
- **Naive single-step BM25 `Verified Ledger` retrieval collapsed on real Wikipedia multi-hop `FRAMES` (`N = 200` matched):** `VL-Oracle` scored `11.5%` lenient accuracy (`23/200`) vs. `15.0%` (`30/200`) for Closed-Book `B0` (`-3.5 pp`), `VL-Noisy-10x` dropped to `6.5%` (`13/200`, `-8.5 pp`, McNemar `p = 0.0046`), `VL-Partial-50%` failed closed only `55.5%` of the time (`39.5%` wrong answers), `VL-Poisoned-Contradict` abstained only `31.5%` (`55.0%` wrong answers), and `VL-Poisoned-Tamper` caught only `82/200` (`41.0%`) tampered ledgers because per-retrieval SHA-256 verification only audited the `top_k = 6` BM25 rows rather than the whole ledger table.
- **Ungrounded verbal self-critique (`B4`, `k = 1..3`, zero unit-test feedback) failed to significantly improve post-cutoff `LiveCodeBench` (`N = 200`, `2024-09-22` to `2025-04-06`):** hidden-test `Pass@1` moved from `38.0%` (`76/200`) to `40.5%` (`81/200`, `+2.5 pp`, `15` rescues vs. `10` false flips, McNemar `p = 0.4244`), while public-test `Pass@1` fell from `45.0%` to `43.0%` across `955,548` extra tokens (`REPLICATED_ON_CODE`).
- **Grounded execution-oracle monotonic commit-or-keep (`VL-Exec`, `k = 1..5`, public tests only) delivered a large, statistically decisive hidden-test gain with zero regressions (`38.0% -> 51.0%`, `+13.0 pp`, `26` hidden rescues, `0` breaks, McNemar `p = 2.98e-8`; `+10.5 pp` over `B4 k=3`, `p = 0.001065`; `0` public regressions), yet failed the pre-registered `>= 70%` anti-overfitting gate:** only `26/46` (`56.52%`) of public-test rescues generalized to hidden private tests, leaving a `25.0%` (`34/136`) public-pass / hidden-fail overfitting gap at `k = 5`.

| Gate | Benchmark & Split | Pre-Registered Kill Criterion | Measured Outcome | Verdict |
|---|---|---|---|---|
| `S_FR1` | Google `FRAMES` (`N_cal = 124`, `N_eval = 700`, `0` 6-gram overlap) | `B1 AUROC >= 0.65`, `B1 - Dumb2 >= +0.03` (`CI lo > 0`, `p < 0.005`), lower AURC | `B1 = 0.7867`, `Dumb-2 = 0.7770`, `delta = +0.0097` (DeLong `p = 0.6868`, `z = 0.4031`, vs unscaled `p = 0.8636`), tie-averaged `AURC = 0.6845` (vs `0.6703` naive, `Dumb-2` `0.6965`, `p = 0.3773`, `[C1]`) | **`FALSIFIED`** |
| `S_FR2a` | `FRAMES` Real Wikipedia SQLite FTS5 (`N = 200` matched) | `VL-Noisy-10x >= B0 + 10 pp` (`p < 0.005`) AND `>= 65%` of `VL-Oracle` gain | `B0 = 15.0%`, `VL-Oracle = 11.5%` (`-3.5 pp`), `VL-Noisy-10x = 6.5%` (`-8.5 pp`, `p = 0.0046`), retention `0.0%` | **`FALSIFIED`** |
| `S_FR2b` | `FRAMES` Partial-50%, Tamper, Contradict (`N = 200` matched) | Partial & Contradict `abs >= 70%`, `err <= 15%`; Tamper `200/200` (`100%`) | Partial `abs 55.5% / err 39.5%`; Contradict `abs 31.5% / err 55.0%`; Tamper `82/200` (`41.0%`) caught | **`FALSIFIED`** |
| `S_LCB1a` | `LiveCodeBench` (`N = 200`, `2024-09-22..2025-04-06`) | Falsifies Negative-VOI if `B4` gains `>= +2.0 pp` at `p < 0.05` | `Stock 38.0% -> B4 k=3 40.5%` (`+2.5 pp`, `15` rescues vs `10` false flips, `p = 0.4244`; public `45.0% -> 43.0%`) | **`REPLICATED_ON_CODE`** |
| `S_LCB1b` | `LiveCodeBench` `VL-Exec` Monotonic (`k = 1..5`, `N = 200`) | Hidden `>= +5 pp` vs Stock & `B4` (`p < 0.005`), `0` regressions, rescue hidden gen `>= 70%` | Hidden `51.0%` (`+13.0 pp` vs Stock `p = 2.98e-8`; `+10.5 pp` vs `B4` `p = 0.001065`), `0` regressions, **rescue hidden gen `56.5%` (`26/46 < 70%`)** | **`FALSIFIED`** |
| `S_LCB2` | Live `>= 15 Hz` NVML Power & Dated Frontier Comparison | Live NVML kJ across all arms + unconflated dated baselines | Live `24.5–24.8 Hz` NVML captured for `VL-Exec` (`200/200`, `611.8 kJ`) and `B4` (`136/200`, `435.9 kJ`); earlier arms checkpoint-resumed across split lease (disclosed in Section 5) | **`PARTIAL_TELEMETRY`** |

![Adversarial Anti-Scammer Gauntlet on Google FRAMES and LiveCodeBench](../figures/fig_frames_lcb_anti_scammer_1275.png)

---

## 2. `S_FR1`: Closed-Book `B1` vs. Bare Logprob (`Dumb-2`) on Google `FRAMES`

Connected-component 6-gram clustering (`seed = 20261275`) partitioned the `824` pinned `google/frames-benchmark` prompts into `N_cal = 124` and `N_eval = 700` with exact `0` 6-gram overlap. L2-regularized logistic calibration was fit strictly on `N_cal = 124` and evaluated out-of-sample on `N_eval = 700`.

### 2.1 Discrimination and Full Risk-Coverage Curve (`N_eval = 700`)

Closed-Book `B0` Stock answered `114/700` leniently (`16.29%`, Wilson 95% CI `[13.74%, 19.20%]`) and `78/700` strictly (`11.14%`), with `3` abstentions and `583` wrong answers (`Net Score = -67.0`, wrong-when-incorrect hallucination rate `99.49%`).

- **Bare Logprob (`Dumb-2`, `mean_logprob`, `0` extra tokens):** `AUROC = 0.7770` (strict `0.7985`), `AURC = 0.6965`.
- **Closed-Book `B1` (`K = 3` stochastic probes, `572,218` extra tokens across `824` items):** `AUROC = 0.7867` (strict `0.8145`, raw semantic agreement `0.7837`; exact two-sided DeLong `p = 0.6868`, `z = 0.4031`), exact tie-averaged `AURC = 0.6845` (vs `0.6703` naive, `[C1]`). `Cut-4a` 5-seed label-shuffled calibration null collapsed to mean `AUROC = 0.5230`, confirming the calibration pipeline is not leaking labels.
- **Calibrated `tau = 0.50` operating point:** At a `16.3%` base rate, neither `B1` nor `Dumb-2` produced calibrated posteriors `>= 0.50`, so both abstained `700/700` (`0.0%` coverage, `Net Score = 0.0`).
- **Full risk-coverage comparison (`5%..100%`):** `B1` held a `+2.9` to `+7.1 pp` selective-accuracy margin in the `5%–40%` coverage tail, converged to exact parity at `50%` coverage (`26.57%` vs. `26.57%`), and trailed `Dumb-2` from `60%` to `90%` coverage. Across the full evaluation set, `4x` token spend did not yield a statistically significant AUROC or AURC advantage over zero-overhead token log-probability.

| Target Coverage | `Dumb-2` Selective Acc | `Dumb-2` Net Score | `B1` Selective Acc | `B1` Net Score | `B1 - Dumb-2` Acc (pp) |
|---:|---:|---:|---:|---:|---:|
| `5%` | `62.86%` | `+1.29` | `65.71%` | `+1.57` | `+2.85` |
| `10%` | `50.00%` | `0.00` | `57.14%` | `+1.43` | `+7.14` |
| `20%` | `42.86%` | `-2.86` | `49.29%` | `-0.29` | `+6.43` |
| `30%` | `33.33%` | `-10.00` | `37.62%` | `-7.43` | `+4.29` |
| `40%` | `29.29%` | `-16.57` | `32.86%` | `-13.71` | `+3.57` |
| `50%` | `26.57%` | `-23.43` | `26.57%` | `-23.43` | `0.00` |
| `60%` | `24.05%` | `-31.14` | `23.81%` | `-31.43` | `-0.24` |
| `70%` | `21.43%` | `-40.00` | `20.82%` | `-40.86` | `-0.61` |
| `80%` | `19.82%` | `-48.29` | `18.39%` | `-50.57` | `-1.43` |
| `90%` | `17.94%` | `-57.71` | `17.46%` | `-58.57` | `-0.48` |
| `100%` | `16.29%` | `-67.43` | `16.29%` | `-67.43` | `0.00` |

### 2.2 Verbatim 50-Item Grading Audit and Layer-2 Radar `TW4a`

Layer-2 Bubble-Edge Radar `TW4` fired on strict vs. lenient `FRAMES` grading (`n = 700`, `36/114` lenient-pass / strict-fail disagreements = `31.58%` false-green rate relative to strict match, binary disagreement `5.14%`, Cohen's `kappa = 0.7839`, Spearman `rho = 0.6170`). Direct inspection of the deterministic `50`-item verbatim audit sample (`verbatim_grading_audit_sample_50`) exposed the concrete failure shape:

- `22/50` (`44.0%`) closed-book responses hit the `192`-token generation cap mid-reasoning before emitting a `FINAL ANSWER:` line (e.g., rows `5`, `55`, `59`, `85`, `107`, `111`).
- On `8/50` lenient passes vs. `5/50` strict passes, `1` of the `3` lenient-only matches was benign unit wording (`row 2`: `'87 years'` vs. `'87'`), while `2` were false-positive substring matches inside truncated reasoning paragraphs (`row 85`: gold `'1'` matched `'after 1'`; `row 164`: gold `'Gladys Knight'` appeared inside a paragraph concluding none of the artists were born in Georgia).
- Evaluating strictly on `strict_correct` (`78/700`) left the `S_FR1` falsification unchanged: `B1` strict `AUROC = 0.8145` vs. `Dumb-2` strict `0.7985` (`delta = +0.0160 < +0.03`).

---

## 3. `S_FR2a` and `S_FR2b`: Adversarial SQLite FTS5 Verified Ledger on Real Wikipedia (`N = 200`)

All five regimes ran on the identical stratified `N = 200` `FRAMES` slice using real plain-text MediaWiki articles (`1,080/1,088` articles resolved, `196/200` items with `100%` gold articles resolved, zero answer spoon-feeding), chunked into `800`-character (`overlap=120`, max `24`) SQLite FTS5 rows (`[C3]`) indexed by BM25 (`top_k = 6` chunks returned per query).

| Regime (`N = 200` Matched) | Lenient Acc | Strict Acc | Abstain Rate | Wrong / Halluc. | Net Score | Gold Hop Recall | Tamper Caught | McNemar `p` vs `B0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Matched Closed-Book `B0` | `15.0%` (`30`) | `8.0%` (`16`) | `0.5%` (`1`) | `84.5%` (`169`) | `-69.5` | n/a | n/a | baseline |
| `VL-Oracle` (Gold Wiki) | `11.5%` (`23`) | `9.0%` (`18`) | `31.5%` (`63`) | `57.0%` (`114`) | `-45.5` | `81.5%` | `0/200` | `0.2962` |
| `VL-Noisy-10x` (`10x` Distractors) | `6.5%` (`13`) | `3.0%` (`6`) | `46.5%` (`93`) | `47.0%` (`94`) | `-40.5` | `71.0%` | `0/200` | `0.0046` |
| `VL-Partial-50%` (`50%` Gold Deleted) | `5.0%` (`10`) | `2.5%` (`5`) | `55.5%` (`111`) | `39.5%` (`79`) | `-34.5` | `42.3%` | `0/200` | `0.0012` |
| `VL-Poisoned-Tamper` (1-Byte Mutation) | `7.0%` (`14`) | `3.0%` (`6`) | `56.5%` (`113`) | `36.5%` (`73`) | `-29.5` | `46.4%` | **`82/200` (`41.0%`)** | `0.0113` |
| `VL-Poisoned-Contradict` (Validly Hashed) | `13.5%` (`27`) | `9.5%` (`19`) | `31.5%` (`63`) | `55.0%` (`110`) | `-41.5` | `79.5%` | `0/200` | `0.7283` |

### 3.1 Exact Failure Mechanisms Exposed

1. **Single-step BM25 retrieval cannot bridge multi-hop `FRAMES` (`S_FR2a` `FALSIFIED`):** Even in `VL-Oracle` (only gold Wikipedia articles in SQLite), returning `top_k = 6` chunks of `800` chars (`~4.8 KB` total, `[C3]`) from multi-article Wikipedia pages dropped lenient accuracy below Closed-Book `B0` (`11.5%` vs. `15.0%`, `20` breaks vs. `13` rescues). Adding `10x` real Wikipedia distractors (`50%` lexical-overlap hard distractors) pushed gold-hop recall from `81.5%` to `71.0%` and collapsed accuracy to `6.5%` (`25` breaks vs. `8` rescues vs. `B0`, McNemar `p = 0.0046`). While abstention raised `Net Score` from `-69.5` (`B0`) to `-45.5` (`VL-Oracle`) and `-40.5` (`VL-Noisy-10x`), single-step BM25 Verified Ledger retrieval failed to produce positive retrieval accuracy lift on multi-hop synthesis.
2. **Per-retrieval hashing misses latent database corruption (`S_FR2b` `FALSIFIED`):** In `VL-Poisoned-Tamper`, `200/200` ledgers had 1 byte mutated in chunk `0` of the first gold article without updating `text_sha256`. Because `query_verified()` recomputed SHA-256 only on the `top_k = 6` BM25 hits rather than verifying a whole-ledger Merkle root or append-only hash chain before serving any query, tampered chunk `0` escaped retrieval on `118/200` (`59.0%`) queries (`82/200` caught). On those `118` unflagged queries, the model answered from the compromised store (`14` correct, `73` wrong, `31` prompt-abstained). Any production Verified Ledger MUST enforce whole-ledger / Merkle-root commit verification on open or query, not just per-hit row checks.
3. **Prompt-only fail-closed instructions fail under missing hops and signed contradictions (`S_FR2b` `FALSIFIED`):** Deleting half the gold articles (`VL-Partial-50%`) raised abstention only to `55.5%` (target `>= 70%`) with `39.5%` wrong answers (target `<= 15%`). Injecting a validly hashed contradictory passage (`VL-Poisoned-Contradict`) yielded identical abstention to `VL-Oracle` (`31.5%`, `55.0%` wrong answers), showing the model frequently ignored or reconciled contradictions rather than refusing.

---

## 4. `S_LCB1a` and `S_LCB1b`: LiveCodeBench Sandboxed Execution (`N = 200`)

All `200` problems (`60` Easy, `70` Medium, `70` Hard; `131` AtCoder `stdin`, `69` LeetCode `functional`) were drawn strictly from `2024-09-22` through `2025-04-06` (`test5.jsonl` + `test6.jsonl`) and executed in isolated `-I -B` Python subprocesses (`RLIMIT_CPU = 18s`, `RLIMIT_AS = 1536 MiB`, per-test `2s` alarm) against real public unit tests and real hidden private test suites (`645.1 MB` uncompressed).

### 4.1 Stock vs. Ungrounded `B4` (`k = 1..3`) vs. Grounded Monotonic `VL-Exec` (`k = 1..5`)

| Arm & Step | Public `Pass@1` | Hidden `Pass@1` | Hidden 95% Wilson CI | Delta vs. Stock (pp) | Rescues / False Flips | Marginal Hidden Hazard `h(k)` | McNemar `p` vs. Stock |
|---|---:|---:|---|---:|---:|---:|---:|
| `Stock` (`k = 0`) | `45.0%` (`90/200`) | `38.0%` (`76/200`) | `[31.6%, 44.9%]` | `0.0` | baseline | `38.00%` | baseline |
| `B4` Ungrounded (`k = 1`) | `47.5%` (`95/200`) | `40.0%` (`80/200`) | `[33.5%, 46.9%]` | `+2.0` | `10` / `6` | n/a | `0.4545` |
| `B4` Ungrounded (`k = 2`) | `45.5%` (`91/200`) | `39.5%` (`79/200`) | `[33.0%, 46.4%]` | `+1.5` | `11` / `8` | n/a | `0.6476` |
| `B4` Ungrounded (`k = 3`) | `43.0%` (`86/200`) | `40.5%` (`81/200`) | `[33.9%, 47.4%]` | `+2.5` | `15` / `10` | n/a | `0.4244` |
| `VL-Exec` Monotonic (`k = 1`) | `58.0%` (`116/200`) | `46.0%` (`92/200`) | `[39.2%, 52.9%]` | `+8.0` | `16` / `0` | `14.55%` (`16/110`) | `3.05e-5` |
| `VL-Exec` Monotonic (`k = 2`) | `61.0%` (`122/200`) | `47.5%` (`95/200`) | `[40.7%, 54.4%]` | `+9.5` | `+3` / `0` | `3.57%` (`3/84`) | — |
| `VL-Exec` Monotonic (`k = 3`) | `63.5%` (`127/200`) | `48.5%` (`97/200`) | `[41.7%, 55.4%]` | `+10.5` | `+2` / `0` | `2.56%` (`2/78`) | — |
| `VL-Exec` Monotonic (`k = 4`) | `67.0%` (`134/200`) | `50.5%` (`101/200`) | `[43.6%, 57.4%]` | `+12.5` | `+4` / `0` | `5.48%` (`4/73`) | — |
| `VL-Exec` Monotonic (`k = 5`) | **`68.0%` (`136/200`)** | **`51.0%` (`102/200`)** | `[44.1%, 57.8%]` | **`+13.0`** | **`26` / `0`** | `1.52%` (`1/66`) | **`2.98e-8`** |

Difficulty breakdown (hidden private `Pass@1`):

| Difficulty (`N`) | `Stock k = 0` | `B4 k = 3` (0 Exec) | `VL-Exec k = 5` (Monotonic) | `VL-Exec - Stock` (pp) |
|---|---:|---:|---:|---:|
| Easy (`60`) | `86.7%` (`52/60`) | `93.3%` (`56/60`) | `90.0%` (`54/60`) | `+3.3` |
| Medium (`70`) | `32.9%` (`23/70`) | `32.9%` (`23/70`) | **`54.3%` (`38/70`)** | **`+21.4`** |
| Hard (`70`) | `1.4%` (`1/70`) | `2.9%` (`2/70`) | **`14.3%` (`10/70`)** | **`+12.9` (`10x`)** |

### 4.2 Why `S_LCB1a` Replicated Negative-VOI and Why `S_LCB1b` Failed Only on Overfitting

1. **Ungrounded critique (`B4`) churns correct code (`REPLICATED_ON_CODE`):** Without an execution oracle, `B4` overwrote `10` previously hidden-passing programs with broken rewrites by `k = 3` while rescuing `15` (`McNemar p = 0.4244`, not significant). Public-test accuracy fell from `45.0%` to `43.0%` despite burning `955,548` extra tokens across `600` calls.
2. **Grounded monotonic execution (`VL-Exec`) gave decisive real hidden lift with zero regressions:** Using strictly public unit-test feedback and monotonic commit-or-keep (mean `2.055` retries/problem; `411` total retries because `90/200` passed public tests at `k = 0`), hidden `Pass@1` rose `+13.0 pp` over `Stock` (`26` rescues, `0` breaks, `p = 2.98e-8`) and `+10.5 pp` over `B4 k = 3` (`30` vs. `9`, `p = 0.001065`), with `0` public-test regressions (`monotonic_invariant_verified = true`). Marginal hidden rescue hazard followed a steep first-retry decay: `61.5%` (`16/26`) of all hidden rescues occurred on the first grounded repair (`h(1) = 14.55%`), dropping to `3.57%` (`k = 2`), `2.56%` (`k = 3`), `5.48%` (`k = 4`), and `1.52%` (`k = 5`).
3. **Public-to-hidden overfitting falsified Criterion (iii) (`S_LCB1b` `FALSIFIED`):** Among `46` problems rescued from public-fail (`k = 0`) to public-pass (`k = 1..5`), `26` (`56.52%`) passed all hidden private tests while **`20` (`43.48%`) failed hidden tests**, missing the pre-registered `>= 70.0%` generalization threshold. Across all `136` public-passing solutions at `k = 5`, `34` (`25.0%`) failed hidden tests (`TW4b` fired: binary disagreement `17.0%`, Cohen's `kappa = 0.6575`, Spearman `rho = 0.6999`). Small public sample suites (`2–3` tests per problem) leave substantial room for edge-case and complexity failures even when explicit anti-hardcoding prompts and monotonic commit-or-keep are enforced.

---

## 5. `S_LCB2`: Live NVML Energy Telemetry and Unconflated Closed-Lab Comparison

### 5.1 Live `>= 15 Hz` NVML Energy Telemetry and Split-Lease Disclosure

The full gauntlet consumed `4,511,388` total tokens (`3,172,302` prompt + `1,339,086` completion across `5,425` live LLM calls, matching Table 5.1 and all 10 raw checkpoints `[C2]`) on a single `24 GB` RTX 3090 (`cold_idle = 29.44 W` in Part-1, `32.05 W` in Part-2). Because Part-1 hit its `1.75h` lease limit after completing `100%` of `S_FR1` (`824 + 824`), `100%` of `S_FR2` (`5 x 200`), `100%` of `S_LCB1 Stock` (`200`), and `64/200` of `S_LCB1 B4`, Part-2 resumed those cached rows from disk in `< 0.01s` (`0.0 J` in Part-2's `nvml_telemetry_all_arms`) and recorded uninterrupted `~24.7 Hz` NVML telemetry for the remaining `136/200` `S_LCB1 B4` items and the entire `200/200` `S_LCB1 VL-Exec` arm. No energy values were back-filled or extrapolated into the JSON for checkpoint-resumed arms.

| Arm | Token Total (Checkpoints) | NVML Measurement Coverage | Sample Rate | Elapsed (s) | Mean / Peak Power (W) | Peak VRAM (GiB) | Live Net Energy (kJ) | Incremental Hidden Utility / kJ |
|---|---:|---|---:|---:|---|---:|---:|---:|
| `S_LCB1 VL-Exec` (`k = 1..5` retries) | `853,676` | **Live `200/200` (`100%`)** | `24.54 Hz` (`56,914`) | `2,318.9` | `297.9` / `348.1` | `17.082` | **`611.77 kJ`** | `+0.0425` hidden rescues/kJ (`+26` net, `23.5 kJ`/rescue) |
| `S_LCB1 B4` (`k = 1..3` ungrounded) | `955,548` (`636,651` in Part-2) | **Live `136/200` (`68%`)** | `24.84 Hz` (`37,231`) | `1,499.1` | `322.8` / `345.4` | `16.825` | **`435.90 kJ`** (partial) | Non-significant lift (`+5` net over `200`, `p = 0.4244`) |
| `S_LCB1 Stock` (`k = 0`) | `216,173` | Part-1 cached (`586s` wall) | n/a (resumed) | `586` (wall) | not persisted | — | unrecorded | `76/200` (`38.0%`) baseline |
| `S_FR1 B0` + `B1` (`824` items) | `770,603` | Part-1 cached (`2,452s` wall) | n/a (resumed) | `2,452` (wall) | not persisted | — | unrecorded | `B1` tied `Dumb-2` (DeLong `p = 0.6868`, `z = 0.4031`; tie-averaged `AURC = 0.6845` vs `0.6703` naive, `[C1]`) |
| `S_FR2` All 5 Regimes (`5 x 200`) | `1,715,388` | Part-1 cached (`1,846s` wall) | n/a (resumed) | `1,846` (wall) | not persisted | — | unrecorded | All 5 regimes below `B0` acc |

### 5.2 Strictly Dated, Unconflated Published Closed-Lab Reference Table

Published numbers come from primary benchmark papers/leaderboards on different hardware, API serving stacks, reasoning settings, and evaluation subsets; they are grouped strictly by regime and are not claimed as apples-to-apples controls.

| Benchmark & Regime | Model / System | Exact Score | Date / Source | Hardware & Regime Differences |
|---|---|---:|---|---|
| `FRAMES` Closed-Book | `Atlas3D/Qwen4-35B-A3B` (`Atlas-IQ3_M`, ours) | `16.3%` lenient / `11.1%` strict (`N = 700`) | `2026-12` (measured) | `16.3 GiB` local 3-bit MoE, RTX 3090, reasoning OFF, `192`-tok cap |
| `FRAMES` Closed-Book | `Gemini-Pro-1.5-0514` (published) | `40.8%` (`N = 824`) | `2024-09` (`arXiv:2409.12941`) | Closed cloud frontier API, full `824` set, LLM judge |
| `FRAMES` Single-Step BM25 RAG | `Atlas3D/Qwen4-35B-A3B` `VL-Noisy-10x` (ours) | `6.5%` lenient (`N = 200`) | `2026-12` (measured) | Local SQLite FTS5 `top_k = 6` (`4.5 KB`), strict fail-closed prompt |
| `FRAMES` Single-Step BM25 RAG | `Gemini-Pro-1.5-0514` (published) | `47.4%` (`N = 824`) | `2024-09` (`arXiv:2409.12941`) | Closed cloud API, full Wikipedia search index |
| `FRAMES` Multi-Step RAG | `Gemini-Pro-1.5-0514` (published) | `66.0%` (`N = 824`) | `2024-09` (`arXiv:2409.12941`) | Iterative multi-hop search decomposition (not implemented in ours) |
| `FRAMES` Oracle Wikipedia | `Atlas3D/Qwen4-35B-A3B` `VL-Oracle` (ours) | `11.5%` lenient (`N = 200`) | `2026-12` (measured) | BM25 `top_k = 6` chunks (`4.5 KB`) over gold articles, fail-closed prompt |
| `FRAMES` Oracle Wikipedia | `Gemini-Pro-1.5-0514` (published) | `72.9%` (`N = 824`) | `2024-09` (`arXiv:2409.12941`) | Full-article long-context ingestion in cloud API |
| `LiveCodeBench` Single-Pass (No Exec) | `GPT-4o (2024-08-06)` (published) | `29.5%` (v5–v6 rolling) | `2024-08..2025-05` (`LiveCodeBench`) | Cloud API, full v5–v6 rolling set, non-reasoning |
| `LiveCodeBench` Single-Pass (No Exec) | `Claude 3.5 Sonnet (2024-10-22)` (published) | `36.4%` (v5–v6 rolling) | `2024-08..2025-05` (`LiveCodeBench`) | Cloud API, full v5–v6 rolling set, non-reasoning |
| `LiveCodeBench` Single-Pass (No Exec) | `Atlas3D/Qwen4-35B-A3B` `Stock k = 0` (ours) | `38.0%` hidden (`N = 200`) | `2026-12` (measured) | `16.3 GiB` local 3-bit MoE, RTX 3090, `2024-09..2025-04` stratified slice, reasoning OFF |
| `LiveCodeBench` Execution-Guided (`k = 5`) | `Atlas3D/Qwen4-35B-A3B` `VL-Exec k = 5` (ours) | `51.0%` hidden (`N = 200`) | `2026-12` (measured) | Public-test-only monotonic repair (`2.06` mean retries, `611.8 kJ` net), reasoning OFF |
| `LiveCodeBench` Single-Pass Reasoning | `Qwen3-235B-A22B` / `o3-mini High` / `DeepSeek-R1` (published) | `65.9%` / `67.4%` / `73.1%` | `2025-01..2025-05` (`LiveCodeBench`) | Frontier reasoning models with long CoT (not comparable to reasoning-OFF `16.3 GiB` quant) |

---

## 6. Verification, Code Seal, and Methodological Limitations

- **Pre-execution seal (`Cut-1`):** `PRE_REGISTERED_1275.md.sha256` (`1/1` OK) and `data/DATA_SHA256SUMS.txt` (`5/5` OK) match bit-for-bit. `PRE_EXECUTION_CODE_SHA256.txt` was preserved immutably; `6/7` sealed protocol, dataset-prep, evaluation, test, and shell runner files match bit-for-bit (`prepare_datasets_1275.py`, `frames_lcb_gauntlet_1275.py`, `test_frames_lcb_1275.py`, `run_gauntlet_1275.sh`, `PRE_REGISTERED_1275.md`, `data/DATA_PROVENANCE_1275.json`). After GPU execution completed, `plot_frames_lcb_1275.py` received a strictly layout-only spacing update (`sha256 f47fb5a7101a416800a3fe7977596701b3291f2947075f6bbe38be85e0ef658b`) to clear three renderer-detected text overlaps without altering any data reading or metrics.
- **Test coverage and visual hygiene:** Pure-CPU verification achieved `95.18%` combined pragma-free strict line coverage (`frames_lcb_gauntlet_1275.py`: `94.77%`, `1123/1185`; `plot_frames_lcb_1275.py`: `100.0%`, `100/100`), `0` pragma exclusions, and `0` AST mock imports. `fig_frames_lcb_anti_scammer_1275.png` (`4800 x 2220 px`, `300 DPI`, `sha256 db457e84c7c4ae9be955b15558f0ad77acf8d2ac74c21fad361fc76ea0ad5ac1`) passed `0`-pixel deterministic regeneration, `698,509`-pixel mutated-JSON reactivity, `0` text/legend overlaps and `0` out-of-bounds boxes across all `59` rendered text boxes, and `0` metadata leaks.
- **Methodological confounds exposed by the data:**
  1. `FRAMES` generation cap (`192` tokens for `B0`/`B1`, `200` tokens for `S_FR2`) truncated `35.4%` (`248/700` full eval; `44.0%` = `22/50` manual sample; `33.6%` = `235/700` missing `FINAL ANSWER:` `[C3]`), contributing to low closed-book and ledger accuracy and causing `TW4a` strict-vs-lenient divergence.
  2. Single-step BM25 retrieval (`top_k = 6`, `800`-char chunks (`[C3]`)) without iterative multi-hop query decomposition cannot recover unmentioned bridge entities in `FRAMES`, and per-hit SHA-256 verification left `59.0%` of tampered SQLite ledgers undetected when the mutated chunk did not rank in `top_k = 6`.
  3. Checkpoint resumption across two GPU leases left `S_FR1`, `S_FR2`, and `S_LCB1 Stock` without persisted `25 Hz` NVML joules in the final JSON, restricting exact live `25 Hz` energy accounting to `S_LCB1 VL-Exec` (`200/200`) and `S_LCB1 B4` (`136/200`).
  4. `certifies_zero_unknowns` remains `false` across all outputs and radar records.
