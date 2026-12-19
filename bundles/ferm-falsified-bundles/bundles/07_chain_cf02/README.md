# Bundle 07 (CF02) — Near-IR Planck Blackbody Photosphere Bias on Cool M-Dwarfs

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C4` & `Arm 2`): Hephaistos Candidate I (`Gaia DR3 3854090071297359616`) fitted with `T* = 3900 K`, `W4 = 65x`, `T_DS = 125 K`, `gamma = 6.3%` via a near-IR monochromatic blackbody.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Model claim under test):** Anchoring a single-temperature monochromatic Planck blackbody to near-infrared (`J, H, Ks, W1, W2`) photometry accurately recovers cool M-dwarf effective temperatures (`|ΔT*| <= 150 K`), clean `12–22 µm` excess ratios (`W3 SNR >= 3`), and bolometric covering fractions (`|Δgamma / gamma| <= 35%`), achieving `>= 50%` reliability (`±0.15 mag` at W3) on main-sequence M-dwarfs.
- **`H1` (Null counterfactual):** The M-dwarf `1.6 µm` `H⁻` opacity minimum (`H`-band bump) biases near-IR blackbody fits `+573 K` to `+646 K` too hot on M3–M4 dwarfs, deflating inferred `gamma` by `~2x` (`T^4` scaling), while producing `76.8%` miss rate (`23.2%` accuracy, `IQR = 0.520 mag`) across `n = 500` clean Gaia DR3 × AllWISE M-dwarfs.
- **Binary Kill Condition:** Kill `H0` if Candidate I violates `|ΔT*| <= 150 K`, `|Δgamma / gamma| <= 35%`, or `W3 SNR >= 3`, OR if single-BB accuracy on the `n = 500` clean M-dwarf sample falls below `50%` and below the calibrated empirical `Ks - 0.42` baseline.

## 2. Key Result & Figure

Every one of the four failure predicates triggers on live Gaia DR3, 2MASS, AllWISE, and Wright et al. (2010) Table 1 photometry. Post 1's reported Candidate I parameters (`3900 K, 65x, 125 K, 6.3%`) match a near-IR-only Planck fit (`naive_bb_nir_w1w2`: `3865 K, 64.93x, 125.1 K, 6.49%`), but fail against Gaia DR3 (`teff_gspphot = 3327.1 K`, `+572.9 K` error = `3.8x` the `±150 K` bound) and Korn et al. (2026, `3254 ± 44 K`, `+646 K` error). Because bolometric flux scales as `T^4` (`(3900 / 3327.1)^4 = 1.888`), that temperature error halves inferred `gamma` from `12.46%` (`12.464%` true Wright 2010; `L_IR/L* = 14.24%`, matching Hephaistos III `14.7 ± 4.6%`) to `6.3%` (`49.5%` error). Compounding the model bias, AllWISE W3 is marginal (`W3 SNR = 2.42`, `ph_qual = AACB`) and a faint red Gaia star (`3854090071297428864`, `G = 20.17`) sits `11.55"` away inside the `12"` W4 beam.

![CF02 M-dwarf NIR blackbody bias on Candidate I and n=500 benchmark](figure.svg)

| Model / Source (`Gaia DR3 3854090071297359616`) | `T*` (K) | `W4 / F_phot` | `T_DS` (K) | `gamma` (%) | `L_IR / L*` (%) | Notes |
|---|---:|---:|---:|---:|---:|---|
| Post 1 Claim | `3900` | `65x` | `125` | `6.3%` | `6.72%` | Reproduces NIR-only Planck H-bump bias |
| Live `naive_bb_nir_w1w2` | `3865` | `64.93x` | `125.1` | `6.49%` | `6.94%` | Matches all 5 Post 1 numbers (`0.1–3.0%`) |
| Live Gaia `Teff` mono BB | `3327.1` | `53.88x` | `120.6` | `8.52%` | `9.31%` | Still omits Wright 2010 bandpass correction |
| True Wright (2010) Table 1 (Gaia `Teff`) | `3327.1` | `53.59x` | `97.5` | `12.46%` | `14.24%` | Exact Table 1 `f_c(T)` + `F_nu ~ nu^-2` ZPs |
| Korn et al. (2026) Hephaistos III | `3254 ± 44` | — | `99 ± 20` | — | `14.7 ± 4.6%` | Calibrated M-dwarf atmosphere |

**Population benchmark (`Arm 2`, `n = 500` clean M-dwarfs):** Single-BB W3 accuracy within `±0.15 mag` is **`23.2%`** (`IQR = 0.520 mag`; **`14.5%`** on `3100–3300 K` stars), versus **`84.4%`** (`IQR = 0.147 mag`) for empirical `Ks - 0.42` (actual median `Ks - W3 = 0.4195 mag`). Audit disclosure: the frozen `Arm 2` script's `Ks - 0.20` control carried `-18.3%` bias (`27.8%` hit rate), and its hardcoded `WRIGHT_FC_W3/W4` arrays were corrupted; all Wright (2010) values above use exact verified Table 1 constants.

## 3. Verified Historical Data & Literature Comparison

- **Wright et al. (2010)**, *AJ* 140, 1868 (`DOI: 10.1088/0004-6256/140/6/1868`; `arXiv:1008.0031`, Table 1): Broadband WISE `W3/W4` flux conversions require temperature-dependent color corrections `f_c(T)` and `F_nu ~ nu^-2` isophotal zero-points (`29.0448 Jy` in W3, not constant-`F_nu` `31.674 Jy`).
- **Korn, Suazo, Zackrisson et al. (2026)**, *Project Hephaistos – III* (`arXiv:2607.25701`): Calibrated M-dwarf spectroscopic and photometric parameters for Candidate I (`d = 552.1 ly` Bailer-Jones, `T* = 3254 ± 44 K`, `T_DS = 99 ± 20 K`, `L_DS/L* = 14.7 ± 4.6%`).
- **Pecaut & Mamajek (2013)**, *ApJS* 208, 9 (`DOI: 10.1088/0067-0049/208/1/9`): Empirical main-sequence optical-to-WISE colors demonstrating non-blackbody `Ks - W3` offsets across cool M spectral types (`BP - RP = 2.82` -> M3.5–M4V).

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/07_chain_cf02/cf02_verify.py
python3 -B -m unittest discover -s bundles/07_chain_cf02 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Using a near-IR-only monochromatic blackbody to infer cool M-dwarf `T*`, `W4/F_phot`, and `gamma` fails quantitatively on Candidate I (`+573 K` bias, `2x` `gamma` deflation) and fails on `76.8%` of `500` clean Gaia DR3 × AllWISE M-dwarfs.
- **What We Cannot Say:** Candidate I's `553.38 ly` distance matches Post 1 accurately, and Candidate I's underlying `22 µm` excess (`W4 SNR = 3.33`) is real in the AllWISE catalog; falsifying the NIR-BB parameter fit does not resolve whether Candidate I's W4 emission is circumstellar or from a sub-beam background galaxy.
- **What We Cannot Falsify:** Near-IR blackbody approximations on hotter, low-opacity stars (`F/G` dwarfs) were not tested in `Arm 2`; maybe in that hotter regime the approximation holds — we cannot know from this M-dwarf test (`certifies_zero_unknowns: false`).
