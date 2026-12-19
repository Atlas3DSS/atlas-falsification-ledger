# Bundle 11 (CF06) — Self-Contradictory `v_tan > 55 km/s` Thick-Disk/Halo Kinematic Framing

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 2 (`2131872636703506673`, `C01` & `M1`): figure title `"ANCIENT HIGH-VELOCITY STAR FORENSICS"` with subtitle `"v_tan > 55 km/s (old thick-disk/halo stars)"`.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** The 4 audited Post 2 stars are ancient thick-disk/halo stars satisfying `v_tan > 55 km/s`, and enforcing `v_tan > 55 km/s` is a valid screen separating genuine W4 excesses from contaminants without destroying clean detections (`<= 25%` clean-star loss).
- **`H1` (Null counterfactual):** `0/4` audited stars exceed `v_tan > 55 km/s` (`35.90, 35.44, 27.17, 11.87 km/s`), all 4 occupy the ordinary Galactic thin disk (`Bensby TD/D = 0.0129–0.0368 << 0.1`), and enforcing `v_tan > 55 km/s` on `n = 600` live Gaia DR3 × AllWISE stars (`M1`) destroys `81.9%` (`86/105`) of clean W4 detections combined (`100%` of clean Stratum-A M dwarfs, `OR = 0.71` / `0.00`).
- **Binary Kill Condition:** Kill `H0` if `< 4/4` audited stars satisfy `v_tan > 55 km/s`, OR `0/4` qualify as Bensby thick-disk/halo (`TD/D >= 1`), OR `M1` kills `> 25%` of clean W4 stars.

## 2. Key Result & Figure

The figure contradicts its own subtitle on `4/4` rows. Exact Gaia DR3 tangential velocities (`v_tan = 4.74047 * PM("/yr) * d(pc)`) match the figure's row labels (`35.9, 35.4, 27.2, 11.9 km/s`), proving every star sits far below `55 km/s`. Full 3D Galactocentric UVW kinematics (Bensby et al. 2014) assign `TD/D = 0.0129–0.0368` (well below the `TD/D < 0.1` thin-disk boundary). In live paired trial `M1` (`n = 600`), enforcing `v_tan > 55 km/s` removes clean stars at a higher rate (`81.9%` combined; `100%` Stratum A) than artifacts (`76.2%`), failing the `<= 25%` side-effect invariant (`drift = -0.819`, Fisher `p = 0.249`).

![CF06 Post 2 v_tan > 55 km/s self-contradiction and M1 attrition](figure.svg)

| Star | Gaia DR3 ID | `d` (ly) | `PM` (mas/yr) | `v_tan` (km/s) vs `> 55` | Gaia `RV` (km/s) | Bensby `TD/D` | Population |
|---|---|---:|---:|---:|---:|---:|---|
| `#1` | `3208239969095305728` | `156.8726` | `157.443` | `35.90` (**FAIL**) | `+54.12` | `0.0368` | Thin disk |
| `#2` | `6369814255228361216` | `288.3456` | `84.553` | `35.44` (**FAIL**) | `-9.73` | `0.0143` | Thin disk |
| `#3` | `1885383032540711680` | `234.9710` | `79.548` | `27.17` (**FAIL**) | `null` | `0.0141` (`RV=0`) | Thin disk (`RV ∈ [-55,+30]`) |
| `#4` | `4344458139729859968` | `250.0375` | `32.666` | `11.87` (**FAIL**) | `-18.33` | `0.0129` | Thin disk |

## 3. Verified Historical Data & Literature Comparison

- **Bensby, Feltzing & Oey (2014)**, *A&A* 562, A71: Canonical Galactic population likelihoods defining thin disk (`TD/D < 0.1`), thick disk (`TD/D > 10`, asymmetric drift `V_asym ~ -50 km/s`), and halo (`V_tot >= 180–200 km/s`).

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/11_chain_cf06/cf06_verify.py
python3 -B -m unittest discover -s bundles/11_chain_cf06 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The 4 audited Post 2 stars do not satisfy `v_tan > 55 km/s`, are not thick-disk/halo stars, and applying `v_tan > 55 km/s` as a W4 contamination filter destroys `81.9%–100%` of clean W4 detections.
- **What We Cannot Say:** Star `#3` lacks a Gaia DR3 radial velocity (`null`); while it stays thin-disk across `RV ∈ [-55, +30] km/s`, an extreme unseen `|RV| > 100 km/s` could alter its 3D UVW classification without changing its failed `v_tan = 27.17 km/s`.
- **What We Cannot Falsify:** Whether a kinematic cut works for isolating old stars in an independent high-velocity halo sample (`v_tan > 180 km/s`) is outside this test; maybe in that distinct context it separates stellar age populations — we cannot know from here (`certifies_zero_unknowns: false`).
