# Study 1339: Real 20 Hz NVML Energy Metering and Selective H(p1) Entropy Gating for Loop4-HC v3.0 on Qwen4-35B-A3B-FP8

**Fuse ID:** `F15_1339_LOOP4HC_NVML_JOULES_AND_SELECTIVE_ENTROPY_GATE`
**Settlement:** `COLLAPSE_FLAT` (`up_ratchet_eligible: false`, `collapse_flat_triggered: true`)
**Epistemic Posture:** `prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`
**Execution Window (UTC):** `2026-12-05T22:58:26Z` to `2026-12-06T01:26:27Z` (`LOCK_TIME_1339.txt = 2026-12-05T22:58:23Z`)

## 1. Headline Findings and Pre-Registered Verdicts

On untouched `Qwen/Qwen4-35B-A3B-FP8` (`55,520,031,873` base parameters, `1,053` tensors) paired with the `34.82 MB` `0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B-FP8` BF16 zero-LoRA sidecar on a single Tesla V100-PCIE-32GB metered at `18.58-18.61 Hz` via NVML, Fuse `F15_1339` settles to `COLLAPSE_FLAT`.

1. **Q2 Selective H(p1) Gating (`FALSIFIED`):** Calibrated strictly on the disjoint `n = 20` split (`tau_H = 0.1531 nats`, `tau_margin = None`), Arm 3 (`selective_h_gate`) reduced summed item net energy by only `1.93%` relative to Arm 1 (`uniform_t3`, `82,499.0 J` vs `84,122.7 J`; `1.91%` at whole-arm NVML `82,567.2 J` vs `84,171.5 J`), missing both the `25.0%` up-ratchet threshold and the `20.0%` collapse-flat threshold. Arm 3 also retained only `66.56%` of Uniform's `+6.52 pp` reasoning accuracy gain (`30.43%` vs `32.61%`, missing the `70.0%` retention gate on one low-entropy math prompt).
2. **Q1 NVML Energy-per-Solve vs 44.44% Token-Reduction Law (`PARTIAL`):** Uniform `T = 3` raised total suite net energy by `1.603x` (`84,171.5 J` or `288.13` Units of Lyra vs `52,507.4 J` or `179.74` Units of Lyra for Stock `T = 1`) and raised per-token energy by `1.617x` (`16.446` vs `10.172 J/tok`), while compressing MATH-500 tokens by only `1.01%` against the `44.44%` uniform break-even law. Across all `70` held-out items, Uniform `T = 3` cost `1.394x` Stock per solve (`3,657.5` vs `2,623.5 J/solve`), and cost `1.604x-1.625x` Stock per solve on the three flat-accuracy slices (BBH Logic, HumanEval+, IFEval). On the pre-registered Think+Code composite (`MATH-500 + HumanEval+`), Uniform's solve jump on MATH-500 (`4/10 -> 6/10`) pulled combined `J/net-solve` down to `1.1584x` (`7,706.0` vs `6,652.2 J/solve`), below the `1.25x` Q1 support gate while failing to beat Stock across all slices.
3. **Prompt-Split Collapse and the Prefill-Cache Conservation Dilemma:** Arm 2 (`prompt_split_t3`, `T_prompt = 1 -> T_gen = 3`) collapsed overall accuracy to `20.00%` (`14/70`, `-8.57 pp` vs Stock, exact two-sided McNemar `p = 0.03125`, `0` wins vs `6` losses) and scored `0/10` (`0.00%`) on MATH-500, while consuming `84,469.4 J` (`+0.35%` above Uniform) due to `10.3%` longer degenerate rollouts (`5,643` vs `5,115` tokens). Together, Arms 2 and 3 expose a structural prefill dilemma: retaining a `T = 1` probe cache into `T = 3` decode breaks looped-state fidelity, whereas discarding the `T = 1` probe cache and re-prefilling at `T = 3` pays `40 + 72 = 112` layer evaluations per prompt token on escalated turns, erasing `82.4%` (`7,586.6 J` of `9,210.4 J`) of gross selective-skip savings.
4. **Integrity Gate (`PASS`):** Base weight SHA-256 matched identically pre- and post-run (`3f45dcfd39cf9a45e4c82f9c8a2e8cd1707f85c7bf96b4e7390a5f371159463c`), Arm 0 Stock `T = 1` achieved bitwise parity with untouched `Qwen4ExpForCausalLM` (`0` `uint16` logit diffs, `0.0` FP64 KL divergence), the sidecar SHA-256 matched verbatim (`4911eb3d5a60cf3180ec8a47d392547c050e84a1395c139c289a198360e8c151`), and all `155,649` arm NVML samples and `280` per-item windows recorded `0` transient errors and `100%` both-ends bracketing.

| Gate / Fuse | Verdict | Measured Statistic | Pre-Registered Threshold |
|---|---|---|---|
| `H_1339_Q1_ENERGY_BREAKEVEN` | **PARTIAL** | Think+Code `J/solve` ratio = `1.1584x`; MATH-500 token delta = `-1.01%`; `4/5` slices `> 1.00x` (`1.090x-1.625x`); overall `1.394x` | `>= 1.25x` SUPPORTED; `< 1.00x` all slices FALSIFIED |
| `H_1339_Q2_SELECTIVE_GATE` | **FALSIFIED** | Energy cut vs Uniform = `1.93%` (`1.91%` arm NVML); reasoning gain retained = `66.56%` (`-2.18 pp` vs Uniform); code+IFEval delta = `0.00 pp` | `>= 25%` cut & `>= 70%` retention UP_RATCHET; `< 20%` cut COLLAPSE_FLAT |
| `H_1339_INTEGRITY` | **PASS** | `pre == post` weight SHA-256; `0` `uint16` Stock diffs (`KLD = 0.0`); sidecar SHA-256 exact; min arm NVML `18.58 Hz`; `0` errors | Identical SHA-256, exact parity, `>= 15.0 Hz`, `0` errors |
| `F15_1339_SETTLEMENT` | **COLLAPSE_FLAT** | `up_ratchet_eligible = false`, `collapse_flat_triggered = true` | Immutable `PROSPECTIVE_FUSE_F15_1339.json` (`375d9c9f...`) |

![Study 1339 four-panel results](../figures/fig_loop4hc_nvml_selective_gate_1339.png)

## 2. Experimental Protocol and Attribution

### 2.1 Upstream Attribution and Model Integrity

This evaluation builds directly on two Apache-2.0 upstream releases without modifying base model weights:

- **Loop4-HC v3.0 sidecar and architecture (`0xBakeer`, Apache-2.0):** `0xBakeer/Loop4-HC-v3.0-Qwen4-35B-A3B-FP8` (`loop4hc_v30_qwen4_35b_zero_lora_bf16.safetensors`, `34.82 MB`, SHA-256 `4911eb3d5a60cf3180ec8a47d392547c050e84a1395c139c289a198360e8c151`) and its `vllm-loop4hc` `DepthAttnResWorkspaceEntry` and `DepthAttnResCrossPassMixer` reference design at layers `L15, L19, L23, L27` looping `L12..27` across `T = 3` passes (`72` vs `40` layer evaluations per token).
- **Base model (`Qwen`, Apache-2.0):** Cached read-only `Qwen/Qwen4-35B-A3B-FP8` (`40` decoder layers, `hc_count = 4`, `256` MoE experts, Layer-2 `20B` 3-gram PLE table; `config.json` SHA-256 `fd8c8182b75563f52bec557fabaa54b451dbb2a34ae80e2d641cf1c3ea51e70f`, index SHA-256 `2b2c439ee21216b63d9fb49fe214c37f527077f4b40454a34c6e87ced12c0d28`).

To fit the full `57 GB` FP8 checkpoint on one `32 GiB` V100 without weight loss or OOM pressure, the loader streamed single shards into `24` GPU-resident FP8 expert layers (all `16` looped core layers `L12..27` plus `L0..7`, allocating `23.267 GiB` VRAM), `16` pinned-CPU FP8 expert layers (`L8..11, L28..39`), and a CPU-resident FP8 PLE table (`load_wall_s = 64.45 s`). All `9` pre-execution files passed `PRE_EXECUTION_CODE_SHA256.txt` (`9/9 OK`) at job start after `LOCK_TIME_1339.txt` (`2026-12-05T22:58:23Z`).

### 2.2 Corpus, Energy Calibration, and Four Paired Greedy Arms

The corpus (`corpus_meta.sha256 = 8eaceb8cbe8d9c236aa6b976a5e2b2f563541a0bd8978599e827c797d447fe04`, `disjoint_verified = true`, `seed = 1339`) splits cleanly into `20` calibration items (`4` per slice) and `70` held-out evaluation items across `5` slices:

- **Reasoning (`n = 46`):** `20` GPQA Diamond No-Think (`max_new_tokens = 24`), `10` MATH-500 L3-L5 Think (`256`), `16` deterministic BBH Logic No-Think (`16`).
- **Code + IFEval (`n = 24`):** `12` HumanEval+ No-Think (`128`, graded by isolated subprocess unit tests), `12` deterministic two-constraint IFEval No-Think (`96`).

All four arms ran greedy (`do_sample = False`) under a `20 Hz` NVML polling thread with both-ends bracketing, subtracting measured cold-idle power (`25.539 W`; warm idle `38.025 W`). Units of Lyra anchor to Study 1333's clean Lyra-326M candle (`1.0 Lyra = 292.13 J` suite net energy, `0.5063 J/tok`). Summed per-item net Joules matched continuous whole-arm NVML net Joules within `0.058%-0.083%` across all four arms, and every one of the `280` per-item measurements polled at `17.86-18.87 Hz`.

## 3. Quantitative Results Across All Four Arms

### 3.1 Suite and Domain Totals

| Arm | Overall Acc (`n=70`) | Reasoning (`n=46`) | Code+IFEval (`n=24`) | Gen Tokens | Sum Item Net J | Whole-Arm Net J | Units of Lyra | Net J / Tok | Net J / Solve | Wall Time (s) | Arm NVML Hz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Arm 0: Stock `T=1` | `20/70` (`28.57%`) | `12/46` (`26.09%`) | `8/24` (`33.33%`) | `5,158` | `52,469.4` | `52,507.4` | `179.74` | `10.172` | `2,623.5` | `1,594.0` | `18.58` |
| Arm 1: Uniform `T=3` | `23/70` (`32.86%`) | `15/46` (`32.61%`) | `8/24` (`33.33%`) | `5,115` | `84,122.7` | `84,171.5` | `288.13` | `16.446` | `3,657.5` | `2,223.8` | `18.61` |
| Arm 2: Prompt-Split `T=3` | `14/70` (`20.00%`) | `8/46` (`17.39%`) | `6/24` (`25.00%`) | `5,643` | `84,410.3` | `84,469.4` | `289.15` | `14.958` | `6,029.3` | `2,242.8` | `18.60` |
| Arm 3: Selective `H(p1)` | `22/70` (`31.43%`) | `14/46` (`30.43%`) | `8/24` (`33.33%`) | `5,114` | `82,499.0` | `82,567.2` | `282.64` | `16.132` | `3,750.0` | `2,307.8` | `18.60` |

Exact two-sided paired McNemar tests against Stock `T = 1` (`n = 70` overall, `n = 46` reasoning, `n = 24` code+IFEval):

- **Uniform `T = 3` vs Stock `T = 1`:** Overall `4` Uniform-only wins vs `1` Stock-only win (`p = 0.375`), all on reasoning (`p = 0.375`); code+IFEval `0` vs `0` (`p = 1.000`).
- **Prompt-Split `T = 3` vs Stock `T = 1`:** Overall `0` wins vs `6` losses (`p = 0.03125`, statistically significant regression); reasoning `0` vs `4` (`p = 0.125`); code+IFEval `0` vs `2` (`p = 0.500`).
- **Selective `H(p1)` vs Stock `T = 1`:** Overall `3` wins vs `1` loss (`p = 0.625`); code+IFEval `0` vs `0` (`p = 1.000`).
- **Selective `H(p1)` vs Uniform `T = 3`:** Overall `0` Selective-only wins vs `1` Uniform-only win (`math500_147`, `p = 1.000`).

### 3.2 Per-Slice Accuracy, Tokens, NVML Energy, and Gate Trigger Rates

| Slice (`n`) | Arm | Solved (`Acc%`) | Gen Tokens | Net J | J / Solve (`vs Stock`) | Units of Lyra | T=3 Trigger |
|---|---|---:|---:|---:|---:|---:|---:|
| GPQA Diamond (`20`) | Stock `T=1` | `2/20` (`10.00%`) | `388` | `6,739.0` | `3,369.5` (`1.000x`) | `23.07` | `0.0%` |
| GPQA Diamond (`20`) | Uniform `T=3` | `3/20` (`15.00%`) | `347` | `10,045.0` | `3,348.3` (`0.994x`) | `34.39` | `100.0%` |
| GPQA Diamond (`20`) | Prompt-Split `T=3` | `2/20` (`10.00%`) | `411` | `8,859.1` | `4,429.5` (`1.315x`) | `30.33` | `100.0%` |
| GPQA Diamond (`20`) | Selective `H(p1)` | `3/20` (`15.00%`) | `347` | `13,172.8` | `4,390.9` (`1.303x`) | `45.09` | `95.0%` |
| MATH-500 (`10`) | Stock `T=1` | `4/10` (`40.00%`) | `2,174` | `18,933.7` | `4,733.4` (`1.000x`) | `64.81` | `0.0%` |
| MATH-500 (`10`) | Uniform `T=3` | `6/10` (`60.00%`) | `2,152` | `30,958.6` | `5,159.8` (`1.090x`) | `105.98` | `100.0%` |
| MATH-500 (`10`) | Prompt-Split `T=3` | `0/10` (`0.00%`) | `2,560` | `34,947.7` | `undefined` (`0/10`) | `119.63` | `100.0%` |
| MATH-500 (`10`) | Selective `H(p1)` | `5/10` (`50.00%`) | `2,152` | `30,670.4` | `6,134.1` (`1.296x`) | `104.99` | `90.0%` |
| BBH Logic (`16`) | Stock `T=1` | `6/16` (`37.50%`) | `71` | `2,738.3` | `456.4` (`1.000x`) | `9.37` | `0.0%` |
| BBH Logic (`16`) | Uniform `T=3` | `6/16` (`37.50%`) | `95` | `4,448.4` | `741.4` (`1.625x`) | `15.23` | `100.0%` |
| BBH Logic (`16`) | Prompt-Split `T=3` | `6/16` (`37.50%`) | `181` | `4,381.8` | `730.3` (`1.600x`) | `15.00` | `100.0%` |
| BBH Logic (`16`) | Selective `H(p1)` | `6/16` (`37.50%`) | `95` | `5,117.2` | `852.9` (`1.869x`) | `17.52` | `56.2%` |
| HumanEval+ (`12`) | Stock `T=1` | `1/12` (`8.33%`) | `1,504` | `14,327.5` | `14,327.5` (`1.000x`) | `49.05` | `0.0%` |
| HumanEval+ (`12`) | Uniform `T=3` | `1/12` (`8.33%`) | `1,504` | `22,983.5` | `22,983.5` (`1.604x`) | `78.68` | `100.0%` |
| HumanEval+ (`12`) | Prompt-Split `T=3` | `1/12` (`8.33%`) | `1,504` | `21,767.1` | `21,767.1` (`1.519x`) | `74.51` | `100.0%` |
| HumanEval+ (`12`) | Selective `H(p1)` | `1/12` (`8.33%`) | `1,504` | `22,329.7` | `22,329.7` (`1.559x`) | `76.44` | `75.0%` |
| IFEval (`12`) | Stock `T=1` | `7/12` (`58.33%`) | `1,021` | `9,730.8` | `1,390.1` (`1.000x`) | `33.31` | `0.0%` |
| IFEval (`12`) | Uniform `T=3` | `7/12` (`58.33%`) | `1,017` | `15,687.3` | `2,241.0` (`1.612x`) | `53.70` | `100.0%` |
| IFEval (`12`) | Prompt-Split `T=3` | `5/12` (`41.67%`) | `987` | `14,454.6` | `2,890.9` (`2.080x`) | `49.48` | `100.0%` |
| IFEval (`12`) | Selective `H(p1)` | `7/12` (`58.33%`) | `1,016` | `11,208.8` | `1,601.3` (`1.152x`) | `38.37` | `25.0%` |

## 4. Exact Failure Shapes and Mechanisms

### 4.1 Why Selective H(p1) Cut Only 1.93% Energy: Re-Prefill Double Payment

Decomposing Arm 3 into its `21` skipped prompts (`30.0%`) and `49` escalated prompts (`70.0%`) isolates the exact energy leak:

| Slice | Skipped `n` | Gross Energy Saved vs Uniform (J) | Escalated `n` | Prompt Toks (Esc.) | Gen Toks (Esc.) | Re-Prefill Overhead vs Uniform (J) | Net Slice Energy Delta vs Uniform (J) |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPQA Diamond | `1` | `203.6` | `19` | `4,191` | `323` | `+3,331.5` (`+35.0%`) | `+3,127.8` (`+31.1%`) |
| MATH-500 | `1` | `1,300.2` | `9` | `908` | `1,896` | `+1,012.0` (`+3.7%`) | `-288.2` (`-0.9%`) |
| BBH Logic | `7` | `599.6` | `9` | `1,000` | `60` | `+1,268.4` (`+49.3%`) | `+668.8` (`+15.0%`) |
| HumanEval+ | `3` | `2,294.4` | `9` | `1,477` | `1,120` | `+1,640.6` (`+9.6%`) | `-653.8` (`-2.8%`) |
| IFEval | `9` | `4,812.6` | `3` | `217` | `196` | `+334.1` (`+10.6%`) | `-4,478.5` (`-28.5%`) |
| **Total (`n=70`)** | **`21`** | **`9,210.4`** | **`49`** | **`7,793`** | **`3,595`** | **`+7,586.6`** | **`-1,623.8` (`-1.93%`)** |

Two forces combined to break Q2:

1. **Throwaway `T = 1` prefill probe tax (`+7,586.6 J`, eating `82.4%` of gross skip savings):** Computing `H(p1)` requires running a full `40`-layer `T = 1` prefill through the prompt. Because reusing that `T = 1` cache in `T = 3` decode causes the Arm 2 collapse, every escalated prompt must discard the probe cache and execute a full `72`-layer `T = 3` prefill (`40 + 72 = 112` layer evaluations per prompt token). On prefill-heavy slices (GPQA `13.0:1` prompt-to-gen ratio, BBH `16.7:1`), Arm 3 spent `35.0%-49.3%` more energy on escalated items than Uniform `T = 3`, raising suite-wide layer evaluations from `1,084,248` to `1,277,528` (`+17.8%`).
2. **Calibration-to-eval entropy shift on HumanEval+ and one low-entropy math blind spot:** On `n = 20` calibration, three of four HumanEval+ prompts opened with deterministic syntax (`H(p1) <= 0.0081`), giving `tau_H = 0.1531 nats` (`cal_reasoning_tpr = 0.750`, `cal_code_ifeval_fpr = 0.125`, `Youden J = 0.625`). On held-out evaluation, IFEval remained well separated (`3/12 = 25.0%` triggered, median `0.0329 nats`, `-28.5%` net Joules with `7/12` unchanged accuracy), whereas HumanEval+ escalated `9/12` (`75.0%`, median `0.2540 nats`) because open Python continuations exhibit legitimate first-token branching entropy. Meanwhile `math500_147` opened with confident boilerplate (`H(p1) = 0.0112 nats`), bypassed escalation, and lost Uniform's solve (`boxed=8` vs `boxed=16`), dropping reasoning gain retention from `100.0%` to `66.56%`.

### 4.2 Why Prompt-Split T=3 Collapsed to 0/10 on MATH-500

In `prompt_split_t3`, the prompt runs `T_prompt = 1` (single pass through `L12..27` with zero `Loop4HCCrossPassMixer` residual mixing) and clones those `T = 1` KV and GatedDeltaNet linear-attention states into passes `p = 0, 1, 2` before running `T_gen = 3` decode. Every one of the `10` MATH-500 prompts hit the `256`-token generation cap (`2,560` tokens vs `2,152` Uniform) and output corrupt arithmetic (`boxed=20` for `\sqrt{5}`, `boxed=13` for `2`, `boxed=9/125` for `\frac{243}{625}`, `boxed=1` for `1.25`, `boxed=5` for `-2`), losing all `4` Stock solves and gaining `0`. On IFEval, two Stock-solved prompts (`ifeval_08`, `ifeval_09`) failed one constraint each under Prompt-Split (`7/12 -> 5/12`). Consequently, Prompt-Split cannot serve as a drop-in cache-reuse shortcut after a `T = 1` entropy probe.

### 4.3 Q1 Energy Tax Under Hybrid Placement vs the 44.44% Break-Even Law

Uniform T=3 executes 72/40 = 1.80x layer evaluations per token, implying a 44.44% token reduction for flat per-prompt energy at uniform layer cost. Under Study 1339's hybrid 24-GPU plus 16-CPU-pinned placement, all 16 looped layers (`L12..27`) reside on GPU while 16 non-looped layers reside in host memory, compressing the measured energy ratio from 1.800x to 1.603x total net Joules (1.617x J/tok: 32.48 vs 20.09 Units of Lyra per token).

Even at that conservative 1.60x multiplier, token counts fell by at most 10.57% (GPQA) and 1.01% (MATH-500), and increased 33.80% on BBH Logic. Uniform T=3 therefore paid 1.60x-1.62x more Joules per solve on every flat-accuracy slice (BBH Logic, HumanEval+, IFEval), while accuracy gains on GPQA (+5.0 pp, 2/20 to 3/20) and MATH-500 (+20.0 pp, 4/10 to 6/10) held those two slices near parity (0.994x and 1.090x J/solve).

## 5. Limitations, Confounds, and Post-Run Visual Correction

1. **Strict decode-length caps created base truncation ceilings:** Pre-registered decode limits (`24` GPQA, `256` MATH-500, `16` BBH, `128` HumanEval+, `96` IFEval) caused `finish_reason = length` on `11/12` HumanEval+ prompts across all four arms (producing truncated `SyntaxError` completions and pinning HumanEval+ to `1/12 = 8.33%` across all arms, which prevented observing any code regression between Stock and Uniform) and on `16/20` Stock / `14/20` Uniform GPQA prompts. Larger token budgets (`512-2048`) would raise absolute Stock accuracy on HumanEval+ and GPQA and test whether long-horizon code regression emerges under Uniform `T = 3`.
2. **Thinking-delimiter accounting (`total_think_tokens = 0`):** `run_loop4hc_v100_1339.py` decoded completions with `skip_special_tokens=True` before calling `strip_think_block`, stripping special thinking tags and reporting `think_tokens = 0` even when `enable_thinking = True`. Total `gen_tokens` (`2,174` Stock vs `2,152` Uniform on MATH-500, `1.01%` delta) captures the complete generated rollout accurately and is the metric used by Q1.
3. **Single-V100 hybrid placement and PyTorch reference kernels:** Running `24` GPU + `16` CPU-pinned FP8 expert layers with PyTorch reference `causal_conv1d` and `gated_delta_rule` implementations increases absolute `J/tok` (`10.17 J/tok` Stock vs `0.5063 J/tok` dense 326M Lyra candle) and makes the `T=3/T=1` ratio (`1.603x`) slightly lower than an all-GPU `1.80x` ratio. An all-GPU deployment would increase Uniform's energy tax further (moving Q1 closer to `1.25x`) while preserving the `40 + 72` re-prefill penalty of Arm 3.
4. **Post-run visual-honesty fix (`plot_1339_fixed.py`):** All `9/9` pre-execution files listed in `PRE_EXECUTION_CODE_SHA256.txt` (including sealed `plot_1339.py`) remain byte-identical. Visual inspection of the initial render showed that Arm 2's unexpected `0/10` MATH-500 collapse (`net_j_per_solve = null`) triggered `plot_1339.py`'s `1.00x` fallback bar and placed three Panel B text labels across the `1.25x` reference line. `plot_1339_fixed.py` (covered by zero-mock `test_plot_1339_fixed.py`) re-renders `fig_loop4hc_nvml_selective_gate_1339.png` directly from untouched `results_1339.json` with an explicit `0/10 (inf)` annotation, `0` geometry/text-data/reference-line collisions, `0` PNG metadata chunks, `300.0 DPI`, and byte-exact deterministic regeneration.

## 6. Reproducibility and Verification Artifacts

- **Frozen pre-execution artifacts:** `PRE_REGISTERED_1339.md` (`PRE_REGISTERED_1339.md.sha256`), `LOCK_TIME_1339.txt` (`2026-12-05T22:58:23Z`), `PRE_EXECUTION_CODE_SHA256.txt` (`9/9 OK`).
- **Raw data and verification logs:** `results_1339.json` (strict RFC 8259, SHA-256 `67c4f1fbb39d11b202a29048eaf7874070370a86af167666241c13a9edce89e2`), `figure_verification_1339.log`, `deslop_lint_1339.log`, `hygiene_1339.json`, `SHA256SUMS.txt`.
- **Zero-mock strict test suite:** `test_all_1339.py` executes `test_1339.py`, `test_plot_1339.py`, `test_plot_1339_fixed.py`, and edge tests (`12/12` OK, `96.94%` combined strict zero-pragma coverage, `95.32%-100.0%` per module across all `7` source files).
- **Figure regeneration command:** `python3 -B plot_1339_fixed.py --input results_1339.json --output fig_loop4hc_nvml_selective_gate_1339.png --verify-log figure_verification_1339.log`.
- **Conclusion for next engineering step:** Any selective looping controller for Loop4-HC must decide looping depth *before* prefill (or train pass-`0` to be state-compatible with `T_prompt = 1` via dedicated prompt-split fine-tuning) so escalated turns do not pay a throwaway `T = 1` prefill probe and non-escalated turns remain at `T = 1`.
