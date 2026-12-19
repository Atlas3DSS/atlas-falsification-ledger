# Bundle 14 (CF09) — Selective Omission Audit of Star #2 (`Gaia DR3 6369814255228361216`)

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 2 (`2131872636703506673`, `C07`): Star #2 (`AllWISE J210357.04-745533.6`) is plotted in the 4-star forensic figure (`W4 = 8.20x`, `T_DS = 185 K`) but omitted from the post's photobomber explanations for `#1`, `#3`, and `#4`.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Implicit survivor claim under test):** Omitted Star #2 survives archival forensics as a clean, star-centered (`W4 peak <= 3.5"`), high-contrast (`>= 3.0 IQR`), high-SNR (`>= 5.0`) unexplained `22 µm` excess with an empty `12"` optical beam.
- **`H1` (Null counterfactual):** Despite sitting in the cleanest foreground patch of the four (`E(B-V) = 0.0531`, `IRAS 100 µm = 2.59 MJy/sr`, `0` catalogued neighbors `<= 15"`), Star #2 fails as a clean unexplained `22 µm` anomaly because AllWISE W4 is borderline (`w4snr = 3.4`), unWISE W4 peaks **`5.83"` SE** with weak center contrast (`1.88 IQR` bilinear `< 3.0`), and DESI LS-DR10 FITS detects **3 uncatalogued faint red optical sources** inside the `12"` W4 beam (`6.40"`, `8.12"`, `8.15"`).
- **Binary Kill Condition:** Kill `H0` if unWISE W4 peak offset exceeds `3.5"`, OR bilinear center contrast falls below `3.0 IQR`, OR `W4 SNR < 5.0` coincides with uncatalogued optical sources inside the `12"` beam.

## 2. Key Result & Figure

Star #2 fails all three W4 checks simultaneously. While its `12 µm` W3 image is compact and centered (`peak 1.94"` SW at `dE = -1.38", dN = -1.38"`, **center contrast `5.68 IQR`**, peak contrast `8.68 IQR`, `w3snr = 14.5`) and its foreground sky has minimal dust (`E(B-V) = 0.0531`), the `22 µm` unWISE W4 peak sits `5.83"` SE (`dE = +4.13"`, `dN = -4.13"`), **center contrast drops to `1.88 IQR` bilinear (`1.89 IQR` pixel-rounded)** (`peak contrast = 3.37 IQR`), AllWISE `w4snr = 3.4` (`w4sigmpro = 0.319`), and direct `5×5`-pixel (`1.31"`) aperture photometry on `star2_ls_dr10.fits` (`0.262"/px`) detects 3 faint red optical sources at `6.40"` NE (`dE = +5.90", dN = +2.49"`, `z = 20.90, r-z = 1.25`), `8.12"` NW (`dE = -7.73", dN = +2.49"`, `z = 21.47, r-z = 2.56`, hyper-red faint galaxy candidate), and `8.15"` SW (`dE = -7.21", dN = -3.80"`, `z = 22.00, r-z = 0.85`).

![CF09 Star #2 12-arcsec beam map and W3/W4 forensic gates](figure.svg)

| Diagnostic (`Gaia DR3 6369814255228361216`) | Measured Value | Gate | Outcome |
|---|---:|---|---|
| Foreground dust `E(B-V)_SFD` / `IRAS 100 µm` | `0.0531` / `2.59 MJy/sr` | Clean sky check | Cleanest of `#1–#4` |
| Catalogued neighbors `<= 15"` (NED/Gaia/WISE) | **`0`** | Retracted NED self-match bug | Clean |
| AllWISE `W3 SNR` / unWISE W3 peak & center contrast | `14.5` / `1.94"` SW / **`5.68 IQR`** (peak `8.68`) | `SNR >= 5`, `<= 3.5"`, `>= 3 IQR` | PASS |
| AllWISE `W4 SNR` (`w4sigmpro`) | **`3.4`** (`0.319`) | `>= 5.0` high-SNR | Borderline |
| unWISE W4 peak offset / center contrast | **`5.83"` SE** / **`1.88 IQR`** (pixel `1.89`, peak `3.37`) | `<= 3.5"`, `>= 3.0 IQR` | **FAIL** |
| Uncatalogued LS-DR10 faint red sources `<= 12"` | **`3`** (`6.40"`, `8.12"`, `8.15"`) | `0` beam contaminants | **FAIL** |

**Audit disclosure:** The frozen Post 2 script originally counted Star #2's own NED WISEA (`0.07"`) and 2MASS (`0.87"`) records as `2` neighbors; that bug is retracted (`0` true catalogued neighbors), and `H0` still fails independently on Factor A2 plus direct LS-DR10 FITS detections.

## 3. Verified Historical Data & Literature Comparison

- **Silverberg et al. (2018)**, *ApJ* 868, 43 (`DOI: 10.3847/1538-4357/aae3e3`): Demonstrated `13/13` marginal `W4 SNR > 3` M-dwarf excesses broke down into faint optical/IR background blends upon deep imaging.
- **Cutri et al. (2013)**, *AllWISE Explanatory Supplement*: Documents Eddington-biased low-SNR (`SNR ~ 3–4`) W4 detections inside the `12"` beam.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/14_chain_cf09/cf09_verify.py
python3 -B -m unittest discover -s bundles/14_chain_cf09 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Star #2 is not a clean, high-SNR, star-centered `22 µm` anomaly in AllWISE/unWISE; its W4 peak is displaced `5.83"` SE with `1.88 IQR` contrast and `3` uncatalogued faint red LS-DR10 sources inside the `12"` beam.
- **What We Cannot Say:** Whether one of the 3 faint red optical sources (`6.40"–8.15"`) or a noise fluctuation produces the `5.83"` SE W4 peak cannot be established without deeper mid-IR imaging.
- **What We Cannot Falsify:** A faint genuine circumstellar disk around Star #2 below AllWISE W4 sensitivity remains testable with JWST/MIRI; maybe in that deeper context Star #2 shows real warm dust — we cannot know from AllWISE (`certifies_zero_unknowns: false`).
