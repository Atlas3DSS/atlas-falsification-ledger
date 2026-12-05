# CEGIS v2 Empirical Falsification of Good-Turing Missing Mass, `ker(Pi)` Self-Coverage Blindness, and Blind Orthogonal `Pi_perp` Holdout (Study 1328b)

## Verdict Summary

Fixing all five methodological blockers from Audit #316 (`[B1]`–`[B5]`) reversed every empirical verdict from Study 1328 on the exact same frozen 273-row historical audit ledger (`52` strict first-pass R1 failure/blocker events, `137` coverage-bearing audited runs, `0` synthetic data, `0` GPUs, `n_perm = 10,000`, `n_boot = 1,000`, `certifies_zero_unknowns = false`).

| Shot / Gate | CEGIS v2 Primary Result (95% CI) | Threshold | CEGIS v2 Verdict | v1 -> v2 Shift |
|---|---|---|---|---|
| **Shot 1: Good-Turing Missing Mass `P_0(t)`** | Open cumulative `P_0(52) = 0.2308` (`N_1 = 12`, `N_2 = 2`, `S_obs = 21`, `Chao1 >= 57.0`), cum MK `tau_b = -0.6392`, `p = 1.55e-10`, TS slope `-0.005591` (`[-0.007360, -0.004155]`); **rolling `w = 15` MK `tau_b = +0.1250`, `p = 0.2050`, TS slope `0.0000` (`[0.0000, +0.004014]`)** | Both cumulative and rolling negative (`p < 0.05`, upper CI `< 0`) | **PARTIAL_INTERMEDIATE** | `CONFIRMED_DECAY` -> `PARTIAL_INTERMEDIATE` |
| **Shot 2: `ker(Pi)` Self-Coverage Blindness** | `>= 95.0%` min per-file coverage (`n = 110`): hard blocker rate `11 / 110 = 10.00%` (`[5.68%, 17.02%]`); strict `FAIL`-only `6 / 110 = 5.45%` (`[2.52%, 11.39%]`); Spearman `rho = -0.0167` (`p = 0.8540`, `n_perm = 10,000`); Fisher `OR = 0.3462` (`p = 0.4595`) | Confirm `>= 30.0%`; collapse flat `< 15.0%` | **FALSIFIED_COLLAPSE_FLAT** | `CONFIRMED_KER_PI_BLIND` -> `FALSIFIED_COLLAPSE_FLAT` |
| **Shot 3: Blind 70/30 Orthogonal `Pi_perp` Holdout** | Train (`n = 36`, rows `<= 186`) in-sample catch `16 / 36 = 44.44%`; **Blind Last-30% (`n = 16`, rows `>= 198`) overall catch `2 / 16 = 12.50%` (`[3.50%, 36.02%]`)**; Det-Primary `1 / 5 = 20.00%` (`[3.62%, 62.45%]`); NoFloor-Primary `1 / 11 = 9.09%` (`[1.62%, 37.74%]`) | Confirm overall `>= 40.0%` & no-floor `<= 10.0%`; collapse flat `< 25.0%` | **FALSIFIED_COLLAPSE_FLAT** | `CONFIRMED_ORTHOGONAL_CATCH` -> `FALSIFIED_COLLAPSE_FLAT` |
| **Lean 4.36.0 Formal Kernel (`117` lines)** | Theorems `K1`, `K2`, `K3` (`[propext]`-only); concrete witness `witness_k1_k2_k3` (`0` axioms); zero Mathlib, `lake build` and `leanchecker` pass | `<= 150` lines, zero `sorryAx` / `Classical.choice` / `Quot.sound` | **VERIFIED** | Unchanged (`VERIFIED`) |

![Study 1328b CEGIS v2 Four-Panel Empirical Results](../figures/fig_audit_kernel_good_turing_1328b.png)

---

## 1. Provenance and Remediation of Audit #316 Blockers (`[B1]`–`[B5]`)

Study 1328b operates on the exact same frozen first-273-row historical prefix of the lab audit ledger (raw source prefix SHA-256 `ec842061173edd052404fcb855a970385eb041b01d0694702d777cc2e6ed2698`, prior to Study 1328 so self-referential audit rows are excluded), materialized as a deterministically scrubbed, zero-leak snapshot (`ledger_snapshot_1328b.json`, `529,516` bytes, SHA-256 `9beb250b77dc44210fcef9e6d3a1b2d90dc8c44df031e841ae7effaad5c1e5c6`). Independent verification confirmed `0` metric divergence between raw `ledger[:273]` and `ledger_snapshot_1328b.json` across all three shots, and dual in-process plus cross-host JSON replays matched byte-for-byte (`d0964dfd91694eadbb541de05ab0349da010b3ba2ff8bfef3aa0747840005c25`).

All five Audit #316 blockers were resolved prior to locking `PRE_REGISTERED_1328b.md` and `PRE_EXECUTION_CODE_SHA256.txt` (`2026-12-05T20:22:28Z < 2026-12-05T20:22:39Z` job start):

1. **`[B1]` Case-sensitive PNG tokens & clause-level negation filtering:** PNG chunk regexes match `\b(?:tEXt|zTXt|iTXt)\b` case-sensitively; failure descriptions are split into clauses and passing summaries (`0 overlaps`, `0 PNG text chunks`, `0 P0/P1 blockers`, `DESLOP/HYGIENE passed`, `ZERO_PRAGMA_OK`) are dropped before tagging. Regression rows `206`, `249`, and `255` receive zero false mechanical tags.
2. **`[B2]` Anchored status classification, base-track deduplication, and min-file coverage:** Leading-prefix classification removes all `57` mislabeled `PASS`-family rows from the blocker stream (`89` `CLEAN_PASS`, `113` `PASS_WITH_CAVEATS`, `6` `PASS_BLOCKED_PUBLIC`, `34` `FAIL_OR_REJECTED`, `12` `DEV_PRELAUNCH_DEFECT`, `9` `PARTIAL`, `10` `SCIENTIFIC_NEGATIVE_OR_DIAG` -> `52` strict first-pass R1 blocker events). Base-track normalization strips revision suffixes (`1321b_r2 -> T1321`), excludes Round-2+ `PASS` closeouts, and extracts strict minimum per-file coverage (`min(vals)`).
3. **`[B3]` Zero holdout taxonomy leakage:** All eight post-cutoff bespoke literals from Audit #316 were deleted; an automated pre-execution unit test verifies zero non-primitive holdout-only patterns in `COARSE_CLASS_RULES`.
4. **`[B4]` Non-tautological Shot 3 no-floor evaluation:** Ground-truth primary stratum (`NO_FLOOR_PRIMARY` vs `DETERMINISTIC_FLOOR_PRIMARY`) is assigned independently of the First-70%-trained mechanical `Pi_perp` detector. On the real blind holdout, `1 / 11` (`9.09%`, row `247`) of `NO_FLOOR_PRIMARY` failures triggered a secondary mechanical check (`COVERAGE_PRAGMA_MOCK_GAP`), proving empirically and in unit tests that `n_no_floor_primary_caught > 0` is reachable (`0` dead code).
5. **`[B5]` Exact permutation parity & public-share hygiene:** `n_perm = 10,000` and `n_boot = 1,000` match identically across pre-registration, code, JSON, and report; workspace hygiene scans `HYGIENE_OK` (`0` clutter, `0` leaks, `ZERO_PRAGMA_OK`) and `deslop_linter` scans `DESLOP_LINT_PASS` (`0` issues).

---

## 2. Why Every Verdict Reversed After Removing Confounds

### Shot 1: Good-Turing Missing Mass `P_0(t)` -> `PARTIAL_INTERMEDIATE`

Removing `57` mislabeled `PASS`-family rows and `(?i)tEXt` false hits reduced the first-pass R1 blocker stream from `100` to `52` events (`n = 48` post-warmup). Cumulative open `P_0(t)` still declines (`S_obs = 21`, `N_1 = 12`, `N_2 = 2`, final `P_0(52) = 0.2308`, `Chao1 >= 57.0`, cumulative MK `tau_b = -0.6392`, `p = 1.55e-10`, Theil-Sen slope `-0.005591` `[-0.007360, -0.004155]`). However, the local rolling `w = 15` missing mass no longer decays (`tau_b = +0.1250`, `Z = +1.2675`, `p = 0.2050`, Theil-Sen slope `0.0000` `[0.0000, +0.004014]`), rebounding above `0.50` over `t = 40..52` as fresh failure signatures appear. Coarse primary classes exhibit the same split (`S_obs = 13`, final `P_0 = 0.0577`, `Chao1 >= 17.5`, cumulative `p = 1.23e-15`, rolling `p = 0.1719`).

### Shot 2: `ker(Pi)` Self-Coverage Blindness -> `FALSIFIED_COLLAPSE_FLAT` (With a `50%` Caveat Nuance)

Across `137` coverage-bearing audited rows using strict minimum per-file coverage, `110` achieved `>= 95.0%` and `27` fell below `95.0%`:

| Minimum Per-File Coverage Stratum | `n` | Clean Pass | Pass w/ Caveats | Pass Blocked Public | Strict `FAIL` | Hard Blocker (`Fail + PubNo`, 95% CI) |
|---|---:|---:|---:|---:|---:|---|
| `>= 95.0%` | `110` | `44` (`40.00%`) | `55` (`50.00%`) | `5` (`4.55%`) | `6` (`5.45%`) | **`11 / 110 = 10.00%`** (`[5.68%, 17.02%]`) |
| `< 95.0%` | `27` | — | — | — | — | `1 / 27 = 3.70%` (`[0.66%, 18.28%]`) |

- On the pre-registered primary gate (hard R1 blockers at `>= 95%`), the rate is **`10.00%`** (`5.45%` for strict `FAIL`-only), falling below the `< 15.0%` collapse-flat threshold (`Spearman rho = -0.0167`, `p = 0.8540` over `10,000` permutations; Fisher `2x2` `[[99, 11], [26, 1]]`, `OR = 0.3462`, `p = 0.4595`). High self-coverage did **not** exhibit the `>= 30%` hard-blocker rate claimed in v1; v1's `35.63%` figure was an artifact of counting `26` `PASS`-family rows as blockers.
- **Secondary diagnostic nuance:** Non-clean outcomes (`Pass w/ Caveats + Hard Blockers`) still occur on **`66 / 110 = 60.00%`** (`[50.66%, 68.67%]`) of `>= 95%` runs (`55` pass with non-blocking caveats `[A1]`/`[C1]`), while clean-pass status shows a modest positive correlation with minimum coverage (`Spearman rho = +0.2205`, `p = 0.0115`, `n_perm = 10,000`).

### Shot 3: Blind 70/30 Orthogonal `Pi_perp` Holdout -> `FALSIFIED_COLLAPSE_FLAT`

Splitting the `52` strict first-pass R1 blockers chronologically at `70/30` places `36` training events in rows `<= 186` and `16` blind holdout events in rows `>= 198`:

| Active First-70% `Pi_perp` Check | First-70% Train Hits (`n = 36`) | Blind Last-30% Holdout Hits (`n = 16`) |
|---|---:|---:|
| `DEAD_LOOP_HARDCODE_AST` | `7` | `0` |
| `SEAL_CHRONOLOGY_PROVENANCE` | `6` | `1` |
| `BOUNDARY_CLAMP_FINITE_NUM` | `1` | `0` |
| `COVERAGE_PRAGMA_MOCK_GAP` | `1` | `1` |
| `NUMERIC_PARITY_TABLE_UNIT` | `1` | `0` |
| `PLOT_OVERLAP_LAYOUT_CLIP` | `1` | `0` |

- **First-70% in-sample catch:** `16 / 36 = 44.44%` (`[29.54%, 60.42%]`).
- **Blind Last-30% overall catch:** **`2 / 16 = 12.50%`** (`[3.50%, 36.02%]`), dropping below the `< 25.0%` collapse-flat gate.
- **Stratified blind holdout:** `DETERMINISTIC_FLOOR_PRIMARY` catch `1 / 5 = 20.00%` (`[3.62%, 62.45%]`); `NO_FLOOR_PRIMARY` catch `1 / 11 = 9.09%` (`[1.62%, 37.74%]`).
- **Mechanism (regime drift, not static failure stationarity):** First-70% failures were concentrated in early AST/hardcode (`7`) and provenance/seal (`6`) defects, with `0` `LINK_LEAK_HYGIENE_SCRUB` events (leaving that check inactive in First-70%). When the lab transitioned into public-release publishing in rows `>= 198`, `4 / 5` mechanical holdout failures were `LINK_LEAK_HYGIENE_SCRUB` (`rows 198, 235, 246, 272`) and `11 / 16` were semantic, behavioral, security, or unmodeled `NO_FLOOR_PRIMARY` failures. Static `Pi_perp` checklists trained strictly on past failures failed to generalize across a regime shift.

---

## 3. Formal Kernel and Software Verification

- **Lean 4.36.0 (`lean4/AuditKernelGoodTuring.lean`, `117` lines, zero Mathlib):** Standalone `lake build` and `lake env leanchecker AuditKernelGoodTuring` succeeded (`lean_verify_1328b.log`); `#print axioms` reports `[propext]` only for `K1`, `K2`, and `K3`, and `0` axioms for `witness_k1_k2_k3`.
- **Isolated Pragma-Free Coverage:** `5 / 5` tests passed (`97.55%` combined: `build_clean_snapshot_1328b.py` `95.74%`, `audit_kernel_core_1328b.py` `97.98%`, `run_audit_kernel_1328b.py` `95.74%`, `plot_audit_kernel_1328b.py` `97.54%`; `ZERO_PRAGMA_OK`, `0` AST mocks).
- **Figure Audit (`fig_audit_kernel_good_turing_1328b.png`):** `4800 x 3300` px (300 DPI), `layout_clean = true` (`0` issues across all `92` visible texts), `0` PNG text metadata chunks (`['IDAT', 'IEND', 'IHDR']`), byte-exact same-host regen, verified mutated-JSON reactivity, and direct visual inspection clean.

---

## 4. Limitations

1. **Smaller clean sample (`N = 52`):** Stripping misclassified `PASS`-family rows reduces the holdout to `n = 16`, widening Wilson 95% CIs (`[3.50%, 36.02%]` overall catch; `[1.62%, 37.74%]` no-floor catch).
2. **Regime non-stationarity:** Early rows (`<= 186`) reflect internal engineering builds whereas later rows (`>= 198`) include public-release audits; adaptive online `Pi_perp` updates could perform better than a static First-70% frozen rule set, which remains untested here.
3. **Non-certification scope:** `certifies_zero_unknowns = false`. Neither `>= 95%` line coverage nor static retrospective `Pi_perp` checks certify absence of novel failure regimes.
