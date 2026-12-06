# Study 1330: Stage-2 30-Day Prospective Real-World Wave — Day-0 Anchor Lock Report

- **Protocol ID:** `prospective_stage2_30day_wave_1330`
- **Status:** **DAY-0 ANCHOR LOCKED** (`is_prospective_evaluation = false`; zero future events scored at lock time)
- **Epistemic Prior:** `ASSUME_FALSE`; `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true`
- **Execution:** Pure 16-thread CPU worker (`CUDA_VISIBLE_DEVICES=""`, zero GPU, zero LLMs, zero mocks, `3.279s` live read-only Day-0 collection; lock timestamp `2026-12-05T20:43:55Z` strictly precedes live anchor execution `2026-12-05T20:44:12Z`)

## 1. Live Day-0 Cryptographic Anchor & Future Evaluation Windows

The Day-0 collector queried strictly whitelisted read-only public endpoints (`eth_getBlockByNumber`, English Wikipedia Action API + Wikimedia REST Pageviews, Snapshot Public GraphQL) with `assert_no_raw_addresses` enforced on all serialized outputs.

| Field | Locked Day-0 Value |
|---|---|
| Ethereum Finalized Block `B_0` | **`26,566,357`** (`2026-12-05T20:25:59Z`, Unix `1796502359`) |
| Ethereum Anchor Hash | `0x328a20a9156d7fb6b4cc1dd53ac933cc62c8959a1394666885e8e71b726e9c6d` |
| Ethereum Primary RPC | `https://ethereum-rpc.publicnode.com` (secondary `eth.llamarpc.com` unavailable at Day-0 lock; `crosscheck_hash_match = null`) |
| Ethereum Pre-`T_0` 10-Block Aggregate | `255.2` mean tx/blk, `49.29%` gas fullness, `0.655619` gwei base fee, `602,931.2` mean blob gas |
| Wikipedia Pre-`T_0` Aggregate (`<= 20:25:59Z`) | `100` recentchanges sampled (`1.0%` revert-tag share); prior UTC day (`2026-12-04`) **`179,204,191`** aggregate views |
| Snapshot 5-DAO Pre-`T_0` Aggregate (`<= 1796502359`) | `50` proposals (`aavedao.eth: 31`, `arbitrumfoundation.eth: 10`, `uniswapgovernance.eth: 5`, `ens.eth: 4`, `opcollective.eth: 0`), `13,873` aggregate votes, `1` active |
| Combined Day-0 Baseline SHA-256 Merkle Root | `37cd0f595ea111d58889cd6fb9003e83855329ead6c5220f4e5fe3abc7663470` (`clean_verified = true`, `tamper_caught = true`) |
| Blind Future Start (Safety Buffer `+7,200` blocks) | Ethereum **`B_start = 26,573,557`**; Wikipedia & Snapshot **`2026-12-06T00:00:00Z`** (`1796515200`) |

**Honest Day-0 Collection Disclosures:** (1) The optional secondary Ethereum RPC (`eth.llamarpc.com`) did not return a finalized block response during the 3.28s window, so Day-0 anchor hash verification rests on `ethereum-rpc.publicnode.com` (`crosscheck_hash_match = null`, independently reproducible against any mainnet archive node). (2) In `fetch_wiki_day0_snapshot`, `rcprop=ids|timestamp|tags|sizes|flags` omits `title`, so Wikipedia does not emit the `ns` key on `recentchanges` rows (`pre_t0_ns0_count = 0`, `pre_t0_ns4_count = 0`); total edit count (`100`), revert-tag share (`1.0%`), size deltas, and Merkle leaf hashes remain intact, and Day-3+ prospective collection should include `title` in `rcprop` if namespace splits are tracked separately.

![Study 1330 Day-0 calibration cadences, staged kill envelopes, Arm 2 cost envelope, and live snapshot telemetry](../figures/fig_prospective_wave_1330.png)

## 2. Strictly Pruned Arms & Audited Pre-Day-0 Calibrations

Zero parameters are hand-tuned. Every threshold is extracted programmatically from five audited prior JSON bundles pinned by SHA-256 in `BLOCK_ANCHOR_1330.json` (`BLOCK_ANCHOR_1309.json`, `results_1315.json`, `mvr2_pulse_cut_ratchet_results.json`, `results_1326.json`, `results_1328b.json`). Mechanisms falsified in prior studies (static `2.6`-sigma triggers, EWMA without dead-man heartbeat, unbounded timescale-separation beating, `8.5x` always-on tripwire ridge-rider, blind unstripped EOA `N_eff` downscaling, and scalar-only monitoring without Merkle verification) are explicitly banned.

| Substrate | Study 1315 Audited Cells | Median `lambda` (`/hr`) | Arm 0 `f0` (`/hr`) | Arm 1/2 Dead-Man `f_dm` (`/hr`) | Dead-Man Max Silence (`hr`) | EWMA Shock Ratio |
|---|---:|---:|---:|---:|---:|---:|
| `ETH` | `16` | `77.103754` | `6.026029` | `0.903904` | `1.1063` | `2.0000x` |
| `SNAPSHOT` | `13` | `0.255367` | `0.948293` | `0.142244` | `7.0302` | `2.0909x` |
| `WIKI` | `63` | `0.027585` | `0.204672` | `0.041667` | `23.9998` | `2.0000x` |

- **Arm 0 (`Baseline_Monad`):** Stationary $\sqrt{\lambda}$ cadence at `1.00x` reference cost (`Study 1315` pulse-frequency scaling law `beta = 0.499123`, `R^2 = 0.999655`).
- **Arm 1 (`Patched_3Channel`):** Causal sliding EWMA (`halflife = 6.0 hr`) + per-source independent dead-man heartbeat (`0` cross-source masking; `26.35x` downtime reduction in Study 1321b Cut 5) + SHA-256 Merkle integrity channel (`100%` Trojan catch, `0%` FP in Studies 1321b Cut 7 and 1326 Killshot F).
- **Arm 2 (`Adaptive_AsyncMonad_SparseSyncDiad`):** Quiet hum at exact `1.00x` Async Monad cost; escalates to bounded `2.00x` Sync-Diad counterfactual cross-verification solely on sliding EWMA shock, per-source dead-man miss, or Merkle mismatch; collapses back to `1.00x` Monad on resolution or at the `<= 25%` duty-cycle cap (`<= 1.25x` total cost ceiling).

## 3. Staged Monotone Open Falsifiers (Days 3, 7, 14, 30)

All four future evaluation windows begin strictly after `B_start = 26,573,557` and `2026-12-06T00:00:00Z`. Once any challenger trips a kill rule at checkpoint $k$, it transitions permanently to `COLLAPSED_FLAT` for all $j \ge k$ while surviving arms continue scoring through Day 30.

| Checkpoint | ETH Closing Block (`span`) | Web / DAO Closing UTC | Arm 1 Max Cost | Arm 2 Max Cost | Max p95 Lag Ratio | Arm 2 Max Duty | Merkle / Dead-Man Misses |
|---|---|---|---:|---:|---:|---:|---:|
| **Day 3** | `26,595,156` (`21,600`) | `2026-12-09T00:00:00Z` | `2.50x` | `2.00x` | `1.25x` | `40.0%` | `0` / `0` (`FP <= 5%`) |
| **Day 7** | `26,623,956` (`50,400`) | `2026-12-13T00:00:00Z` | `2.00x` | `1.60x` | `1.10x` | `35.0%` | `0` / `0` (`FP <= 5%`) |
| **Day 14** | `26,674,356` (`100,800`) | `2026-12-20T00:00:00Z` | `1.75x` | `1.40x` | `1.00x` | `30.0%` | `0` / `0` (`FP <= 5%`) |
| **Day 30** | `26,789,556` (`216,000`) | `2027-01-05T00:00:00Z` | `1.50x` | `1.30x` | `0.90x` | `25.0%` | `0` / `0` (`FP <= 5%`) |

- **Day-30 Up-Ratchet Bar:** Survive all four checkpoints with `0` kill-rule trips AND achieve `>= 20%` lower shock p95 lag (`<= 0.80x`) OR `>= 20%` lower combined cost (`<= 0.80x`) vs Arm 0 on `>= 2/3` live substrates with paired block-bootstrap 95% CI upper bound `< 1.0`.
- **Open-Falsifier Good-Turing `P_0` Tracker (Study 1328b prior: `P_0 = 0.230769`, `Chao1 = 57.0`):** Initialized cleanly at Day-0 (`n_events = 0`, `DAY0_ZERO_FUTURE_EVENTS_PENDING`). Resolves `DECAYING_TAIL` at Day 14/30 only if rolling `W = 15` Mann-Kendall `tau_b < 0` (`p < 0.05`) AND final rolling `P_0 <= 0.15`; otherwise resolves `OPEN_ARRIVAL_PERSISTS`.

## 4. Formal Verification & Day-0 Self-Check Evidence

- **Lean 4.36.0 (`lean4/ProspectiveWave1330.lean`, `114` lines, zero Mathlib):** `lake build` and `lake env leanchecker ProspectiveWave1330` pass with zero warnings (`lean_verify_1330.log`). Theorem `w1_monotone_irreversible_collapse` depends on zero axioms; `w2_survivor_isolation`, `w3_per_source_deadman_isolation`, `w4a_arm2_exact_cost_identity`, and `w4b_sparse_diad_cost_envelope` depend strictly on `[propext]`.
- **Day-0 Deterministic Dry-Run (`day0_dryrun_1330.json`):** Across 8 baseline/self-check windows (6 quiet + 2 injected shock/dead-man tests; explicitly labeled `is_prospective_evaluation = false`), `Arm 1` and `Arm 2` catch `2/2` shocks (`SNAPSHOT` dead-man triggers independently without cross-source masking), `Arm 2` holds `1.25x` cost at `25.0%` duty cycle, Merkle verification passes clean payloads and catches `100%` mutations, and scorer replay is byte-exact (`scorer_replay_byte_exact = true`).
- **Offline Verification & Hygiene:** `6/6` zero-mock real-loopback HTTP tests pass with `>= 95%` strict zero-pragma coverage (`coverage_audit_1330.json`), `0` AST mock imports, `DESLOP_LINT_PASS` (`0` issues), `HYGIENE_OK` (`0` clutter, `0` leaks, `0` pragmas), and 300-DPI 4-panel PNG audit pass (`0` PNG metadata chunks, `0` text/data/legend/tick overlaps, byte-exact regen, mutation reactive).
