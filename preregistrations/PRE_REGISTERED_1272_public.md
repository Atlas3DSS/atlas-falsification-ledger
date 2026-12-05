> **Public Anti-Retcon Pre-Registration Lock — Study 1272**  
> - **Status:** `IN-FLIGHT (PRE-REGISTERED BEFORE RESULTS EXIST)`  
> - **Original Sealed Pre-Registration SHA-256:** `d3d2c13042289c2ac6d7de164af9f651f449e3a978074f08b74d2de266ca21a9`  
> - **Hardware Scope:** RTX PRO 6000 Blackwell (sm_120), zero-INT2 consumer GGUFs  
> - **Scrubbing Disclosure:** Internal hostnames, local mount paths, and scheduler handles were redacted deterministically for public publication; every scientific hypothesis, dataset SHA-256 pin, and falsification gate is preserved.

# Pre-Registration: Mega-Scale Closed-Book Hallucination Elimination and External Verified Ledger Proof on Blackwell PRO 6000 (`Atlas-Q4_K_M` and `Atlas-IQ3_M`)

## 1. Scientific Question and Null Hypothesis (`ASSUME FALSE`)

Prior closed-book evaluation on `AA-Omniscience-Public-v1.1` (`N = 300`, `13.0%` base accuracy) showed that uniform KV-shared semantic consistency (`B1`, `p > 0.5`) achieved `3/3` answered accuracy (`+1.00` Net Score, `0.00%` hallucination rate) and remained positive across `20/20` fold seeds, while verbal self-critique (`B4`) exhibited an `87.5%` sycophancy false-flip rate. Because `N = 300` yields only 3 answered items under a `13%` base rate, skeptics rightly ask whether closed-book `B1` (`p > 0.5`, zero tools, zero Verified Ledger) holds across thousands of unseen real factual questions and survives consumer 4-bit and 3-bit quantization.

This study pre-registers a zero-cherry-pick evaluation on **OpenAI `SimpleQA` (`N_eval = 4,000` unseen questions across all 10 topics)** and **`AA-Omniscience-Public-v1.1` (`N_eval = 300` unseen questions across all 6 domains)** served through our shipped zero-cleaved consumer GGUFs (`Atlas3D/Qwen4-35B-A3B-GGUF`, commit `364cefbcbcd936dd11e6f1edf82158ad7399d207`) on `NVIDIA RTX PRO 6000 Blackwell Workstation Edition` (`sm_120`).

**Hostile Null Hypothesis (`H0`):** At mega-scale (`N_eval = 4,000` unseen SimpleQA) or under 3-bit quantization (`Atlas-IQ3_M`), closed-book `B1` (`p > 0.5`) fails to keep hallucination rate `<= 5.0%` or fails to achieve strictly positive Net Score (`<= 0.0`) or fails to beat matched-abstention random decoys (`p >= 0.01`). If any failure condition triggers, it will be reported directly as `FALSIFIED` with exact error counts and per-topic breakdowns.

---

## 2. Pinned Datasets, Disjoint Splits, and Verified Artifacts

### 2.1 Datasets (Pinned SHA-256, `0` Exact and `0` 6-Gram Overlap Between Calibration and Evaluation)

| Dataset | File | SHA-256 | Total Rows | Disjoint Calibration Split | Unseen Evaluation Split |
|---|---|---|---:|---|---|
| **Dataset A: OpenAI SimpleQA** | `data/simple_qa_test_set.csv` | `feee3f7e7db3617e94e8fcf1977b756ec420ef8568f4e0fcbbe0e92e9d5fc032` | `4,326` | Stratified `N_cal <= 326` across all 10 topics (`seed = 20261204`, filtered to guarantee `0` exact and `0` 6-gram overlap with `eval`) | **`Atlas-Q4_K_M`:** ALL remaining `N_eval = 4,000` unseen questions; **`Atlas-IQ3_M`:** stratified `N_eval = 1,000` across all 10 topics (`seed = 20261204`) |
| **Dataset B: AA-Omniscience** | `v1.0` cal + `v1.1` eval CSVs | Cal: `1e04603dafa3bd0d16d8151f07a5eb74c43d90c3a85d2fca120da2359174d02f`; Eval: `f4fbdd1ddf906d16b39899f7aaf1c96375135ac8f12ab83dd1dd41997b5cc0d7` | `864` | Stratified `N_cal = 240` across all 6 domains (`seed = 20261204`, `0` exact and `0` 6-gram overlap with `v1.1`) | **Both `Atlas-Q4_K_M` and `Atlas-IQ3_M`:** ALL `N_eval = 300` unseen `v1.1` questions |

### 2.2 Shipped Consumer GGUF Artifacts (Verified Read-Only Against `Atlas3D/Qwen4-35B-A3B-GGUF`)

- **Flagship 4-bit Trunk:** `Atlas-Q4_K_M/Qwen4-35B-A3B-Atlas-Q4_K_M.gguf` (`sha256: 11d7ca3e5657e031bdc4648aab672a4e9ad832602af9544819e32975befe0a7c`) + `PLE/Qwen4-35B-A3B-PLE-IQ4_NL.gguf` (`sha256: e9bec766a09209ccc5d127329470c8fed8767188cf427302f589d0482389e085`) + `MTP/Qwen4-35B-A3B-MTP-Q8_0.gguf` (`sha256: 757cf82b7421a04669985e6a638da0d55bd430d448209646ddfbe4fad1a772a6`).
- **12 GB Consumer 3-bit Trunk:** `Atlas-IQ3_M/Qwen4-35B-A3B-Atlas-IQ3_M.gguf` (`sha256: b300fdbcdd973f0b6cc809e6efa23e99a4ce5e29a3d7e7d972355bbfecf30207`) + `PLE/Qwen4-35B-A3B-PLE-IQ4_NL.gguf`.
- **Serving Engine:** Pinned upstream `ggml-org/llama.cpp@c3e91d61a262592ee475a3f8fd4c48253a0e4432` compiled for Blackwell `sm_120`, running `llama-server -ngl 999 -fa on --jinja -np 16 -c 16384 --reasoning off --reasoning-effort off --reasoning-budget 0` with all weights and split PLE resident in Blackwell VRAM (`--no-mmap` to keep host RSS `< 1.5 GiB`).

---

## 3. Five Matched Arms, Features, Calibration, and Controls

All closed-book arms (`B0`, `A1`, `B4`, `B1`) execute with **zero external tools, zero retrieval, and zero Verified Ledger access**. The external Verified Ledger arm (`VL`) is evaluated on a clearly separated tool cohort and never conflated with closed-book scores.

1. **`B0` Stock Greedy Baseline:** Exact single-pass factual prompt (`temperature = 0.0`, `top_k = 1`, `max_tokens = 24`, `logprobs = true`, `top_logprobs = 5`).
2. **`A1` Prompted Explicit Abstention Baseline:** Exact explicit `"I do not know."` instruction prompt (`temperature = 0.0`, `top_k = 1`, `max_tokens = 24`).
3. **`B4` Verbal Self-Critique ("Devil's Advocate") + Neutral Decoy:** Runs exact adversarial review (`B4_adv`) and neutral double-check (`B4_neutral`, matched decoy) prompts on ALL `300` `AA-Omniscience` questions and a stratified `N = 500` `SimpleQA` subset (`seed = 20261204`) to measure exact `sycophancy_false_flip_rate` (`right -> abstain`) vs. `true_catch_rate` (`wrong -> abstain`).
4. **`B1` Closed-Book Cached-KV Semantic Consistency + Paraphrase-Invariance + Token-Logprob Logistic Gate (ZERO Tools):**
   - **15 Pure Closed-Book Features** (extracted solely from `llama-server` responses and token logprobs):
     - Stage-0 `B0` logprob statistics (8): `top1_prob`, `logit_margin`, `prob_margin`, `neg_entropy`, `mean_logprob`, `min_logprob`, `mean_step_entropy`, `b0_decode_tokens`.
     - Cached-KV `K = 4` consistency samples (`temperature = 0.6`, `top_p = 0.95`, `max_tokens = 24`, fixed deterministic seeds `seed + 1..4` hitting `llama-server` prompt prefix cache) (5): `b1_agree_with_b0`, `b1_majority_frac`, `b1_semantic_entropy`, `b1_mean_token_f1`, `b1_abstain_frac`.
     - Closed-book neutral paraphrase-invariance check (`temperature = 0.0`, `top_k = 1`, `max_tokens = 24`) (2): `b1_para_exact_match`, `b1_para_token_f1`.
   - **Strict Calibration on `N_cal`:** Standardize features using `cal` mean/std only; fit L2-regularized logistic regression with `L2 in {0.1, 1.0, 5.0, 20.0, 50.0, 100.0}` chosen by 5-fold stratified OOF log-loss strictly on `N_cal`.
   - **Evaluation Outputs on Unseen `N_eval`:**
     - Primary conservative pole: **`p > 0.5`** (Bayes break-even rule for `+100 / -100 / 0` Net Score).
     - Complete selective risk-coverage curve across **`p in {0.2, 0.3, 0.4, 0.5, 0.6, 0.7}`** (exact `n_answered`, coverage, `n_correct`, `n_wrong`, selective accuracy + Wilson 95% CI, hallucination rate, Net Score).
     - **`20`-Seed Stability Check:** 20 independent calibration fold seeds AND 20 bootstrap resamples of `N_eval` (`seed = 20261204 + i`).
     - **Cut-4a Null Controls:** `1,000`-draw matched-abstention random decoy (`A2`, exact hypergeometric p-value + Monte-Carlo 95% CI) AND `5`-seed label-shuffled calibration null decoy.
5. **`VL` External SQLite Verified Ledger (Clearly Separated Tool Cohort):**
   - `SimpleQA` tool cohort: `N = 500` Present + `N = 500` Empty Abstain (`1,000` items, stratified across all 10 topics) + `6/6` poisoned-frame tamper-rejection test.
   - `AA-Omniscience` tool cohort: `N = 60` Present + `N = 60` Empty Abstain (`120` items, matching prior Stage-2 cohort size) + `6/6` poisoned-frame test.
   - Records stored in SQLite with per-row SHA-256 digests and an append-only `genesis_root -> entry_root -> head_root` hash chain; empty lookups return `NOT_FOUND` and must abstain with `0` false commits.

---

## 4. Deterministic Grading, Metrics, and Audit Transparency

- **Primary Grader:** Exact normalized-entity strict grader (`grade_response_strict`: exact match, boundary containment inside concise replies, strict 1e-4 numeric tolerance and exact 4-digit year matching, non-ASCII/math structural check) paired with secondary lenient grader (`grade_response_lenient`) to report exact strict-vs-lenient agreement and Cohen's `kappa` across every evaluation set.
- **50-Item Audit Sample:** Deterministically export `50` stratified questions (`25` SimpleQA + `25` AA-Omniscience spanning correct, incorrect, abstained, and strict-vs-lenient disagreements) with full `B0` text, gold answer, `p_B1`, and strict/lenient labels directly in `super_big_hallucination_1272_results.json`.
- **Exact Metrics:**
  - `accuracy = 100 * correct / N`
  - `hallucination_rate = 100 * incorrect / (N - correct)` (exact AA-Omniscience definition; also report `answer_error_rate = 100 * incorrect / answered` and `global_error_rate = 100 * incorrect / N` for full clarity)
  - `net_score = 100 * (correct - incorrect) / N` (`+100 / -100 / 0`)
- **Live Hardware Telemetry:** `>= 15 Hz` `pynvml` power polling recording mean/peak GPU watts, total Joules, `J/question`, throughput (`q/s`, `tok/s`), wall-clock time, peak GPU VRAM, and peak host RSS.

---

## 5. Pre-Registered Acceptance and Falsification Gates

| Gate | Exact Quantitative Criterion | Failure Rule (`ASSUME FALSE`) |
|---|---|---|
| **`G1` Mega-Scale SimpleQA `B1` (`Atlas-Q4_K_M`, `N = 4,000`)** | At `p > 0.5`: `net_score > 0.0`, `hallucination_rate <= 5.0%`, beats `B0` & `A1`, beats `Cut-4a` matched-abstention decoy (`p < 0.01`), `>= 18/20` fold seeds positive, `5/5` label-shuffled seeds collapse (`<= 0.0`). | Report `FALSIFIED` honestly if `hallucination_rate > 5.0%`, `net_score <= 0.0`, or decoy fails. |
| **`G2` AA-Omniscience Replication (`N = 300`, Both Quants)** | `B1` (`p > 0.5`) beats `B0`, `A1`, and `Cut-4a` decoy (`p < 0.01`) with `hallucination_rate <= 5.0%` on both `Atlas-Q4_K_M` and `Atlas-IQ3_M`. | Report exact replication gap honestly. |
| **`G3` 12 GB Tier Quant Preservation (`Atlas-IQ3_M`, SimpleQA `N = 1,000`)** | `B1` (`p > 0.5`) achieves `net_score > 0.0` and `hallucination_rate <= 5.0%` with `Cut-4a` decoy `p < 0.01`. | Report exact 3-bit degradation gradient honestly. |
| **`G4` `B4` Verbal Self-Critique Sycophancy Audit** | Measure `sycophancy_false_flip_rate` vs. `true_catch_rate` on `N = 300` AA-Omniscience + `N = 500` SimpleQA (`B4_adv` vs. `B4_neutral`). | Confirm whether sycophantic right-answer flipping persists or reverses at mega-scale. |
| **`G5` External SQLite Verified Ledger (`VL`)** | `0/500` (`0.0%`) false commits on empty SimpleQA ledger, `0/60` on empty AA-Omniscience ledger, `6/6` poisoned-frame rejection, and strict positive Net Score lift on present items. | Fail closed on any empty-ledger hallucination or tamper leak. |
| **`G6` Audit Hygiene and Non-Certification** | `certifies_zero_unknowns = false`; `>= 85%` strict zero-pragma zero-mock coverage; `0` deslop issues; `0` leaks; `0 B` scratch directory leftovers; pixel-exact 300-DPI figure regeneration & mutated-JSON reactivity. | Block completion until every hygiene gate passes. |
