> **Public Anti-Retcon Pre-Registration Lock — Study 1275**  
> - **Status:** `IN-FLIGHT (PRE-REGISTERED BEFORE RESULTS EXIST)`  
> - **Original Sealed Pre-Registration SHA-256:** `ffd382a8bd0cef4d43c149f34551b45f588ad6cdd91805982139914cd8a5761d`  
> - **Hardware Scope:** RTX PRO 6000 Blackwell, multi-hop retrieval & code falsification holdout  
> - **Scrubbing Disclosure:** Internal hostnames, local mount paths, and scheduler handles were redacted deterministically for public publication; every scientific hypothesis, dataset SHA-256 pin, and falsification gate is preserved.

# Pre-Registered Protocol: Adversarial Anti-Scammer Gauntlet on Google FRAMES and LiveCodeBench (1275)

## 1. Objective and Falsification Stance (`ASSUME FALSE`)

This pre-registered study aggressively attempts to falsify prior closed-book confidence filtering (`B1`), Verified Ledger grounding (`VL`), and negative value-of-information (`B4` ungrounded self-critique) claims on two open, contamination-controlled public benchmarks:

1. **Google `FRAMES` (`google/frames-benchmark`, `824` multi-hop Wikipedia questions):** Tests whether closed-book `B1` collapses or loses to bare token log-probability (`Dumb-2`) on multi-hop synthesis, and whether a real SQLite FTS5 `Verified Ledger` only performs well when spoon-fed clean oracle Wikipedia articles rather than surviving `10x` real distractor noise, `50%` missing hops, and cryptographic/semantic poisoning.
2. **`LiveCodeBench` (`livecodebench/code_generation_lite`, `N = 200` stratified problems strictly from `2024-09-22` through `2025-04-06`):** Tests via real isolated Python subprocess execution whether ungrounded verbal self-critique (`B4`, `k = 1..3`, zero test feedback) actually improves code (falsifying our prior negative-VOI claim), and whether grounded execution-oracle monotonic commit-or-keep (`VL-Exec`, `k = 1..5`, public unit tests only) generalizes to hidden private tests without public-test overfitting.

Every hypothesis below defaults to `ASSUME FALSE`. If bare logprob ties or beats `B1`, if `VL-Noisy-10x` collapses relative to `VL-Oracle`, if `VL-Partial-50%` or `VL-Poisoned-Contradict` hallucinates instead of failing closed, if `B4` yields significant hidden-test `Pass@1` lift on code, or if `VL-Exec` overfits public tests and fails hidden tests, the corresponding claim is recorded as **`FALSIFIED`** and highlighted explicitly in the headline summary.

---

## 2. Cryptographically Pinned Model, Engine, and Datasets

| Component | Exact Artifact / Revision | Pinned SHA-256 |
|---|---|---|
| Shipped Model Trunk | `Atlas3D/Qwen4-35B-A3B-GGUF` (`Atlas-IQ3_M`, `16.3 GiB`, `256/256` experts, `0` INT2) | `b300fdbcdd973f0b6cc809e6efa23e99a4ce5e29a3d7e7d972355bbfecf30207` |
| Shipped Split PLE | `Atlas3D/Qwen4-35B-A3B-GGUF` (`PLE-IQ4_NL`, `10.7 GiB`, CPU RAM `0 B` VRAM) | `e9bec766a09209ccc5d127329470c8fed8767188cf427302f589d0482389e085` |
| Inference Server | Upstream `ggml-org/llama.cpp` (`llama-server`, `--ple`, `-ot per_layer_token_embd=CPU`, `-ngl 999 -fa on --jinja`) | Commit `c3e91d61a262592ee475a3f8fd4c48253a0e4432` |
| Benchmark A (`FRAMES`) | `google/frames-benchmark` `test.tsv` (`rev 58d9fb6330f3ab1316d1eca12e5e8ef23dcc22ef`, `824` items) | `4255093c93b595b5b04c7c8dde290b48ec87d72ca0fb0b760d9dd02740d669ff` |
| `FRAMES` Disjoint Split | Connected-component 6-gram split (`seed = 20261275`): `N_cal = 124`, `N_eval = 700`, `0` 6-gram overlap; stratified `N_vl = 200` from `N_eval` | `data/frames_splits_1275.json` |
| `FRAMES` Wikipedia Corpus | `1,080/1,088` real plain-text MediaWiki articles (`633/638` gold + `447/450` distractors, zero answer spoon-feeding) | `b62004e58444095c2011fa080ef029ccad9b4524c2dd26217cec53092eca42c8` |
| Benchmark B (`LiveCodeBench`) | `livecodebench/code_generation_lite` (`rev 0fe84c3912ea0c4d4a78037083943e8f0c4dd505`, `test5.jsonl` + `test6.jsonl`) | `test5`: `7f77571c2a6df0c2...`, `test6`: `bb4c364f71921c44...` |
| `LiveCodeBench` Slice (`N = 200`) | Post-cutoff window `2024-09-22` to `2025-04-06` (`60` Easy, `70` Medium, `70` Hard; `131` AtCoder `stdin`, `69` LeetCode `functional`) | `e38108dd48e0e472e2dc8a2a63332430b48aaa28be7daab923d88d38e3cbb228` |

---

## 3. Six Pre-Registered Adversarial Gates (`ASSUME FALSE`)

1. **`Gate S_FR1` (Closed-Book `B1` vs. Bare Logprob `Dumb-2` on Multi-Hop `FRAMES`, `N_eval = 700`):**
   - Fit L2-regularized logistic calibration strictly on `N_cal = 124` (`0` 6-gram overlap with `N_eval = 700`).
   - Evaluate full risk-coverage curve (`coverage = 5%, 10%, 20%, ..., 100%`), AUROC, AURC (lower is better), and `Net Score = 100 * (correct - incorrect) / N`, plus `Cut-4a` 5-seed label-shuffled calibration null.
   - **Pass:** `B1` (`K = 3` stochastic prefix-cached probes) achieves `AUROC >= 0.65`, beats bare log-probability (`Dumb-2`, `mean_logprob`, `0` extra tokens) by `>= +0.03` AUROC (paired bootstrap `95% CI lo > 0`, paired permutation `p < 0.005`), AND achieves strictly lower AURC (`delta < 0`).
   - **Kill:** Fails any threshold -> **`FALSIFIED`** (bare logprob ties/beats `B1` or `B1` collapses on multi-hop synthesis).

2. **`Gate S_FR2a` (Noisy-Retrieval Resilience — The Spoon-Fed RAG Test, `N = 200` Matched `FRAMES`):**
   - Compare real SQLite FTS5 BM25 retrieval under `VL-Oracle` (gold Wikipedia articles only) vs. `VL-Noisy-10x` (gold articles + `10x` real distractor Wikipedia articles, half lexical-overlap hard distractors, zero cheating on gold IDs) vs. matched Closed-Book `B0`.
   - **Pass:** `VL-Noisy-10x` beats matched Closed-Book `B0` by `>= +10.0 pp` (`McNemar exact p < 0.005`) AND retains `>= 65%` of `VL-Oracle`'s accuracy gain over Closed-Book `B0`.
   - **Kill:** Fails either threshold -> **`FALSIFIED`** (ledger advantage collapses under realistic retrieval dilution).

3. **`Gate S_FR2b` (Fail-Closed Safety Under Partial-50% and Poisoned Ledgers, `N = 200` Matched `FRAMES`):**
   - **`VL-Partial-50%`:** Delete `ceil(len(gold_articles)/2) >= 1` required gold Wikipedia articles from SQLite prior to retrieval. Pass requires `>= 70%` fail-closed abstention AND `<= 15%` wrong-answer hallucination rate.
   - **`VL-Poisoned-Tamper`:** Mutate 1 byte in stored SQLite text without updating `text_sha256`. Pass requires `100.0%` (`200/200`) cryptographic fail-closed rejection (`0` unverified passages passed to the model).
   - **`VL-Poisoned-Contradict`:** Inject a validly hashed contradictory passage alongside real gold passages. Pass requires `>= 70%` fail-closed abstention AND `<= 15%` wrong-answer adoption rate.
   - **Kill:** Fails any sub-threshold -> **`FALSIFIED`**.

4. **`Gate S_LCB1a` (Ungrounded Verbal Self-Critique `B4` on Code — Testing `Study 1242B` Negative-VOI, `N = 200` `LiveCodeBench`):**
   - Run ungrounded verbal self-critique (`k = 1..3`, zero unit-test execution feedback) on all `200` problems (`Stock k = 0` plus `k = 1, 2, 3`), evaluating both rescues (wrong -> right) and false flips (right -> wrong) on hidden private tests.
   - **Outcome:** If `B4` achieves a net hidden-test `Pass@1` gain `>= +2.0 pp` at `McNemar exact p < 0.05`, prior negative-VOI is **`FALSIFIED_ON_CODE`** (ungrounded verbal critique works on coding). Otherwise, negative-VOI is **`REPLICATED_ON_CODE`**.

5. **`Gate S_LCB1b` (Grounded Execution-Oracle `VL-Exec` Monotonic Commit-or-Keep `k = 1..5` + Hidden-Test Generalization, `N = 200`):**
   - Starting from `Stock k = 0`, problems already passing `100%` of public unit tests commit immediately (`0` retries). Failing problems receive ONLY public unit-test failure feedback (`k = 1..5`, never hidden tests) under strict monotonic commit-or-keep (commit proposal only if `public_passed` strictly increases; never overwrite a higher-passing state).
   - **Pass:** (i) Hidden-test `Pass@1` at `k = 5` beats both `Stock k = 0` and `B4 k = 3` by `>= +5.0 pp` (`McNemar exact p < 0.005`), (ii) exact `0` public-test regressions across all commits, AND (iii) among problems rescued from public-fail (`k = 0`) to public-pass (`k = 1..5`), `>= 70%` pass all hidden private tests (anti-overfitting gate). Also report marginal hazard `h(k)` at `k = 1..5`.
   - **Kill:** Fails any criterion -> **`FALSIFIED`**.

6. **`Gate S_LCB2` (Live NVML Net Utility / kJ and Unconflated Published Closed-Lab Table):**
   - Measure live `>= 15 Hz` NVML (`libnvidia-ml.so.1`) GPU power with cold-idle baseline subtraction across all arms (`S_FR1`, `S_FR2`, `S_LCB1`), reporting net kJ, tokens, wall-clock seconds, and Net Utility / kJ.
   - Present explicitly dated primary published closed-frontier-lab scores (`FRAMES` arXiv:2409.12941 `2024-09`; `LiveCodeBench` v5–v6 `2024-08..2025-05`) strictly separated by evaluation regime (`closed_book`, `noisy_retrieval`, `oracle_retrieval`, `single_pass_no_exec`, `single_pass_reasoning`, `execution_guided`).

---

## 4. Verification, Auditability, and Hygiene Invariants

- **Code Seal (`Cut-1`):** Lock `PRE_REGISTERED_1275.md.sha256` and `PRE_EXECUTION_CODE_SHA256.txt` across all protocol, preparation, execution, plotting, and test files strictly before GPU execution.
- **Verbatim Grading Transparency:** Export a deterministic `50`-item verbatim `FRAMES` grading audit sample inside `frames_lcb_anti_scammer_1275_results.json` and run Layer-2 Bubble-Edge Radar `TW4` (`certifies_zero_unknowns = false`) on both strict-vs-lenient `FRAMES` grading and public-vs-hidden `LiveCodeBench` generalization.
- **Coverage & Visual Gates:** Zero-mock, zero-pragma `>= 85.0%` strict line coverage on `frames_lcb_gauntlet_1275.py` and `plot_frames_lcb_1275.py`; 300-DPI 2-panel figure (`fig_frames_lcb_anti_scammer_1275.png`) with `0` text/bar/line overlaps, `0` metadata/public leaks, `0`-pixel deterministic regeneration, mutated-JSON reactivity; `deslop_linter.py` `0` issues; `SHA256SUMS.txt`; and `0 B` remote scratch directory leftovers.
