# Bundle 08 (CF03) — Live Catalog & JWST GO 8301 Replication of Candidate F and M-Dwarf 4936999799344230400

**Status:** `SURVIVED` -> `survived/` (catalog-scoped; `certifies_zero_unknowns: false`)  
**Source Claims:** Post 1 (`2131870046297190460`, `C3` & `C5`): quantitative Gaia/AllWISE metrics for Project Hephaistos Candidate F (`Gaia DR3 2956570141274256512`) and JWST-targeted M-dwarf (`Gaia DR3 4936999799344230400`).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Replication claim under test):** Live ESA Gaia DR3, 2MASS, AllWISE, and STScI JWST Phase 2 records reproduce the reported distances (`875 ly`, `292 ly`), clean AllWISE `W3/W4` detections (`SNR >= 3`), monochromatic 2-blackbody parameters (`33x / 140 K / 3.1%` and `16x / 275 K / 3.1%`), and JWST target status for `2956570141274256512` and `4936999799344230400` within preregistered tolerances (`dist <= 2%`, `|ΔT*| <= 150 K`, `W4 <= 25%`, `T_DS <= 15%`, `gamma <= 35%`).
- **`H1` (Null counterfactual):** Either object's Gaia parallax distance, AllWISE `W3/W4` detection quality, monochromatic 2-blackbody fit, or STScI JWST GO 8301 target membership fails preregistered agreement bounds.
- **Binary Kill Condition:** Kill `H0` if either target violates any preregistered tolerance or fails independent STScI `8301.pdf` target confirmation.

## 2. Key Result & Figure

Both objects **survive** live catalog replication cleanly (`survived/`). Direct verification of STScI `https://www.stsci.edu/jwst/phase2-public/8301.pdf` (`137,884` bytes; PI Inseok Song) confirms `Gaia-DR2-4936999799344230400` as **Target #17** in JWST Cycle 4 GO Program 8301 (warm M-dwarf debris disks). Both targets have clean AllWISE detections (`AABB`, `W4 SNR = 4.47` for Cand F; `AAAB`, `W3 SNR = 31.93`, `W4 SNR = 8.97` for `4936999799344230400`), exact parallax distances (`874.97 ly` and `292.00 ly`), and monochromatic 2-blackbody fits matching Post 1 within `0.0–6.4%` (`naive_bb_nir_w1w2`: `35.12x` / `140.1 K` / `3.22%` for Cand F and `15.05x` / `272.0 K` / `3.22%` for `4936999799344230400`; `gaia_teff_mono_bb` default verifier row for Cand F: `32.25x` / `137.4 K` / `3.45%`, which is `11.3%` above Post 1's claimed `3.1%` `gamma` — `10.14%` relative difference under the verifier's `|c - o| / o` denominator — and within `125.7 K` of claimed `T*`).

![CF03 Live catalog replication of Cand F and JWST GO 8301 M-dwarf](figure.svg)

| Target | Source | Dist (ly) | `T*` (K) | `W4 / F_phot` | `T_DS` (K) | `gamma` (%) | `L_IR / L*` (%) | AllWISE Quality / Notes |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Cand F** `2956570141274256512` | Post 1 Claim | `875` | `3800` | `33x` | `140` | `3.1%` | `3.20%` | — |
| | Live `naive_bb_nir_w1w2` | `874.97` | `3865.0` | `35.12x` | `140.1` | `3.22%` | `3.33%` | Reproduces Post 1 pipeline (`0.0–6.4%`) |
| | Live Gaia `Teff` mono BB *(verifier default)* | `874.97` | `3674.3` | `32.25x` | `137.4` | `3.45%` | `3.57%` | `AABB`, `W3=5.65`, `W4=4.47`, `0` nb `15"` |
| | True Wright (2010) Table 1 | `874.97` | `3674.3` | `32.03x` | `111.3` | `4.48%` | `4.69%` | Exact Table 1 `f_c(T)` + `F_nu ~ nu^-2` ZPs |
| | Hephaistos III (`arXiv:2607.25701`) | `864.4` (BJ) | `3533 ± 44` | — | `176 ± 21` | — | `16.7 ± 3.2%` | Calibrated M-dwarf atmosphere (`L_DS/L*`) |
| **JWST M-Dwarf** `4936999799344230400` | Post 1 Claim | `292` | `3300` | `16x` | `275` | `3.1%` | `3.20%` | — |
| | Live `naive_bb_nir_w1w2` *(verifier default)* | `292.00` | `3170.0` | `15.05x` | `272.0` | `3.22%` | `3.33%` | `AAAB`, `W3=31.93`, `W4=8.97` |
| | True Wright (2010) Table 1 | `292.00` | `3170.0` | `15.27x` | `272.0` | `3.31%` | `3.42%` | STScI `8301.pdf` Target #17 confirmed |

**Audit disclosure:** The frozen Post 1 script originally skipped `8301.pdf` due to a `urls[:1]` slice and substituted optical-TiO-biased `2690 K` when `teff_gspphot` was null for `4936999799344230400`; direct post-audit verification (`post_audit_checks.json`) resolved both without altering frozen pins.

## 3. Verified Historical Data & Literature Comparison

- **STScI JWST Cycle 4 GO Program 8301** (`https://www.stsci.edu/jwst/phase2-public/8301.pdf`, PI Inseok Song): *"JWST Mid-IR Observations of Warm Debris Disks around Nearby M-dwarfs"* — lists `Gaia-DR2-4936999799344230400` as Target #17 (`MIRI LRS`), targeted as a warm circumstellar debris disk.
- **Suazo et al. (2024)**, *MNRAS* 531, 695 (`DOI: 10.1093/mnras/stae1186`; `arXiv:2405.02927`) & **Korn et al. (2026)** (`arXiv:2607.25701`): Original Project Hephaistos discovery and calibrated atmospheric parameters for Candidate F.
- **Wright et al. (2010)**, *AJ* 140, 1868 (`DOI: 10.1088/0004-6256/140/6/1868`; `arXiv:1008.0031`, Table 1): Exact WISE color-correction and zero-point standards used for the calibrated `111.3 K` / `272.0 K` checks.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/08_chain_cf03/cf03_verify.py
python3 -B -m unittest discover -s bundles/08_chain_cf03 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The null hypothesis that Post 1 fabricated or miscalculated the Gaia DR3 / AllWISE catalog photometry or JWST GO 8301 targeting of `2956570141274256512` and `4936999799344230400` is falsified; both objects and their basic monochromatic fits replicate.
- **What We Cannot Say:** Catalog replication does not imply a Dyson-swarm origin. `4936999799344230400` is a JWST warm-debris-disk target, and Candidate F's `T_DS` and `L_IR/L*` shift substantially once calibrated M-dwarf atmospheres (`arXiv:2607.25701`) and Wright (2010) bandpass corrections are applied.
- **What We Cannot Falsify:** Whether Candidate F hosts a sub-arcsecond background dusty galaxy (like Hephaistos D and E resolved by JWST/MIRI in `arXiv:2607.09460`) remains open pending high-resolution MIRI/ALMA observations (`certifies_zero_unknowns: false`).
