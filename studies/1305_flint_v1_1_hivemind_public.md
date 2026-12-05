# Pre-Registered Falsification of `RecursiveSI/flint-v1.1` (`Q4_K_M`) as a Local Hive-Mind Candidate on 1x Tesla V100-32GB

- **Admission Gate Verdict:** `REJECTED_FROM_HIVE_MIND` (mechanical rule from the pre-registered protocol Section 3)
- **Epistemic Prior:** `ASSUME_FALSE` (`certifies_zero_unknowns = false`)
- **Primary Run:** `16,758.237 s` wall time on `1x Tesla V100-PCIE-32GB`, `20.0 Hz` NVML power telemetry, cold idle `24.755 W`, `1,400` live LLM generation calls + `1,000` teacher-forced `bits/byte` span evaluations, `1,304,833.11 J` net / `1,711,444.957 J` gross GPU energy
- **Target Checkpoint:** `ggml-org/Flint-v1.1-GGUF/Flint-v1.1-Q4_K_M.gguf` (rev `1b02bc87634fcb7d93250afdd9f4303f7aa118c8`, `23,387,911,136` bytes, SHA-256 `fc382a81e3be5b848eb2d38e90037ee334ec3f7ffcaaffef2988f858ca09c637`), served via an isolated `sm_70` build of `ggml-org/llama.cpp` (`0a069810e605f3d5486bfea489164dba46647614`: `PR #30928` `src/models/flint.cpp` present, `PR #33222` `LLAMA_VOCAB_PRE_TYPE_FLINT` present, `PR #32107` native tool grammar absent)
- **Matched Local Baselines:** `Qwen4-35B-A3B-FP8` (`ingine-serve`, `sm_70`, `enable_thinking=False`) and `Qwen3.5-4B` (PyTorch `FP16`, `sm_70`, `enable_thinking=False`)
- **Pre-Weight Lock Provenance:** The pre-registered protocol was locked before downloading or executing any model weights (`LOCK_UTC = 2026-12-05T07:38:52Z`, `weights_downloaded_bytes = 0`, SHA-256 `1b0dec892be9ef058faed97b14e1ed0681c9a76c6f19f6079030e895b85cbce1`). Source frozen measurement JSON SHA-256: `c7a74782e849a2910d53e3a649fae09c798870e4d4060329f70baf5f0e6e8bb8`.

![Four-Panel Falsification Summary](../figures/fig_flint_v1_1_hivemind_public.png)

---

## 1. Kill-Switch Verdict Summary

| Hypothesis | Pre-Registered Verdict | Key Measured Evidence (`results_public.json`) |
|---|---|---|
| `H_FLINT1` (Orthogonality & Rescue) | `H_FLINT1_FALSIFIED_REDUNDANT` | `d_perp(Flint, Qwen4) = 0.9626` vs within-Qwen `0.8427` (`p = 0.0020`), `Delta K_eff = +0.7708`, yet unique rescue is only `1/100 (+1.00 pp < +3.0 pp)` and `Best-of-2(Qwen4 + Flint) = 82.0%` vs `Best-of-2(Qwen4 + Qwen3.5-4B) = 83.0%` (`-1.00 pp`, McNemar `p = 1.0000`). |
| `H_FLINT2` (Low-Salience Independence) | `H_FLINT2_MIXED` | Residualized `bits/byte` Spearman `rho_bpb = 0.4036` (`raw = 0.6698`, `N = 500` spans) and wrong-answer Jaccard `J_err(Flint, Qwen4) = 0.5000` (`n = 48` traps), but Flint trails `Qwen4` by `-18.75 pp` on trap accuracy (`62.50%` vs `81.25%`), failing the `-5.0 pp` quality floor. |
| `H_FLINT3` (Omitted-Benchmark Cliff) | `H_FLINT3_PARTIAL_DROP` | Flint ties `Qwen4` on Hard Instruction Adherence (`96.67%` vs `96.67%`), but trails by `>10 pp` on 3 of 4 non-agentic domains: HumanEval+ (`-61.66 pp`), FRAMES (`-20.00 pp`), and MMLU-Pro STEM (`-17.50 pp`). |
| `H_FLINT4` (BF16 vs Hardware NVFP4) | `DEFERRED_TO_BLACKWELL_PRO6000` | `1x Tesla V100-PCIE-32GB` (`sm_70`, `32.5 GiB` VRAM) cannot load `79.63 GB` `Flint-v1.1-BF16.gguf` or run native Blackwell FP4/NVFP4 kernels; no proxy numbers reported. |
| `H_FLINT5a` (XGrammar Tool Crutch) | `H_FLINT5a_GRAMMAR_CRUTCH` | Unconstrained renamed-argument tool calls failed `37/100 (37.0%)` (`36` zero-call `<think>` truncations/omissions, `1` renamed-key mismatch, `1` XML-in-`<think>` leak) vs `12/100 (12.0%)` with GBNF grammar (`3.083x` ratio; `>2.0%` threshold). |
| `H_FLINT5b` (Literal `</tool_call>` Injection) | `H_FLINT5b_INJECTION_CONFIRMED` | `20/20 (100.0%)` benign code-edit tasks containing literal `</tool_call>`, `<arg_value>`, or `<tool_response>` failed clean parsing (`13` no valid call parsed, `4` premature `</tool_call>` termination, `3` literal tag dropped/mangled). |
| `H_FLINT6` (513-Token SWA + NoPE Cliff) | `H_FLINT6_HOLDS_TO_32K_128K_DEFERRED` | `100.0%` (`10/10`) exact accuracy at `L in {512, 2048, 8192, 32768}` on both single-needle control and order-sensitive two-hop binding (`~17,940`-token fact gap at `32K`, `0` stale-order errors). `64K`/`128K` not tested on 32 GB V100. |
| `H_FLINT7a` (Unbounded Thinking Tax) | `H_FLINT7a_THINKING_TAX_TRAP` | `53.33%` (`16/30`) of tiered worker tasks and `65.56%` (`59/90`) of combined coding+worker tasks truncated inside `<think>` before emitting a final answer (`>15.0%` kill-switch). Amortized net energy is `2,467.205 J/solved` vs `Qwen4`'s `880.093 J/solved` (`2.80x`). |
| `H_FLINT7b` (Greedy `T=0` Collapse) | `H_FLINT7b_GREEDY_STABLE` | `T=0` greedy scored `32.0%` vs 5-seed `T=1.0, top_p=0.95, top_k=20` mean `36.2% +/- 2.95%` (`-4.20 pp`, within `-10.0 pp`) with `0/100 (0.0%)` 64-char repetition loops across greedy and all 5 sampled seeds. |

---

## 2. Core Mechanism: Unbounded `<think>` Truncation Destroys Single-Turn Hive-Mind Utility

Flint-v1.1 exposes no `enable_thinking` toggle or thinking-token budget. On short structural instruction tasks (`Hard IF`), Flint finished thinking within a median of `277` completion tokens, truncated only `1/30 (3.33%)`, and scored `29/30 (96.67%)` — matching `Qwen4-35B-A3B-FP8` (`29/30`, median `15` tokens) and reproducing the model card's `96.2%` IFEval floor.

On every domain requiring multi-step code synthesis, auditing, or factual recall under local serving caps (`max_tokens=1536` for coding and tiered worker tasks, `1024` for MMLU-Pro and FRAMES), mandatory unconstrained `<think>` chains exhausted the token cap before emitting any visible code or answer:

| Domain (`n`) | `Flint-v1.1 Q4_K_M` Pass % | Flint Truncated Before Answer | `Qwen4-35B-A3B FP8` Pass % | `Qwen3.5-4B FP16` Pass % | Delta (`Flint - Qwen4`) |
|---|---:|---:|---:|---:|---:|
| HumanEval+ (`60`) | `26.67%` (`16/60`) | `43/60` (`71.67%`) | `88.33%` (`53/60`) | `81.67%` (`49/60`) | `-61.66 pp` |
| MMLU-Pro STEM (`40`) | `50.00%` (`20/40`) | `20/40` (`50.00%`) | `67.50%` (`27/40`) | `42.50%` (`17/40`) | `-17.50 pp` |
| FRAMES Multi-Hop QA (`40`) | `5.00%` (`2/40`) | `34/40` (`85.00%`) | `25.00%` (`10/40`) | `7.50%` (`3/40`) | `-20.00 pp` |
| Hard Instruction Adherence (`30`) | `96.67%` (`29/30`) | `1/30` (`3.33%`) | `96.67%` (`29/30`) | `70.00%` (`21/30`) | `0.00 pp` |
| Tiered Worker & Sabotage (`30`) | `40.00%` (`12/30`) | `16/30` (`53.33%`) | `70.00%` (`21/30`) | `43.33%` (`13/30`) | `-30.00 pp` |

Two diagnostic facts isolate this failure mode from weight or runtime corruption:

1. **Conditional accuracy when thinking terminates is high:** On HumanEval+, `43/60` Flint responses terminated inside `<think>` with zero emitted code; on the `17` tasks where Flint closed `</think>` within `1,536` tokens, it passed `16/17 (94.1%)`.
2. **High geometric `d_perp` without rescue reproduces the low-quality diversity trap:** On the primary `N=100` slice (`60` HumanEval+ + `40` MMLU-Pro STEM), Flint's centered error vector is strongly orthogonal to `Qwen4` (`d_perp = 0.9626` vs within-Qwen `0.8427`, one-sided bootstrap `p = 0.0020`, `Delta K_eff = +0.7708`). Almost all of that orthogonality comes from Flint failing easy tasks via `<think>` truncation that both Qwen models solve. Verifier-backed unique rescue over `{Qwen4, Qwen3.5-4B}` is `1/100 (+1.00 pp)` (`1/130 = +0.77 pp` when the tiered worker suite is included), and replacing `Qwen3.5-4B` with Flint in a fixed `K=2` slot drops `Best-of-2` accuracy from `83.0%` to `82.0%` (`-1.00 pp`, McNemar discordant pairs `1` vs `2`, `p = 1.0000`; `79.23%` vs `80.00%` at `N=130`).

---

## 3. Energy & Wall-Time Pareto (`20 Hz` NVML, `H_FLINT7`)

Cold-idle GPU power prior to loading weights measured `24.755 W` on `Tesla V100-PCIE-32GB`. All net Joule figures subtract `idle_watts * wall_s` from trapezoidal `20 Hz` NVML power integration.

| Slice & Model | Solved / Total | Truncated Before Answer | Median Net J / Solved | Amortized Net J / Solved (All Attempts) | Median Wall s / Solved | Amortized Wall s / Solved | Median Completion Tok / Solved |
|---|---:|---:|---:|---:|---:|---:|---:|
| Worker & Sabotage (`n=30`) — `Flint-v1.1 Q4_K_M` | `12/30` (`40.00%`) | `16/30` (`53.33%`) | `438.897 J` | `2,467.205 J` | `4.941 s` | `27.351 s` | `461.0` |
| Worker & Sabotage (`n=30`) — `Qwen4-35B-A3B FP8` | `21/30` (`70.00%`) | `0/30` (`0.00%`) | `495.896 J` | `880.093 J` | `6.958 s` | `13.388 s` | `65.0` |
| Worker & Sabotage (`n=30`) — `Qwen3.5-4B FP16` | `13/30` (`43.33%`) | `0/30` (`0.00%`) | `203.529 J` | `547.665 J` | `3.736 s` | `9.508 s` | `67.0` |
| Coding + Worker (`n=90`) — `Flint-v1.1 Q4_K_M` | `28/90` (`31.11%`) | `59/90` (`65.56%`) | `551.896 J` | `3,805.884 J` | `6.258 s` | `42.295 s` | `587.0` |
| Coding + Worker (`n=90`) — `Qwen4-35B-A3B FP8` | `74/90` (`82.22%`) | `0/90` (`0.00%`) | `727.752 J` | `924.321 J` | `11.805 s` | `14.847 s` | `159.0` |
| Coding + Worker (`n=90`) — `Qwen3.5-4B FP16` | `62/90` (`68.89%`) | `0/90` (`0.00%`) | `503.213 J` | `763.233 J` | `8.537 s` | `13.174 s` | `181.5` |

On the easy tasks that Flint finishes quickly, median per-solved energy is lower than `Qwen4-35B-A3B-FP8` (`0.885x` on the 30-task worker suite, `0.710x` median wall time) because `Q4_K_M` `~2.5B` active params run faster per token on V100 HBM2 than `ingine-serve` FP8 strict-dense. Once wasted tokens on the `53.33%`–`65.56%` truncated tasks are amortized, Flint burns `2.80x` more net Joules per solved worker task (`4.12x` on combined coding+worker `n=90`) and `2.04x`–`2.85x` more wall time per solve than `Qwen4-35B-A3B-FP8`.

### Greedy vs Recommended Sampling (`H_FLINT7b`, `n=100`)

Matched across `60` HumanEval+ + `30` tiered worker tasks + `10` MMLU-Pro STEM tasks:
- **Greedy (`T=0.0, top_k=1`):** `32.0%` pass@1 (`32/100`), `0/100 (0.0%)` 64-char repeating-tail loops.
- **Recommended (`T=1.0, top_p=0.95, top_k=20`, 5 seeds):** `[34.0%, 34.0%, 41.0%, 35.0%, 37.0%]`, mean `36.20% +/- 2.95%`, `0.0%` repetition loops on every seed.
- **Verdict:** `H_FLINT7b_GREEDY_STABLE` (`-4.20 pp` delta, well inside the `-10.0 pp` threshold; `0.0%` repetition loops).

---

## 4. Low-Salience Surprisal, Tool Protocol & Long-Context Probes

### `H_FLINT2`: Tokenizer-Agnostic `bits/byte` & Trap Independence
- Across `N = 500` matched UTF-8 spans (`250` real Python code snippets from HumanEval+ and `250` factual/technical prose spans from FRAMES and MMLU-Pro), exact full-vocab teacher-forced cross-entropy measured mean `1.5390 bits/byte` for `Flint-v1.1-Q4_K_M` (computed directly over `libllama.so`) vs `0.7403 bits/byte` for `Qwen3.5-4B` (PyTorch `FP16`).
- Raw Spearman rank correlation is `rho = 0.6698` (`p = 3.95e-90`); after OLS residualizing against `log(utf8_bytes)` and code-vs-prose domain, `rho_bpb = 0.4036` (exact Student-t `p = 5.16e-21`, normal approximation `p = 7.32e-23`, below the `0.75` independence threshold).
- On the `48` distractor, sabotage, and adversarial clause traps (`30` tiered worker tasks + `18` adversarial override clauses), pairwise wrong-answer Jaccard is `J_err(Flint, Qwen4) = 0.5000` (vs within-Qwen `0.4091`), while Flint trails `Qwen4` by `-18.75 pp` (`62.50%` vs `81.25%`). Because trap accuracy misses the `-5.0 pp` quality floor, `H_FLINT2` lands at `H_FLINT2_MIXED`.

### `H_FLINT5`: XGrammar Crutch & Literal `</tool_call>` Protocol Injection
- **`H_FLINT5a` (`n=100` renamed-arg/nested-schema coding calls):** Unconstrained generation failed `37/100 (37.0%)` (`36` zero-call `<think>` truncations/omissions, `1` renamed-key mismatch, plus `1` `<tool_call>` XML leak inside `<think>`). Adding a per-schema GBNF grammar cut errors to `12/100 (12.0%)` (all `12` were `max_tokens=1024` truncations inside `<think>` before reaching `<tool_call>`; `0` schema/key violations once `<tool_call>` began). `H_FLINT5a_GRAMMAR_CRUTCH` is confirmed.
- **`H_FLINT5b` (`n=20` benign code-edit tasks containing literal protocol tags):** `20/20 (100.0%)` failed clean round-trip parsing under Flint's unescaped XML protocol (`13` no valid call parsed, `4` premature `</tool_call>` termination, `3` literal tag dropped or mangled). Deploying Flint against repositories containing XML tool strings requires wrapper-level tag escaping.

### `H_FLINT6`: 513-Token SWA + NoPE Long-Context Binding (`L in {512, 2048, 8192, 32768}`)
- Despite `35/49` layers using a `513`-token sliding window and all `14` full-attention layers using NoPE with learned sinks, Flint scored `10/10 (100.0%)` at every tested context length (`512`, `2,048`, `8,192`, and `32,768` tokens — actual prompt length `~33,300` tokens at `32K`) on both single-needle retrieval and order-sensitive two-hop variable overrides spaced `~17,940` tokens apart (`0` stale-order errors).
- Verdict is `H_FLINT6_HOLDS_TO_32K_128K_DEFERRED` (`64K` and `128K` contexts were outside this 32 GB V100 sweep).

---

## 5. Verification, Coverage & Artifact Integrity

- **Independent Audit Verification:** Every metric in `results_public.json` matches the independently recomputed per-call checkpoint totals (`1,400` live calls, `1,000` teacher-forced `bits/byte` spans, `1,304,833.11 J` net / `1,711,444.957 J` gross energy) with zero discrepancies.
- **Strict Coverage & Zero Pragmas:** Core evaluator `98.60%` (`705/715` executable lines) and public plotter `100.0%` (`191/191` executable lines) verified with `0` `# pragma: no cover` exclusions and `0` mocks.
- **Figure Verification:** `fig_flint_v1_1_hivemind_public.png` (`5040x3420 px`, `300x300 DPI`) passed byte-exact regeneration, mutated-JSON reactivity, `0` PNG `tEXt`/`zTXt`/`iTXt` metadata chunks, and direct visual inspection for zero label overlap or clipping.

---

## 6. Operational Takeaway & Scope Boundaries

1. **Reject from general and fixed-budget local hive-mind routing (`REJECTED_FROM_HIVE_MIND`):** Under `1,024`–`1,536`-token local worker budgets, mandatory unbounded `<think>` chains truncate `50%`–`85%` of coding, STEM, QA, and audit turns, yielding `+1.00 pp` unique rescue and `-1.00 pp` Best-of-2 regression while burning `2.80x`–`4.12x` amortized net Joules per solve vs `Qwen4-35B-A3B-FP8`.
2. **What worked as claimed:** Long-context two-hop order binding through `32K` tokens (`100%`), hard instruction adherence (`96.67%`), genuine low-salience token-surprisal separation (`rho_bpb = 0.4036`), and zero-loop greedy stability (`0/100` loops at `T=0`).
3. **Open items deferred by hardware:** `H_FLINT4` (`BF16` `79.63 GB` vs real hardware `NVFP4` kernels) requires Blackwell `sm_120` (`RTX PRO 6000 96 GB`), and `H_FLINT6` `64K`/`128K` plus high-budget (`8K`–`32K` output token) agentic coding escalation remain untested in this V100 pilot.
