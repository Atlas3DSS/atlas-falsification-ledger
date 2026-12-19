# Bundle 17 (CF12) — `RUWE = 0.993` Close-Binary Astrometric Blind Spot and Maturity Certification

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim & Routing Disclosure:** Post 3 (`2131875326892429718`, `C03` & `arm4`): *"mature single k-dwarf, dead-on the main sequence (ruwe 0.99)"* for `Gaia DR3 1227155036451758208`. In the raw Post 3 source directory (`FINAL_SEALED_REPORT.md`), `C03_mature_single_star_inference` was routed to `survived/` with explicit caveats because `arm4` passed its general-orbit binary screen (`81.0%` vs `50%`) and archival activity flags were quiet. This atomic bundle isolates the distinct certification threshold (`RUWE <= 1.05` certifying physical singleness with `<= 10%` close-binary leakage), which fails on short-period and equal-mass orbits.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** Observing Gaia DR3 `RUWE = 0.993` (`<= 1.05`) and main-sequence placement certifies physical singleness (`<= 10%` false-single leakage across close and equal-mass binary orbits) and stellar maturity.
- **`H1` (Null counterfactual):** Although `RUWE <= 1.05` beats a `50%` constant-prior dummy on general binary orbits (`arm4`: `81.0%` vs `50%`, `209/54`, `p = 1.07e-22`), stratifying its binary arm at `105.5 pc` exposes the Belokurov et al. (2020) astrometric blind spot: **`59.7%` of `P <= 10 d` binaries, `69.4%` of `P <= 5 d` binaries, and `29.3%` of equal-mass (`q >= 0.95`) binaries still produce `RUWE <= 1.05`** (`21.6%` overall binary false-single rate), while Gaia `v_g = 8.11%` (Barber & Mann 2023) and `vbroad = 12.38 km/s` leave youth/activity open pending optical spectroscopy (`Li 6708 Å`).
- **Binary Kill Condition:** Kill `H0` if close-binary (`P <= 10 d`, `P <= 5 d`), equal-mass (`q >= 0.95`), OR overall mixed-period (`arm4`) binary false-single leakage at `RUWE <= 1.05` exceeds `10%`.

## 2. Key Result & Figure

At `105.51 pc`, Gaia's 5-parameter single-star goodness-of-fit statistic (`RUWE`) is insensitive to sub-milliarcsecond close orbits (`P << 34 mo` Gaia baseline; analytic circular Keplerian photocenter wobble at `M1 = 0.60 M_sun` is only `0.13 mas` [`0.1320 mas`] for `P = 5 d, q = 0.5` and `0.21 mas` [`0.2096 mas`] for `P = 10 d, q = 0.5`) and near-equal-mass binaries (`q ~ 1`, where photocenter tracks barycenter: `0.05 mas` [`0.0534 mas`] at `P = 100 d, q = 0.98`). While `Gaia DR3 1227155036451758208` passes all archival singleness and quiet-activity checks (`NSS = 0`, `ROSAT 2RXS = 0`, `GALEX = 0`, `H-alpha EW = -0.05 ± 0.09 nm`, DR2/DR3 RV consistent within `1σ`, TESS S50 flat `0.30%` RMS, thin-disk kinematics `|V_helio| = 22.7 km/s` [`22.746 km/s`] / `V_LSR = 34.6 km/s` [`34.604 km/s`], `z = +96.5 pc`), `RUWE = 0.993` cannot certify singleness against close binaries (`59.7%–69.4%` leakage), and fast line broadening (`vbroad = 12.38 km/s`) plus high Gaia photometric scatter (`8.11%`) remain unresolved without optical spectroscopy.

![CF12 RUWE close-binary blind spot and archival target checklist](figure.svg)

| Binary Population Stratum (`arm4`, `d = 105.5 pc`, `n = 500`) | False-Single Rate (`RUWE <= 1.05`) | Status vs. `10%` Certification Cap |
|---|---:|---|
| Overall mixed-period binaries (`arm4`, `54/250`) | `21.6%` | Exceeds `10%` cap |
| Equal-mass binaries (`q >= 0.95`) | `29.3%` | Exceeds `10%` cap |
| Close binaries (`P <= 10 d`) | **`59.7%`** | Exceeds `10%` cap |
| Tight binaries (`P <= 5 d`) | **`69.4%`** | Exceeds `10%` cap |

**Source-directory routing disclosure:** In Post 3's raw directory (`FINAL_SEALED_REPORT.md` and `bundle_paired/`), `C03` was placed in `survived/` and `arm4` cleared `PASS_SCREEN` (`(209 + 196)/500 = 81.0%` vs `50.0%` dummy, exact two-sided McNemar `p = 1.07e-22`) because `RUWE` detects intermediate-period unequal-mass binaries well (`2.31 mas` [`2.3071 mas`] photocenter wobble at `P = 365.25 d, q = 0.5`). Under strict 1-pair counterfactual decomposition, this bundle tests the distinct certification claim (`RUWE = 0.99` -> physical singleness `<= 10%` binary leakage), which is falsified on close and equal-mass orbits.

## 3. Verified Historical Data & Literature Comparison

- **Belokurov et al. (2020)**, *MNRAS* 496, 1922 (`DOI: 10.1093/mnras/staa1522`): Characterized Gaia `RUWE` binary sensitivity and documented the short-period and equal-mass photocenter-barycenter blind spots.
- **Barber & Mann (2023)**, *ApJ* 953, 127 (`DOI: 10.3847/1538-4357/ace044`): Calibrated Gaia photometric excess uncertainty (`v_g`) as a stellar youth/magnetic-activity proxy (`~ t^-0.4`) driven by cool starspots on K/M dwarfs.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/17_chain_cf12/cf12_verify.py
python3 -B -m unittest discover -s bundles/17_chain_cf12 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Treating `RUWE = 0.993` as proof of physical singleness is falsified by `59.7%–69.4%` close-binary and `29.3%` equal-mass-binary false-single leakage at `105.5 pc`.
- **What We Cannot Say:** This blind-spot proof does not prove `Gaia DR3 1227155036451758208` IS a binary or IS young; its archival `NSS = 0`, `ROSAT = 0`, `GALEX = 0`, and quiet `H-alpha` measurements remain consistent with a single non-accreting dwarf.
- **What We Cannot Falsify:** True binarity and age (`Li 6708 Å`, `Ca II H&K`, multi-epoch radial velocities) require optical spectroscopy not present in public archives (`certifies_zero_unknowns: false`).
