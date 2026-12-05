# Atlas Public Falsification Ledger

Pre-registered experiments, audited passes, negative results, and quarantined runs for Verified Ledger and `atlas-ingine`.
Every entry in this repository is generated from audited source JSONs and frozen pre-registrations with zero cherry-picking.
Global invariant: `certifies_zero_unknowns = false`.

- **Shipped zero-INT2 consumer GGUFs (`Qwen4-35B-A3B`):** [https://huggingface.co/Atlas3D/Qwen4-35B-A3B-GGUF](https://huggingface.co/Atlas3D/Qwen4-35B-A3B-GGUF) (commit `364cefbcbcd9`)
- **Inference engine (`atlas-ingine`):** [https://github.com/Atlas3DSS/atlas-ingine](https://github.com/Atlas3DSS/atlas-ingine) ([PR 146](https://github.com/Atlas3DSS/atlas-ingine/pull/146), commit `45d9b5709531`)
- **Machine-readable ledger & hashes:** [`ledger_public.json`](ledger_public.json) and [`SHA256SUMS.txt`](SHA256SUMS.txt)

---

## 1. Audited Visual Evidence (300-DPI, 100% JSON-Driven)

All three standalone figures below are byte-identical copies of the audited Study 1269 release (`98.93%` strict zero-pragma coverage, `0` text/bar/line overlaps, `0` metadata leaks).

### Hallucination Suppression (`Qwen4-35B`, AA-Omniscience Hard Closed-Book Test)

![Stopping Hallucination on Qwen4-35B](figures/fig_hallucination_aa_omniscience.png)

### Reproducible Live GPU Electricity Proof (`RTX 4090`, `19.8–36.3 Hz` NVML)

![Cutting GPU Electricity 37% to 52% While Making Answers More Accurate](figures/fig_gpu_energy_joules_repro.png)

### Hardware Memory, Electricity, and Wet-Lab Screening Cost

![What It Costs to Run](figures/fig_cost_efficiency_atlas_stack.png)

---

## 2. In-Flight Pre-Registered Studies (Anti-Retcon Lock)

Pre-registrations below are published with cryptographic SHA-256 hashes **before** their evaluation runs complete so pass/fail criteria cannot be retconned after seeing outcomes.
Full SHA-256 digests (both unmodified original and public scrubbed copies) are pinned in [`ledger_public.json`](ledger_public.json).

| Study | Pre-Registered Experiment | Status | Original Sealed SHA-256 | Public Scrubbed SHA-256 | Public Protocol |
|---|---|---|---|---|---|
| `Study 1272` | Mega-Scale Closed-Book Hallucination Elimination & Verified Ledger (SimpleQA N=4,000 + AA-Omniscience N=300 on Atlas-Q4_K_M & Atlas-IQ3_M) | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `d3d2c13042289c2a...` | `b116ad747a0df992...` | [`preregistrations/PRE_REGISTERED_1272_public.md`](preregistrations/PRE_REGISTERED_1272_public.md) |
| `Study 1266` | Official SemiAnalysis AgentX + Full Information-Theoretic Hostile Falsification & Real-vs-Synthetic Gradient Hunt | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `4e281b9a84c8a0c3...` | `7bb623a673467ebb...` | [`preregistrations/PRE_REGISTERED_1266_public.md`](preregistrations/PRE_REGISTERED_1266_public.md) |
| `Study 1273` | Giant Dense Non-Qwen Counterfactual (Mistral-Medium-3.5-128B Q4_K_L vs IQ3_M, AA-Omniscience + SimpleQA) | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `64eb90bb609a82e6...` | `66cf369e79ecbc62...` | [`preregistrations/PRE_REGISTERED_1273_public.md`](preregistrations/PRE_REGISTERED_1273_public.md) |
| `Study 1274` | External Adversarial Holdout: CAIS Humanity's Last Exam (HLE) | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `3d1157e03aabd40e...` | `cd4faab81392e730...` | [`preregistrations/PRE_REGISTERED_1274_public.md`](preregistrations/PRE_REGISTERED_1274_public.md) |
| `Study 1275` | External Adversarial Holdout: Google FRAMES & LiveCodeBench | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `ffd382a8bd0cef4d...` | `532c18a3531d97e2...` | [`preregistrations/PRE_REGISTERED_1275_public.md`](preregistrations/PRE_REGISTERED_1275_public.md) |
| `Study 1279` | Adversarial Monitor-Evasion & White-Box Goodharting of Closed-Book B1 vs. Silent-Drift KLD Radar, Cross-Family Auditing & Verified Ledger | `IN-FLIGHT (SEALED BEFORE RESULTS)` | `5e7e9485c6be1567...` | `2c6f00acce0364ab...` | [`preregistrations/PRE_REGISTERED_1279_public.md`](preregistrations/PRE_REGISTERED_1279_public.md) |

---

## 3. Audited Results (Passes, Falsifications, and Quarantined Runs)

| Study | Scope | Audited Verdict | Verified Headline Metrics | Auditor-Hardened Caveats and Falsifications |
|---|---|---|---|---|
| `Study 2643` | Closed-book `Qwen4-35B` (`N=300` AA-Omniscience, zero tools) | `MIXED (B1 PASS; B4 SYCOPHANCY; 3 DROPPED)` | Stock `98.5%` halluc. / Net `-72.7`; Prompted `A1` `46.0%` / Net `-34.3`; Verbal `B4` flips `87.5%` right (`Net 0.0`); Uniform `B1 (p>0.5)` `0.0%` halluc. / Net `+1.00` (`3/300` ans, `20/20` splits >0, mean `+0.62`) | Dropped Bellman staging lift over uniform `B1`, Stage-2 router `B2` AUROC, and `mid_last_norm_ratio`; none are claimed. |
| `Study 2642` | External Verified Ledger tool arm (`N=60`, strictly separate) | `PASSED (TOOL ARM)` | `78.3%` exact accuracy (`47/60` right, `6/60` wrong, Net `+68.3`) vs. stock baseline `13.3%` / Net `-71.0` (`N=300`); `60/60` empty abstain | Strictly separated from closed-book metrics; tool lookup is never presented as closed-book reasoning. |
| `Study 1238` | Live `RTX 4090` NVML GPU energy (`19.8-36.3 Hz`, `5.27 W` cold-idle subtracted) | `PASSED` | `Qwen3.5-4B` `12.51 -> 7.74/7.84 kJ` (`-38.1%/-37.3%`, Net `-14 -> +27`); `DeepHermes-3-8B` `20.14 -> 11.76 kJ` (`-41.6%`, Net `-22 -> -2`, wrong `47 -> 34`); `Lyra-326M` `1.16 -> 0.55 kJ` (`-52.2%`, Net `-40 -> +3`) | Savings measure total net GPU Joules via online early-stop (not batching or J/tok); DeepHermes-3-8B remains net `-2`. |
| `Study 1242B` | Clean matched-prompt I/O confidence & context pollution (`Qwen3.5-4B`, `Qwen2.5-7B`) | `3/4 FALSIFIED (H_IO4 MONOTONIC ONLY)` | Stacked in-context self-critique (`k=4`) flips `100.0%` (4B) and `75.0%` (7B) of right answers (`0%` rescue); monotonic commit-or-keep holds false-flips to `12.0%` / `3.6%`; orthogonal `rho` `0.426 -> 0.135` (4B), `0.541 -> 0.117` (7B) | `H_IO1`, `H_IO2`, and `H_IO3` were FALSIFIED / NULL on both models; stopping at `k=0` beats verbal nagging. |
| `Study 1242` | Original I/O confidence & context pollution suite | `QUARANTINED` | Do not cite (`superseded by Study 1242B`) | Quarantined after independent code audit exposed unprompted Gumbel arm-asymmetry in `H_IO4`, degenerate `Cut-4a` decoys, and static `TW4` payloads. |
| `Study 1248 / 1250` | Public chemistry & hostile wet-lab unit economics (`10,107` retained rows, 5 datasets) | `MIXED (STAGE-0 5/5 & S4 PASS; S1, S2, S5 & H_POLY3 FALSIFIED)` | Stage-0 cost saved vs. direct lab: FreeSolv `-64.8%`, ESOL `-56.7%`, RadonPy `-47.7%`, Tox21 `-30.1%`, Lipophilicity `-25.4%` | `S1` (class OOD), `S2` (scaffold OOD), `S5` (Bellman vs fixed `m*`), and `H_POLY3` FALSIFIED; paid 2nd check only wins when cost stays `<= 12%` of `$50.00` terminal cost. |
| `Study 1249` | Double-blind cross-substrate signal check (CWRU bearing, MIT-BIH ECG, LLM Room B) | `ALL 5/5 FALSIFIED` | Bearing AUROC `1.000` (lift `+0.030`), ECG `0.547` (`+0.016`), LLM Room B `0.486` (`-0.015`) | All 5/5 cross-substrate gates (`G1`–`G5`) FALSIFIED under leave-load-out, patient-disjoint, and blind Room-B tests (`Cut-4b` passed). |
| `Study 1254` | X Community Notes (`250,000` notes / `21,794,205` ratings) & Wikipedia governance | `MIXED (4 SUPPORTED; 3 FALSIFIED)` | `336,331` users, `13.67%` CRH; Wikipedia protection cut established revert rate `68.6% -> 22.8%` | `H1b` (correlated `N_eff` ceiling), `H2b` (`Cut-4a` sockpuppet resistance), and fixed Dunbar-150 threshold were FALSIFIED. |
| `Study 1243 / 1251 / 1270` | Zero-axiom `Lean 4.36.0` bounds (`leanchecker` replayed, zero Mathlib) | `PASSED WITH CAVEATS` | `Study 1243`: `32` theorems + `7` witnesses (`4,380` checks); `Study 1251`: `4` + `1` (`18,576` checks); `Study 1270`: `5` decls / `205` LOC (`12,767` checks, `0` forbidden tokens) | Analytic model bounds only. `Study 1270` retrospective ledger (`N=187`): broad regex hit `139/187` via `'0 blockers'` collisions; strict auditor-hardened failure rates are `31/187` (status column) and `70/187` (`RE_STRICT_FAILURE`). |
| `Study 1256` | Zero-axiom `Lean 4.36.0` negative-cut crossover, `TW1` hub bound & zoop-loop collapse (`NegCutCrossover.lean`) | `PASSED WITH CAVEATS` | `147` LOC, `4` decls (`3` theorems + `1` witness), `0` forbidden tokens, `24,947` exact-`Fraction` checks (`0` fails) | `ANALYTIC_EXACT_BOUND_AND_SWEEP_ONLY`. Minor notes: `[A1]` Lean `T3` proves unclamped signed-`Int` contraction while Panel C clamps display at `max(0, ...)`; `[A2]` bbox check scanned `19` label boxes (`0` visual overlaps). |
| `Study 1271` | Zero-axiom `Lean 4.36.0` game-theoretic rollout & immune containment (`WarlordContainment.lean`, promoted from pre-reg) | `PASSED WITH CAVEATS` | `215` LOC, `5` decls (`4` theorems + `1` witness), `0` forbidden tokens, `14,950` exact-`Fraction` checks (`0` fails) | `ANALYTIC_GAME_THEORETIC_ROLLOUT_MODEL_ONLY` (`sociological_guarantee = false`). Caveats: `[A1]` `T2` is Euclidean sharpness while `T1`/`T3`/`T4` are piecewise model identities; `[A2]` `W1` activates `W1`&`W3` (`3,840` `T1` sweep checks); `[A3]` `832` vs `952` canonical cells (`0` fails on both); `[A4]` Panel B caps red curve at `125%`. |
| `Study 1246` | Zero-INT2 consumer GGUFs (`Atlas3D/Qwen4-35B-A3B-GGUF`) | `PASSED (SHIPPED)` | Peak VRAM `55.2 GiB` (FP8) -> `22.6 GiB` (`Atlas-Q4_K_M`), `9.6 GiB` (`Atlas-IQ3_M`), `9.4 GiB` (`Atlas-Q3_K_M`); `37/37` HF files | `0` INT2 experts across all variants; 12 GB fit uses split PLE plus CPU offload verified on Volta 32 GB and capped 24 GB GPUs. |
| `Study 1247` | `atlas-ingine` main integration (`PR 146`) | `PASSED WITH CAVEATS` | `298/298` rebuild, `0` touched-file warnings, `27/27 in 24.36s` live CTests | `0` code blockers; commit `45d9b5709531` verified cleanly. |

---

## 4. Verification Contract and Integrity

- Every file in this repository is audited by a fail-closed publisher (`audit_staged_tree`) that rejects internal hostnames, local paths, scheduler IDs, credentials, model weights or raw databases, unexpected PNG text metadata chunks, and promotions of quarantined or in-flight studies.
- All file digests are locked in [`SHA256SUMS.txt`](SHA256SUMS.txt) and verifiable locally via `sha256sum -c SHA256SUMS.txt`.
- Licensed under the [Apache License 2.0](LICENSE).
