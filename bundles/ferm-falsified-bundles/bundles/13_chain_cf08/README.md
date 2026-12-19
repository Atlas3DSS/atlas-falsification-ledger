# Bundle 13 (CF08) — Star #3 `"10\" Infrared Galaxy"` WISE Beam Bleed (De Morgan Geometry vs. Mechanism Split)

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (De Morgan split; `certifies_zero_unknowns: false`)  
**Source Claim:** Post 2 (`2131872636703506673`, `C05`): *"#3 has a bright infrared galaxy 10\" away bleeding into its wise beam"* (`Gaia DR3 1885383032540711680` / `AllWISE J231047.19+292718.8`).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** Star #3's apparent WISE excess is produced by a single bright infrared galaxy `~10"` away (`<= 12.0"`, point-source `12"` FWHM W4 Gaussian overlap `>= 5%`).
- **`H1` (Null counterfactual):** The primary bright NED galaxy (`WISEA J231047.65+292731.8`, `z = 0.064593`, `W4 = 6.849 [SNR 14.3]`, `3.54x` brighter) lies **`14.33"` NE** (`43.3%` farther than `"10\""`, point-source W4 Gaussian overlap `1.92% < 5%`), falsifying the `"10\""` single-galaxy geometry, while physical extragalactic bleed IS confirmed via Star #3's strictly negative unWISE W4 center (`-3,569` across 4 central pixels) bridged by an unmentioned extended companion galaxy **`2MASXi J2310480+292722` at `11.37"` E** (`8.30%` W4 overlap).
- **Binary Kill Condition:** Kill `H0` if the primary NED galaxy separation exceeds `12.0"` OR its point-source W4 Gaussian overlap falls below `5%`.

## 2. Key Result & Figure

Strict De Morgan decomposition separates the falsified geometric detail from the confirmed physical mechanism. At `14.33"` separation, a point-source Gaussian with WISE W4 `FWHM = 12.0"` attenuates to `exp(-4 ln 2 * (14.33 / 12.0)^2) = 1.92%` (`< 5%`), refuting the `"10\""` (`14.58%`) single-galaxy figure. However, linear unWISE W4 FITS photometry proves Star #3 has **zero intrinsic W4 point source** (all 4 central pixels are negative, `-1,447` to `-5,177`, mean `-3,569`; AllWISE `w4rchi2 = 1.588`, highest of the four stars), and DESI LS-DR10 + unWISE reveal an extended companion galaxy **`2MASXi J2310480+292722`** at `11.37"` E (`8.30%` Gaussian overlap, blank NED `prefphytype`, forming a `+18,690` to `+44,569` W4 emission bridge into Star #3's NE aperture).

![CF08 Star #3 WISE W4 PSF wing profile and two-galaxy bridge](figure.svg)

| Object / Location | Separation from Star #3 | W4 Gaussian Overlap (`12"` FWHM) | Photometry / unWISE Flux |
|---|---:|---:|---|
| Star #3 (`1885383032540711680`) | `0.00"` | `100.0%` | AllWISE `W4 = 8.223` (`SNR 3.9`, `rchi2 = 1.588`); unWISE center **`-3,569`** |
| Post 2 claimed single galaxy | `10.00"` | `14.58%` | Claimed geometry (falsified by `43.3%`) |
| Companion `2MASXi J2310480+292722` | **`11.37"` E** | **`8.30%`** | Extended disk bridging `+18,690`–`+44,569` W4 flux (blank NED type) |
| Primary `WISEA J231047.65+292731.8` | **`14.33"` NE** | **`1.92%`** | `NED G`, `z = 0.064593`, `ext = 1`, `W4 = 6.849` (`SNR 14.3`, `3.54x` brighter) |

## 3. Verified Historical Data & Literature Comparison

- **Cutri et al. (2013)**, *Explanatory Supplement to the AllWISE Data Release Products*: Characterizes the `6.5"` (W3) and `12.0"` (W4) PSF cores, extended-source (`ext_flg = 1`) blending, and elevated `w4rchi2` signatures of background wing contamination.
- **NASA/IPAC NED & DESI Legacy Survey DR10**: Confirm `WISEA J231047.65+292731.8` (`z = 0.064593`) and extended companion `2MASXi J2310480+292722`.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/13_chain_cf08/cf08_verify.py
python3 -B -m unittest discover -s bundles/13_chain_cf08 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The `"10\""` single-galaxy geometric claim is falsified (`14.33"` separation, `1.92%` point-source PSF wing).
- **What We Cannot Say:** Falsifying the `"10\""` figure does not mean Star #3 hosts intrinsic circumstellar dust; unWISE center pixels (`-3,569`) confirm the physical extragalactic bleed mechanism via the two-galaxy (`11.37"` + `14.33"`) system.
- **What We Cannot Falsify:** Non-Gaussian extended PSF tails and extended galaxy morphology (both galaxies are resolved, `ext_flg = 1`) transmit more integrated wing flux than a point-source Gaussian model; exact aperture deconvolution requires full 2D forward modeling (`certifies_zero_unknowns: false`).
