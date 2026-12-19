# Bundle 21 (CF16) — Boyajian-Analog `"10x Deeper Secular Bowl"` and Extreme Debris Disk Claim vs. Stationary DRW Red Noise

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claims:** Post 4 (`2131876974645608630`, `C3, C5, C7` / `arm1, arm2, arm5`): *"massive, aperiodic 20–28% brightness plunges ... riding on top of a multi-year dimming bowl like boyajian's star, except 10x deeper ... probably an uncataloged extreme debris disk / giant colliding planetesimal swarm."*

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Time-series & classification claim under test):** The 2019–2021 optical excursion on `Gaia DR3 1227155036451758208` is a statistically rare Boyajian-analog secular dimming bowl (`p_DRW < 0.05`, autocorrelation-adjusted 30-day block McNemar clearing Fold-1 Holm `<= 0.0002`) riding on a steady quiescent continuum and isolating an extreme debris disk over young/evolved Class III disks.
- **`H1` (Null counterfactual):** While dimming against quiet field controls is physically real (`0/1,354` control-vs-control false dips), strong temporal autocorrelation (`lag1_rho = 0.96`, `tau = 232.8 d`, `n_eff ~ 10–17`) deflates 30-day block McNemar to `7/0` (`p = 0.0156`), a stationary Damped Random Walk (`tau = 232.8 d`, `sigma = 0.086 mag`) reproduces a bowl at least as deep **`39.8%` of the time (`drw_p_bowl = 0.398`)**, pre-ZTF Gaia/ATLAS show continuous variability rather than Boyajian's flat `100.0% ± 0.1%` baseline, and `vbroad = 12.38 km/s` + flat NEOWISE W1/W2 + Marton+2016 Class III status leave a young Class III / RZ Psc-like disk uneliminated.
- **Binary Kill Condition:** Kill `H0` if stationary DRW reproduces the observed `zr` yearly-median span (`0.215 mag`) at `p >= 0.05`, OR 30-day block McNemar exceeds the Fold-1 Holm cutoff (`0.0002`), OR competing Class III / RZ Psc-like disk classes remain uneliminated.

## 2. Key Result & Figure

All three kill conditions fire on live ZTF DR23, Pan-STARRS1 `g`, ATLAS, Gaia DR3, and NEOWISE-R archives. The 2019–2021 optical dimming is real relative to quiet same-field controls (empirical `ctrl2` vs `ctrl1` produces `0/1,354` false dips), and post-hoc diurnal-alias-masked GLS confirms no strong short period in `[0.15, 30 d]` (`max R² <= 0.057`; frozen `arm2` hard-failed on Palomar's unmasked `P = 0.996 d` diurnal alias). However, exact DRW maximum likelihood (Kelly et al. 2009) yields relaxation timescale `tau = 232.82 d` and amplitude `sigma = 0.0862 mag`, generating `N_mc = 200` stationary realizations whose median 7-year yearly-median span is `0.196 mag` (`p95 = 0.326 mag`, **`drw_p_bowl = 0.398`** vs observed `0.215 mag`). Autocorrelation reduces `arm1`/`arm5` from naive i.i.d. `n = 1,423 / 624` (`raw PASS_SCREEN` invalid as i.i.d.) to `7/0` 30-day blocks (`p = 0.0156 > 0.0002`).

![CF16 Multi-year chromatic ZTF vs flat NEOWISE light curve and DRW null](figure.svg)

| Diagnostic | Measured Value | Significance / Implication |
|---|---:|---|
| Observed `zr` yearly-median span (2018–2025) | `0.2151 mag` | `2020 = 13.433` vs `2024 = 13.218` |
| Stationary DRW (`tau = 232.8 d`, `sigma = 0.086 mag`) | median `0.196 mag`, `p95 = 0.326` | **`drw_p_bowl = 0.398`** (ordinary red noise) |
| Autocorrelation-adjusted 30-day block McNemar | `7 / 0` blocks, `p = 0.0156` | Fails Fold-1 Holm cutoff (`0.0002`) |
| Optical bowl depth vs contemporaneous NEOWISE `W1 / W2` | `18.8% g / 13.4% r / 10.0% i` vs `2.0% / 0.7%` | Strongly chromatic; zero IR collision brightening |
| Competing disk classification indicators | `vbroad = 12.38 km/s`, `Marton+2016 Class III` | Evolved young Class III / RZ Psc-like disk uneliminated |

## 3. Verified Historical Data & Literature Comparison

- **Kelly, Bechtold & Siemiginowska (2009)**, *ApJ* 698, 895 (`DOI: 10.1088/0004-637X/698/1/895`): Continuous-time Ornstein-Uhlenbeck / Damped Random Walk (DRW) red-noise model demonstrating multi-year excursions mimic secular trends over finite windows.
- **Meng et al. (2017)**, *ApJ* 847, 131 (`DOI: 10.3847/1538-4357/aa899c`) & **Boyajian et al. (2018)**, *ApJL* 853, L8 (`DOI: 10.3847/2041-8213/aaa405`): Established KIC 8462852's flat `100.0% ± 0.1%` quiescent continuum and chromatic extinction.
- **Marton et al. (2016)**, *MNRAS* 458, 3479 (`DOI: 10.1093/mnras/stw398`): Previously selected `J141635.61+135935.0` as an AllWISE Class III / evolved YSO candidate.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/21_chain_cf16/cf16_verify.py
python3 -B -m unittest discover -s bundles/21_chain_cf16 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Calling the 2019–2021 excursion a statistically significant non-DRW Boyajian analog or an established extreme debris disk is falsified by `drw_p_bowl = 0.398`, `30d-block p = 0.0156`, continuous pre-ZTF variability, and uneliminated Class III / RZ Psc-like disks.
- **What We Cannot Say:** Falsifying premature EDD classification does not eliminate EDD as a viable leading hypothesis; `Gaia DR3 1227155036451758208` is genuinely a dusty, chromatically varying nearby K/M dwarf (`CF11`, `CF15`).
- **What We Cannot Falsify:** Distinguishing a mature extreme debris disk from a ~20–100 Myr isolated Class III / RZ Psc-like disk requires optical spectroscopy (`Li 6708 Å`, `H-alpha`, `Ca II`) and multi-decade photometric monitoring (`certifies_zero_unknowns: false`).
