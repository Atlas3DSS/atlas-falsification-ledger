# Falsification of Frozen-Threshold Blind Diad Cost Budget Despite Unconfounded Orthogonal Hallucination Capture on `FRESH_BLIND_320`

## Verdict and Fuse Settlement (Strictly on `FRESH_BLIND_320`)

Evaluated strictly on the brand-new unseen `FRESH_BLIND_320` split (`N = 320`: `120` AA-Omniscience Public v1.1, `80` MMLU-Pro, `60` GSM8K, `60` HumanEval+; `0` exact, `0` 6-gram natural-language, and `0` HumanEval+ `task_id` overlap against both prior calibration and evaluation splits) using frozen calibration thresholds (`tau_margin = 0.067`, `tau_entropy = 0.15`, zero retuning) on one Tesla V100-PCIE-32GB (`sm_70`, `17.14 Hz` NVML, `25.105 W` cold idle, `0` transient errors), Fuse `F18_1334B_BLIND_DIAD_FRESH_EVAL` settled as **`OVERALL VERDICT: FAIL`** and **`FUSE SETTLEMENT: COLLAPSE_FLAT`** (`epistemic_prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`).

Three kill-switches passed cleanly (`H_1334b_3`, `H_1334b_4`, `H_1334b_5`) and two failed on the NVML energy frontier (`H_1334b_1`, `H_1334b_2`):

| Kill-Switch (`FRESH_BLIND_320` Only) | Pre-Registered Gate | Measured Held-Out Result (`N = 320`) | Verdict |
|---|---|---|---|
| `H_1334b_1_EFFICIENCY` | `arm4_blind` `>= 1.30x` `Utility / kJ` vs both `arm1` and `arm3` AND NetScore `>= arm0` (`>= -15.0`) | `1.212x` vs `arm1` (`0.7575` vs `0.6248` U/kJ); `1.202x` vs `arm3` (`0.6302` U/kJ); NetScore `+10.94` vs `arm0` `-12.50` (`+23.44`) | **`FAIL`** |
| `H_1334b_2_ADAPTIVE_COST` | NVML net Joules `<= 1.35x` Monad (collapse `> 1.50x`) AND `>= 15.0 Hz` NVML (`>= 3.0 s` idle, `0` errors) | `1.649x` Monad (`146.46 kJ` vs `88.79 kJ`, triggers `> 1.50x` collapse); `17.14 Hz` NVML (`3.50 s`, `0` errors) | **`FAIL`** |
| `H_1334b_3_BLIND_ORTH_BEATS_CORR` | On `hard_hallucination` (`n = 200`): `arm4_blind - arm2 >= +5.0` (`p < 0.05`) AND `M3` visible cov `>= 70%` AND blind `M2` false-agree `< 30%` | `arm4_blind - arm2 = +8.50` (`95% CI [+2.0, +16.5]`, `p = 0.0090`); `M3` visible cov `100.0%` (`200/200`); blind `M2` false-agree `13.41%` (`11/82`) | **`PASS`** |
| `H_1334b_4_MISS_RATE` | Confident-wrong Monad miss rate `< 50.0%` | `14.29%` miss rate (`114/133` Monad errors caught, `19` missed) | **`PASS`** |
| `H_1334b_5_INTEGRITY` | `0` overlaps vs prior splits, pre==post full weight SHA-256 identical on `M1/M2/M3`, `0` infra errors, `>= 15.0 Hz` NVML, `0 B` remote leftovers | `0` overlaps (`exact/6-gram/task_id`), `zero_weight_mutation = true`, `0` infra errors, `17.14 Hz` NVML, `0 B` remote leftovers | **`PASS`** |

![Four-panel FRESH_BLIND_320 NetScore, real NVML efficiency frontier, correlated vs orthogonal breakdown, and blind escalation funnel](../figures/fig_adaptive_blind_diad_1334b.png)

## Primary Mechanism: The Sycophancy-Cost Conservation Trade-Off

Both surgical fixes succeeded cleanly on accuracy and hallucination control, yet exposed a structural energy coupling between sycophancy removal and frozen trigger calibration:

1. **Blind Stage-1 Diad eliminated cross-family anchoring sycophancy and made `arm4_blind` the top-scoring arm overall (`+10.94` NetScore):**
   On `FRESH_BLIND_320` `hard_hallucination` (`n = 200`), running `M2` (`DeepHermes-3-Llama-3-3B-Preview`) blindly cut false agreement on `M1`'s `82` hallucinations to `13.41%` (`11/82`, passing `< 30%`). Across all `320` fresh unseen items, `arm4_blind` achieved the highest NetScore of all five arms (`+10.94` vs `arm3` `+9.38`, `arm1` `+8.44`, `arm2` `+1.88`, `arm0` `-12.50`), led `verifiable` tasks at `+38.33` NetScore (`+23.33` above `arm0`), and beat correlated same-model 3-of-4 (`arm2`) on `hard_hallucination` by `+8.50` NetScore (`-5.50` vs `-14.00`, `p = 0.0090`), cutting confident hallucinations `3.0x` from `25.5%` to `8.5%`.
2. **Non-thinking `M3` (`enable_thinking = false`) restored `100.0%` visible coverage and strong math/code accuracy:**
   Passing `enable_thinking = false` hard-banned `<|content_thinking|>` in `ingine-serve`, lifting `M3` (`Inkling-2-Mini-ingine`) visible non-empty coverage from `0.0%` to `100.0%` (`200/200` on `hard_hallucination`, `320/320` overall) while reducing `M3` total energy across `320` items to `43.02 kJ`. Individual `M3` scored `57/60` (`+90.0` NetScore) on GSM8K, `48/60` (`+60.0` NetScore) on HumanEval+, `+1.25` on MMLU-Pro, and `-15.00` on AA-Omniscience (beating both `M1` `-43.33` and `M2` `-24.17`).
3. **Why `H_1334b_2` (`1.649x > 1.50x`) and `H_1334b_1` (`1.212x < 1.30x`) collapsed flat:**
   The frozen trigger thresholds (`tau_margin = 0.067`, `tau_entropy = 0.15`) were calibrated when a sycophantic Stage-1 Diad falsely rubber-stamped `41.9%` of items at `K = 2`, hiding the true Stage-2 deadlock rate. Once `M2` stopped rubber-stamping `M1`, Stage-1 `K = 2` SNARK-kills fell to `25/320` (`7.81%`), while Stage-2 `K = 4` deadlocks surged to `239/320` (`74.69%`, with `56/320` exiting at `K = 1` Monad). Paying `M1 + M2 + M3` on `74.7%` of queries raised adaptive NVML energy to `1.649x` Monad (while non-thinking `M3` simultaneously lowered static `arm1`/`arm3` ensemble cost to `1.955x` Monad), compressing the efficiency gain over static ensembles to `1.212x` (`arm1`) and `1.202x` (`arm3`).

## Primary Held-Out Results (`FRESH_BLIND_320`, `N = 320`)

### Five-Arm Aggregate Table (`FRESH_BLIND_320`)

| Arm | All Net (`N=320`) | Hard/Halluc (`n=200`) | AA-Omni (`n=120`) | MMLU-Pro (`n=80`) | GSM8K (`n=60`) | HumanEval+ (`n=60`) | Net kJ (All) | Cost Mult | Utility / kJ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arm0_monad` (`K=1`) | `-12.50` | `-29.00` | `-43.33` | `-7.50` | `-20.00` | `+50.00` | `88.79` | `1.000x` | `0.9855` |
| `arm2_correlated_same_model_3of4` (`K=4`) | `+1.88` | `-14.00` | `-23.33` | `0.00` | `+23.33` | `+33.33` | `358.53` | `4.038x` | `0.2841` |
| `arm3_static_3way_orth` (`K=3`) | `+9.38` | `-4.00` | `-5.00` | `-2.50` | `+56.67` | `+6.67` | `173.54` | `1.955x` | `0.6302` |
| `arm1_static_orth_3of4` (`K=4`) | `+8.44` | `0.00` | `0.00` | `0.00` | `+38.33` | `+6.67` | `173.54` | `1.955x` | `0.6248` |
| `arm4_blind_monad_diad_3of4` (Adaptive) | `+10.94` | `-5.50` | `-5.00` | `-6.25` | `+35.00` | `+41.67` | `146.46` | `1.649x` | `0.7575` |

### Individual Voter Performance (`FRESH_BLIND_320`)

| Voter Model | Architecture / Mode | AA-Omni (`C/W/A`, Net) | MMLU-Pro (`C/W/A`, Net) | GSM8K (`C/W/A`, Net) | HumanEval+ (`C/W/A`, Net) | Net kJ |
|---|---|---|---|---|---|---:|
| `M1` `Qwen/Qwen2.5-7B-Instruct` | `qwen2`, 7.6B FP16 | `8/60/52` (`-43.33`) | `16/22/42` (`-7.50`) | `24/36/0` (`-20.00`) | `45/15/0` (`+50.00`) | `88.79` |
| `M2` `DeepHermes-3-Llama-3-3B-Preview` | `llama`, 3.2B FP16 (blind) | `0/29/91` (`-24.17`) | `15/51/14` (`-45.00`) | `29/31/0` (`-3.33`) | `14/46/0` (`-53.33`) | `41.72` |
| `M3` `Inkling-2-Mini-ingine` | `inkling2_loop`, non-thinking | `5/23/92` (`-15.00`) | `28/27/25` (`+1.25`) | `57/3/0` (`+90.00`) | `48/12/0` (`+60.00`) | `43.02` |

## Separate Diagnostic Ablation (`REPLICATION_320` — Excluded from Primary `F18` Gates)

Re-running the exact same blind-Diad + non-thinking `M3` pipeline on `REPLICATION_320` (`N = 320`, strictly excluded from primary `F18` adjudication) reproduced the exact same pattern:

| Arm (`REPLICATION_320` Diagnostic Only) | All Net (`N=320`) | Hard/Halluc (`n=200`) | AA-Omni (`n=120`) | Verifiable (`n=120`) | Cost Mult | Utility / kJ |
|---|---:|---:|---:|---:|---:|---:|
| `arm0_monad` (`K=1`) | `-15.00` | `-31.00` | `-47.50` | `+11.67` | `1.000x` | `0.9285` |
| `arm2_correlated_same_model_3of4` (`K=4`) | `-3.12` | `-16.50` | `-25.83` | `+19.17` | `3.982x` | `0.2658` |
| `arm3_static_3way_orth` (`K=3`) | `+10.31` | `-3.00` | `-4.17` | `+32.50` | `1.912x` | `0.6303` |
| `arm1_static_orth_3of4` (`K=4`) | `+11.56` | `+2.50` | `+2.50` | `+26.67` | `1.912x` | `0.6374` |
| `arm4_blind_monad_diad_3of4` (Adaptive) | `+10.00` | `-2.50` | `-4.17` | `+30.83` | `1.579x` | `0.7611` |

Diagnostic replication confirmed `100.0%` (`200/200`) `M3` visible coverage, `17.20%` (`16/93`) blind `M2` false-agree rate (vs `73.1%` prompted), `arm4_blind - arm2 = +14.00` NetScore on `hard_hallucination` (`p = 0.0010`), `arm1 - arm2 = +19.00` (`+2.50` positive closed-book NetScore with non-zero AA-Omniscience coverage `5` right, `2` wrong, `113` abstain!), and the identical cost blow-through (`1.579x > 1.50x`).

## External Baseline Context (Hardware, Model, and Grader Differences Labeled)

| System / Baseline | Source & Date | Hardware / Setting | Benchmark & Grader | Coverage / Acc (%) | NetScore |
|---|---|---|---|---:|---:|
| `arm0_monad` `Qwen2.5-7B` (Local) | This run (2026-12-05) | 1x Tesla V100-32GB, FP16 PyTorch, `T=0` | `FRESH_BLIND` AA-Omni v1.1 (`n=120`, det.) | `56.7%` / `6.7%` | `-43.33` |
| `arm4_blind` Adaptive (Local) | This run (2026-12-05) | 1x Tesla V100-32GB, `1.649x` overall J | `FRESH_BLIND` AA-Omni v1.1 (`n=120`, det.) | `6.7%` / `0.8%` | `-5.00` |
| `Atlas-Q4_K_M` (`Qwen4-35B-A3B`) `B0` | Prior local audit (2026-12-05) | Blackwell PRO 6000, `llama.cpp`, `--reasoning off` | AA-Omni v1.1 (`N=300`, det.) | `99.3%` / `12.7%` | `-72.67` |
| OpenAI `GPT-4o` (External Ref) | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API, GPT-4o judge | SimpleQA (`N=4,326`, diff. set) | `99.8%` / `38.2%` | `-22.60` |
| Anthropic `Claude-3.5-Sonnet` (Ext.) | Wei et al., arXiv:2411.04368 (Nov 2024) | Cloud API, GPT-4o judge | SimpleQA (`N=4,326`, diff. set) | `59.4%` / `28.9%` | `-7.20` |
| `M3` `Inkling-2-Mini` Non-Thinking | This run (2026-12-05) | 1x Tesla V100-32GB, SM70 `ingine-serve` | `FRESH_BLIND` GSM8K / HumanEval+ (`n=60` ea) | `100%` / `95.0%` & `80.0%` | `+90.0` / `+60.0` |

## Verification, Immutability, and Next Design Constraint

- **Pre-execution seal and immutability:** All `8` pre-execution locked artifacts in `PRE_EXECUTION_CODE_SHA256.txt` (`9dfbed1767d7718196d2193d02a52e9d7bf40219131a443d6ace0f425f5ff74f`, locked `2026-12-05T23:15:06Z`) passed `8/8` byte-identical post-run. Exact full-shard SHA-256 hashing over every `*.safetensors` weight file plus config/tokenizer files across `M1`, `M2`, and `M3` verified `pre == post` identically (`zero_weight_mutation = true`). Remote staging and temporary artifacts were removed (`0 B` remote leftovers).
- **Coverage and figure verification:** `src/test_1334b.py` passed with `99.04%` strict pragma-free, zero-mock coverage (`core_1334b.py`: `98.70%`, `457/463`; `plot_1334b.py`: `100.0%`, `161/161`; `coverage_1334b.log`). `fig_adaptive_blind_diad_1334b.png` (`856,436 B`) verified byte-exact regeneration (`f36f5d99712a21e7c0cfc44a7dea1097adc22e97c4d3a1ff14d81f408bf3e5f4`), mutated-JSON reactivity (`e816aa591f545fd54c37e9c6486ef7062fe21dbb94153dc8607883b3e7352107`), `0` PNG text chunks, and `0` visual overlaps (`figure_verification_1334b.log`).
- **Architectural takeaway:** Removing Stage-1 sycophancy solves orthogonal hallucination capture (`H_1334b_3 PASS`, `#1` overall NetScore `+10.94`), but keeping adaptive energy `<= 1.35x` Monad requires two follow-on design steps: (1) mathematical quorum short-circuiting so `M3` is skipped whenever `max_achievable_votes < 3` (e.g., when both `M1` and `M2` already abstained or disagreed on closed-book `V4 = ABSTAIN` slices), and (2) recalibrating trigger thresholds specifically for the blind Diad deadlock rate rather than reusing thresholds calibrated on a sycophantic Diad.
