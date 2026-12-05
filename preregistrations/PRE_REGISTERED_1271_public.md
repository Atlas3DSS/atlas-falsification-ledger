> **Public Anti-Retcon Pre-Registration Lock — Study 1271**  
> - **Status:** `IN-FLIGHT (PRE-REGISTERED BEFORE RESULTS EXIST)`  
> - **Original Sealed Pre-Registration SHA-256:** `1b326cbd66c58d387c5bcbba84d732776e9c37a9fee8bc44ec759a7f998c4232`  
> - **Hardware Scope:** Lean 4.36.0 standalone zero-Mathlib proof + exact Fraction sweeps  
> - **Scrubbing Disclosure:** Internal hostnames, local mount paths, and scheduler handles were redacted deterministically for public publication; every scientific hypothesis, dataset SHA-256 pin, and falsification gate is preserved.

# Pre-Registered Protocol: Game-Theoretic Rollout & Adaptive Receipt Immune Containment (`1271`)

**Protocol Version:** `lean4-warlord-containment-mvg-mvd-1271-v1`  
**Scope Label:** `ANALYTIC_GAME_THEORETIC_ROLLOUT_MODEL_ONLY`  
**Zero-Unknowns Certification:** `false` (analytic game-theoretic rollout model only; explicitly not a sociological guarantee)  
**Toolchain Pin:** `leanprover/lean4:v4.36.0` (zero Mathlib, zero external packages, isolated `leanchecker` replay)  
**Anti-Slop Conciseness Budget:** Primary Lean module `WarlordContainment.lean` `<= 220` lines total, exposing `4` universally quantified theorems (`T1`–`T4`) plus `1` compact constructive both-sides witness (`W1`, `5 <= 6` primary declarations total, `0` private helper lemmas), `0` `sorry`/`admit`/`axiom`/`unsafe`/`implemented_by`/`extern`/`native_decide`/`partial`/`opaque`, and `0` `Classical.choice` dependencies (only subsets of `{propext, Quot.sound}`).

---

## 1. Four Pre-Registered Lean 4 Theorems and Witness

All algebraic models use exact cleared-denominator `Int` / `Bool` arithmetic over positive integer scales `S > 0`, `D > 1`, `rd > 0` (zero floating-point rounding in proofs):

| ID | Lean Declaration | Exact Mathematical Statement |
|---|---|---|
| **T1** | `warlord_win_iff_any_W1_to_W5` | Models short-term defection gain `rDefect`, verification friction `cVerify` vs adoption ceiling `bAdopt`, fail-closed adopter fraction `q / S`, detection probability `pDet / S`, rejection penalty `pCut`, sentinel count `m`, correlation `rho = rn / rd` vs diversity floor `mvg`, and unmeasured-hazard flag `u : Bool`. Defines cleared-denominator warlord spread `rWarlordNum / D` from exact channel excess terms `e1..e5` (`D > 1`). Proves universally: `D < rWarlordNum <-> (chanW1 \/ chanW2 \/ chanW3 \/ chanW4 \/ chanW5)` and `rWarlordNum < D <-> (~chanW1 /\ ~chanW2 /\ ~chanW3 /\ ~chanW4 /\ ~chanW5)`, where `W1`: unoffset positive defection at full adoption (`0 < rDefect /\ pDet * pCut * S <= rDefect * S^2`), `W2`: adoption friction exceeds ceiling (`bAdopt < cVerify`), `W3`: sub-critical deterrence (`0 < rDefect /\ q * pDet * pCut <= rDefect * S^2`), `W4`: correlated blind-spot capture (`m * rd < mvg * (rd + (m - 1) * rn)`), and `W5`: unmeasured hazard (`u = true`). |
| **T2** | `verified_efficiency_collapses_q_star` | Defines the exact integer rollout cliff `qStarMin rDefect pDet pCut S := if rDefect <= 0 then 0 else (rDefect * S^2) / (pDet * pCut) + 1`. Proves universally for `0 < S`, `0 < pDet`, `0 < pCut`: (a) when `0 < rDefect`, `1 <= qStarMin`, `q = 0` triggers `W3`, and `q >= qStarMin` eliminates `W3`; (b) when verified default is cheaper/easier (`rDefect <= 0` and `cVerify <= bAdopt`), `qStarMin = 0`, and for every `q >= 0` (including `q = 0`, zero central authority mandate), `chanW1 = false`, `chanW2 = false`, and `chanW3 = false`; (c) when additionally `chanW4 = false` and `u = false`, `rWarlordNum < D` holds at `q = 0`. |
| **T3** | `immune_containment_window_iff` | Couples cluster size `g` and inter-cluster distance `d` over window `[mvg, maxvg] x [mvd, maxvd]` (`0 < mvg <= maxvg`, `0 < mvd <= maxvd`, `0 < tDet`, `0 < vSpread`) to effective diversity `nEffCluster g`, broadcast/immunization time `tauImmunize`, spread time `tauSpread`, and effective rejection penalty `pCutEff`. Proves universally: (a) `g < mvg` collapses to King/Oligarch blind-spot capture (`nEffCluster g < mvg`, `W4`); (b) `maxvg < g` collapses to committee paralysis / human battery burnout (`tauSpread <= tauImmunize`); (c) `d < mvd` collapses to monoculture instant contagion (`rhoFull = true` and `tauSpread = 0`); (d) `maxvd < d` collapses to deaf warlord silos (`pCutEff = 0` and `tauSpread <= tauImmunize`); and (e) local novel formation (`W5`) is contained from spreading (`immuneContained = true`) **if and only if** `mvg <= g /\ g <= maxvg /\ mvd <= d /\ d <= maxvd /\ tauImmunize < tauSpread`. |
| **T4** | `irreducible_catastrophe_and_coercion_limits` | Explicitly proves both irreducible failure boundaries that defeat adaptive receipt containment even inside `[mvg, maxvg] x [mvd, maxvd]` and even under verified efficiency (`rDefect <= 0`, `cVerify <= bAdopt`): **(4a) Single-shot irreversible catastrophe:** whenever irreversible harm completes in `tauSingleShot <= tauImmunize`, containment fails (`containedWithLimits = false`); **(4b) Outside-protocol coercion (`W6`):** whenever external coercion (`coercion = true`) disables sentinels or severs the broadcast channel, effective sentinels drop below `mvg`, effective penalty drops to `0`, and containment fails (`containedWithLimits = false`). |
| **W1** | `w_rollout_window_and_limits` | Compact zero-axiom `decide` witness verifying all five `W1`–`W5` triggers vs clean containment, rollout cliff `q* > 0` vs `q* = 0` collapse, safe `(g, d)` interior vs all four surrounding failstates plus interior race-corner, and both irreducible boundaries (4a single-shot catastrophe and 4b `W6` coercion). |

---

## 2. Pre-Registered Exact-`Fraction` Phase Sweep and Visual Gates

1. **Exact-`Fraction` Sweep (`>= 10,000` grid checks, `0` failures):**
   - Dynamic `.lean` source audit (`<= 220` lines, `<= 6` primary declarations, `0` private lemmas, `0/11` comment- and string-stripped forbidden tokens).
   - Exact `fractions.Fraction` sweeps over:
     - `T1`: full 5-channel `W1`–`W5` truth table and cleared-denominator `R_warlord` boundary (`>= 3,500` checks);
     - `T2`: exact rollout cliff `q*(R_defect)` across negative, zero, and positive `R_defect` and `(p_detect, P_cut)` grids (`>= 2,500` checks);
     - `T3`: dense 2D `(g, d)` phase plane over `[1..34] x [1..28]` (`MVG=5, MAXVG=25, MVD=4, MAXVD=20`, `tauDet=2`, `vSpread=4`) plus parametric shifts (`>= 4,500` checks) verifying all 4 failstates, interior race corner (`tauImmunize >= tauSpread`), and exact safe operating window;
     - `T4` and `W1`: single-shot catastrophe sweep (`tauSingleShot <= tauImmunize`) and `W6` coercion sweep across every interior safe point (`>= 1,500` checks) plus concrete witness cross-checks.
2. **Publication Visual (`fig_warlord_containment_window_1271.png`, `300 DPI`, 100% JSON-driven):**
   - **Left Panel:** 2D `(Group Size g, Cluster Distance d)` phase diagram displaying the `[MVG, MAXVG] x [MVD, MAXVD]` Safe Operating Window, the interior speed-race corner (`tau_immunize >= tau_spread`), and all 4 surrounding failstates labeled cleanly (King/Oligarch Capture, Committee Paralysis, Monoculture Contagion, Deaf Warlord Silos).
   - **Right Panel:** Exact rollout cliff `q*(R_defect)` vs `R_defect` across verification regimes, highlighting `q* -> 0` collapse when `R_defect <= 0` alongside explicit callouts for the two irreducible limits (single-shot catastrophe `tau_spread <= tau_immunize` and outside-protocol coercion `W6`).
   - Verified properties: byte-exact determinism across repeated runs, `0` visible artist bbox overlaps (including ticks, titles, legends, annotations), `> 30,000` changed pixels on JSON mutation, `0` PNG text metadata chunks, `>= 90.0%` strict clean-subprocess `trace` coverage (`0` mocks, `0` pragmas) on both core and plotting scripts, `deslop_linter.py` `0` issues, `0` public leaks, `SHA256SUMS.txt` parity, and `0 B` remote scratch leftovers.
