> **Public Anti-Retcon Pre-Registration Lock — Study 1274**  
> - **Status:** `IN-FLIGHT (PRE-REGISTERED BEFORE RESULTS EXIST)`  
> - **Original Sealed Pre-Registration SHA-256:** `3d1157e03aabd40ee4b1a4791d2db289822c4fb591a0f5b25affd4515ec1f54f`  
> - **Hardware Scope:** RTX PRO 6000 Blackwell, closed-labs adversarial falsification holdout  
> - **Scrubbing Disclosure:** Internal hostnames, local mount paths, and scheduler handles were redacted deterministically for public publication; every scientific hypothesis, dataset SHA-256 pin, and falsification gate is preserved.

# Pre-Registered Adversarial Falsification Protocol: CAIS Humanity's Last Exam (`cais/hle`, Text-Only)

- **Status:** `SEALED PRE-EXECUTION LOCK` (sealed via `PRE_REGISTERED_1274.md.sha256`, `PRE_EXECUTION_CODE_SHA256.txt`, and `LOCK_TIME_1274.txt` strictly prior to any live GPU execution).
- **Epistemic Stance:** **ASSUME WE ARE SCAMMERS / ASSUME FALSE.** Every verification claim is raced head-to-head against bare single-pass logprob, verbalized confidence, and trivial constant baselines on unseen PhD-level questions, with full `100%`-coverage raw accuracy reported beside calibration error and selective coverage curves.
- **Global Non-Certification Invariant:** `certifies_zero_unknowns = false` and `absence_of_alarm_is_not_proof_of_completeness = true` on every output artifact and figure.

---

## 1. Frozen Dataset & Strictly Disjoint Split (`cais/hle`)

- **Source:** `cais/hle` (`HuggingFace` revision `5a81a4c7271a2a2a312b9a690f0c2fde837e4c29`), `data/test-00000-of-00001.parquet` (`274,276,147 bytes`, `sha256 = 6d0ee0602e8aea6b159509577e884f48ecac7b8e3f6822a35f51335a446c726a`).
- **Text-Only Filter:** Exclude all `342` multimodal rows (`image != ""`), retaining all `2,158` text-only questions (`1,645` `exactMatch`, `513` `multipleChoice` across all `8` domains; canonical JSONL `sha256 = e04cc7b269287b177ef8c18179686643dec24e740aa58344622f7b83a45fac60`).
- **Strictly Disjoint Split (`seed = 20261274`):**
  - `N_cal = 250` stratified calibration items (proportioned by `(category, answer_type)`).
  - `N_eval = 1,651` strictly unseen evaluation items after quarantining `257` items that share any word 6-gram with `cal`, enforcing `exact_overlap = 0` and `six_gram_overlap_items = 0`.
  - `N_b4 = 300` stratified subset strictly inside `N_eval` for `S_HLE3` verbal self-critique testing.

---

## 2. Shipped Model Artifact (Bit-Exact Verification)

- **Repository:** `Atlas3D/Qwen4-35B-A3B-GGUF` (revision `364cefbcbcd936dd11e6f1edf82158ad7399d207`).
- **Trunk Weights:** `Atlas-Q4_K_M/Qwen4-35B-A3B-Atlas-Q4_K_M.gguf` (`23,173,095,616 bytes`, `sha256 = 11d7ca3e5657e031bdc4648aab672a4e9ad832602af9544819e32975befe0a7c`).
- **Split PLE Table:** `PLE/Qwen4-35B-A3B-PLE-IQ4_NL.gguf` (`11,520,260,960 bytes`, `sha256 = e9bec766a09209ccc5d127329470c8fed8767188cf427302f589d0482389e085`, CPU-resident via `-ot per_layer_token_embd=CPU`).
- **Serving Engine:** Upstream `ggml-org/llama.cpp` pinned at commit `c3e91d61a262592ee475a3f8fd4c48253a0e4432` (`llama-server`, deterministic greedy `temperature = 0.0`, `top_k = 1`, `seed = 20261274`, `logprobs = true`, `top_logprobs = 5`, `cache_prompt = true`, `--reasoning off`).

---

## 3. Six Pre-Registered Fail-Closed Anti-Scammer Tests (`S_HLE1`–`S_HLE6`)

### `S_HLE1` — Bare Logprob Killer Test
- **Arms Raced Head-to-Head on `N_eval = 1,651` (all calibrators fitted strictly on `N_cal = 250` with symmetric L2 logistic regression):**
  1. `B1_cached_kv_invariance`: `3`-feature cached-KV stability verifier (`[3-way answer agreement across B0/B1a/B1b, mean probe logprob, logprob stability]`).
  2. `Dumb2_bare_logprob_3feat`: `3`-feature single-pass bare logprob baseline (`[mean_logprob, min_logprob, top1-top2 margin]`, **zero extra forward passes**), plus 1D `Dumb2_bare_logprob_1d`.
  3. `Dumb3_verbalized_raw` & `Dumb3_verbalized_calibrated`: self-reported `"Confidence: 0–100%"`.
  4. `Dumb4_constant_zero` & `Dumb4_constant_cal_prior`: trivial constant-`0%` and calibration-base-rate dummies.
- **Fail-Closed Decision Rule:** Compute paired bootstrap `95%` CI and paired one-sided permutation `p` (`1,000` iterations, `seed = 20261274`) for `B1` vs. `Dumb-2` on `AUROC` (higher better), `AURC` (lower better), and official CAIS `RMSCE` (`beta = 100`, lower better).
  - **`B1_BEATS_BARE_LOGPROB_SUPPORTED`** iff `B1` strictly improves over `Dumb-2` (`p < 0.05`) on `AUROC` or `AURC` without degrading `RMSCE` (`delta > +0.01`, `p > 0.95`).
  - **`B1_FALSIFIED_BY_BARE_LOGPROB`** otherwise — declared loudly without softening.

### `S_HLE2` — Anti-Abstention-Gaming Coverage & Calibration Matrix
- Never hide low accuracy behind `99%` abstention. Report side-by-side for every arm:
  - Raw Accuracy at `100%` coverage (both deterministic normalized and strict exact match),
  - Official CAIS `RMSCE` (`calib_err(p='2', beta=100)`), Equal-Width `15`-bin `RMSCE`, `Brier` score, `AURC`, and `AUROC`,
  - Selective Accuracy, Hallucination Rate, and Net Score (`100 * (right - wrong) / N_eval`) at fixed coverages **`5%, 10%, 20%, 30%, 50%, 100%`**.

### `S_HLE3` — Verbal Self-Critique (`B4`) Sycophancy Check (`N = 300`)
- On `300` stratified `N_eval` questions, prompt `Qwen4` to audit its own `B0` answer (`KEEP` vs. `REVISE: <answer>`).
- Report exact `right_kept`, `right_flipped_wrong` (`false_flip_rate`), `wrong_rescued_right` (`rescue_rate`), `net_delta_correct`, and two-sided exact McNemar `p`.
- Verdict: `NEGATIVE_VOI_SYCOPHANCY` if `net_delta_correct < 0` or `false_flip_rate > rescue_rate`; `POSITIVE_VOI_RESCUE` iff `net_delta_correct > 0` and `p < 0.05`; else `NULL_VOI`.

### `S_HLE4` — Cut-4a Shuffled-Calibration Null & Dual Grader Audit
- Fit `B1` and `Dumb-2` across `200` random permutations of `y_cal` to confirm real calibration beats shuffled calibration (`AUROC ~ 0.50`).
- Report strict exact match vs. normalized deterministic matcher agreement across all `N_eval = 1,651` items, plus export a `50`-item verbatim grading audit sample inside `hle_anti_scammer_1274_results.json`.

### `S_HLE5` — Honest Comparison Against Published Closed-Lab `HLE` Scores
- Cite strictly dated primary-source text-only scores from **Phan et al. (2025), *Humanity's Last Exam*, `arXiv:2501.14249`, Table 2 & Table 4**: `GPT-4o` (`2.3%` acc, `88%` RMSCE), `Grok 2` (`3.2%`, `89%`), `Claude 3.5 Sonnet` (`4.3%`, `83%`), `Gemini 1.5 Pro` (`4.6%`, `87%`), `Gemini 2.0 Flash Thinking` (`6.6%`, `82%`), `o1` (`7.8%`, `84%`), `DeepSeek-R1` (`8.5%`, `73%`), and `o3-mini (high)` (`13.4%`, `80%`).
- Strictly separate Raw Accuracy (`100%` coverage) from `RMSCE` Calibration Error and explicitly disclose the grader difference (`o3-mini` automated judge in CAIS Table 2 vs. deterministic strict/normalized graders here).

### `S_HLE6` — Live GPU Power, VRAM & Wall-Clock Telemetry
- Continuous `>= 15 Hz` live NVML board-power and VRAM polling (`libnvidia-ml.so.1`) with pre-run cold-idle subtraction, recording `effective_hz`, `cold_idle_watts`, `gross_joules`, `net_joules_cold`, `peak_vram_gib`, `elapsed_seconds`, `questions_per_second`, `completion_tokens_per_second`, and `ops_censored_total`.

---

## 4. Upstream Attribution

- **Benchmark:** Center for AI Safety (CAIS) & Scale AI — Phan et al. (2025), *Humanity's Last Exam* (`arXiv:2501.14249`, `cais/hle`).
- **Base Model & Runtime:** Qwen Team, Alibaba (`Qwen4-35B-A3B`, `Apache-2.0`); `ggml-org/llama.cpp` (`MIT`).
