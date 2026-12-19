# Bundle 04 — Critique of Proxy-Only Speculative KV Rollback and Joule Claims

**Status:** `FALSIFIED` (proxy-only paper received blind adversarial **Strong Reject** in `#1328`; zero live LLM-agent experiments executed; live GPU NVIDIA Management Library (NVML) + CUDA-event in-real-life (IRL) protocol specified below)

## Summary of Findings

An architecture addendum (`#1328-ADDENDUM`) argued that porting CPU out-of-order (OoO) speculation primitives (Tomasulo scheduling, reorder-buffer rollback, Manne-style pipeline gating, Store Sets, and copy-on-write state) to speculative LLM-agent runtimes breaks three hardware axioms:

- **Break 1 (Open-Loop Gating & Static Residency):** Fixed `M = 1` gating under low negative predictive value (PVN; `PVN = 0.11`, `p_mispred = 0.04`) lost `-43.7%` instructions per cycle (IPC) (`2.390 -> 1.346`), increased total energy (`1.316 -> 1.372`), and worsened energy-delay product (EDP) `1.85x` in an analytic CPU model (`ooo_manne_storesets_honest_v2.json`).
- **Break 2 (Zero-Noise Commit vs. Noisy Verification):** On a finite `SSIT-64` sweep with hash collisions and non-aligned shift (`t = 2317`), permanent hard exclusions collapsed to `3.292` cycles/pair (`2,318` false serializations) vs. `1.746` optimistic, global TTL resets spanned `1.741..3.292`, and per-entry 2-bit saturating decay achieved `1.735` (`2.297` vs. `2.409..3.314` under `0.5%` noise).
- **Break 3 (Partial-Rollback Non-Interference):** Whenever committed state is a proper subset of observable state (`C ⊂neq O`), resetting committed state does not imply zero mutual information (`I(S; O) = 0`), anchored on AMD Zen 3 (Ryzen 9 5900XT) CPU measurements: an early-exit 64 B compare returning `0` leaked prefix length (`1.94 -> 37.01 ns`), store-load stalls jumped `+37%` at `+4096 B` (`0.646` vs. `0.472 ns`) and vanished at `+4104 B` (`0.448 ns`, `[11:0]` store-to-load index (STLI) aliasing), and `2×32 -> 64` split writes caused a `13.3x` store-to-load forwarding (STLF) cliff (`0.444 -> 5.894 ns`).

Although the paper verified six theorems in Lean 4.18.0 with zero `sorryAx` and zero custom axioms (`propext`, `Quot.sound` only) and explicitly flagged `BOTH_NOT_YET_ACHIEVED_ON_LIVE_LLM_AGENT`, the independent blind PC review (`MIRROR_TWIN_CRITIQUE.md`) returned **Strong Reject** on four concrete defects.

## Exact Failure Shapes Exposed by the Blind Critique

1. **Zero live LLM-agent execution (proxy substitution failure):**
   - Breaks 1 and 2 rest solely on an analytic CPU model parameterized with synthetic cycle and static-leakage ratios — not measured GPU KV-cache residency power, token latency, or empirical semantic-verifier PVN distributions.
   - Break 3 substitutes x86 Zen 3 microbenchmarks for an instrumented KV serving engine. The `1.94 -> 37.01 ns` curve measures an early-exit software compare loop, not a speculative transient-execution side channel.
2. **Unisolated measurement jitter on the Break 3 control:**
   - The constant-time control in the Zen 3 probe varied `2x` (`29.77–58.66 ns`), and `early_exit_ns` dipped downward at `k = 63` (`37.01 -> 33.91 ns`), exposing unisolated host/cache jitter.
   - The `4096 B` STLI aliasing and `13.3x` STLF split-store cliffs are textbook Zen 3 load-store-unit artifacts with no demonstrated causal link to paged GPU KV allocators.
3. **Kernel-verified Lean 4 proofs encode tautological hypotheses:**
   - Zero `sorryAx` certifies proof-checker soundness, not modeling fidelity.
   - `open_loop_gating_degrades_both_delay_and_energy` assumes `h_pvn_fail` (`n_t * E_w < n_f * delta_T * P_s`) directly, omitting closed-loop online PVN recalibration or non-stalling width-throttling.
   - `rob_sequential_commit_not_monotonic` exhibits `10 -> 3` over `Nat` with `fault = fun _ => false`.
   - `decaying_nogood_recovers_in_finite_steps` assumes noiseless monotonic countdown (`K - t`) with zero re-poisoning arrivals; false rejections arriving faster than every `K` steps lock out saturating counters too.
   - `partial_rollback_fails_noninterference` assumes `h_micro_diff` directly (`⟨rfl, h_micro_diff⟩`), reducing the proof to a one-line pair projection.
4. **Canonical literature overlap:**
   - PVN-gated energy degradation is Grunwald/Manne (ISCA 1998); per-entry saturating decay over global flushes is Yoaz et al. (ISCA 1999); `C ⊂neq O` non-interference leakage is Kocher (CRYPTO 1996; IEEE S&P 2019).

## Exact Conditions That Close Break 3 on Serving Runtimes

Unlike shared-core speculative silicon where hardware microstate is hidden from software, LLM serving runtimes control page allocation and batch scheduling. Copy-on-write (CoW) KV rollback falsifies `h_micro_diff` and achieves `I(S; O_adv) = 0` when four conditions hold jointly:

1. Speculative KV pages allocate inside per-tenant isolated CoW arenas with zero pre-commit insertion into shared cross-tenant radix/prefix caches.
2. External tool mutations buffer in post-commit idempotent outboxes (never executed pre-commit).
3. Response emission and batch-slot release pad to fixed-budget / constant-time quanta.
4. GPU execution is tenant-partitioned (no shared cross-tenant SM/memory contention window during speculative rollback).

## Open IRL Protocol (Required Silicon NVML + CUDA-Event Benchmark)

Do not cite analytic CPU ratios or Zen 3 load-store unit (LSU) timing probes as evidence for LLM-agent KV rollback or GPU energy claims. Run all three physical GPU Probable, Verifiable, Falsifiable (PVF) falsification tests on a live speculative serving engine (e.g., vLLM or SGLang) before making any external claim:

| Test ID | Target Claim | Required Instrumentation | Exact Falsification (Kill) Criterion |
|---|---|---|---|
| `PVF-T1` | Open-loop `M = 1` gating degrades energy and delay at low PVN with held KV blocks | Physical GPU with `NVML` integrated energy (`nvmlDeviceGetTotalEnergyConsumption`, mJ) + `CUDA events` (`cudaEventElapsedTime`) across >= 500 matched tool-serving requests at calibrated `PVN <= 0.15` vs. ungated baseline, holding KV blocks resident during stalls. | Kill Break 1 if fixed `M = 1` gating lowers **both** measured NVML Joules/request and p50/p95 CUDA-event latency relative to ungated serving. |
| `PVF-T2` | Per-entry 2-bit saturating decay beats hard bans and global TTL under verifier noise + shift | Live multi-agent speculative tool search with `>= 0.5%` empirical verifier false-rejection noise and non-aligned prime-step regime shift; compare hard bans, swept global TTL, and 2-bit saturating decay on verified solves per GPU-second and NVML Joule. | Kill Break 2 if hard bans or a single fixed global TTL achieves higher verified throughput per Joule than per-entry 2-bit decay across the shift. |
| `PVF-T3` | CoW KV rollback leaks cross-request secret state without tenant isolation | Shared-radix vLLM/SGLang server executing secret-conditioned speculative prefills rolled back via CoW; measure cross-request probe time to first token (TTFT) via CUDA events (controlling host jitter and isolating constant-time control CV `< 5%`) under (a) default shared radix cache vs. (b) the 4 tenant-isolation conditions above. | Kill Break 3 if default CoW rollback alone yields statistically indistinguishable cross-request TTFT (`I(S; O) = 0`), or confirm the exact isolation boundary if (a) leaks and (b) eliminates the signal. |
