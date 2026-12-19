# Bundle 20 (CF15) — Cross-Post Seam #1: Single Corrupted ZTF Frame (`expid 154841694`) Creates Fake Achromaticity, Contradicting Post 3 and Four Observatories

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Cross-Post Seam:** Post 3 (`2131875326892429718`, `22:14:20Z`) cited Gaia `9.9% BP > 8.1% G > 7.5% RP` blue-dominant chromaticity on `Gaia DR3 1227155036451758208`; **6.5 minutes later**, Post 4 (`2131876974645608630`, `22:20:53Z`, `C1, C4, arm3, arm4`) claimed the **exact same star** dims *"almost perfectly achromatic across green, red, and infrared (std_g = 0.111, std_r = 0.111 mag) — all 3 color bands drop in lockstep, which means optically thick opaque material, not thin dust."*

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Post 4 headline physics claim):** `Gaia DR3 1227155036451758208` dims achromatically (`1:1:1:1:1`) across optical and infrared bands (`std_g = std_r = 0.111 mag`), demonstrating optically thick opaque material rather than micron-scale dust.
- **`H1` (Null counterfactual):** The `0.111 == 0.111` equality is an artifact of ONE unflagged bad-PSF ZTF exposure (`expid 154841694`) that simultaneously plunged two same-CCD control stars by `+2.40` and `+1.70 mag`; excluding that single frame restores strong monotonic chromaticity across four independent observatories (`ZTF`, `ATLAS`, `Gaia DR3`, and flat `NEOWISE-R W1/W2`), ruling out opaque material in favor of micron-scale dust (`R_V ~ 4–5`).
- **Binary Kill Condition:** Kill `H0` if `expid 154841694` drops `>= 1` same-CCD control star, OR matched-epoch Deming `dg/dr` 30-day block bootstrap 95% CI lower bound exceeds `1.05`, OR contemporaneous NEOWISE `W1/r` dimming ratio falls below `0.50`.

## 2. Key Result & Figure

All three kill conditions fire. On `expid 154841694` (`MJD 59302.4169444`, ZTF `field = 529`, `ccdid = 0xf`, `catflags = 0`; preceding `zg` exposure `1.46 hr` earlier was flagged `catflags = 32768`), the target (`+1.835 mag`, `chi = 10.94`, `sharp = +0.877`), Control 1 (`0.73'` away, `+2.396 mag`, `chi = 11.42`, `sharp = +1.435`), and Control 4 (`9.31'` away, `+1.701 mag`, `chi = 7.89`, `sharp = +0.887`) plunged together. That single corrupted frame inflated target `std_zr` from **`0.0891 mag`** to **`0.1112 mag`** (reproduced analytically by the 1-outlier variance identity to `0.1112 mag`, exact `0.11120`), accidentally matching `std_zg = 0.1108 mag` (while `std_zi = 0.0701 mag` was already `37%` smaller). Note Post 4's footnote also miscounted `MJD 59302.42` as `"1 additional"` frame (`-1.84 mag` sign flipped; it is inside `N = 759` and `+1.835 mag` fainter).

![CF15 expid 154841694 same-CCD bad-frame audit and 5-band dimming law](figure.svg)

| Observatory / Metric (Clean, Excl. `expid 154841694`) | Measured Value | Post 4 Opaque Prediction | Verdict |
|---|---:|---:|---|
| ZTF `std_zg / std_zr / std_zi` (2018–2025) | **`0.1108 / 0.0891 / 0.0701`** | `0.111 / 0.111 / 0.111` | **FAIL** |
| ZTF matched-epoch Deming `dg/dr` (`abs(dt) <= 1 d`, `N = 319`) | **`1.267`** (`30d CI [1.220, 1.329]`, `> 6σ`) | `1.000` | **FAIL** |
| ZTF Bland-Altman `corr(g - r, avg)` & matched-pair bowl `dg/dr`, `di/dr` | `+0.671`; `1.391`, `0.782` | `0.000`; `1.000`, `1.000` | **FAIL** |
| ATLAS `rms_c / rms_o` (2015–2017, Heinze+2018) | **`1.58`** (`0.0606 / 0.0383`) | `1.00` | **FAIL** |
| Gaia DR3 `v_BP / v_G / v_RP` (2014–2017; Post 3's own data) | **`9.89% > 8.11% > 7.45%`** (`1.328x`) | `1.000x` | **FAIL** |
| NEOWISE-R (`N = 302`, 2014–2024) `ΔW1` / `ΔW2` during optical bowl | **`+0.0215 mag (-1.96%)` / `+0.0080 (-0.73%)`** | `~20%` lockstep (`0/86` drops) | **FAIL** |

## 3. Verified Historical Data & Literature Comparison

- **Bland & Altman (1986)**, *The Lancet* 327(8476), 307–310 (`DOI: 10.1016/S0140-6736(86)90837-8`): Equal marginal standard deviations (`std_X = std_Y`) never establish 1:1 agreement; matched-pair differences and level-correlation tests are mandatory.
- **Wang & Chen (2019)**, *ApJ* 877, 116 (`DOI: 10.3847/1538-4357/ab1c61`): Standard `R_V = 3.1` optical-to-mid-IR extinction ratios (`g:r:i:W1:W2 = 1.431:1.000:0.739:0.046:0.031`). The observed slope (`1.267–1.391 : 1.000 : 0.782–0.807 : 0.138 : 0.051`) matches slightly larger micron-scale dust (`R_V ~ 4–5`), ruling out opaque blocks (`1:1:1:1:1`) and disfavoring pure `3500 K` starspots (`W1/r = 0.34`).
- **Meng et al. (2017)**, *ApJ* 847, 131 (`DOI: 10.3847/1538-4357/aa899c`) & **Boyajian et al. (2018)**, *ApJL* 853, L8 (`DOI: 10.3847/2041-8213/aaa405`): Established chromatic dust extinction as the primary test ruling out opaque macroscopic screens on KIC 8462852.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/20_chain_cf15/cf15_verify.py
python3 -B -m unittest discover -s bundles/20_chain_cf15 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Both Post 4's `"std_g = 0.111, std_r = 0.111"` equality and its `"optically thick opaque material, not thin dust"` mechanism are falsified by same-CCD control forensics (`expid 154841694`) and four independent observatories (`ZTF, ATLAS, Gaia, NEOWISE`).
- **What We Cannot Say:** Ruling out opaque screens does not isolate the exact grain size distribution (`R_V ~ 4–5` micron dust vs mixed dust + minor starspot modulation); multi-band optical/NIR spectroscopy during an active dimming event is needed.
- **What We Cannot Falsify:** A minor gray component (`< 15%` of total amplitude) embedded beneath dominant micron-scale dust reddening remains within the `W1` (`-1.96%`) uncertainty envelope (`certifies_zero_unknowns: false`).
