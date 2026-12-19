# Bundle 16 (CF11) — Cross-Post Physical Replication Consensus: `Gaia DR3 1227155036451758208` and Its `22 µm` Thermal Excess

**Status:** `SURVIVED` -> `survived/` (`certifies_zero_unknowns: false`)  
**Source Claims:** Post 3 (`2131875326892429718`, `C01, C02, C04, C06`) & Post 4 (`2131876974645608630`, `C6`): physical existence, astrometry, Gaia photometric scatter, and star-centered `12–22 µm` thermal excess of `Gaia DR3 1227155036451758208` (`AllWISE J141635.61+135935.0`).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Shared physical claim under test):** `Gaia DR3 1227155036451758208` is a real nearby (`344.13 ly`, `b = +66.19°`, `RUWE = 0.993`) cool dwarf with verified `8–10%` Gaia photometric scatter (`v_BP = 9.89%`, `v_G = 8.11%`, `v_RP = 7.45%`, absent from Gaia `vari_summary`) and a clean, star-centered `12–22 µm` thermal excess (`AllWISE AAAA/0000/ext=0`, `W3 SNR = 44.9`, `W4 SNR = 17.8`, `16.6–23.4x` at `22 µm`, `T_dust ~ 190 K`, zero radio/X-ray counterparts).
- **`H1` (Null counterfactual):** Live Gaia DR3, AllWISE, linear unWISE FITS centroiding (`> 1.5"` offset), or radio/X-ray cross-matches refute a real, star-centered `~190 K` `12–22 µm` thermal excess.
- **Binary Kill Condition:** Kill `H0` if parallax distance disagrees by `> 1%`, OR `W3/W4 SNR < 10`, OR `W4 / F_phot < 10x`, OR linear unWISE W4 centroid shifts `> 1.5"` from the star, OR a radio/X-ray AGN counterpart is detected.

## 2. Key Result & Figure

Two mutually blind verification runs (Post 3 and Post 4) independently replicated every underlying astrophysical observable (`survived/`). Gaia DR3 parallax `9.4776 ± 0.0156 mas` yields `344.13 ly` (`105.51 pc`, `b = +66.19°`, `RUWE = 0.9925`, `NSS = 0`). AllWISE photometry is clean (`ph_qual = AAAA`, `cc_flags = 0000`, `ext_flg = 0`, `w4rchi2 = 0.864`, `W3 = 8.840 ± 0.024 [SNR 44.9]`, `W4 = 6.578 ± 0.061 [SNR 17.8]`). Proper-motion-propagated Gaia-to-AllWISE offset is `0.0263"` (`0.55σ`), and linear unWISE FITS centroids place W3 within `0.169"–0.223"` and W4 within `0.269"–0.692"` (`0.25 px`) of the star — ruling out the `5.40"` dirty DECaLS halo source (`8000411129002194`, `fclean = 0`) and `7.76"` / `8.76"` faint optical neighbors as the `18.44 mJy` W4 emitter. Radio (`FIRST, NVSS, VLASS`) and all-sky X-ray (`ROSAT 2RXS`) show `0` detections.

![CF11 Optical-to-mid-IR SED and astrometric centroid lock](figure.svg)

| Observable | Post 3 Blind Replication | Post 4 Blind Replication | Consensus Status |
|---|---|---|---|
| Distance / Galactic `b` / `RUWE` | `344.134 ly` / `+66.193°` / `0.9925` | `344.134 ly` / `+66.193°` / `0.9925` | Exact match |
| Gaia scatter `v_BP / v_G / v_RP` | `9.89% / 8.11% / 7.45%` (`0` `vari_summary`) | `9.89% / 8.11% / 7.45%` (`0` `vari_summary`) | Exact match |
| AllWISE `W3 / W4` SNR & flags | `44.9 / 17.8` (`AAAA/0000/ext=0`) | `44.9 / 17.8` (`AAAA/0000/ext=0`) | Exact match |
| `W4 / F_phot` & `T_dust` | `17.59x` (Planck) / `21.03x` (PM13), `190–193 K` | `16.6–17.6x` (Planck) / `22.4–23.4x` (PM13), `190 K` | Replicated |
| Linear unWISE `W3 / W4` centroid | `0.169"` / `0.269"` from Gaia 2010.5 | `0.223"` / `0.692"` from W1 | Locked to star (`< 0.7"`) |

**Calibration caveats:** Panel A plots the exact 8-band observed SED from Post 3 (`G = 12.46 mJy` via `2861 Jy` Vega zero-point, `J = 59.77`, `H = 71.24`, `Ks = 55.30`, `W1 = 29.89`, `W2 = 17.18`, `W3 = 9.22`, `W4 = 19.55 mJy`) against the continuous analytical W1-anchored Planck photosphere at `4171.2 K` (`W2 = 18.61`, `W3 = 3.77`, `W4 = 1.11 mJy`, matching `W3 = 2.446x` and `W4 = 17.586x` verbatim). Gaia GSP-Phot applies spurious `A_G = 0.498` at `b = +66.2°` (SFD `E(B-V) = 0.0134`), inflating `teff_gspphot` from true K9V/M0V (`~3879–3910 K`) to `4171 K`, causing the `4171 K` Planck curve to overshoot optical `G` and shifting `L_IR/L_*` across `1.28%–1.51%` (FLAME) -> `1.72%` (TIC `L_* = 0.0725 L_sun`) -> `~2.4%` (`A_G = 0`).

## 3. Verified Historical Data & Literature Comparison

- **Pecaut & Mamajek (2013)**, *ApJS* 208, 9 (`DOI: 10.1088/0067-0049/208/1/9`): Empirical main-sequence colors yielding `21.0x–23.4x` W4 excess at `BP - RP = 1.86`.
- **Cutri et al. (2013)**, *AllWISE Explanatory Supplement*: Clean `AAAA / 0000 / ext = 0` PSF-fit benchmark (`w4rchi2 = 0.864`).

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/16_chain_cf11/cf11_verify.py
python3 -B -m unittest discover -s bundles/16_chain_cf11 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The null hypothesis that `Gaia DR3 1227155036451758208`'s `12–22 µm` excess is a low-SNR AllWISE artifact, cirrus bleed, radio-loud AGN, or offset `5"–9"` neighbor is falsified by clean `AAAA/0000` photometry and `< 0.7"` linear unWISE centroids.
- **What We Cannot Say:** Confirming a real star-centered `~190 K` excess does not establish an opaque screen (`CF15`), Boyajian-like bowl (`CF16`), novelty (`CF18`), or Dyson-swarm origin.
- **What We Cannot Falsify:** A chance-aligned `< 1.5"` dust-obscured background galaxy hidden behind the saturated optical core (as JWST/MIRI found on Hephaistos D and E) cannot be ruled out without JWST/MIRI or ALMA (`certifies_zero_unknowns: false`).
