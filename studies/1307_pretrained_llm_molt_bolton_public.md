# Pretrained Qwen3.5-0.8B Frozen-Trunk Molt and Bolt-On Specialists: Five Hostile Kill-Switches

Across three independent seeds (`130701`, `130702`, `130703`; `384` pooled held-out multi-domain evaluations and `96` shifted-schema evaluations per arm) on a single RTX 4090 (`sm_89`, `24 GiB` VRAM) with real `20 Hz` NVML power integration, freezing a pretrained `Qwen3.5-0.8B` language trunk (`752,393,024` parameters) and sequentially bolting `K = 4` orthogonal rank-16 LoRA specialists (`10,223,616` parameters per module, `1.36%` of trunk) routed by a frozen-trunk Layer-4 MLP survives three kill-switches (`H_MOLT_TAX`, `H_MOLT_CLEAVE`, `H_MOLT_RATIO`), lands `PARTIAL` (`2/3` legs) on live hot-swap (`H_MOLT_HOTSWAP`), and is **FALSIFIED** on `H_MOLT_TRIVIAL` against a matched single shared un-routed LoRA.

Modular `K = 4` specialists outperform matched full-parameter FP32-master monolithic fine-tuning by +27.86 pp (72.14% vs 44.27%, 277/384 vs 170/384, exact McNemar 112 vs 5, p = 2.11e-27) while using 0.655x the total NVML energy (36,784.9 J vs 56,143.4 J). They reach near-exact parameter orthogonality ($K_{\text{eff}}^{\text{PR}}(\Delta W) = 4.000$, functional $K_{\text{eff}}^{\text{PR}}(\Delta h) = 2.423$) with 0.00 pp forgetting on D1..D3 after bolting D4, incur 1.32% routing latency overhead at 100.0% router accuracy, and cut hot-swap update energy to 22.78% (12,351.3 J vs 54,208.2 J) with 0.00 pp bleed on untouched domains and bit-identical trunk/untouched-adapter/router SHA-256 digests.

Two real empirical limits broke the stronger claims. First, a single un-routed `r = 16` LoRA trained on pooled data matched `K = 4` modular specialists within noise (70.83% vs 72.14%, gap +1.30 pp, p = 0.533 pre-shift; 52.60% vs 50.52%, -2.08 pp, p = 0.134 after continual update on D2'), falsifying `H_MOLT_TRIVIAL`. Second, the breaking Schema v2 shift (`D2_prime`), which required single-pass zero-scratchpad tax rounding plus a coupled modulo-97 checksum, scored 0/96 (0.0%) across every trained arm (modular hot-swap, monolithic retrain, and shared LoRA alike), leaving `H_MOLT_HOTSWAP` recovery unverified at 0.0%.

`certifies_zero_unknowns = false`. Prior: `ASSUME FALSE`. Every number below is extracted strictly from the sealed artifact `results_1307.json` produced by unmodified pre-registered code (`9/9` `PRE_EXECUTION_CODE_SHA256.txt` matches; zero weight mutations on `Qwen3.5-0.8B` verified pre- and post-run via safetensors SHA-256 `04b1c301231dd422b8860db31311ab2721511346a32cb1e079c4c4e5f1fe4696`).

![Pretrained Qwen3.5-0.8B Frozen-Trunk Molt and Bolt-On Specialists: Five Hostile Kill-Switches](../figures/fig_pretrained_llm_molt_bolton_1307.png)

## 1. Pre-Registered Kill-Switch Summary

| Kill-Switch | Pre-Registered Gate (3-Seed Mean) | Measured Outcome (`n = 3` Seeds, `384` Pooled Eval Items) | Verdict |
|---|---|---|---|
| `H_MOLT_TAX` | Accuracy gap `(Mono - Mod) <= 3.0 pp` AND total NVML energy ratio `Mod / Mono <= 1.35x` | Accuracy gap `-27.86 pp` (`72.14%` vs `44.27%`, 95% CI `[-37.82, -17.91]`, McNemar `p = 2.11e-27`); Energy ratio `0.655x` (`36,784.9 J` vs `56,143.4 J`, CI `[0.634x, 0.676x]`) | **CONFIRMED** (`2/2`) |
| `H_MOLT_CLEAVE` | Exact $\Delta W$ $K_{\text{eff}}^{\text{PR}} \ge 2.2$ across `K = 4` AND `D1..D3` forgetting after bolting `D4 <= 1.5 pp` | $K_{\text{eff}}^{\text{PR}}(\Delta W) = 4.000$ (`3.999986`, $\mu_{\max} = 0.00141$, Welch `0.00109`); functional $K_{\text{eff}}^{\text{PR}}(\Delta h) = 2.423$; forgetting `0.00 pp` (`0.00 ± 0.00 pp`, router `100.0%`) | **CONFIRMED** (`2/2`) |
| `H_MOLT_TRIVIAL` | Beat Zero-Shot by `>= +5.0 pp` (pre & post) AND beat Single Shared LoRA by `>= +5.0 pp` (pre-shift pooled AND post-shift continual) | vs Zero-Shot: `+68.49 pp` pre (`p = 3.02e-76`), `+49.74 pp` post (PASS); vs Shared LoRA: `+1.30 pp` pre (`72.14%` vs `70.83%`, `p = 0.533`, FAIL) and `-2.08 pp` post (`50.52%` vs `52.60%`, `p = 0.134`, FAIL) | **FALSIFIED** (`1/3`) |
| `H_MOLT_RATIO` | Adapter/trunk `<= 25.0%` per module, routing latency overhead `<= 20.0%`, verified NVML `>= 15.0 Hz` across `K = 1..4` | Per-module ratio `1.36%` total (`2.05%` non-embed); routing overhead `1.32%` (`45.9 ms` route vs `3,470.1 ms` decode); NVML min effective rate `16.65 Hz` (`17.07–18.34 Hz` per K) | **CONFIRMED** (`3/3`) |
| `H_MOLT_HOTSWAP` | Zero-touch `D2 -> D2'` molt: recovery `>= 95%` of monolithic retrain, max untouched bleed `<= 0.5 pp` + hash proof, energy `< 50.0%` of monolithic retrain | Recovery `0.0%` (`0/96` modular vs `0/96` monolithic retrain — shared 0.8B zero-scratchpad arithmetic wall, FAIL); max bleed `0.00 pp` + `3/3` SHA-256 proofs (PASS); energy `22.78%` (`12,351.3 J` vs `54,208.2 J`, wall-time `22.38%`, PASS) | **PARTIAL** (`2/3`) |

## 2. Experimental Setup and Matched Controls

- **Pretrained Trunk:** `Qwen3.5-0.8B` (`Qwen3_5ForCausalLM`, 24 layers: 18 GatedDeltaNet linear-attention layers + 6 full-attention layers, `hidden_size = 1024`, `intermediate_size = 3584`, `vocab_size = 248320`, tied embeddings, `752,393,024` total LM parameters, `498,113,344` non-embedding parameters). Zero downloads occurred; pre- and post-run disk safetensors hashes matched identically.
- **Four Verifiable Domains + Breaking Shift (`D2_prime`):**
  1. `D1` (`py_exec`): Python bug-repair across 5 algorithmic bug classes graded by AST safety check + restricted sandbox `exec()` against 4 hidden unit tests.
  2. `D2` (`json_schema`): Corrupted raw record normalization to strict RFC-8259 JSON Schema v1 (`id`, `item`, `qty`, `unit_cents`, `total_cents = qty * unit_cents`, `date`, `status`).
  3. `D2_prime` (`json_schema_v2_shift`): Breaking Schema v2 migration (`schema_ver = 2`, `record_id`, `sku`, `epoch_ym`, `status_code`, tax-inclusive `net_cents = (qty * unit_cents * (100 + tax_pct) + 50) // 100`, `checksum = (record_id * 31 + net_cents) % 97`). Verified `0/32` `D2` gold targets pass the `D2_prime` verifier.
  4. `D3` (`sym_logic`): Exact modular linear congruences, reduced rational fractions, 4-variable Boolean CNF with disjoint train/test variable symbols (`p,q,r,s` vs `u,v,w,z`), and 3-step linear recurrences, graded by independent re-derivation of `ANSWER` and `WITNESS`.
  5. `D4` (`sql_extract`): Two-table relational SQLite `SELECT` synthesis graded by exact result-set equality against gold SQL across two independent seeded in-memory SQLite databases per task with disjoint train/test schemas.
- **Matched Compute and Anti-Leakage:** Every seed generated 96 train and 32 strictly disjoint held-out test items per domain (zero prompt overlap across all 5 domains; zero target overlap across all generative domains; unified neutral prompt frame with zero domain tags). All trained arms executed 3 epochs at effective batch size 8 (`micro_batch = 2, grad_accum = 4`, `max_seq_len = 256`, zero truncation against real tokenizer max 238 tokens): 36 optimizer steps per specialist and 144 pooled steps for Shared LoRA, Full Monolithic Fine-Tune, and Full Monolithic Retrain (exact 1,152 example-passes).
- **Adapter and Monolithic Optimization:** Modular specialists used rank 16, `alpha = 32`, `lr = 3e-4`, and cosine-squared Frobenius orthogonality penalty `lambda_orth = 0.5` across all 150 MLP, GDN, and attention linear projections. Full Monolithic Fine-Tune unfroze all 752,393,024 parameters with FP32 master weights, BF16 autocast, gradient checkpointing, and `lr = 3e-5`. Evaluation used deterministic greedy decoding (`do_sample = False`, `max_new_tokens = 80`); total wall time across all 3 seeds was 12,614.8 s (210m 21s).

## 3. Multi-Domain Accuracy: `H_MOLT_TAX` (CONFIRMED) and `H_MOLT_TRIVIAL` (FALSIFIED)

### 3.1 Pre-Shift Multi-Domain Pass Rates (`D1..D4`, 3 Seeds, `n = 96` Items/Domain, `384` Pooled)

| Arm | `D1: Py-Exec` (%) | `D2: JSON-v1` (%) | `D3: Sym-Logic` (%) | `D4: SQL-Exec` (%) | Macro Mean ± SD (%) | Pooled `k / 384` (Wilson 95% CI) | Total NVML Energy (J) |
|---|---:|---:|---:|---:|---:|---|---:|
| Zero-Shot Frozen Trunk | `3.12 ± 3.12` | `11.46 ± 9.02` | `0.00 ± 0.00` | `0.00 ± 0.00` | `3.65 ± 2.39` | `14 / 384` (`[2.18%, 6.03%]`) | `2,345.7 ± 13.8` (eval only) |
| Full Monolithic Fine-Tune | `100.00 ± 0.00` | `12.50 ± 9.38` | `11.46 ± 3.61` | `53.12 ± 20.49` | `44.27 ± 7.22` | `170 / 384` (`[39.38%, 49.27%]`) | `56,143.4 ± 989.0` |
| Shared Un-Routed LoRA (Pooled) | `100.00 ± 0.00` | `78.12 ± 3.12` | `8.33 ± 7.86` | `96.88 ± 3.12` | `70.83 ± 1.97` | `272 / 384` (`[66.10%, 75.16%]`) | `37,404.3 ± 128.3` (train `35,888.8 J`) |
| Modular Bolt-On (`K = 4`, Routed) | `100.00 ± 0.00` | `86.46 ± 1.80` | `12.50 ± 9.38` | `89.58 ± 18.04` | `72.14 ± 5.08` | `277 / 384` (`[67.45%, 76.38%]`) | `36,784.9 ± 969.3` |

**Why `H_MOLT_TAX` passed decisively while `H_MOLT_TRIVIAL` failed:**
1. **Frozen trunk + LoRA eliminates monolithic multi-task instability (`H_MOLT_TAX` CONFIRMED):** Full-parameter FP32-master fine-tuning converged on `D1 Py-Exec` (`100.0%`) but stalled on `D2 JSON-v1` (`12.50%` vs `86.46%` modular) and `D4 SQL-Exec` (`53.12%` vs `89.58%` modular) under the matched 144-step multi-domain budget, trailing `Modular K = 4` by `27.86 pp` (`McNemar 112 vs 5`, `p = 2.11e-27`) while burning `1.53x` more NVML Joules (`56,143.4 J` vs `36,784.9 J`; `Mod/Mono = 0.655x`, well under `1.35x`).
2. **A single pooled `r = 16` LoRA matches `K = 4` specialists statically (`H_MOLT_TRIVIAL` FALSIFIED):** Although `Modular K = 4` beat Zero-Shot by +68.49 pp pre-shift (72.14% vs 3.65%, p = 3.02e-76) and +49.74 pp post-shift (50.52% vs 0.78%), its pre-shift margin over a single un-routed `r = 16` LoRA (10.22M active parameters across 150 projections) was only +1.30 pp (277/384 vs 272/384, 95% CI [-6.54, +9.15], McNemar 23 vs 18, p = 0.533), failing the >= +5.0 pp gate. Modular led on D2 JSON-v1 (+8.33 pp) and D3 Sym-Logic (+4.17 pp), tied on D1 Py-Exec (100.0%), and trailed on D4 SQL-Exec (-7.29 pp, driven by Seed 130702: 68.75% modular vs 96.88% shared LoRA).
3. **Continual update on `D2_prime` did not collapse the shared LoRA:** Fine-tuning the single shared LoRA for 36 steps on `D2_prime` without full replay retained 100.0% on D1, 100.0% on D4, and 10.42% on D3 (52.60% macro, 202/384), slightly above `modular_hotswap` (50.52%, 194/384; gap -2.08 pp, McNemar 7 vs 15, p = 0.134).
4. **Zero-scratchpad arithmetic ceiling on `D3 Sym-Logic`:** Both modular (12.50%) and baseline arms (8.33% to 11.46%) solved primarily the 4-variable Boolean CNF subset while failing multi-step modular division, rational GCD reduction, and 3-step recurrences emitted directly without intermediate chain-of-thought or external execution.

## 4. Subspace Cleavage, Parameter Ratio, and NVML Scaling (`H_MOLT_CLEAVE` & `H_MOLT_RATIO` CONFIRMED)

### 4.1 Cross-Adapter Orthogonality and Sequential Forgetting (`H_MOLT_CLEAVE`)

| Metric | Seed `130701` | Seed `130702` | Seed `130703` | 3-Seed Mean ± SD | Gate |
|---|---:|---:|---:|---:|---|
| $K_{\text{eff}}^{\text{PR}}(\Delta W)$ (exact 150-layer Gram) | `3.999985` | `3.999984` | `3.999988` | `3.999986 ± 0.000002` | `>= 2.2` (PASS) |
| $K_{\text{eff}}^{\text{Shannon}}(\Delta W)$ | `3.999993` | `3.999992` | `3.999994` | `3.999993 ± 0.000001` | — |
| $\mu_{\max}(\Delta W)$ / $\mu_{\text{Welch}}(\Delta W)$ | `0.00130 / 0.00111` | `0.00153 / 0.00117` | `0.00140 / 0.00099` | `0.00141 / 0.00109` | — |
| $K_{\text{eff}}^{\text{PR}}(\Delta W)$ post-hotswap | `3.999985` | `3.999987` | `3.999987` | `3.999986 ± 0.000001` | preserved |
| $K_{\text{eff}}^{\text{PR}}(\Delta h)$ (functional last-layer deltas) | `2.240` | `2.548` | `2.481` | `2.423 ± 0.162` | `>= 2.2` (PASS) |
| $\mu_{\max}(\Delta h)$ / $\mu_{\text{Welch}}(\Delta h)$ | `0.587 / 0.512` | `0.522 / 0.436` | `0.515 / 0.452` | `0.541 / 0.466` | — |
| `D1..D3` forgetting after bolting `D4` (pp) | `0.00` | `0.00` | `0.00` | `0.00 ± 0.00` | `<= 1.5 pp` (PASS) |

The cosine-squared Frobenius penalty (`lambda_orth = 0.5`) drove all six off-diagonal $\Delta W$ coherence entries below `0.0016` across all `150` linear projections ($K_{\text{eff}}^{\text{PR}}(\Delta W) = 4.000$). Crucially, functional hidden-state deltas $\Delta h^{(m)}(x)$ on unseen mixed-domain prompts retained lower effective dimensionality ($K_{\text{eff}}^{\text{PR}}(\Delta h) = 2.423$, $\mu_{\max} = 0.541$) because orthogonal weight perturbations still project partially onto shared high-variance directions of the frozen trunk residual stream. Even in functional activation space, $K_{\text{eff}}^{\text{PR}}(\Delta h)$ exceeded `2.2` in every seed (`2.240–2.548`). Expanding the frozen-trunk Layer-4 router from 3-way (`K = 3`) to 4-way (`K = 4`) achieved `100.0%` classification accuracy (`384/384`) and `0.00 pp` forgetting on `D1..D3`.

### 4.2 Parameter Budget, Routing Overhead, and `K = 1..4` NVML Energy Scaling (`H_MOLT_RATIO`)

| Stage (`K`) | Domain Added | Module Train Energy (J) | Cumulative Train Energy (J) | Routed Eval Energy (J) | NVML Effective Rate (Hz) |
|---|---|---:|---:|---:|---:|
| `K = 1` | `D1: py_exec` | `8,652.4 ± 353.9` | `8,652.4 ± 353.9` | `452.9 ± 13.8` | `17.07 ± 0.56` |
| `K = 2` | `D2: json_schema` | `10,257.9 ± 242.2` | `18,910.4 ± 565.9` | `889.0 ± 13.9` | `17.56 ± 0.05` |
| `K = 3` | `D3: sym_logic` | `7,053.4 ± 158.5` | `25,963.8 ± 723.5` | `1,040.7 ± 18.2` | `18.34 ± 0.19` |
| `K = 4` | `D4: sql_extract` | `9,321.4 ± 228.0` | `35,285.2 ± 947.8` | `1,499.7 ± 71.1` | `17.82 ± 0.36` |

- **Parameter Budget:** Each specialist adds `10,223,616` parameters across `150` linear layers (`1.359%` of the `752,393,024`-param total LM trunk, `2.052%` of the `498,113,344`-param non-embedding trunk; gate `<= 25.0%`). All four specialists plus the `133,764`-param Layer-4 router (`0.0178%`) total `5.453%` of trunk parameters.
- **Routing Latency Overhead:** Running only the first `4/24` frozen trunk layers via early-exit hook plus the 2-layer router averaged `45.86 ms` per prompt against `3,470.10 ms` greedy decode (`1.32% ± 0.03%` overhead, 95% CI `[1.25%, 1.39%]`, `1.30%` share of total inference latency; gate `<= 20.0%`).
- **NVML Telemetry Fidelity:** Every training phase across all 3 seeds recorded real hardware power at `16.65–18.60 Hz` (`min = 16.65 Hz >= 15.0 Hz` gate), with transient polling timeouts handled without terminating sampling threads.

## 5. Live Hot-Swap Molt Test (`D2 -> D2_prime`): `H_MOLT_HOTSWAP` (PARTIAL, `2/3` Legs)

| Post-Shift Arm (`D1, D2', D3, D4`) | `D1` Untouched (%) | `D2'` Shifted (%) | `D3` Untouched (%) | `D4` Untouched (%) | Post-Shift Macro (%) | Update Energy (J) | Update Wall Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pre-Molt Old Module 2 (Routed) | `100.00` | `0.00` | `12.50` | `89.58` | `50.52` | `0.0` | `0.0` |
| Full Monolithic Retrain (`4` domains) | `100.00 ± 0.00` | `0.00 ± 0.00` | `10.42 ± 6.51` | `36.46 ± 21.95` | `36.72 ± 5.47` | `54,208.2 ± 552.5` | `1,044.1 ± 10.5` |
| Shared LoRA Continual (`D2'` only) | `100.00 ± 0.00` | `0.00 ± 0.00` | `10.42 ± 9.55` | `100.00 ± 0.00` | `52.60 ± 2.39` | `9,700.6 ± 114.8` | `174.2 ± 0.6` |
| Modular Zero-Touch Hot-Swap (`M2 -> M2'`) | `100.00 ± 0.00` | `0.00 ± 0.00` | `12.50 ± 9.38` | `89.58 ± 18.04` | `50.52 ± 5.08` | `12,351.3 ± 387.1` | `233.6 ± 6.8` |

1. **Cryptographic Zero-Bleed Isolation (Leg 2 PASS):** Unbolting Slot 1 and training fresh Module `2'` on `D2_prime` produced **`0.00 pp` maximum bleed** and **`0.00 pp` mean bleed** across `{D1, D3, D4}` in all 3 seeds (`<= 0.5 pp` gate). SHA-256 tensor digests verified `3/3` seeds had bit-identical frozen trunk weights across all stages, bit-identical Slots `{0, 2, 3}`, bit-identical Layer-4 router weights, and strictly replaced Slot 1. Even without retraining the router, the unmodified Layer-4 router routed **`100.0%` (`96/96`)** of shifted `D2_prime` prompts directly to Slot 1.
2. **Energy and Wall-Time Savings (Leg 3 PASS):** Modular hot-swap training burned `12,351.3 ± 387.1 J` in `233.6 ± 6.8 s` vs `54,208.2 ± 552.5 J` in `1,044.1 ± 10.5 s` for full monolithic retrain — **`22.78%` of monolithic energy** (`77.22%` Joules saved, 95% CI `[21.32%, 24.24%]`, well under `< 50.0%`) and **`22.38%` of wall time** (`77.62%` faster), while beating monolithic retrain on post-shift 4-domain accuracy by `+13.80 pp` (`50.52%` vs `36.72%`, McNemar `58 vs 5`, `p = 1.66e-12`).
3. **Shared Zero-Scratchpad Arithmetic Wall on `D2_prime` (Leg 1 FAIL):** Both `modular_hotswap` and `monolithic_retrain` scored `0/96` (`0.0%`) on `D2_prime`. Because `D2_prime` required single-pass calculation of tax-inclusive rounding `(qty * unit_cents * (100 + tax_pct) + 50) // 100` coupled into a modulo-97 checksum `(record_id * 31 + net_cents) % 97` inside compact JSON without scratchpad tokens or tool execution, `Qwen3.5-0.8B` hit an architecture-independent arithmetic ceiling across every fine-tuning regime. Under the pre-registered evaluator, `0.0% / 0.0%` yields recovery ratio `0.0` (strictly `FAIL`), preventing a vacuous pass when the replacement task is beyond the base model's single-pass arithmetic capacity.

## 6. Engineering Takeaways and Limitations

1. **Frozen-trunk LoRA strictly dominates matched full fine-tuning at 0.8B scale on multi-domain structured tasks:** Freezing the `752.4M`-param pretrained trunk improved multi-domain accuracy by `+27.86 pp` (`p = 2.11e-27`) and cut NVML energy by `34.5%` (`0.655x`), avoiding the optimization drag that crushed full fine-tuning on JSON schema repair (`12.5%`) and SQL synthesis (`53.1%`).
2. **Do not claim an accuracy premium for modular routing over a single pooled LoRA without proving capacity saturation first:** At `K = 4` distinct grammars and `r = 16` (`10.22M` params), a single un-routed LoRA matched modular specialists statically (`70.83%` vs `72.14%`, `p = 0.533`) and resisted forgetting under a 36-step continual shift (`52.60%` vs `50.52%`). Modular bolt-on adapters earn their keep through **cryptographically provable zero-bleed isolation (`0.00 pp`)**, **independent module unbolting/compliance**, and **`77.2%` energy savings over full monolithic retrain** — not static 4-domain accuracy over pooled LoRA.
3. **Weight-space orthogonality does not imply full activation-space orthogonality:** Exact Frobenius $\Delta W$ regularization pushed $K_{\text{eff}}^{\text{PR}}(\Delta W)$ to `4.000` ($\mu_{\max} = 0.0014$), whereas induced hidden-state deltas compressed to $K_{\text{eff}}^{\text{PR}}(\Delta h) = 2.423$ ($\mu_{\max} = 0.541$). Future modular designs should track both $\Delta W$ and $\Delta h$ geometry.
4. **Zero-scratchpad multi-step arithmetic cannot be bolted into a 0.8B adapter without tool offloading:** Both `D3 Sym-Logic` (`12.5%`) and `D2_prime` (`0.0%` across all arms) demonstrate that multi-digit modular arithmetic (`% 97`) requires either an explicit chain-of-thought or a deterministic coprocessor/verifier call rather than single-pass weight adaptation. Re-testing `H_MOLT_HOTSWAP` Leg 1 on a learnable breaking schema shift (e.g., key/type/unit/format restructuring without zero-scratchpad mod-97 arithmetic) remains open follow-up work.
5. **Verification & Scope (`certifies_zero_unknowns = false`):** All six core and plotting modules passed fresh-subprocess strict zero-pragma line coverage (`tasks_1307.py` `98.3%`, `nvml_telemetry_1307.py` `98.0%`, `molt_model_1307.py` `99.0%`, `analysis_1307.py` `100.0%`, `run_molt_4090_1307.py` `95.9%`, `plot_molt_1307.py` `100.0%`; zero mocks, zero coverage pragmas). `fig_pretrained_llm_molt_bolton_1307.png` was rendered from unmodified pre-registered `plot_molt_1307.py` (`300 DPI`, `0` tick overlaps, `0` clipped texts, `0` PNG metadata chunks, byte-exact deterministic regeneration, mutated-JSON reactive). Findings are scoped strictly to `Qwen3.5-0.8B`, `r = 16`, `3` epochs, and the five deterministic tasks in `tasks_1307.py`.
