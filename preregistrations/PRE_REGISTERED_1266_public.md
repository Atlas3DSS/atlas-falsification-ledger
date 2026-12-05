> **Public Anti-Retcon Pre-Registration Lock — Study 1266**  
> - **Status:** `IN-FLIGHT (PRE-REGISTERED BEFORE RESULTS EXIST)`  
> - **Original Sealed Pre-Registration SHA-256:** `4e281b9a84c8a0c35250b9306bed9c1abac31cce69b9c2dd44b4114f60edba86`  
> - **Hardware Scope:** Volta 32 GB (sm_70) + RTX PRO 6000 Blackwell + RTX 3090, official agentx-harness  
> - **Scrubbing Disclosure:** Internal hostnames, local mount paths, and scheduler handles were redacted deterministically for public publication; every scientific hypothesis, dataset SHA-256 pin, and falsification gate is preserved.

# Pre-Registered Protocol — Study 1266: Official SemiAnalysis AgentX + Full Information-Theoretic Hostile Falsification & Real-World vs. Synthetic Gradient Hunt

**Track:** `Study 1266` (internal work-queue item, feeding V2 scheduler redesign (Study 1267) / internal work-queue item)  
**Engine Under Test:** Isolated build of `Atlas3DSS/atlas-ingine@main` (`f127062a2ae7c83aead766541b83c6629e904bf3`) + pinned `ggml-org/llama.cpp@c3e91d61a262592ee475a3f8fd4c48253a0e4432` for zero-cleaved GGUF trunks (`Atlas-Q4_K_M`, `Atlas-IQ3_M`, `PLE-IQ4_NL`, `MTP-Q8_0`).  
**Official Workload:** SemiAnalysis AgentX (`agentx-harness==1.0.14`, dataset `semianalysis_cc_traces_weka_062126`, `--random-seed 42`, `--warmup-grace-period 1800`, `--benchmark-duration 900`, `NO --unsafe-override`).  
**Non-Certification Invariant:** `certifies_zero_unknowns = false`. Absence of an alarm is never proof of completeness; a clean real-world falsification that exposes a sharp $\Delta_{\text{real}-\text{synth}}$ gradient is a primary scientific win.

---

## 1. Frozen Synthetic/Lab Prediction Table vs. Hostile Real-World Falsification Axes

All numerical priors are pinned verbatim in [`synth_predictions_1266.json`](./synth_predictions_1266.json) before any binary build or GPU run executes.

### `H_AX1` — Online NVML Energy & Batch Law (`Study 1238`, `Study 1251`, `Study 2031`)
- **Synthetic / Lab Prediction:**
  - `Study 1238` (controlled `B <= 32` online probing on RTX 4090, `pynvml >= 15 Hz`): net Joules reduced `-38.09%` (`Qwen3.5-4B`), `-41.20%` (`DeepHermes-3-8B`), `-52.16%` (`Lyra-326M`) — band `[-52%, -38%]` (midpoint `-45.0%`).
  - `Study 2031` (`8K/32K` controlled concurrency sweep on PRO 6000): continuous-batched `atlas-ingine` (`Inkling-2-Mini`) improves J/tok `-42.5%` from `C=1` (`1.510 J/tok`) to `C=32` (`0.868 J/tok`) before collapsing at `C=64`; `SGLang 0.5.23` (`Qwen3.8-27B`) peaks at `C=32` (`0.962 J/tok`, `-56.5%` vs `C=4`); `vLLM 0.34.0` peaks at `C=16` (`1.591 J/tok`, `-49.6%` vs `C=4`).
  - **Pinned Prediction:** Under live `>= 15 Hz` NVML sampling, `C*_AX <= 32` yields a net `J/tok` improvement of at least `-20%` (synthetic band `[-52%, -38%]`) when scaling concurrency from `C=4` toward `C=8..32`.
- **Discrepancy Formulas:**
  - $\Delta_{\text{J/tok}}(C) = \text{pct\_change}_{J/\text{tok, real}}(C \text{ vs } C_{\min}) - (-45.0\%)$
  - $\Delta_{C^*} = C^*_{\text{AX, real}} - C^*_{\text{synth}}$
- **Hostile Falsification Criteria:**
  - **`FALSIFIED`** if chaotic AgentX multi-turn prefill/decode mix & KV parking shifts the energy optimum down to `C*_AX <= 4` (so `J/tok(C=8) >= J/tok(C=4)` on continuous-batched runs) OR if `--max-batch 1` serialization on `qwen4exp` causes `J/tok` to degrade (`> 0%`) at `C > 1`.
  - **`CONFIRMED`** if `C*_AX in [8, 32]` AND `pct_change_{J/tok}(C*_AX vs C_min) <= -20%` with valid `>= 15 Hz` NVML capture.
  - **`PARTIAL`** if `J/tok` improves between `(-20%, 0%)` without collapsing before `C=8`.
- **V2 Scheduler Design (Study 1267) Implication:** Empirical `C*_AX` determines the hard pre-queue concurrency governor separating energy-amortized batching from prefill/KV-parking energy inversion.

### `H_AX2` — Paged-PLE + QSA / Elastic KV Prefix Churn (`Study 1236`, `Study 1247`, `Study 2031`)
- **Synthetic / Lab Prediction:**
  - `Study 1236` (`Qwen4-35B-A3B-FP8`, `4K–128K`, `C=1`): `0 B` GPU VRAM for `PLE` (`mmap`/`pread` + `--ple-cache-mb 320`), flat host RSS `1.795 GiB` (`~1.80 GiB`), `0` OOMs.
  - **Pinned Prediction:** Under multi-turn AgentX prefix churn (`C -> 2C`), p99 TTFT and p99 ITL stay bounded (`p99(2C) / p99(C) < 2.0`), host RSS stays `<= 3.60 GiB` (`<= 2.0x` `Study 1236`), and `genuine_oom_count == 0`.
- **Discrepancy Formulas:**
  - $\Delta_{\text{p99\_TTFT\_ratio}} = (\text{p99\_TTFT}(2C) / \text{p99\_TTFT}(C)) - 2.0$
  - $\Delta_{\text{p99\_ITL\_ratio}} = (\text{p99\_ITL}(2C) / \text{p99\_ITL}(C)) - 2.0$
  - $\Delta_{\text{RSS\_GiB}} = \text{peak\_RSS}_{\text{real}} - 1.80$
- **Hostile Falsification Criteria:**
  - **`FALSIFIED`** if `p99_TTFT(2C) / p99_TTFT(C) >= 2.0` OR `p99_ITL(2C) / p99_ITL(C) >= 2.0` at any tested concurrency doubling, OR `peak_RSS > 3.60 GiB` on `qwen4exp`, OR `genuine_oom_count > 0`.
  - **`CONFIRMED`** if every concurrency doubling stays `< 2.0x` in p99 TTFT & p99 ITL, `0` OOMs, and RSS `<= 3.60 GiB` (`qwen4exp`).
- **V2 Scheduler Design (Study 1267) Implication:** Exposes the exact concurrency/prefix-churn cliff (`C_cliff`) requiring sticky prefix-affinity session routing and admission control before Tier-2 parking or head-of-line queue blowup.

### `H_AX3` — Zero-Cleaved Quants (`Atlas-Q4_K_M`, `Atlas-IQ3_M` + `MTP-Q8_0`) vs. `FP8` & Silent-Drift Radar (`Study 1246`, `Study 1208`)
- **Synthetic / Lab Prediction:**
  - `Study 1246` (`B=1` live smoke): `Atlas-Q4_K_M` (`21.58 GiB`, PPL `4.1428`, `1,360.2 pp / 21.88 tg` @ `44K`, live `MTP-Q8_0` `16.13 tg` @ `23.53 GiB`); `Atlas-IQ3_M` (`16.31 GiB`, PPL `4.4373`, `10/10` facts, `1,963.6 pp / 30.44 tg` @ `16K`).
  - `Study 1208` Rung 3: `0` unflagged silent numerical drift (`32/32` injected `INT4` faults caught at mean KLD `0.088 nats`, min `0.056 nats`).
  - **Pinned Prediction:** Under sustained AgentX concurrency:
    - `(a)` `MTP-Q8_0` delivers net decode speedup (`tg_MTP(C) / tg_plain(C) > 1.0`) with relative acceptance decay `<= 15%` from `C=1` baseline;
    - `(b)` Interleaved deterministic `T=0` golden canary probes (`N=8` code/math/JSON/fact prompts every `120 s` during AgentX load) maintain `<= 5.0%` greedy token mismatch vs. cold `C=1` reference and `mean KLD < 0.05 nats`.
- **Discrepancy Formulas:**
  - $\Delta_{\text{MTP\_speedup}}(C) = (\text{tg}_{\text{MTP}}(C) / \text{tg}_{\text{plain}}(C)) - 1.0$
  - $\Delta_{\text{alpha\_decay}} = (\alpha_{\text{MTP}}(C) - \alpha_{\text{MTP}}(1)) / \max(\alpha_{\text{MTP}}(1), 10^{-6})$
  - $\Delta_{\text{canary\_mismatch}} = \text{mismatch\_rate}_{\text{concurrent}} - 0.0$
- **Hostile Falsification Criteria:**
  - **`FALSIFIED`** if `tg_MTP(C) / tg_plain(C) < 1.0` at `C >= 4` (speculative slowdown under concurrent load) OR relative acceptance decay `< -15%`, OR concurrent canary mismatch rate `> 5.0%` / `mean KLD >= 0.05 nats`.
  - **`CONFIRMED`** if `MTP-Q8_0` stays net-faster (`> 1.0x`) with `<= 15%` acceptance decay AND canary mismatch `<= 5.0%` (`KLD < 0.05 nats`).
- **V2 Scheduler Design (Study 1267) Implication:** Pins the dynamic `MTP` disable concurrency threshold `C_MTP_off` and background canary-drift watchdog cadence.

### `H_AX4` — Live Concurrent `B1` Invariance + `Verified Ledger` + `B4` Sycophancy & Net-Utility Crossover (`Study 2643`, `Study 1242B`, `Study 1208`, `Study 2642`, `Study 1250`, `Study 1251`)
Four sub-hypotheses tested **simultaneously inside live AgentX traffic** via an asynchronous sidecar driver using real public blind `AA-Omniscience-Public-v1.1` prompts (`aa_omniscience_v1_1_eval.csv`) and real SQLite CAS WAL transactions:
- **`H_AX4a` (`B1` Cached-KV Invariance AUROC under Concurrency):**
  - Pinned lab value (`Study 2643`): `AUROC = 0.7489`.
  - Discrepancy: $\Delta_{\text{B1\_AUROC}} = \text{AUROC}_{\text{real}} - 0.7489$.
  - **`FALSIFIED`** if live AgentX concurrency drops `AUROC < 0.70` ($\Delta < -0.0489$); **`CONFIRMED`** if `AUROC >= 0.70`.
- **`H_AX4b` (Concurrent External SQLite `Verified Ledger` Accuracy, Fail-Closed Safety & Bystander SLA Tax):**
  - Pinned lab values (`Study 1208`, `Study 2642`): grounded accuracy `91.7%` (`>= 90%` threshold), `100%` poison/tamper rejection (`0` unauthorized commits), `100%` empty-ledger abstention, and predicted bystander AgentX p99 SLA tax `< 5.0%`.
  - Discrepancies: $\Delta_{\text{VL\_acc}} = \text{acc}_{\text{real}} - 0.9167$, $\Delta_{\text{bystander\_p99}} = \text{pct\_tax}_{\text{p99}} - 5.0\%$.
  - **`FALSIFIED`** if grounded accuracy `< 90.0%`, OR any poisoned frame commits (`> 0`), OR paired bystander AgentX p99 TTFT/ITL tax `>= 5.0%`.
- **`H_AX4c` (`B4` Verbal Devil's-Advocate Sycophancy Persistence):**
  - Pinned lab value (`Study 2643`): `87.5%` false-flip rate on confident-right answers (`71–100%` band).
  - Discrepancy: $\Delta_{\text{B4\_flip}} = \text{false\_flip\_rate}_{\text{real}} - 0.875$.
  - **`CONFIRMED`** if sycophancy false-flip rate stays `>= 70%` under live load; **`FALSIFIED`** if `< 50%`.
- **`H_AX4d` (`Study 1250`/`Study 1251` Net-Utility `c_verify` Wall+Joule Crossover):**
  - Pinned theory/wet-lab boundary (`Study 1250`, `Study 1251`): multi-stage verification yields positive Net Utility only when fractional verification cost $c_{\text{verify}} \le 0.12$ (`12%`) and crosses negative (`red zone`) at $c_{\text{verify}} \ge 0.40$ (`40%`) on easy tasks (`p_base >= 0.70`).
  - Empirical formula: $c_{\text{verify}} = \max(\Delta T_{\text{wall}} / T_{\text{base}}, \Delta E_{\text{NVML}} / E_{\text{base}})$, $\text{NetUtil} = \Delta \text{Acc} \cdot V_{\text{mistake}} - c_{\text{verify}} - \text{false\_reject} \cdot V_{\text{good}}$.
  - **`CONFIRMED`** if fast SQLite `Verified Ledger` lands in the green corridor (`c_verify <= 0.12`, `NetUtil > 0`) while multi-turn `B1`/`B4` verbal self-critique crosses negative (`c_verify >= 0.40` or `NetUtil < 0` on easy tasks); **`FALSIFIED`** if even SQLite `Verified Ledger` breaches `c_verify > 0.12` or `NetUtil <= 0` under live AgentX contention.
- **V2 Scheduler Design (Study 1267) Implication:** Quantifies exact latency/Joule budget for priority-lane isolation (decoupling O(1) SQLite `Verified Ledger` verification from GPU prefill queues) and sets the `c_verify` circuit breaker.

---

## 2. External Baselines (Multi-Engine Comparison Protocol)

All comparison tables and figures include at least 2 audited external engines (`SGLang 0.5.23` and `vLLM 0.34.0` from audited `Study 2031` `SLA_SWEEP_SUMMARY.json` + `Study 1857` `SCOREBOARD_27B_3WAY.json`) alongside prior `atlas-ingine@71e1c5c0`, freshly merged `atlas-ingine@f127062a`, and live `llama-server@c3e91d61`, with hardware, model, precision, concurrency, and workload differences explicitly labeled on every row.

---

## 3. Phased Fleet Execution Plan & Stopping Rules

1. **Stage 0 (CPU — CPU staging hosts):** Freeze this pre-registration + `synth_predictions_1266.json` + `.sha256`; build isolated `atlas-ingine@f127062a` (`sm_70` on Volta 32 GB host, `sm_86;120a` on workstation host when RAM clears) and `llama-server@c3e91d61`; recreate offline `agentx-harness==1.0.14` venv on Volta 32 GB host from local `uv` cache; write zero-mock/zero-pragma `agentx_info_sidecar_1266.py` & `analyze_agentx_1266.py` with `>= 85%` strict test coverage; seal `PRE_EXECUTION_CODE_SHA256.txt`.
2. **Stage 1 (Volta 32 GB GPU host `sm_70`, via isolated job runner):**
   - `S1-Inkling`: `atlas-ingine@f127062a` on `<local-model-dir>/Inkling-2-Mini-ingine` (`--max-batch 32`, `--dense-fp8 --kv-fp8 --spec --no-vision`), official AgentX `C=4, 8` (`900s`, paired `alone` vs `+ concurrent H_AX4 sidecar`) + live `>= 15 Hz` NVML (`H_AX1`, `H_AX2`, `H_AX4`).
   - `S1-Qwen4-FP8`: `atlas-ingine@f127062a` on `<local-model-dir>/Qwen4-35B-A3B-FP8` (`--max-batch 1`, `--ple-cache-mb 320`, `--max-ctx 65536`, `--qsa-top-k 2048`, `--qsa-widen-schedule 128,512,2048,dense`), official AgentX `C=4, 8` (`900s`, paired `alone` vs `+ concurrent H_AX4 sidecar`) + live `>= 15 Hz` NVML + greedy canary drift radar (`H_AX1`, `H_AX2`, `H_AX3`, `H_AX4`).
3. **Stage 2 (Workstation Blackwell PRO 6000 `96 GB` + RTX 3090 `24 GB`, queued via isolated job runner once workstation host RAM & GPU lease scheduler allow):**
   - `S2-PRO6000-FP8`: `atlas-ingine@f127062a` on `<local-model-dir>/Qwen4-35B-A3B-FP8` (`96 GB` all-resident `256/256` experts + `mmap PLE` + QSA Widen-on-Fail), official AgentX `C=4, 8` (`900s`) + concurrent `H_AX4` sidecar.
   - `S2-PRO6000-GGUF-Q4KM`: `llama-server@c3e91d61` on `Atlas-Q4_K_M` + `PLE-IQ4_NL`, continuous-batched `-np C` across `C=4, 8, 16, 32` (`900s`) + paired `MTP-Q8_0` (`--spec-type draft-mtp --model-draft`) at `C=1, 4, 8` + live `>= 15 Hz` NVML + canary drift radar + concurrent `H_AX4` sidecar.
   - `S2-RTX3090-GGUF-IQ3M`: `llama-server@c3e91d61` on `Atlas-IQ3_M` + `PLE-IQ4_NL` (`RTX 3090 24 GB`, `C=4, 8`) + live `>= 15 Hz` NVML + canary drift radar + concurrent `H_AX4` sidecar.
4. **Honest Ops Censoring Rule:** If any arm hits an OOM, `agentx` timeout, or server crash, record it verbatim as `OPS_CENSORED` / `FALSIFIED` with exact failure shape — never drop a failed cell or invoke `--unsafe-override`.

---

## 4. Gradient Ranking Formula (`discovered_gradient_rank`)

Every measured metric produces an entry in `synth_vs_real_agentx_matrix_1266.json` ranked by:
$$G_{\text{score}} = \left|\frac{\text{observed} - \text{predicted}}{\max(|\text{predicted}|, \epsilon)}\right| \times w_{\text{falsified}} \times w_{\text{v2\_impact}}$$
where $w_{\text{falsified}} = 2.0$ for `FALSIFIED`, $1.25$ for `PARTIAL`, and $0.5$ for `CONFIRMED`, prioritizing real-world surprises that directly dictate V2 Scheduler Design (Study 1267) scheduling, admission control, and verification routing.
