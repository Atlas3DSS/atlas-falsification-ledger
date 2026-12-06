# Adaptive Monad to Sparse Counterfactual Diad to Orthogonal Multi-Family 3-of-4 vs Correlated Same-Model 3-of-4

## Verdict and Fuse Settlement

Across `N = 320` strictly held-out evaluation items (`120` AA-Omniscience Public v1.1, `80` MMLU-Pro, `60` GSM8K, `60` HumanEval+) paired with a strictly disjoint `N_cal = 100` calibration split (`0` exact overlap, `0` 6-gram overlap, `0` task overlap) on one Tesla V100-PCIE-32GB (`sm_70`, `18.0 Hz` NVML power telemetry, `25.27 W` cold idle), the pre-registered study returned **`OVERALL VERDICT: PARTIAL`** and **`FUSE SETTLEMENT: HOLD_PARTIAL`** (`4/5` binary kill-switches passed, `0` collapse-flat triggers fired, `epistemic_prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`).

| Kill-Switch | Pre-Registered Gate | Measured Held-Out Result (`N = 320`) | Verdict |
|---|---|---|---|
| `H_1334_1` (Efficiency Frontier) | `arm4` beats `arm1` and `arm3` on `Utility / kJ` by `>= 1.30x` AND `arm4 NetScore >= arm0 NetScore` | `1.602x` vs `arm1` (`0.8212` vs `0.5125` U/kJ); `1.551x` vs `arm3` (`0.5296` U/kJ); `arm4` NetScore `-5.31` vs `arm0` `-15.00` (`+9.69`) | **`PASS`** |
| `H_1334_2` (Adaptive Cost Gate) | `cost_mult_vs_monad <= 1.35x` (collapse `> 1.50x`) | `1.280x` Monad (`115.30 kJ` vs `90.08 kJ`; cal predicted `1.274x`) | **`PASS`** |
| `H_1334_3` (Orthogonal vs Correlated Wall) | On `hard_hallucination` (`n = 200`), both `arm1` and `arm4` beat `arm2` by `>= +5.0` NetScore (`p < 0.05`) | `arm1 - arm2 = +16.50` (`95% CI [+8.5, +24.5]`, `p = 0.0020`, **confounded by `0%` `M3` coverage**); `arm4 - arm2 = -5.00` (`p = 0.9201`) | **`FAIL`** |
| `H_1334_4` (Confident-Wrong Trigger) | Confident-wrong Monad miss rate `< 50.0%` | `13.70%` miss rate (`126/146` Monad errors caught, `20` missed) | **`PASS`** |
| `H_1334_5` (Integrity & Telemetry) | `0` split overlap, `0` weight mutations, `0` infra errors, `>= 15 Hz` NVML (`>= 3.0 s` calib), positive net Joules | `0` overlaps, `zero_weight_mutation = true` (`3/3` models), `0` infra errors, `18.0 Hz` NVML (`3.50 s`, `0` transient errors) | **`PASS`** |

![Four-panel NetScore, 20 Hz NVML efficiency frontier, correlated vs orthogonal breakdown, and sparse trigger frontier](../figures/fig_adaptive_monad_diad_3of4_1334.png)

## Two Mechanistic Findings Exposed by the Data

1. **Cross-family anchoring sycophancy broke the prompted Stage-1 Diad (73.1% false-agree vs 17.2% blind):**
   On the hard/hallucination slice (n = 200), `M1` (`Qwen/Qwen2.5-7B-Instruct`) emitted 93 wrong answers. Conditioning the Stage-1 Diad (`NousResearch/DeepHermes-3-Llama-3-3B-Preview`) on M1's proposed answer caused M2 to rubber-stamp `AGREE` on **68/93 (73.1%)** of those hallucinations, SNARK-killing escalation to Stage-2 before orthogonal verification could fire.
   When M2 answered the same 93 questions blindly without seeing M1's draft, M2 agreed with M1's hallucination on only **16/93 (17.2%)** — a 55.9 pp reduction in false agreement. On M1's 31 correct hard-slice answers, prompted M2 agreed 77.4% (24/31) vs 73.1% on wrong answers (1.06x discrimination, pure anchoring), whereas blind M2 agreed 45.2% (14/31) vs 17.2% (2.63x discrimination). This anchoring effect explains why `arm4` scored -21.50 vs `arm2` -16.50 on hard/hallucination tasks while winning cleanly on verifiable tasks (+21.67 NetScore, including +43.33 on HumanEval+ at 1.124x Monad energy where deterministic V4 overrode sycophancy).

2. **Unconfounded two-family blind orthogonal intersection (`M1` ∩ `M2`) broke the correlated hallucination wall, while `M3` thinking-budget truncation confounded strict 3-of-4 (`arm1`) on short-token slices:**
   Inspecting raw token counts exposed a serving confound on `M3` (`Inkling-2-Mini-ingine`): despite passing `chat_template_kwargs = {"reasoning_effort": "none"}`, `M3` generated internal thinking tokens up to the hard token cap on `120/120` AA-Omniscience prompts (`24/24` tokens) and `80/80` MMLU-Pro prompts (`64/64` tokens), emitting empty visible `content = ""` (`0/200` coverage; on longer budgets `M3` produced `14/60` GSM8K and `19/60` HumanEval+ responses). Consequently, `arm1_static_orth_3of4`'s `+16.50` NetScore margin over `arm2_correlated_same_model_3of4` (`0.00` vs `-16.50`) is a `0%`-coverage abstention artifact rather than valid 3-family consensus.
   However, `arm3_static_3way_orth` (`>= 2 of 3`), which reduces directly to unconfounded **two-family blind orthogonal agreement (`M1 Qwen2.5-7B` ∩ `M2 DeepHermes-3-Llama-3-3B`)** when `M3` abstains, beat `arm2_correlated_same_model_3of4` decisively with non-zero coverage:
   - **`hard_hallucination` (`n = 200`):** `arm3` scored **`-1.00`** NetScore (`15.0%` coverage, `46.67%` selective accuracy, `8.0%` global error) vs `arm2` **`-16.50`** (`39.5%` coverage, `29.11%` selective accuracy, `28.0%` global error) — **`+15.50` NetScore** (`95% CI [+8.5, +22.5]`, `p = 0.000999`).
   - **`aa_omniscience` (`n = 120`):** `arm3` scored **`-1.67`** NetScore (`11.67%` coverage, `42.86%` selective accuracy, `6.67%` global hallucination error) vs `arm2` **`-25.83`** (`42.50%` coverage, `19.61%` selective accuracy, `34.17%` global hallucination error) — **`+24.17` NetScore** (`95% CI [+15.0, +34.2]`, `p = 0.000999`, **`5.1x` lower global hallucination rate**).
   - **`gsm8k` (`n = 60`):** `arm3` achieved **`+36.67`** NetScore (`95.83%` selective accuracy, `23/24` correct) vs `arm2` **`+21.67`** (`74.07%` selective accuracy) and `arm0` **`-10.00`** (`45.00%` accuracy).

## Quantitative Results

### Five-Arm Aggregate Comparison (`N = 320`, Real `18.0 Hz` NVML Net Joules)

| Arm | All NetScore (`N=320`) | Hard/Halluc Net (`n=200`) | AA-Omni Net (`n=120`) | MMLU-Pro Net (`n=80`) | GSM8K Net (`n=60`) | HumanEval+ Net (`n=60`) | Net kJ (All) | Cost Mult | Utility / kJ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arm0_monad` (`K=1`) | `-15.00` | `-31.00` | `-47.50` | `-6.25` | `-10.00` | `+33.33` | `90.08` | `1.000x` | `0.9436` |
| `arm2_correlated_same_model_3of4` (`K=4`) | `-3.12` | `-16.50` | `-25.83` | `-2.50` | `+21.67` | `+16.67` | `358.64` | `3.982x` | `0.2701` |
| `arm3_static_3way_orth` (`K=3`) | **`+6.88`** | `-1.00` | `-1.67` | `0.00` | **`+36.67`** | `+3.33` | `201.82` | `2.241x` | `0.5296` |
| `arm1_static_orth_3of4` (`K=4`, `M3`-confounded on Hard) | `+3.44` | `0.00` | `0.00` | `0.00` | `+15.00` | `+3.33` | `201.82` | `2.241x` | `0.5125` |
| `arm4_adaptive_monad_diad_3of4` (Adaptive) | `-5.31` | `-21.50` | `-31.67` | `-6.25` | `0.00` | **`+43.33`** | `115.30` | **`1.280x`** | **`0.8212`** |

### Individual Voter Baseline Breakdown (`N = 320`)

| Voter Model | Architecture / Dtype | AA-Omni (`C/W/A`, Net) | MMLU-Pro (`C/W/A`, Net) | GSM8K (`C/W/A`, Net) | HumanEval+ (`C/W/A`, Net) | Total Net kJ |
|---|---|---|---|---|---|---:|
| `M1` `Qwen/Qwen2.5-7B-Instruct` | `qwen2`, 7.6B FP16 | `12/69/39` (`-47.50`) | `19/24/37` (`-6.25`) | `27/33/0` (`-10.00`) | `40/20/0` (`+33.33`) | `90.08` |
| `M2` `DeepHermes-3-Llama-3-3B-Preview` | `llama`, 3.2B FP16 | `7/29/84` (`-18.33`) | `16/54/10` (`-47.50`) | `33/27/0` (`+10.00`) | `11/49/0` (`-63.33`) | `40.32` |
| `M3` `Inkling-2-Mini-ingine` | `inkling2_loop`, `128x1.8B` SM70 | `0/0/120` (`0.00`)* | `0/0/80` (`0.00`)* | `6/8/46` (`-3.33`) | `4/15/41` (`-18.33`) | `71.42` |

*\*`M3` exhausted `max_tokens = 24` (`120/120`) and `max_tokens = 64` (`80/80`) inside internal `reasoning_content` before emitting visible text.*

### Adaptive Escalation Funnel and Trigger Frontier (`arm4`, Frozen Cal Thresholds)

Calibration strictly on `N_cal = 100` froze `tau_margin = 0.067` and `tau_entropy = 0.15` (`cal_cost_mult = 1.2736x`, `cal_cw_miss_rate = 10.42%`). Applied blindly to `N_eval = 320`:

- **Stage 0 (`monad_k1` exit):** `61/320` (`19.06%`)
- **Stage 1 (`diad_k2_snark_kill` exit):** `134/320` (`41.88%`)
- **Stage 2 (`orth_3of4_k4` deadlock escalation):** `125/320` (`39.06%`)
- **Confident-wrong capture:** `126/146` Monad errors triggered (`13.70%` miss rate, `20` missed) at `1.280x` Monad NVML net Joules (`1.124x` on HumanEval+, `1.204x` on GSM8K, `1.426x` on MMLU-Pro, `2.937x` on short-answer AA-Omniscience).

## External Baseline Context (Different Models, Hardware, and Graders Labeled)

| System / Baseline | Source & Date | Hardware / Setting | Benchmark & Grader | Coverage / Acc (%) | NetScore |
|---|---|---|---|---:|---:|
| `Qwen2.5-7B` Monad (`arm0`, Local) | This run (2026-12-05) | 1x Tesla V100-32GB, FP16 PyTorch, `T = 0.0` | AA-Omni v1.1 `n=120` (strict det.) | `67.5%` / `10.0%` | `-47.50` |
| `M1` ∩ `M2` Blind Orthogonal (`arm3`, Local) | This run (2026-12-05) | 1x Tesla V100-32GB, `Qwen2.5-7B` + `Llama-3-3B` | AA-Omni v1.1 `n=120` (strict det.) | `11.7%` / `5.0%` (`42.9%` sel.) | `-1.67` |
| `Atlas-Q4_K_M` (`Qwen4-35B-A3B`) `B0` Greedy | Local prior audit (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | AA-Omni v1.1 `N=300` (strict det.) | `99.3%` / `12.7%` | `-72.67` |
| `Atlas-Q4_K_M` (`Qwen4-35B-A3B`) `B1` (`p > 0.5`) | Local prior audit (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, 6x same-model | AA-Omni v1.1 `N=300` (strict det.) | `3.3%` / `1.0%` (`30.0%` sel.) | `-1.33` |
| OpenAI `GPT-4o` (External Reference) | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API, GPT-4o LLM judge | SimpleQA `N=4,326` (different set) | `99.8%` / `38.2%` | `-22.60` |
| Anthropic `Claude-3.5-Sonnet` (External Reference) | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API, GPT-4o LLM judge | SimpleQA `N=4,326` (different set) | `59.4%` / `28.9%` | `-7.20` |
| `arm4` Adaptive Cascade (Local) | This run (2026-12-05) | 1x Tesla V100-32GB, `1.124x` Monad NVML J | HumanEval+ `n=60` (hidden tests) | `90.0%` / `66.7%` (`74.1%` sel.) | `+43.33` |

## Execution Audit, Verification, and Next Iteration Requirement

- **Checkpoint resume disclosure:** An initial single-pass GPU run completed Phase 1 (`M1` + 3 correlated voters) and Phase 2 (`M2` independent + counterfactual Diad) cleanly into `ckpt/phase2_m2.json` (`SHA-256 8e0b1bdc3cc8...`) before failing in Phase 4 when HumanEval+ test scripts (`> 128 KB`) exceeded Linux `MAX_ARG_STRLEN` under `python -c`. `_run_python_sandbox` was fixed to stream scripts via `stdin` (`python -I -B -`), `PRE_EXECUTION_CODE_SHA256.txt` was re-sealed (`ff76592900e5be93ab64a67618234e86f55f7800d5ebafd8fe40b6cd5af74708`, with `PRE_REGISTERED_1334.md` byte-identical at `4c47a9895840b90f5c113862080674b271d41be18cbbf964960c304649cbb58f`), and the completion run resumed from `ckpt/phase2_m2.json` to finish Phase 3 (`M3`) and Phase 4 (`V4` + exact grading) with `exit 0` (`0` infra errors, `zero_weight_mutation = true`).
- **Tests, coverage, and figure verification:** `src/test_1334.py` passed with `98.66%` strict pragma-free, zero-mock line coverage (`core_1334.py`: `98.25%`, `505/514`; `plot_1334.py`: `100.0%`, `160/160`; `coverage_1334.log`). `fig_adaptive_monad_diad_3of4_1334.png` (`806,418 B`) verified byte-exact across repeated renders (`b5d5d7864e42336b8ad57b06c3193b32ccf34302f71db8d52335615ef51551b7`), reactive to JSON mutation (`da605df05f7dc7009a4d3b6b6f32df1f5368185e976497b039144c0b93586f1a`), visually checked with `0` overlaps, and `0` PNG text chunks (`figure_verification_1334.log`).
- **Concrete architectural revision to settle `HOLD_PARTIAL`:**
  1. Replace the prompted Stage-1 Diad with a **blind independent Stage-1 Diad** (`M2` solves without seeing `M1`'s answer), eliminating the `73.1% -> 17.2%` cross-family anchoring sycophancy gap.
  2. Replace `M3`'s thinking-locked `ingine-serve` short-budget path with either a non-thinking third family (or sufficient thinking budget + visible extraction) so true 3-family quorum has non-zero coverage on short factual questions.
