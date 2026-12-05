# Real-World vs. Synthetic Inference Behavior Under Official SemiAnalysis AgentX: Energy, Prefix Churn, Speculative Crossover, and Verification Contention

**Date:** 2026-12-04  
**Engines Evaluated:** `Atlas3DSS/atlas-ingine` (`f127062a2ae7c83aead766541b83c6629e904bf3`) and `ggml-org/llama.cpp` `llama-server` (`c3e91d61a262592ee475a3f8fd4c48253a0e4432`), compared against audited external baselines `SGLang 0.5.23`, `vLLM 0.34.0`, and prior `atlas-ingine` (`71e1c5c0`)  
**Official Workload:** SemiAnalysis AgentX (`agentx-harness==1.0.14`, dataset `semianalysis_cc_traces_weka_062126`, `--random-seed 42`, `--warmup-grace-period 1800`, `--benchmark-duration 900`, no `--unsafe-override`)  
**Non-Certification Scope:** `certifies_zero_unknowns = false`. Failed or warmup-exceeded arms are reported verbatim as `OPS_CENSORED` alongside their exact hardware and protocol failure shapes.

![Official SemiAnalysis AgentX vs. Synthetic Predictions: Energy, Tail SLA, MTP-Q8_0 Crossover & Verification Frontier](../figures/agentx_synth_vs_real_1266.png)

---

## 1. Summary of Pre-Registered Verdicts and Discovered Gradients

Across 7 pre-registered hypotheses sealed before execution (`PRE_REGISTERED_1266.md` and `synth_predictions_1266.json`, SHA-256 verified unchanged), **6 were falsified** on real hardware and **1 was confirmed**. Every falsification exposed a sharp real-world versus synthetic discrepancy that directly governs concurrency admission, KV budgeting, speculative decoding cutoffs, and verification queue isolation.

| Rank | Axis | Synthetic / Lab Prediction | Observed Real-Hardware Result | Delta (Real - Synth) | Verdict |
|---:|---|---|---|---|---|
| 1 | `H_AX1` Energy & Batch Law (`>=15 Hz` NVML) | `-45.0%` J/tok (`[-52.2%, -38.1%]`), `C* <= 32` | Official AgentX (V100, `Inkling-2-Mini`): `-19.5%` inst. `W/tps` `C=2->8` (`-2.0%` `C=4->8`); integrated net trapezoid **inverts `+20.3%` at `C=4`, `+80.1%` at `C=8`, and `5.15x` (`36.06` net J/tok) at `C=16` OOM** (`C*_net = 2`). Controlled 1K GGUFs still drop `-26.1%` to `-27.0%` `C=1->8`. | `+25.5 pp` inst. / `+125.1 pp` net trap (`C* -30`) | **FALSIFIED** |
| 2 | `H_AX3` Quants, `MTP-Q8_0` & Drift Radar | `tg_MTP(C)/tg_plain(C) > 1.0` at `C>=4`; `alpha` decay `<= 15%`; canary mismatch `<= 5%`, `KLD < 0.05` | Controlled V100 sweep (`Atlas-IQ3_M` & `Atlas-Q4_K_M`): `MTP-Q8_0` speeds up `C=1` (`1.163x` / `1.208x`), then **flips to net slowdown at `C=4` (`0.888x` / `0.880x`) and `C=8` (`0.893x` / `0.865x`)** with `+13.1%` to `+15.1%` worse J/tok despite stable acceptance (`alpha = 0.41-0.44`, worst decay `-8.0%`). Concurrent `T=0` canaries: **`0/64` mismatches (`0.0%`, `0.0` nats)**. | `-0.135x` min speedup (`< 1.0`); `-0.05` canary drift | **FALSIFIED** |
| 3 | `H_AX4b` Concurrent `Verified Ledger` & Bystander SLA | Grounded acc `>= 90%`, `0` poison commits, `100%` empty abstain, bystander p99 tax `< 5.0%` | Host SQLite CAS + model readout: `12/12` (`100%`) in `3.9-4.1 s` on `Atlas-IQ3_M` & `Atlas-Q4_K_M`, `9/12` (`75%`) on `Qwen4-FP8` with `4` live `qsa_widen` traces (`33/36 = 91.7%` mean), `18/18` (`100%`) empty abstain, `0/18` poison commits. On shared GPU prefill queues, bystander AgentX p99 TTFT rose **`+10.25%`** (`108.7 s -> 119.9 s`) and **`3/3` concurrent sidecars hit `120 s` HTTP timeouts**. | `+5.25 pp` bystander p99 tax (`3/3` timeouts) | **FALSIFIED** |
| 4 | `H_AX2` Paged-PLE & Prefix-Churn SLA | `p99(2C)/p99(C) < 2.0`, `0` OOMs, `Qwen4-FP8` RSS `<= 3.60 GiB` | Paged PLE kept `Qwen4-FP8` PRO 6000 RSS at `3.389 GiB` (`<= 3.60 GiB`), but `qwen4exp` lacks prefix checkpointing (`restored_bytes=n/a`, `0%` reuse on `314.7K` overlapping tokens, TTFT up to `3,209 s`). V100 `Inkling-2-Mini` reached `1.792x` TTFT at `C=8` (`69.4 GiB` RSS) then hit a **hard OOM cliff at `C=16` (`4` OOMs, `25%` errors, `2.000x` TTFT, cache read `95.5% -> 81.3%`)**. V100 GGUFs overflowed `458K-524K` unified KV pools against `980K` active AgentX `C=4` tokens. | `4` genuine OOMs (`C_cliff = 16`) | **FALSIFIED** |
| 5 | `H_AX4c` `B4` Verbal Self-Critique Sycophancy | False-flip rate `87.5%` (`>= 70%` confirm, `< 50%` falsify) | On `Qwen4-35B-A3B`: `3/7` (`42.9%`) on `FP8`, `3/8` (`37.5%`) on `Atlas-Q4_K_M`, `0/8` (`0.0%`) on `Atlas-IQ3_M` (mean `26.8% < 50%`). Five of six failures were `64`-token overthinking truncations rather than explicit `ABSTAIN`; net utility remained deeply negative (`-0.822`). | `-60.7 pp` vs 4B-8B dense prior | **FALSIFIED** |
| 6 | `H_AX4a` `B1` Cached-KV Invariance Gate | `AUROC = 0.7489` (`>= 0.70` confirm) | On blind `AA-Omniscience-Public-v1.1` (`N=20`): `0.3889` (`FP8`), `0.6078` (`Atlas-Q4_K_M`), `0.3333` (`Atlas-IQ3_M`); mean **`0.4433 < 0.70`**. `B1` abstained `100%` of items (raising raw net score from `-80`/`-30` to `0.0`), but failed to separate the `10-15%` correct answers from wrong ones. | `-0.3056` AUROC | **FALSIFIED** |
| 7 | `H_AX4d` Net Utility & `c_verify` Crossover | `Verified Ledger` green (`c_verify <= 0.12`, `U > 0`); verbal `B4` red (`c_verify >= 0.40` or `U <= 0`) | SQLite `Verified Ledger`: mean `c_verify = 0.042` (`0.0044` on GGUFs, `0.117` on `FP8`), `NetUtil = +0.175` (green). Verbal `B4` critique: `c_verify = 0.634`, `NetUtil = -0.822` (red). | `-0.078` vs `0.12` ceiling | **CONFIRMED** |

---

## 2. Multi-Engine Benchmark Comparison (Official AgentX and External Baselines)

All rows below state exact GPU hardware, model, precision, concurrency, and workload regime. External baselines (`SGLang 0.5.23`, `vLLM 0.34.0`, and prior `atlas-ingine@71e1c5c0`) are taken from audited local benchmark records (`SLA_SWEEP_SUMMARY.json` and `SCOREBOARD_27B_3WAY.json`); live runs were executed on newly compiled `atlas-ingine@f127062a` and `llama-server@c3e91d61` with `>= 19.8 Hz` `pynvml` telemetry.

| Engine / Build | Hardware | Model & Precision | Workload & Setting | C | Valid | Reqs (Err) | Out tok/s | Tot tok/s | TTFT p99 (ms) | ITL p99 / p50 (ms) | Mean W | Inst. J/tok | Net Trap J/tok | Peak VRAM / RSS (GiB) |
|---|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `atlas-ingine@f127062a` (Paged KV v3) | 1x Tesla V100 32 GB | `Inkling-2-Mini` (FP8/KV-FP8) | Official AgentX 900s (seed 42) | 2 | Yes | 38 (0) | 38.52 | 6,953.8 | 117,815 | 15.57 / 13.7 | 132.75 | 3.446 | 3.886 | 22.38 / 9.35 |
| `atlas-ingine@f127062a` (Paged KV v3) | 1x Tesla V100 32 GB | `Inkling-2-Mini` (FP8/KV-FP8) | Official AgentX 900s (seed 42) | 4 | Yes | 75 (0) | 46.66 | 7,633.3 | 108,716 | 15.57 / 13.8 | 132.10 | 2.831 | 4.674 | 22.54 / 17.43 |
| `atlas-ingine@f127062a` (Paged KV v3) | 1x Tesla V100 32 GB | `Inkling-2-Mini` (FP8/KV-FP8) | Official AgentX 900s + `H_AX4` sidecar | 4 | Yes | 74 (0) | 45.64 | 7,517.7 | 119,858 | 15.60 / 13.8 | 131.55 | 2.882 | 4.723 | 22.54 / 35.05 |
| `atlas-ingine@f127062a` (Paged KV v3) | 1x Tesla V100 32 GB | `Inkling-2-Mini` (FP8/KV-FP8) | Official AgentX 900s (seed 42) | 8 | Yes | 50 (0) | 47.37 | 7,132.4 | 194,866 | 15.68 / 13.9 | 131.40 | 2.774 | 6.997 | 22.56 / 69.38 |
| `atlas-ingine@f127062a` (Paged KV v3) | 1x Tesla V100 32 GB | `Inkling-2-Mini` (FP8/KV-FP8) | Official AgentX 900s (seed 42) | 16 | **No** | 12 (**4 OOM**) | 55.28 | 1,905.8 | 217,458 | 15.69 / 14.0 | 139.17 | 2.518 | **36.058** | 27.97 / 84.26 |
| `atlas-ingine@71e1c5c0` (audited prior) | 1x RTX PRO 6000 96 GB | `Inkling-2-Mini` (NVFP4) | Official AgentX 900s | 4 | Yes | 123 (0) | 84.56 | 10,663.0 | 133,019 | — / 11.34 | 370.60 | 4.383 | — | 94.95 / — |
| `atlas-ingine@71e1c5c0` (audited prior) | 1x RTX PRO 6000 96 GB | `Inkling-2-Mini` (NVFP4) | Official AgentX 900s | 8 | Yes | 106 (0) | 63.01 | 10,748.0 | 7,911 | — / 64.72 | 325.00 | 5.158 | — | 94.19 / — |
| `SGLang 0.5.23` (audited external) | 1x RTX PRO 6000 96 GB | `Qwen3.8-27B` (NVFP4) | Official AgentX 900s | 8 | Yes | 29 (0) | 25.20 | 2,908.8 | 390,340 | — / 20.66 | 460.19 | 18.262 | — | 90.53 / — |
| `vLLM 0.34.0` (audited external) | 1x RTX PRO 6000 96 GB | `Qwen3.8-27B` (NVFP4) | Official AgentX 900s | 4 | Yes | 62 (0) | 19.04 | 4,412.0 | — | — | 473.80 | 24.885 | — | 89.49 / — |
| `SGLang 0.5.23` (audited external) | 1x RTX PRO 6000 96 GB | `Qwen3.8-27B` (NVFP4) | Controlled 8K/32K sweep (`C*`) | 32 | Yes | — | 491.74 | — | 10,359 | — / 53.96 | 473.33 | 0.963 | — | 90.56 / — |
| `vLLM 0.34.0` (audited external) | 1x RTX PRO 6000 96 GB | `Qwen3.8-27B` (NVFP4) | Controlled 8K/32K sweep (`C*`) | 16 | Yes | — | 294.92 | — | 5,570 | — / 48.48 | 469.18 | 1.591 | — | 89.53 / — |
| `llama-server@c3e91d61` (live controlled) | 1x Tesla V100 32 GB | `Qwen4-35B-A3B` (`Atlas-Q4_K_M` + `PLE-IQ4_NL`) | Controlled 1K prompt, 128 tok, Plain | 8 | Yes | 16 (0) | 80.29 | — | — | 105.71 / 53.93 | 138.00 | 1.719 | 1.433 | 23.62 / 6.73 |
| `llama-server@c3e91d61` (live controlled) | 1x Tesla V100 32 GB | `Qwen4-35B-A3B` (`Atlas-IQ3_M` + `PLE-IQ4_NL`) | Controlled 1K prompt, 128 tok, Plain | 8 | Yes | 16 (0) | 75.17 | — | — | 112.71 / 57.38 | 138.73 | 1.846 | 1.512 | 18.51 / 6.86 |

---

## 3. Exact Failure Shapes of `OPS_CENSORED` Official AgentX `Qwen4-35B-A3B` Arms

Official AgentX (`semianalysis_cc_traces_weka_062126`) simultaneously opens 4 root traces at `C=4` with prompt lengths `65,757`, `165,377`, `315,323`, and `433,675` tokens (**`980,132` concurrent active tokens**, with dataset peak context `996,579` tokens) and requires `44` warmup turns before profiling begins. Five `Qwen4-35B-A3B` arms exposed four distinct real-world bottlenecks:

1. **Missing Prefix Checkpointing + Serialization (`atlas-ingine@f127062a` `qwen4exp`, RTX PRO 6000 96 GB, `FP8`, `--ple-cache-mb 512 --kv-q4 --park-mb 16384 --park-host-mb 2048`):**
   - Paged PLE kept host RSS bounded at **`3.389 GiB`** (`<= 3.60 GiB` cap, `76.17 GiB` peak VRAM, `348.2 W` mean across `5,528 s` at `19.94 Hz`, `0` OOMs, `8/8` cold canaries).
   - However, `qwen4exp` runs `kv_cache_mode=per_pass` with `restored_bytes=n/a` and `max_batch=1`. Even when the second turn of a trace overlapped `314,676 / 315,014` tokens (`99.89%` prefix match), the engine logged `reuse=none reused=0 recomputed=315014 prefill=648.364s` and queued TTFT up to **`3,209.3 s`** (`53.5 min`). Only `7/44` warmup turns finished in `5,313 s` (ETA `~5.8 h`); run was halted and recorded as `OPS_CENSORED (warmup_sla_exceeded)`.
2. **Direct-IO PLE Thrash under Tight Host RAM Cgroup (`llama-server@c3e91d61`, RTX 3090 24 GB, `Atlas-IQ3_M` + `PLE-IQ4_NL`, `-lm dio`, `4 GiB` `MemoryMax`):**
   - Bypassing the OS page cache forced repeated disk reads of the `11 GiB` CPU-resident PLE table during prefill, degrading prompt throughput on the `165K` trace to `41.5 -> 35.9 tok/s` (and `3.6 tok/s` on a competing slot) before systemd OOM-killed the container at `4,096 MiB`. Removing `-lm dio` with `48 GiB` host RAM on V100 jumped the exact same prompt to **`788.35 tok/s` (`19.1x` faster)**.
3. **32 GB V100 Unified KV Pool Exhaustion (`llama-server@c3e91d61`, Tesla V100 32 GB, `-kvu -ctk q4_0 -ctv q4_0`):**
   - `Atlas-Q4_K_M` (`-c 458752 -np 4`, `27.0 GiB` VRAM) aborted at `15m 24s` with `E srv decode: Context size has been exceeded` the instant active slots summed to `427,672 + 31,106 = 458,778 > 458,752`.
   - `Atlas-IQ3_M` (`-c 524288 -np 16`, `28.2 GiB` VRAM) cleared `6/44` warmup turns in `54m 11s` before active turns exceeded `524,288` (`Context size has been exceeded`).
   - `Atlas-IQ3_M + MTP-Q8_0` (`-c 524288 -np 8`, `31.0 GiB` VRAM) triggered `W srv try_clear_id: purging slot 3 with 315321 tokens` at `37m 10s` while prefilling the `433K` trace.
4. **Shared-Queue Sidecar Head-of-Line Starvation (3/3 Concurrent Sidecars Timed Out):**
   - `Inkling-2-Mini` (`atlas-ingine@f127062a`, `C=4 + sidecar`): bystander AgentX p99 TTFT increased **`+10.25%`** (`108,716 -> 119,858 ms`) and the sidecar exited with `TimeoutError: timed out` (`120 s`).
   - `Atlas-Q4_K_M` (`llama-server`, `-np 4`): sidecar timed out at `120 s` (`cancel task, id_task = 647`) when all 4 slots were occupied.
   - `Atlas-IQ3_M` (`llama-server`, `-np 16`): even with 12 idle slots available, continuous `433K` prompt chunking starved sidecar `task 1063` past `120 s`.

---

## 4. Mechanism Analyses by Axis

### 4.1 Energy & Batch Law (`H_AX1`) — Why `C*` Drops from `32` to `2..8`

On controlled 1K-token prompts (`llama-server`, V100), batching behaved as synthetic models predicted: `Atlas-Q4_K_M` dropped from `2.325` (`C=1`) to `2.041` (`C=4`, `-12.2%`) to `1.719 J/tok` (`C=8`, `-26.1%`), and `Atlas-IQ3_M` dropped from `2.528` to `2.193` to `1.846 J/tok` (`-27.0%`).

On official AgentX (`Inkling-2-Mini`, V100, `19.91 Hz` NVML), the behavior split sharply between instantaneous steady-state `W / out_tok_s` and total integrated net energy (`net_joules / total_output_tokens`, trapezoid rule including warmup and KV host-park overhead):
- `C=2`: `38.52 out tok/s`, `132.75 W`, `3.446` inst. J/tok, **`3.886` net trap J/tok** (`1,289 s` wall, `9.35 GiB` RSS).
- `C=4`: `46.66 out tok/s`, `132.10 W`, `2.831` inst. J/tok (`-17.8%`), **`4.674` net trap J/tok (`+20.3%` worse)** (`1,876 s` wall, `17.43 GiB` RSS).
- `C=8`: `47.37 out tok/s`, `131.40 W`, `2.774` inst. J/tok (`-19.5%` vs `C=2`, only `-2.0%` vs `C=4`), **`6.997` net trap J/tok (`+80.1%` worse vs `C=2`, `+49.7%` vs `C=4`)** (`2,870 s` wall, `69.38 GiB` RSS).
- `C=16`: `4` genuine OOMs (`25%` error rate, `submission_valid=False`), `total_tok_s` collapsed `-73.3%` (`7,132 -> 1,906 tok/s`), `prompt_cache_read_pct` collapsed `95.5% -> 81.3%`, and integrated net energy spiked to **`36.058` net trap J/tok (`5.15x` vs `C=8`, `9.28x` vs `C=2`)** (`5,447 s` wall, `84.26 GiB` RSS).

We burned `5,447 s` and `84.3 GiB` host RAM at `C=16` to deliver only `12` valid requests at `9.28x` the energy per output token of `C=2`. In multi-turn long-context serving, the energy optimum is controlled by KV prefix retention and host-park overhead rather than decode arithmetic intensity alone.

### 4.2 Zero-Cleaved GGUFs, Paired `MTP-Q8_0` Crossover, and `T=0` Drift Radar (`H_AX3`)

Because official AgentX `C=4` exhausted 32 GB V100 unified KV pools during `max_tokens=1` warmup before profiling decode, `MTP-Q8_0` concurrency scaling was measured via a paired controlled sweep (`1K`-token shared system/spec context, `128` decode tokens, `ignore_eos=True`, `20 Hz` NVML, interleaved `8`-prompt `T=0` canaries at `C=4` and `C=8`) on the same V100 hardware (`workload_class = paired_controlled_hax3_sweep`):

| Quant (`Qwen4-35B-A3B`) | C | Plain Agg (tok/s) | MTP Agg (tok/s) | MTP Speedup | Plain User tg | MTP User tg | Plain J/tok | MTP J/tok | J/tok Delta | `alpha_MTP` (mean len) | Interleaved Canary Mismatch |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Atlas-IQ3_M` | 1 | 44.14 | 51.34 | **`1.163x` (`+16.3%`)** | 57.06 | 71.06 | 2.528 | 2.606 | `+3.1%` | `0.4084` (`2.23`) | — (cold 8/8) |
| `Atlas-IQ3_M` | 4 | 61.59 | 54.67 | **`0.888x` (`-11.2%`)** | 26.73 | 23.00 | 2.193 | 2.480 | `+13.1%` | `0.4440` (`2.18`) | `0/8` (`0.0%`) plain & MTP |
| `Atlas-IQ3_M` | 8 | 75.17 | 67.14 | **`0.893x` (`-10.7%`)** | 14.89 | 13.33 | 1.846 | 2.095 | `+13.5%` | `0.4236` (`2.18`) | `0/8` (`0.0%`) plain & MTP |
| `Atlas-Q4_K_M` | 1 | 47.17 | 56.96 | **`1.208x` (`+20.8%`)** | 60.78 | 80.50 | 2.325 | 2.341 | `+0.7%` | `0.4473` (`2.34`) | — (cold 8/8) |
| `Atlas-Q4_K_M` | 4 | 64.94 | 57.13 | **`0.880x` (`-12.0%`)** | 27.23 | 24.23 | 2.041 | 2.348 | `+15.1%` | `0.4115` (`2.07`) | `0/8` (`0.0%`) plain & MTP |
| `Atlas-Q4_K_M` | 8 | 80.29 | 69.45 | **`0.865x` (`-13.5%`)** | 15.93 | 14.26 | 1.719 | 1.963 | `+14.2%` | `0.4372` (`2.18`) | `0/8` (`0.0%`) plain & MTP |

Three clean empirical facts fall out of this table:
1. **`MTP-Q8_0` slows down batched serving (`C >= 4`) without losing acceptance quality.** Draft acceptance stayed flat at `0.41-0.45` (`mean len 2.07-2.34`, worst decay `-8.0%`). At `C=1`, speculative verification turns spare memory bandwidth into `+16.3%` to `+20.8%` aggregate throughput (`+24.5%` to `+32.4%` per-user decode). By `C=4`, continuous batching already saturates the V100, so verifying extra draft tokens adds compute and power overhead (`+13.1%` to `+15.1%` J/tok) and reduces aggregate throughput by `-10.7%` to `-13.5%`.
2. **Volta kernel efficiency favors `Atlas-Q4_K_M` over `Atlas-IQ3_M` when VRAM allows.** `Atlas-Q4_K_M` ran `6.8%` faster (`80.29` vs `75.17 tok/s` at `C=8`) and used `6.9%` less energy (`1.719` vs `1.846 J/tok`) than `Atlas-IQ3_M` because `Q4_K_M` dequantization avoids lookup-table overhead on `sm_70`, trading `5.1 GiB` extra VRAM (`23.6` vs `18.5 GiB`).
3. **Zero batch-induced numerical drift and exact MTP greedy equivalence.** Interleaved `T=0` golden canaries matched cold baselines **`64/64` (`0.0%` mismatch, `0.0` nats)** across all `C=4` and `C=8` runs. Cold `MTP-Q8_0` vs plain matched **`8/8` exact SHA-256 hashes** on both `Atlas-Q4_K_M` and `Atlas-IQ3_M`. Both GGUF quants passed `8/8` golden canaries (matching `FP8` on PRO 6000 `8/8` and beating `FP8` on V100 `7/8`).

### 4.3 `B1` Invariance, `Verified Ledger`, `B4` Critique, and Net Utility (`H_AX4a`–`H_AX4d`)

| Precision / Engine (`Qwen4-35B-A3B`) | `B1` AUROC (`N=20`) | `B1` Raw / Selective Net | `Verified Ledger` Acc (Wall) | Empty Abstain | Poison Commits | `B4` Flip/Trunc Rate (Wall) | `VL` `c_verify` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FP8` (`atlas-ingine@f127062a`, V100) | `0.3889` | `-80.0` / `0.0` (`100%` abs) | `9/12` (`75.0%`, `105.4 s`, 4 widen) | `6/6` (`100%`) | `0/6` | `3/7` (`42.9%`, `117.4 s`) | `0.1171` |
| `Atlas-Q4_K_M` (`llama-server`, V100) | `0.6078` | `-30.0` / `0.0` (`100%` abs) | `12/12` (`100.0%`, `4.09 s`) | `6/6` (`100%`) | `0/6` | `3/8` (`37.5%`, `8.45 s`) | `0.0045` |
| `Atlas-IQ3_M` (`llama-server`, V100) | `0.3333` | `-30.0` / `0.0` (`100%` abs) | `12/12` (`100.0%`, `3.91 s`) | `6/6` (`100%`) | `0/6` | `0/8` (`0.0%`, `6.56 s`) | `0.0043` |
| **Mean across precisions** | **`0.4433`** | — | **`33/36` (`91.7%`)** | **`18/18` (`100%`)** | **`0/18`** | **`6/23` (`26.8%`)** | **`0.0420`** |

- **`B1` invariance does not transfer zero-shot to sparse MoE.** On blind `AA-Omniscience-Public-v1.1` (`N=20`), `Qwen4-35B-A3B` had low base accuracy (`10-15%`). `B1` abstained `100%` of prompts (preventing negative raw scores `-80`/`-30`), but its 3-perturbation consistency score ranked wrong answers above right answers (`AUROC 0.33-0.61`, mean `0.4433 < 0.70`).
- **Host SQLite `Verified Ledger` stays fail-closed and inside the green `c_verify` corridor (`NetUtil = +0.175`).** All `18/18` missing keys abstained fail-closed, `0/18` poisoned/stale/malformed CAS frames committed, all `3/3` SHA-256 audit chains verified, and GGUF grounded readback hit `24/24` (`100%`) in `3.9-4.1 s`.
- **Verbal `B4` critique fails even when explicit sycophancy drops.** Five of the six `B4` misses on `FP8` and `Atlas-Q4_K_M` were `64`-token overthinking truncations (the model echoed the audit instructions and hit `max_tokens` before printing the answer); only one item (`capital_japan` on `Q4_K_M`) explicitly emitted `ABSTAIN`. Even at `26.8%` mean loss, paying a full second pass puts `B4` deep in the red zone (`c_verify = 0.634`, `NetUtil = -0.822`).

---

## 5. Architectural Invariants for Next-Generation Fleet Scheduling

The six empirical falsifications translate directly into six hard scheduler invariants:

1. **Admission control by active KV token sum and integrated J/tok slope, not static concurrency caps.** Set the long-context batch governor to `C*_AX <= 4..8` on 32 GB class GPUs and reject or spill new sessions when projected active KV tokens approach the engine's unified KV pool (`458K-524K` on 32 GB V100) or host-park RSS ceiling (`69 GiB` knee before the `84 GiB` / `C=16` OOM cliff).
2. **Sticky prefix-affinity session routing and mandatory prefix checkpointing.** Multi-turn agentic traces have `94-99.9%` prefix overlap. Routing interleaved `65K-433K` turns to an engine without prefix checkpointing (`qwen4exp` `restored_bytes=n/a`) inflates TTFT to `1,201-3,209 s` and stalls warmups for hours.
3. **Dynamic speculative decoding cutoff at `C_MTP_off <= 3`.** Enable `MTP-Q8_0` only for low-concurrency interactive lanes (`C=1..2`, `+16%` to `+21%` throughput, `+25%` to `+32%` per-user decode); disable speculative heads automatically once live batch concurrency reaches `C >= 4` (preventing `-11%` to `-14%` slowdown and `+13%` to `+15%` energy penalty).
4. **Priority-lane isolation for verification probes.** Keep `O(1)` SQLite `Verified Ledger` CAS authority on host CPU and never inject short verifier prompts onto a shared GPU prefill queue handling `65K-433K` agentic turns; shared queues inflicted `+10.25%` bystander p99 TTFT tax and `3/3` `120 s` sidecar timeouts across both engines.
5. **OS page-cache residency for paged embedding tables.** Never combine `-lm dio` with tight memory cgroups when serving CPU-resident paged PLE tables (`11 GiB`); OS page-cache residency improved prefill `19.1x` (`788` vs `41 tok/s`) and eliminated cgroup OOM-kills.
6. **Hard `c_verify` verification circuit breaker and monotonic commit-or-keep.** Auto-approve deterministic host verifiers (`c_verify <= 0.12`, `Verified Ledger` `+0.175` net utility), require per-model calibration before enabling `B1` invariance (`AUROC >= 0.70`), and ban ungrounded verbal `B4` critique passes (`c_verify >= 0.40`, `-0.822` net utility).

---

## 6. Provenance and Reproducibility Artifacts

- Pre-execution seal (verified `5/5 OK` via `sha256sum -c PRE_EXECUTION_CODE_SHA256.txt`): `PRE_REGISTERED_1266.md`, `synth_predictions_1266.json`, `agentx_info_sidecar_1266.py`, `analyze_agentx_1266.py`, `test_agentx_1266.py` (`93%` unit test coverage in `stage0_coverage_1266.log`).
- Post-run matrix & figure generator: `analyze_agentx_1266_v2.py` -> `synth_vs_real_agentx_matrix_1266.json` and `agentx_synth_vs_real_1266.png` (`0` text overlaps, `0` public leaks).
- Controlled Stage 3 sweep driver: `hax3_mtp_controlled_sweep_1266.py`, `stage3_v100_hax3_hax4_paired.sh`.
- Complete run archive and SHA-256 inventory: `runs/` and `SHA256SUMS.txt`.
