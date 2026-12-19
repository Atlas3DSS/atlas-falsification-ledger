# Bundle 18 (CF13) — Blue-Dominant Gaia Scatter (`BP > G > RP`) as Proof of Optical Dust Occultation

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 3 (`2131875326892429718`, `C05` / `arm1` / `arm3`): *"dimming 8–10% across all 3 gaia bands (stronger in blue = occulting material)"* (`v_BP = 9.9% > v_G = 8.1% > v_RP = 7.5%`).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Causal rule under test):** Observing blue-stronger Gaia photometric scatter (`v_BP > v_G > v_RP`) identifies optical dimming caused by occulting material (`<= 10%` cool-starspot false-positive rate), confirmed by asymmetric dimming dips in real time-series light curves (`Cody M >= +0.25` or short-timescale dips `> 5σ`).
- **`H1` (Null counterfactual):** By Planck's law, cool starspots (`T_spot = 3000–3850 K` on a `3910–4171 K` K-dwarf photosphere) trigger `v_BP > v_G > v_RP` **`100%` of the time** (`arm1`: `250/250`, `p = 1.0`), Gaia `v_g` is unsigned dispersion rather than dimming, real ZTF DR23 shows a smooth multi-year brightening wave (`2021–2025`, `-0.272 mag`, `Cody M < +0.25` in all 3 bands), and TESS Sector 50 (`2,141` cadences, `26.2 d`) is flat to `0.30%` RMS with **`0` dips `> 5σ`**.
- **Binary Kill Condition:** Kill `H0` if cool starspots trigger `v_BP > v_G > v_RP` at FPR `> 10%`, OR real multi-epoch light curves fail dipper asymmetry (`Cody M < +0.25` across ZTF and `0` TESS `> 5σ` dips).

## 2. Key Result & Figure

Both kill conditions fire cleanly. Exact monochromatic Planck passband evaluation (`505 nm` vs `773 nm`) for a `3500 K` starspot on a `3910 K` K9V photosphere yields `BP/RP = 1.337` (broadband-integrated Post 3 model: `1.29–1.31`; both match observed Gaia `9.887% / 7.447% = 1.328` within `0.7%–2.8%`) and `d(g-r)/dg = +0.217` (matching observed ZTF `+0.225`). Across `n = 500` paired realizations (`arm1`), `250/250` cool-starspot curves pass Post 3's rule (`100%` false-positive rate). Independently, MAST TESS Sector 50 (`TIC 310417927`, `2,141` good 10-minute cadences over `26.22 d`) stays flat at `0.299%` RMS (`Cody M = -0.080`) with **zero dips `> 5σ`**, while ZTF (`551 zg, 759 zr, 160 zi`) exhibits a smooth `7.4 yr` brightening wave (`14.852 -> 14.580 mag` in `zg`, `-0.272 mag`, exact per-band `Cody M`: `zg = -0.3160`, `zr = +0.2333` [including single corrupted bad-PSF outlier `expid 154841694`, see `CF15`], `zi = -0.6235` — all `< +0.25`).

![CF13 Starspot BP/RP degeneracy and TESS Sector 50 flat light curve](figure.svg)

| Diagnostic | Observed / Measured | Implication for `H0` |
|---|---:|---|
| `arm1` cool-starspot FPR on `BP > G > RP` (`n = 500`) | **`100.0%`** (`250/250`, `p = 1.0`) | Rule cannot separate dust from starspots |
| Observed Gaia `v_BP / v_RP` vs `3500 K` spot on `3910 K` | `1.328` vs `1.337` (mono) / `1.29–1.31` (broadband) | Starspot matches target chromatic gradient |
| ZTF `zg` `2021 -> 2025` multi-year wave & `Cody M` | `-0.272 mag`; `zg=-0.316, zr=+0.233*, zi=-0.624` | Smooth multi-year wave, all `< +0.25` (`*zr` incl. `expid 154841694`) |
| TESS Sector 50 (`2,141` cadences, `26.2 d`) | `0.30%` RMS, **`0` dips `> 5σ`**, `M = -0.080` | Refutes short-timescale `8–10%` occultation dips |

**Audit disclosure:** Frozen `arm3` paired sorted order statistics of one autocorrelated time series (`p = 3.44e-13` invalid as an i.i.d. McNemar test) and used a convex flux transform; `H0` fails independently on `arm1` (`100%` starspot FPR), ZTF `Cody M < +0.25` in magnitude space, and TESS Sector 50.

## 3. Verified Historical Data & Literature Comparison

- **Barber & Mann (2023)**, *ApJ* 953, 127 (`DOI: 10.3847/1538-4357/ace044`): Showed Gaia `v_g` on K/M dwarfs tracks rotational cool-starspot modulation and magnetic activity rather than occultation by default.
- **Cody et al. (2014)**, *AJ* 147, 82 (`DOI: 10.1088/0004-6256/147/4/82`): Defines flux-asymmetry statistic `M >= +0.25` separating dippers from symmetric/brightening variables.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/18_chain_cf13/cf13_verify.py
python3 -B -m unittest discover -s bundles/18_chain_cf13 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The causal rule `"stronger in blue = occulting material"` is falsified as an identifier (`100%` cool-starspot false-positive rate), and TESS Sector 50 (`26.2 d`) rules out frequent short-timescale `8–10%` occultation dips during that sector.
- **What We Cannot Say:** Falsifying the `"stronger in blue = occultation"` shortcut does not refute that `Gaia DR3 1227155036451758208` undergoes genuine `8–10%` redder-when-fainter multi-year variability (`CF15`, `CF16`), which may still involve micron-scale circumstellar dust (`W1/W2` remains flat in `CF15`, favoring micron dust over large-filling-factor spots).
- **What We Cannot Falsify:** Rare discrete occultation dips occurring outside the `26.2 d` TESS Sector 50 window cannot be excluded by TESS alone (`certifies_zero_unknowns: false`).
