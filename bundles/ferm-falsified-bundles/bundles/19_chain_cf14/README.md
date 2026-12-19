# Bundle 19 (CF14) — Computer-Vision Cutout Contrast (`"63.8x above bg"`) and Sub-Beam Hot DOG Non-Identifiability

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 3 (`2131875326892429718`, `C07` / `arm2`): computer-vision cutout vetter measuring `"63.8x above bg"` proves zero background contaminant inside the `12"` WISE W4 beam of `Gaia DR3 1227155036451758208`.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** Achieving `"63.8x above bg"` contrast and roundness in WISE `22 µm` cutouts reproduces linearly at `22 µm` (`within 50%`) and rejects sub-beam background Hot DOGs (`r <= 3.5"`) inside WISE's `12"` W4 PSF (`FPR <= 10%`).
- **`H1` (Null counterfactual):** Linear photometry on `cutout_unwise-w3w4.fits` measures **`20.42x`** above `bg_MAD` in W4 (matching AllWISE `w4snr = 17.8` and AllSky `21.2`) vs **`66.60x`** in W3 — conflating `12 µm` W3 contrast with `22 µm` W4 (`3.12x` overstatement) — and in `arm2` (`n = 500`), **`100%` (`250/250`, `p = 1.0`) of compact sub-beam Hot DOGs (`r <= 3.5"`, `FWHM = 0.5"–2.5"`) pass contrast and roundness cutout vetting** (axis ratio `p95 = 1.023`).
- **Binary Kill Condition:** Kill `H0` if linear unWISE W4 contrast disagrees with `63.8x` by `> 50%`, OR compact sub-beam Hot DOGs (`r <= 3.5"`) pass cutout contrast/roundness vetting at FPR `> 10%`.

## 2. Key Result & Figure

Both kill conditions fire cleanly. Direct linear unWISE FITS photometry proves `63.8x` does not reproduce at `22 µm` (`W4 peak / bg_MAD = 20.42x`, `peak / bg_std = 19.00x`, consistent with AllWISE `w4snr = 17.8`), whereas `12 µm` W3 gives `66.60x` above `bg_MAD` (`50.66x` above `bg_std`). In `arm2` (`n = 500`), cutout vetting rejects dust walls and wide `12"` neighbors (`0%` false pass) but passes **`250/250` (`100%`)** of compact sub-beam Hot DOGs inside `r <= 3.5"` (median contrast `63.03x` vs centered disk `65.66x`, `p95` axis ratio `1.023`). Querying the correct DECaLS South hemisphere (`VII/292/south`, closing a frozen hemisphere bug) also surfaces a dirty halo source (`8000411129002194`, `pstar = 0.007`, `zphot = 0.827 ± 0.591`, `fclean = 0`) at `5.404"`.

![CF14 W3/W4 contrast conflation and arm2 sub-beam Hot DOG pass rates](figure.svg)

| Metric | Claimed / Expected | Measured | Outcome |
|---|---:|---:|---|
| `22 µm` W4 contrast above background | `63.8x` | **`20.42x`** (`W3 = 66.60x`) | **FAIL** (`3.12x` W3/W4 conflation) |
| `arm2` sub-beam Hot DOG (`r <= 3.5"`) false-pass rate | `<= 10%` | **`100.0%`** (`250/250`, `p = 1.0`) | **FAIL** |
| `arm2` Hot DOG `p95` axis ratio in `12"` W4 PSF | Elongated | `1.023` (indistinguishable from round) | **FAIL** |
| `arm2` dust wall & wide `12"` neighbor controls | Rejected | Rejected (`0%` false pass) | Valid on wide/diffuse clutter |

## 3. Verified Historical Data & Literature Comparison

- **Ren, Garrett & Siemion (2024)** (`arXiv:2405.14921`) & **Zackrisson et al. (2026)** (`arXiv:2607.09460`): Proved compact sub-beam Hot DOGs and starbursts (`~1"` offset, Hephaistos D and E) survive both WISE cutout vetting and CNN classifiers, requiring JWST/MIRI (`0.4"–0.7"` FWHM) to resolve.
- **Silverberg et al. (2018)**, *ApJ* 868, 43 (`DOI: 10.3847/1538-4357/aae3e3`): Documented sub-beam blending limits of WISE `12"` cutout inspection.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/19_chain_cf14/cf14_verify.py
python3 -B -m unittest discover -s bundles/19_chain_cf14 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The `"63.8x above bg"` `22 µm` figure does not reproduce linearly (`W4 = 20.4x`), and single-band WISE cutout contrast/roundness cannot rule out sub-beam Hot DOGs inside `r <= 3.5"`.
- **What We Cannot Say:** Cutout vetting remains effective against wide `> 10"` neighbors and extended dust walls (`CF07`), and independent linear unWISE W3 (`0.17"`) / W4 (`0.27"–0.69"`) centroids plus `FIRST/NVSS/VLASS = 0` (`CF11`) constrain contamination far more tightly than raw contrast alone.
- **What We Cannot Falsify:** Whether a sub-arcsecond (`< 1.5"`) radio-quiet Hot DOG sits behind the saturated optical core of `1227155036451758208` requires JWST/MIRI or ALMA (`certifies_zero_unknowns: false`).
