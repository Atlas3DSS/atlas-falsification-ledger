# Bundle 15 (CF10) — 30-Year Proper-Motion Figure Epoch-Marker Violation (`RED = 2010` vs. `CYAN = 2020`)

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (audited downgrade; `certifies_zero_unknowns: false`)  
**Source Claim:** Post 2 (`2131872636703506673`, `C08`): figure legend stating `"RED circle = 2010 WISE position | CYAN circle = 2020 star position"` across 16 panels (`1990s DSS2`, `2020s LS-DR10`, `2010 WISE W3`, `2010 WISE W4`).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** All 16 panels in Post 2's 30-year proper-motion figure accurately display RED circles at the 2010 WISE position and CYAN circles at the 2020 star position as specified in the figure legend.
- **`H1` (Null counterfactual):** While `8/8` optical panels (DSS2 + LS-DR10) use genuine archival cutouts with accurate Gaia DR3 proper-motion vectors, **`0/8` WISE W3/W4 panels plot the legend's RED 2010 circle and `8/8` plot ONLY a CYAN circle placed at the 2010 panel center `(dx ≈ 0, dy ≈ 0)`**.
- **Binary Kill Condition:** Kill `H0` if any of the 8 WISE W3/W4 panels omits the RED 2010 marker or substitutes a CYAN-only marker at the 2010 center.

## 2. Key Result & Figure

Independent pixel-level inspection of the original attached figure (`944 × 1222 px`) verified `8/8` optical panel compliance (Star #1's LS-DR10 cyan circle sits `(-7.8, +4.5) px` from center, matching 10-year Gaia PM `dE = +1.33"`, `dN = -0.85"` at `~0.19"/px`) alongside **`8/8` WISE panel legend failure**: zero WISE panels draw a RED circle, and all 8 draw a single CYAN circle centered on `(0, 0)` (including `206 px` and `187 px` cyan rings on Star #1 W3 and W4).

![CF10 4x4 panel epoch-marker audit matrix](figure.svg)

| Column | Panels | Expected by Legend | Measured in Figure | Status |
|---|---:|---|---|---|
| `1990s DSS2` | `4` | RED (`2010`) | RED only (`4/4`), optical PM shift matches Gaia | PASS |
| `2020s LS-DR10` | `4` | RED (`2010`) + CYAN (`2020`) | Both circles (`4/4`); `#1` cyan `(-7.8, +4.5) px` | PASS *(single-band dropouts `#3 i=0%`, `#4 z=0%`)* |
| `2010 WISE W3` | `4` | RED (`2010`) | **0/4 RED, 4/4 CYAN only at `(0, 0)`** | **FAIL** |
| `2010 WISE W4` | `4` | RED (`2010`) | **0/4 RED, 4/4 CYAN only at `(0, 0)`** | **FAIL** |

**Audit disclosure:** The frozen Post 2 script originally returned a false `SURVIVED` on `C08` because its strict RGB mask `(R < 90 & G > 180 & B > 200)` clipped Star #1's yellow-background JPEG cyan rings to `9` and `5 px` (`< 15`), inverting `wise_panels_with_cyan == 8` to `False`. Independent `Author ≠ Auditor` pixel inspection caught the bug and downgraded `C08` to `context_failed_1x/`.

## 3. Verified Historical Data & Literature Comparison

- **Multi-epoch astrometric registration principle (Gaia DR3 × DSS2 × DESI LS-DR10 × unWISE):** Epoch-gate mismatch between 2010 WISE frames and 2020 optical positions introduces artificial shifts of `PM × 10 yr` (`1.57"` for Star #1); clear epoch-color discipline is required to avoid confounding proper motion with centroid pull.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/15_chain_cf10/cf10_verify.py
python3 -B -m unittest discover -s bundles/15_chain_cf10 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The 8 WISE subpanels in Post 2's figure violate the figure's own `RED = 2010 | CYAN = 2020` color legend (`0/8` red, `8/8` cyan at 2010 center).
- **What We Cannot Say:** This plotting-script color bug does not invalidate the underlying archival DSS2/LS-DR10/unWISE cutouts (`CF07`); the optical panels show genuine archival sky patches and accurate Gaia DR3 motion vectors.
- **What We Cannot Falsify:** Whether the original script's source code outside the posted PNG/JPEG applied the wrong color string only during rendering cannot be audited without the script (`certifies_zero_unknowns: false`).
