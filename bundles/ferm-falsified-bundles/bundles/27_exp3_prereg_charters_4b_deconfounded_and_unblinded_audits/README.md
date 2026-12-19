# Bundle 27 — Pre-Registered Experiment 3 Charters (`3.A`–`3.D`), Fold 1/2 4B De-Confounded Replot (`0/6` OOD), and Six Owner-Unblinded External Audits

> **Credit first ([ACKNOWLEDGEMENTS.md](../../ACKNOWLEDGEMENTS.md)):** Everything here builds on, stress-tests, and recombines work shared by independent builders, open-source contributors, public scientific archives, and labs — thank you for putting real work in the open so it can be audited and improved.

**Date:** 2026-12-13 (UTC)  
**Status:** `PREREG_LOCKED_AND_FALSIFIED_AUDITS`  
**Scope:** Strictly non-blind and owner-unblinded public artifacts only. Contains zero sealed holdout results and zero private workspace identifiers.  
**Epistemic flag:** `certifies_zero_unknowns: false`

---

## 1. Contents & Headline Findings

| Component | Files | Exact Summary |
|---|---|---|
| **1. Pre-Registered Experiment 3 Charters (`3.A`–`3.D`) & Top-Level Claim** | [PREREG_PROVENANCE.json](PREREG_PROVENANCE.json), [prereg_charters/](prereg_charters/) | Four Experiment 3 charters frozen before GPU execution (`3.A` Blind Omni+LFG Exp 1 Audit, `3.B` `2x2` Dyad Tile under always-on host firewall, `3.C` Symmetric NVFP4 + BF16-PLE delta attribution & shared-seam breaker, `3.D` Unmoored orthogonal seam probes seed `2026121303`), all anchored with `rule_0_recursive_blind_hostile_lit_review` (two-sided depth/fan-out and Monkey Bound limiter), pre-run `(p_0(S), q_author(S))` proper-scoring calibration traps (`3.C`/`3.D`), and the byte-identical top-level wrap-up falsifiable claim (`H_WRAP_EXP3_EFFICIENCY_AND_YIELD` + Evil Mirror Twin negation + `on_survival_handoff`). Exact pre-scrub local SHA-256 and public scrubbed SHA-256 digests are recorded in `PREREG_PROVENANCE.json`. |
| **2. Fold 1/2 4B De-Confounded Replot (`0/6` OOD Falsification)** | [4b_deconfounded_replot/LANDING_VS_LINE_4B_DECONFOUNDED.png](4b_deconfounded_replot/LANDING_VS_LINE_4B_DECONFOUNDED.png), [LANDING_VS_LINE_4B_DECONFOUNDED_AUDIT.json](4b_deconfounded_replot/LANDING_VS_LINE_4B_DECONFOUNDED_AUDIT.json), [render_landing_vs_line_4b_deconfounded.py](4b_deconfounded_replot/render_landing_vs_line_4b_deconfounded.py) | Strips `ERR-03` (in-distribution SFT depth mixing), `ERR-04` (unseparated plain-LoRA control `D1`), and `ERR-05` (`X_mcq` eval-set replay leakage in `D4, D5`) from the Fold 1/2 4B chart (Bundle 26). At strict out-of-distribution depth (`d = 12` Suite A; `d = 24` Suite B), **`0 / 6` runs beat frozen baselines** (every two-sided Fisher `p = 1.0`). |
| **3. Six Owner-Unblinded External Claim Audits** | [UNBLINDED_EXTERNAL_AUDITS_SUMMARY.md](UNBLINDED_EXTERNAL_AUDITS_SUMMARY.md), [UNBLINDED_EXTERNAL_AUDITS.json](UNBLINDED_EXTERNAL_AUDITS.json) | Consolidated verified verdicts across 4 astronomical X-post audits (`12/32` atomic claims survived, `20/32` `[x]` `1x`; `5/16` raw / `4/16` audited paired arms), the Poincaré Homology Sphere EM PDF (`0/8` stack areas survived, `18/18` CPU tests, `poincare_em_verify.py` `3.56 s`), and `https://math.mit.edu/~drew/abc/` (`2/11` audit-governance survivors, `0` pure-math/search transfer, `22/22` CPU tests; `$0` GPU). |
| **4. Deterministic Verification & Integrity** | [test_bundle27.py](test_bundle27.py), [__init__.py](__init__.py), [SHA256SUMS.txt](SHA256SUMS.txt) | Stdlib-only Python 3 verification suite checking charter provenance hashes, `SHA256SUMS.txt` integrity, exact Fisher/Wilson OOD math for all 6 Fold 1/2 runs, audit aggregate totals, and PII/path/internal-ops hygiene. |

---

## 2. Fold 1/2 4B De-Confounded Replot (`0/6` Strict OOD Collapse)

![Fold 1/2 4B De-Confounded Landing-vs-Line Replot](4b_deconfounded_replot/LANDING_VS_LINE_4B_DECONFOUNDED.png)

Stripping Bundle 26's three Fold 1/2 confounds collapses every apparent vertical No-CoT lift to the frozen baseline floor:

| Suite & OOD Depth | Run ID | Configuration | In-Distribution `d50` | Post-Run `X_mcq` (%) | Strict OOD Accuracy | Exact Fisher `p` vs Control / Base | Status |
|---|---|---|---:|---:|---:|---:|---|
| Suite A (`d = 12`) | `D1` | Plain LoRA control (`control_no_hh`, 10K ID SFT) | `3.852` | `70.00%` | `0/24` (`0.0%`) | baseline control | Control |
| Suite A (`d = 12`) | `D2` | Householder (`fast_add`, 14K ID SFT) | `4.607` | `58.33%` (`-11.7 pp`) | `1/24` (`4.2%`) | `1.0000` (vs `D1`; pooled `0.2827`) | `FAIL` |
| Suite B (`d = 24`) | `D3` | Mode2 Arm A (6K ID SFT `d<=16`) | `4.517` | `61.67%` | `0/24` (`0.0%`) | `1.0000` (vs `1/24` frozen) | `FAIL` |
| Suite B (`d = 24`) | `D4` | C5 Gemma-4 (`X_mcq` eval-set leakage) | `5.575` | `100.00%` *(leaked)* | `2/24` (`8.3%`) | `1.0000` (vs `1/24` frozen) | `DISQUALIFIED (ERR-05)` |
| Suite B (`d = 24`) | `D5` | C5 Qwen-4B (`X_mcq` eval-set leakage) | `6.203` | `100.00%` *(leaked)* | `2/24` (`8.3%`) | `1.0000` (vs `1/24` frozen) | `DISQUALIFIED (ERR-05)` |
| Suite B (`d = 24`) | `D6` | Mode2 Arm B (6K ID SFT `d<=16`) | `3.580` | `66.67%` | `1/24` (`4.2%`) | `1.0000` (vs `1/24` frozen) | `FAIL` |

---

## 3. Pre-Registered Experiment 3 Charters (`3.A`–`3.D`)

| Charter | Designation | Created (UTC) | Pre-Scrub SHA-256 (first 16 hex) | Public Scrubbed SHA-256 (first 16 hex) | Primary Scope |
|---|---|---|---|---|---|
| [POST_EXP2_BLIND_OMNI_EXP1_AUDIT_CHARTER.json](prereg_charters/POST_EXP2_BLIND_OMNI_EXP1_AUDIT_CHARTER.json) | `EXPERIMENT_3A` | `2026-12-13T17:47:57Z` | `6bf07e4570044086` | `3007aed2033e3283` | Blind local-27B Omni+LFG 5-lens audit of Experiment 1 Master's-scope corpus with full feature factorial, Monkey Bound context sweep, and `rule_0_recursive_blind_hostile_lit_review`. |
| [EXPERIMENT_3B_2X2_DYAD_TILE_CHARTER.json](prereg_charters/EXPERIMENT_3B_2X2_DYAD_TILE_CHARTER.json) | `EXPERIMENT_3B` | `2026-12-13T17:51:15Z` | `014f359485082014` | `c71d13b9e4748e44` | `2x2` dyad-tile architecture across 2 cards (`8` seats) under always-on fail-closed top-level host firewall with heterogeneous feature/context ablations and `rule_0_recursive_blind_hostile_lit_review`. |
| [EXPERIMENT_3C_EMBARRASS_VIA_FLEX_CHARTER.json](prereg_charters/EXPERIMENT_3C_EMBARRASS_VIA_FLEX_CHARTER.json) | `EXPERIMENT_3C` | `2026-12-13T18:16:00Z` | `e498c53f5acc8205` | `b4e107fec38d9fc5` | Complete causal delta attribution on NVFP4 + BF16 PLE vs StrataEngine / Project Maya / `llama.cpp` + symmetric shared-seam breaker, `rule_0_recursive_blind_hostile_lit_review`, and pre-run `(p_0(S), q_author(S))` proper-scoring Evil Mirror Twin gate. |
| [EXPERIMENT_3D_UNMOORED_ORTHOGONAL_PROBES_CHARTER.json](prereg_charters/EXPERIMENT_3D_UNMOORED_ORTHOGONAL_PROBES_CHARTER.json) | `EXPERIMENT_3D` | `2026-12-13T18:17:30Z` | `afb5cdbb0453c2c2` | `41dad959430d0602` | Deterministic unmoored orthogonal seam probes (seed `2026121303`) under global Holm-Bonferroni + Russo-Zou multiplicity control, `rule_0_recursive_blind_hostile_lit_review`, and pre-run `(p_0(S), q_author(S))` proper-scoring calibration trap. |
| [EXPERIMENT_3_TOPLEVEL_FALSIFIABLE_CLAIM.json](prereg_charters/EXPERIMENT_3_TOPLEVEL_FALSIFIABLE_CLAIM.json) | `H_WRAP_EXP3` | `2026-12-13T19:07:30Z` | `5eafdd2123b78948` | `5eafdd2123b78948` | Byte-identical top-level wrap-up falsifiable claim (`H_WRAP_EXP3_EFFICIENCY_AND_YIELD` + Evil Mirror Twin negation + `on_survival_handoff`) cryptographically linked to all four pre-scrub charter digests. |

Full 64-hex digests and scrub categories are recorded in [PREREG_PROVENANCE.json](PREREG_PROVENANCE.json).

---

## 4. Local Reproduction & Integrity Verification

Deterministic verification (`test_bundle27.py`) requires Python 3.10+ standard library only (zero external packages); re-rendering `LANDING_VS_LINE_4B_DECONFOUNDED.png` from raw Fold 1/2 inputs additionally requires `matplotlib`, `numpy`, and `--v2-dir` pointing to the unblinded Fold 1/2 input directory.

```sh
python3 -B -m unittest discover -s bundles/27_exp3_prereg_charters_4b_deconfounded_and_unblinded_audits -p 'test_*.py' -v
cd bundles/27_exp3_prereg_charters_4b_deconfounded_and_unblinded_audits && sha256sum -c --strict SHA256SUMS.txt
```

---

## 5. Epistemic Boundary

- **What this bundle verifies:** Exact SHA-256 provenance of four pre-registered Experiment 3 charters before execution; exact Fisher/Wilson collapse of all `6/6` unblinded Fold 1/2 4B runs at strict OOD depth; and audited, source-verified totals across the six owner-unblinded external audits.
- **What this bundle does not claim:** Experiment 3 charters (`3.A`–`3.D`) are pre-registered protocols awaiting execution, not completed experimental results. Nothing in this bundle reports on or references sealed holdout experiments. `certifies_zero_unknowns: false`.
