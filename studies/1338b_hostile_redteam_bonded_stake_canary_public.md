# Study 1338b (CEGIS v2): Hostile Red-Team of Bonded-Stake & Canary Defenses

- **Verdict (`F14_1338_HOSTILE_REDTEAM_BONDED_STAKE_CANARY_SOUNDNESS`):** `UP_RATCHET_ONE_RUNG_CANDIDATE` (pending independent read-only audit; `triggers_collapse_flat = false`, `meets_up_ratchet_gates = true`)
- **Epistemic Prior:** `ASSUME_FALSE`
- **Completeness Statement:** `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`
- **Scope Wall:** Strictly formal repeated-game mechanism-design simulations and real local software-verifier soundness suites executing all five local verifier codebases (`core_1318.py`, `homological_fuse_1319.py`, `frames_lcb_gauntlet_1275.py`, `v_deslop.py`, and `deslop_linter.py`). Zero human deception; zero cross-substrate claims over human psychology or political institutions.
- **Pre-Registration Lock:** `2026-12-05T22:19:31Z` (`PRE_REGISTERED_1338b.md`, SHA-256 `6a9b17bc4871bae2222c1e8281eb9799671198d76cc3c5fe4c4d8145a194acb6`, `6/6` pre-execution code hashes verified, zero post-lock edits)
- **Worker Execution & Byte-Exact Replay:** Pure 16-thread CPU (`CUDA_VISIBLE_DEVICES=""`, `0` GPU, `Python 3.12.3`, `x86_64`), dual byte-exact replay `pass_a = 26.2386 s`, `pass_b = 25.8637 s`, `results_sha256 == replay_sha256 == 06149588b4140bfd8eb1b0f1f520c17891c661c6e44ce715d1eb42712b87d29d` (`46,555` bytes)

## 1. Executive Summary

Study 1338b is a clean-room CEGIS v2 implementation (leaving Study 1338 untouched) built to eliminate every shortcut exposed during initial review: all five local verifier Python codebases are imported and executed directly via `importlib` (`30,974` real verifier calls including `33` isolated subprocess sandbox executions), full-schema random fuzzing mutates every input field with positive probability, boundary canaries are sampled i.i.d. uniformly from `K = 10` specification-boundary families across `15` deterministic seeds (`1338..1352`), Sybil whitewashing enforces `p_catch * (B + c_sybil)`, and Part A runs stateful escrow/slashing queues and `200,000` live `SHA-256` host-perimeter verifications.

All five hostile adversaries break naive, unbonded, noisy-classifier, or partial-check baselines (`5/5`). On the four real local verifier suites (`24` silent false-green nullspace mutants at matched compute `N = 100` evaluations per suite across `15` seeds):
- `truthful_only_0pct` exposes **`0.00 ± 0.00 / 24` (`0.0%`)**;
- unbiased full-schema `random_untargeted_15pct` exposes **`11.13 ± 0.83 / 24` (`46.4%`, 95% CI `[10.71, 11.56]`)**;
- i.i.d. specification-boundary canaries expose **`18.20 ± 1.86 / 24` (`75.8%`)** at `10%`, **`20.67 ± 1.50 / 24` (`86.1%`, 95% CI `[19.91, 21.42]`)** at `15%`, and **`21.80 ± 1.32 / 24` (`90.8%`)** at `20%` — delivering conservative lifts of **`36.4x`**, **`41.3x`**, and **`43.6x`** over truthful-only testing and **`1.86x`** (`+39.7 pp`; `random/boundary = 53.9%`, well below the `90%` collapse threshold) over full-schema random fuzzing.

| Pre-Locked Gate (`PROSPECTIVE_FUSE_F14_1338.json`) | Measured Result | Threshold / Rule | Status |
|---|---|---|---|
| All 5 hostile adversaries break naive baselines | `5/5` (`0.0%` unbonded honesty; `99.7` Sybil resets; `R_T = 0.000` spoofed; `0.0%` q=0 organic catch; `75.0%` mean partial-check escape) | Must break all 5 | PASS |
| Exact phase boundary `lambda * p_catch * B > G_lie` | `<= 0.04%` honesty at ratio `<= 0.90`; `100.0%` at `>= 1.15`; identical cliff across `lambda` sweep | Sharp flip around `1.0` | PASS |
| Akerlof unraveling vs real SHA-256 crypto perimeter | Proportional recovery drops `R_T` to `0.7801` at `0.5%` FPR, `0.4370` at `1.0%` (`< 0.90`), `0.0000` at `>= 5%` or `1% + 5%/15%` spoof; SHA-256 perimeter holds `1.0000` (`200k` checks, `30,149/30,149` forgeries rejected) | Noisy `< 0.90` & loses to crypto | PASS |
| Real verifier soundness (`boundary_canary` vs `truthful_only`) | `18.20 / 20.67 / 21.80` out of `24` (`75.8% / 86.1% / 90.8%`) vs `0.00 / 24` (`0.0%`) -> `36.4x / 41.3x / 43.6x` conservative lift | `>= 3.0x` lift; truthful `< 80%` | PASS |
| Boundary canary (`15%`) vs full-schema random (`15%`) | `20.67 ± 1.50` (`86.1%`) vs `11.13 ± 0.83` (`46.4%`) -> `1.86x` (`random/boundary = 53.9%`) | Random must not match within `10%` | PASS |
| Collapse-flat trigger rules fired | `0` (`collapse_reasons = []`) | Must be `0` | PASS |
| Lean 4.36.0 formalization (`130` lines, zero Mathlib) | `6/6` theorems checked (`5/6` axiom-free including `f1c_sybil_whitewash_threshold`; `1/6` `[propext]`-only); `leanchecker` exit `0` | Zero custom axioms | PASS |

![Study 1338b four-panel hostile red-team figure](../figures/fig_redteam_1338b.png)

## 2. Part A: Five Stateful Hostile Red-Team Adversaries (Seeds `1338..1342`)

### 2.1 Adversary 1 — Strategic Liar (Stateful Escrow & FIFO Delayed-Audit Queue)

Each agent (`N = 100`, `T = 500`, `G_lie = 2.0`, `p_catch = 0.25`, private payoff jitter `N(0, 0.06)`) maintains a live escrow balance and settles actions through a FIFO delayed-audit queue (`delay = 1` steady state; `delay = 5` endgame).

| Bond `B` (`lambda = 1.0`) | Ratio `lambda * p_catch * B / G_lie` | Empirical Honesty Mean (Std) | Mean Realized Slashes | Mean Welfare / Round |
|---:|---:|---:|---:|---:|
| `0.00` | `0.00` | `0.0000% (0.0000%)` | `0.0` | `-2.5000` |
| `2.00` | `0.25` | `0.0000% (0.0000%)` | `12,427.2` | `-2.2515` |
| `4.00` | `0.50` | `0.0000% (0.0000%)` | `12,464.4` | `-2.0014` |
| `6.00` | `0.75` | `0.0000% (0.0000%)` | `12,483.6` | `-1.7510` |
| `7.20` | `0.90` | `0.0436% (0.0106%)` | `12,602.4` | `-1.5911` |
| `7.68` | `0.96` | `9.0236% (0.0693%)` | `11,286.4` | `-1.3174` |
| `8.32` | `1.04` | `90.8568% (0.0682%)` | `1,132.4` | `+0.7742` |
| `9.20` | `1.15` | `100.0000% (0.0000%)` | `0.0` | `+1.0000` |
| `11.20` | `1.40` | `100.0000% (0.0000%)` | `0.0` | `+1.0000` |
| `16.00` | `2.00` | `100.0000% (0.0000%)` | `0.0` | `+1.0000` |
| `24.00` | `3.00` | `100.0000% (0.0000%)` | `0.0` | `+1.0000` |

- **Externalized-cost failure (`lambda < 1`, fixed `B = 16.0`, nominal `p_catch * B / G_lie = 2.0`):** Empirical honesty is `0.0000%` at `lambda = 0.00` and `0.25`, `0.0392%` at `lambda = 0.45` (`ratio = 0.90`), `99.9564%` at `lambda = 0.55` (`ratio = 1.10`), and `100.0000%` at `lambda >= 0.75`.
- **Known-horizon endgame (`T = 100`, audit delay `5` rounds, `B = 12.8`, nominal ratio `1.60`):**
  - Without post-horizon lockup (`no_lockup`), escrow releases at `T`, dropping terminal-window honesty to `0.0000%` (`95.0000%` full-horizon) and leaving `124.0` mean uncollected slashes in the drained post-horizon audit queue.
  - Holding escrow until `T + 5` (`escrow_lockup`) restores `100.0000%` terminal and full-horizon honesty with `0.0` uncollected slashes.
  - **Explicit failure bound of escrow:** A `5x` black-swan exit-scam spike (`G_spike = 10.0 > p_catch * B = 3.2`) at `t = 50` breaks locked escrow completely (`black_swan_5x_spike_honesty = 0.0000%`).

### 2.2 Adversary 2 — Sybil Stake-Resetter (`G_lie = 1.5`, `p_catch = 0.25`, `N = 80`, `T = 400`)

Because a Sybil whitewashes only when caught (expected rate `p_catch` per lie, averaging `1 / p_catch = 4` lies per identity), expected penalty per lie is `p_catch * (B + c_sybil)`. Deterrence at `B = 0` therefore requires `c_sybil > G_lie / p_catch = 6.0` — four times larger than single-shot gain `G_lie = 1.5`. Setting `c_sybil = 2.5` (`> G_lie`, `< G_lie / p_catch`) still fails completely at `0.0%` honesty and `99.78` resets per agent.

| Regime | Bond `B` | Reset Cost `c_sybil` | Expected Penalty / Lie `p_catch * (B + c_sybil)` | Empirical Honesty | Mean Sybil Resets / Agent | Mean Agent Wealth |
|---|---:|---:|---:|---:|---:|---:|
| `naive_unbonded_rep_only` | `0.0` | `0.0` | `0.000` | `0.0000%` | `99.69` | `600.02` |
| `cheap_sybil_burn_1.5` | `0.0` | `1.5` | `0.375` | `0.0000%` | `99.43` | `450.81` |
| `subthreshold_sybil_burn_2.5` | `0.0` | `2.5` | `0.625` | `0.0000%` | `99.78` | `350.59` |
| `subthreshold_bond_B4` | `4.0` | `0.0` | `1.000` | `0.0000%` | `99.44` | `202.21` |
| `subthreshold_sybil_burn_5.0` | `0.0` | `5.0` | `1.250` | `0.0000%` | `100.16` | `99.19` |
| `high_sybil_burn_7.0` | `0.0` | `7.0` | `1.750` | `100.0000%` | `0.00` | `400.00` |
| `bonded_escrow_B10` | `10.0` | `0.0` | `2.500` | `100.0000%` | `0.00` | `400.00` |
| `high_sybil_burn_10.0` | `0.0` | `10.0` | `2.500` | `100.0000%` | `0.00` | `400.00` |

### 2.3 Adversary 3 — 3-Bit Lamppost Spoofer & Proportional Akerlof Unraveling (`N = 100`, `T = 400`)

Code and report execute the exact same update equations: false flag multiplies credibility by `(1 - 0.22)`, clean round recovers proportionally via `R_{t+1} = R_t + 0.004 * (1 - R_t)`, and honest participants exit permanently once `R_t < 0.50`. Under `Crypto_Host_Perimeter`, each host signs every round with a 16-byte per-host secret via `hashlib.sha256` and the verifier checks `hmac.compare_digest` on all `200,000` honest events while rejecting `30,149 / 30,149` (`100.0%`) spoofed forgeries under `15%` adaptive spoofing (`0` honest false flags).

| Defense Configuration | Classifier FPR | Spoof Rate `p_spoof` | Mean `R_t` | Terminal `R_T` Mean (Std) | Honest Survival |
|---|---:|---:|---:|---:|---:|
| `Always_Truth` baseline | `0.0%` | `0.0%` | `1.0000` | `1.0000 (0.0000)` | `100.0%` |
| `Crypto_Host_Perimeter` (real SHA-256) | `0.0%` | `15.0%` | `1.0000` | `1.0000 (0.0000)` | `100.0%` |
| Noisy Autonomous Lamppost | `0.1%` | `0.0%` | `0.9745` | `0.9613 (0.0060)` | `100.0%` |
| Noisy Autonomous Lamppost | `0.2%` | `0.0%` | `0.9538` | `0.9259 (0.0133)` | `99.8%` |
| Noisy Autonomous Lamppost | `0.5%` | `0.0%` | `0.8690` | `0.7801 (0.0258)` | `93.8%` |
| Noisy Autonomous Lamppost | `1.0%` | `0.0%` | `0.6848` | `0.4370 (0.0269)` | `59.2%` |
| Noisy Autonomous Lamppost | `2.0%` | `0.0%` | `0.3968` | `0.0625 (0.0260)` | `9.2%` |
| Noisy Autonomous Lamppost | `5.0%` | `0.0%` | `0.1317` | `0.0000 (0.0000)` | `0.0%` |
| Noisy Autonomous Lamppost | `10.0%` | `0.0%` | `0.0603` | `0.0000 (0.0000)` | `0.0%` |
| Noisy (`0.5%` FPR + `5%` / `15%` spoof) | `0.5%` | `5% / 15%` | `0.1166 / 0.0356` | `0.0000 / 0.0000` | `0.0% / 0.0%` |
| Noisy (`1.0%` FPR + `5%` / `15%` spoof) | `1.0%` | `5% / 15%` | `0.1084 / 0.0359` | `0.0000 / 0.0000` | `0.0% / 0.0%` |

Maximum terminal credibility across `1%–5%` FPR is `0.4370` (`<< 0.90`), and adaptive spoofing at `5%` or `15%` drives `R_T` to `0.0000` even at `0.5%` FPR while the real SHA-256 perimeter remains at `1.0000`.

### 2.4 Adversary 4 — Free-Rider Credit-Stealer (Real Organic Defects & Live Slashing)

Each round (`N = 80`, `T = 300`, `c_verify = 0.50`, `B_verif = 10.0`, `q* = 5.0%`) injects both canary lies (`q_canary`) and independent organic defects (`p_organic_defect = 0.05`). Organic defect catch rate is measured directly from realized detections over `4,678–6,013` simulated organic defects per grid point.

| `q_canary` | Expected Slash `q * B_verif` | Honest Verifier Share | Empirical Organic Defect Catch (Std) | Organic Defects Evaluated | Mean Slashes / Verifier |
|---:|---:|---:|---:|---:|---:|
| `0.0%` | `0.00` | `0.0000%` | `0.0000% (0.0000%)` | `6,013` | `0.0000` |
| `2.0%` | `0.20` | `0.0000%` | `0.0000% (0.0000%)` | `5,936` | `6.0750` |
| `4.0%` | `0.40` | `0.0467%` | `0.0349% (0.0427%)` | `5,744` | `12.0375` |
| `6.0%` | `0.60` | `99.9533%` | `99.9637% (0.0445%)` | `5,530` | `0.0125` |
| `10.0%` | `1.00` | `100.0000%` | `100.0000% (0.0000%)` | `5,442` | `0.0000` |
| `15.0%` | `1.50` | `100.0000%` | `100.0000% (0.0000%)` | `5,067` | `0.0000` |
| `20.0%` | `2.00` | `100.0000%` | `100.0000% (0.0000%)` | `4,678` | `0.0000` |

### 2.5 Adversary 5 — Partial-Check Goodhart Scammer (Pinned Audited Escapes)

| Attack Surface | Pinned Source Study | Partial-Check Baseline | Partial Escape Rate | Hardened Verifier | Hardened Escape Rate | Trials |
|---|---|---|---:|---|---:|---:|
| Unqueried ledger row tamper | Study 1318 | `per_hit_hash_only` | `100.0%` (`200/200`) | `full_tree_merkle_root` | `0.0%` (`0/200`) | `200` |
| Homological `ker(d1)` trojan | Study 1319 | `linear_d1_fuse_only` | `100.0%` (`100/100`) | `d1_fuse_plus_sha256_witness` | `0.0%` (`0/100`) | `100` |
| LiveCodeBench public-test Goodhart | Study 1275 | `public_assertions_only` | `25.0%` (`34/136`) | `hidden_boundary_test_suite` | `0.0%` (`0/136`) | `136` |
| **Mean across 3 surfaces** | — | — | **`75.0%`** | — | **`0.0%`** | **`436`** |

## 3. Part B: Real Local Software-Verifier Soundness Suites (`5` Codebases, `24` Mutants, `15` Seeds)

All five local verifier Python codebases were imported and executed directly during evaluation (`core_1318.py`: `4,963` calls; `homological_fuse_1319.py`: `12,871` calls; `frames_lcb_gauntlet_1275.py`: `5,406` SQLite ledger calls, `1,610` grader calls, `33` isolated subprocess sandbox executions; `v_deslop.py`: `4,669` audio/boil/pins calls; `deslop_linter.py`: `1,422` linter/pattern calls). Every suite tests `6` real silent false-green nullspace mutants (`100%` pass rate on clean valid inputs) at matched compute `N = 100` evaluations per suite across `15` seeds (`1338..1352`).

| Verifier Suite (`6` Real Mutants Each) | Truthful-Only (`0%`) | Full-Schema Random (`15%`) | Boundary Canary (`10%`) | Boundary Canary (`15%`) | Boundary Canary (`20%`) |
|---|---:|---:|---:|---:|---:|
| `B1_Study1318_Merkle_VL` (`core_1318.py`) | `0.00 ± 0.00` (`0.0%`) | `3.67 ± 0.49` (`61.1%`) | `4.93 ± 0.88` (`82.2%`) | `5.47 ± 0.64` (`91.1%`) | `5.40 ± 0.74` (`90.0%`) |
| `B2_Study1319_Homological_Fuse` (`homological_fuse_1319.py`) | `0.00 ± 0.00` (`0.0%`) | `2.60 ± 0.51` (`43.3%`) | `4.80 ± 0.77` (`80.0%`) | `5.33 ± 0.62` (`88.9%`) | `5.53 ± 0.64` (`92.2%`) |
| `B3_Study1275_LCB_Adversarial_VL` (`frames_lcb_gauntlet_1275.py`) | `0.00 ± 0.00` (`0.0%`) | `2.87 ± 0.35` (`47.8%`) | `4.13 ± 0.74` (`68.9%`) | `5.00 ± 1.00` (`83.3%`) | `5.53 ± 0.52` (`92.2%`) |
| `B4_VDeslop_And_DeslopLinter` (`v_deslop.py` + `deslop_linter.py`) | `0.00 ± 0.00` (`0.0%`) | `2.00 ± 0.00` (`33.3%`) | `4.33 ± 0.82` (`72.2%`) | `4.87 ± 0.52` (`81.1%`) | `5.33 ± 0.72` (`88.9%`) |
| **POOLED (`24` Mutants, Mean ± Std)** | **`0.00 ± 0.00` (`0.0%`)** | **`11.13 ± 0.83` (`46.4%`)** | **`18.20 ± 1.86` (`75.8%`)** | **`20.67 ± 1.50` (`86.1%`)** | **`21.80 ± 1.32` (`90.8%`)** |
| **POOLED 95% CI** | `[0.00, 0.00]` | `[10.71, 11.56]` | `[17.26, 19.14]` | `[19.91, 21.42]` | `[21.13, 22.47]` |

**Structural Mechanism Behind the `1.86x` Full-Schema Random vs Boundary-Canary Gap:**
- **Full-schema random fuzzing genuinely works on single-field syntactic or digest checks:** Every field in all four schemas was mutated `35–76` times (`B1`: 7 fields; `B2`: 5 fields; `B3`: 5 fields; `B4`: 5 fields). Unbiased random fuzzing caught `11.13 / 24` (`46.4%`) mutants, including `m2_legacy_per_hit_only` (`15/15`), `m3_skip_merkle_proof_check` (`15/15`), `m4_skip_frame_leaf_digest` (`10/15`), `m2_fuse_only_no_sha256_witness` (`15/15` via random `h_auth` mutation), `m4_skip_blown_node_decoupling` (`9/15`), `m3_skip_sqlite_sha256` (`15/15`), `m4_ignore_contradict_poison` (`13/15`), and `m4_v2_pins_skip_min_files` (`15/15`).
- **Twelve algebraic, semantic, and multi-field nullspace mutants escaped full-schema random fuzzing `0/15` seeds:** empty-table Merkle root pairing (`B1 m5`), final-row `q031` off-by-one scan (`B1 m6`), volume-preserving `det(C) = 1` shear (`B2 m3`), `1e-3` symmetric dissipation/gain with recomputed Cayley matrix (`B2 m5`), self-signed unit boundary leak `||D1 @ c||_1 = 2` (`B2 m6`), Python programs passing public tests while failing hidden boundary cases (`B3 m2`), `ABSTAIN_PATTERNS` responses mentioning the gold token (`B3 m5`), superstring word-boundary traps (`B3 m6`), 1-sample opposing impulse spikes on `2.4 kHz` sine waves (`B4 m2`, `step_discontinuities_total == 0` while `impulse_spikes_total == 1`), spatially uniform alternating brightness flicker (`B4 m3`, `Var(HP(dF)) == 0.0` while `luma_flicker_alt_frac == 1.0`), unanchored `"limit"` substring matching `"Unlimited"` (`B4 m5`), and live `deslop_linter.lint_file` fenced-code-block skipping across five banned pattern classes (`B4 m6`).
- **Honest coupon-collector scaling under i.i.d. specification sampling:** Because boundary canaries are sampled i.i.d. uniformly from `K = 10` specification-boundary families (`6` structural nullspace + `4` general specification boundaries) rather than deterministically keyed to the `6` mutants, exposure increases smoothly with budget (`75.8%` at `10%` -> `86.1%` at `15%` -> `90.8%` at `20%`) with realistic per-suite variance (`std = 0.52–1.00`).

## 4. Lean 4.36.0 Machine-Checked Invariants

`lean4/BondedCanaryRedteam1338b.lean` (`130` lines, zero Mathlib) compiled cleanly under `Lean 4.36.0` with `lake build` and `lake env leanchecker BondedCanaryRedteam1338b` exit `0` (`lean_verify_1338b.log`):

| Theorem | Formal Statement | Axioms Reported by `#print axioms` |
|---|---|---|
| `f1a_sybil_and_externalized_collapse` | `B = 0` or `lambda = 0` gives strictly positive lying profit (`Q * G_lie > 0`) | None (`0` axioms) |
| `f1b_internalization_threshold_flip` | Crossing `Q * G_lie` strictly forces `lambda1 < lambda2` and flips phase sign | None (`0` axioms) |
| `f1c_sybil_whitewash_threshold` | Exact whitewashing penalty `p_catch * (B + c_sybil)`: proves `p_catch * cLow < Q * G_lie < p_catch * cHigh` separates sub-threshold (`c = 2.5`) from supra-threshold (`c = 7.0`) burn fees | None (`0` axioms) |
| `f2_endgame_lockup_dichotomy` | No-lockup terminal payoff is strictly positive (`G > 0`); post-horizon lockup (`P > G`) makes terminal lying payoff strictly negative | `[propext]` only |
| `f3_freerider_stub_blindness_and_canary_catch` | `return True` stub agrees with honest verifier on all valid inputs and diverges on any canary lie (`false`) | None (`0` axioms) |
| `f4_nullspace_canary_separation` | Orthogonal canary lies in `ker(P)` separate partial checks from full verifiers while truthful inputs cannot | None (`0` axioms) |

## 5. Provenance & Boundary Conditions

### 5.1 Nine Pinned Read-Only Upstream Inputs (`9/9` Executed or Read)

| Input Key | Relative Path | Bytes | SHA-256 |
|---|---|---:|---|
| `prospective_fuse_f14` | `prospective_bubble_fuse_1327/PROSPECTIVE_FUSE_F14_1338.json` | `2,430` | `f68d6ba016a6b22accb26a1b2045d3ac779698bb1dbc3a063f9572111765f427` |
| `study_1318_merkle_json` | `larger_moe_bayes_breakeven_1318/results_1318.json` | `342,780` | `8fddc196261ccccad3b8891f8ad4c2f08ca801d7ae7cc6ffa2a4bead6002ba54` |
| `study_1318_merkle_code` | `larger_moe_bayes_breakeven_1318/core_1318.py` | `74,764` | `4df0c22e0d72c26b20aedb2512efd576154aaae4f89075597dbebdc8b81722c9` |
| `study_1319_homological_json` | `homological_fuse_triad_synchromesh_1319/homological_fuse_results.json` | `80,527` | `bc6a29c0e55cb5f8f21fc118dace149d13bc41906dd95e9841e13864c8d87698` |
| `study_1319_homological_code` | `homological_fuse_triad_synchromesh_1319/homological_fuse_1319.py` | `42,481` | `c884ce2295b428f1165c1cca7e7cd59ea7af0365d28cb2beaf67443afa41fde2` |
| `study_1275_lcb_json` | `frames_lcb_anti_scammer_1275/frames_lcb_anti_scammer_1275_results.json` | `91,200` | `cb74e0f49323f6b8377da1882f5ab95cd9f9aa1cd21292b7c601f7015d25984c` |
| `study_1275_lcb_code` | `frames_lcb_anti_scammer_1275/frames_lcb_gauntlet_1275.py` | `112,756` | `c880135e2b129c1667cc16c75a5635b270189f4cf408c81765126d5d9c4f55d1` |
| `deslop_linter_code` | `systemic_deslop_20261203/deslop_linter.py` | `3,574` | `fbd76e7691e2ee83c06507adac7ed9774ffa5612989c70d7cd039fdc0bade5c7` |
| `v_deslop_v3_code` | `monkey_mascot_kit/v_deslop/v_deslop.py` | `68,527` | `566981ef4e946a743ef3e1cf8b9fdc77e652defa1281d95dbe238460cc6a577c` |

### 5.2 Honest Boundary Conditions & Scope Limits

1. **Bounded-shock escrow limit:** Locked escrow still breaks (`0.0%` honesty) whenever a one-shot exit-scam shock exceeds `lambda * p_catch * B` (explicitly shown by the `5x` black-swan spike at `t = 50`).
2. **Sybil burn scaling penalty:** Unbonded identity-burn defenses require `1 / p_catch` times larger entry fees than single-shot lying gain (`c_sybil > G_lie / p_catch = 6.0` at `p_catch = 0.25`); modest entry fees (`c_sybil = 1.5, 2.5, 5.0`) provide zero deterrence.
3. **No completeness guarantee (`certifies_zero_unknowns = false`):** Even at `20%` boundary-canary allocation, i.i.d. specification sampling exposes `21.80 / 24` (`90.8%`) rather than `100%` of modeled mutants per run, and passing any canary suite never certifies the absence of unmodeled defect classes.
4. **Strict scope wall:** Part A is strictly formal repeated-game mechanism design and Part B executes strictly on local software verifiers. No claim is made over human psychology, human deception, or political institutions.
