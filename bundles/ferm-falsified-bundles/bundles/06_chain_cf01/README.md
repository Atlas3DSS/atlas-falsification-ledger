# Bundle 06 (CF01) — Zero Sun-Like Stars with Warm Mid-IR Excess Within 326 Light-Years

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C7` / `Arm 1`): *"found 0 sun-like stars with warm mid-ir excess within 326 light-years"*

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** Zero main-sequence sun-like (G-type) stars within `326.16 ly` (`100 pc`, Gaia DR3 `parallax >= 10.0 mas`) exhibit genuine warm mid-infrared (`12–22 µm`) excess above photospheric flux.
- **`H1` (Null counterfactual):** The `100 pc` solar neighborhood contains clean, high-latitude, isolated G-dwarf warm debris-disk hosts (`Ks - W4 >= 0.50` or `W4 >= 2x` photosphere), and an automated `0` count arises from AllWISE `W1 < 8.1` saturation censoring (`89.0%` of clean-W4 100 pc G-dwarfs), Gaia cross-match dropout on nearby bright stars, and an unstated `W4 >= 10x` Dyson-scale threshold.
- **Binary Kill Condition:** Kill `H0` if live ESA Gaia DR3 × 2MASS × AllWISE queries plus verified solar-neighborhood literature benchmarks yield `>= 1` clean, isolated, high-latitude (`|b| >= 10°`, `cc_flags = 0000`, `ext_flag = 0`, `0` Gaia neighbors within `15"`) main-sequence G-dwarf within `326.16 ly` with warm mid-IR excess.

## 2. Key Result & Figure

Live ESA Gaia DR3 × 2MASS × AllWISE census (`12,250` main-sequence G-dwarfs within `100 pc`; `7,200` with clean W4 `SNR >= 5`, `ext_flag = 0`, `Ks >= 4.5`) falsifies `H0`: **82** stars satisfy `Ks - W4 >= 0.50` with `cc_flags = 0000`, **14** reach `W4 >= 2.0x` photosphere, and **9** of the top 15 sit at high Galactic latitude (`|b| >= 10°`), led by isolated `Gaia DR3 5498909546046688256` (`284.52 ly`, `b = -29.1°`, `W4 = 4.18x`, `SNR = 16.96`, `0` neighbors in `15"`) and `Gaia DR3 4867855155206070784` (`254.83 ly`, `b = -40.9°`, `W4 = 2.67x`, `SNR = 13.24`, `0` neighbors in `15"`).

![CF01 100 pc sun-like census and verified counterexamples](figure.svg)

| Stratum (`<= 326.16 ly` Main-Sequence G-Dwarfs) | Count | Diagnostic Mechanism |
|---|---:|---|
| Gaia DR3 100 pc G-dwarfs (`5300–6000 K`, `logg >= 4.0`, `RUWE < 1.4`) | `12,250` | Full parallax-selected volume (`parallax >= 10.0 mas`) |
| Clean AllWISE W4 (`SNR >= 5`, `ext_flag = 0`, `Ks >= 4.5`) | `7,200` | Denominator for census rates |
| AllWISE `W1` saturated (`W1 < 8.1 mag`) | `6,408` | **89.0%** saturate `W1`; naive unsaturated cuts drop nearby G-dwarfs |
| Warm excess `Ks - W4 >= 0.50` (`cc_flags[3] = 0` / `0000`) | `126` / `82` | Direct refutation of `0` warm mid-IR claim |
| Warm excess surviving naive `W1 > 8.1` + `cc_flags = 0000` | `59` | Non-zero even under naive `W1` saturation filter |
| Moderate excess `W4 >= 2.0x` (`cc_flags = 0000`) | `14` | `9` of top 15 at `abs(b) >= 10°` |
| Extreme Dyson-scale `W4 >= 10.0x` (`abs(b) >= 10°`, clean) | `0` | Sole raw `12.26x` hit (`2066466133709268480`) sits in Cygnus X (`b = -0.13°`, cirrus confound) |

**De Morgan diagnosis:** Once Cygnus-X Galactic-plane cirrus (`b = -0.13°`, `W4 SNR = 7.81`) is excluded, **0** clean high-latitude sun-like stars within `326 ly` reach `W4 >= 10x`. Combining an unstated `>= 10x` Dyson-scale threshold with `89.0%` `W1` bright-star saturation and `gaiadr3.allwise_best_neighbour` dropouts (`HD 69830`, `HD 107146`, `HD 38858`) creates the `0` count reported as `"0 sun-like stars with warm mid-ir excess"`.

## 3. Verified Historical Data & Literature Comparison

- **Beichman et al. (2005)**, *ApJ* 626, 1061 (`DOI: 10.1086/430059`): Identified warm asteroid-belt dust around nearby solar-type star **HD 69830** (`41.03 ly`, G8V/K0V), dropped by Gaia DR3's default `allwise_best_neighbour` table due to brightness and proper motion.
- **Patel, Metchev & Heinze (2014)**, *ApJS* 212, 10 (`DOI: 10.1088/0067-0049/212/1/10`; `arXiv:1403.3435`): Calibrated saturated WISE photometry to identify **220** Hipparcos warm debris-disk hosts within `75 pc` (`245 ly`), raising known `10–30 µm` excesses within `75 pc` to **379**, and explicitly documenting bright-star WISE `W1/W2` saturation censoring.
- **Cotten & Song (2016)**, *ApJS* 225, 15 (`DOI: 10.3847/0067-0049/225/1/15`; `arXiv:1606.01134`): All-sky Tycho-2 × AllWISE census (`~500` Prime and `>= 1,200` Reserved IR-excess stars), including solar-neighborhood G-dwarfs **HD 61005** (`118.89 ly`, `W4 = 2.04x`, `14.7σ`), **HD 377** (`125.26 ly`, `5.85σ`), and **HD 107146** (`89.59 ly`, `11σ`).
- **Contardo & Hogg (2024)**, *AJ* 168, 157 (`DOI: 10.3847/1538-3881/ad6b90`; `arXiv:2403.18941`): Data-driven Gaia DR3 × 2MASS × unWISE search across `~5 million` main-sequence FGK stars identifying 53 extreme warm mid-IR excess candidates (`1.1e-5` occurrence rate).

## 4. Reproducible Deterministic Verification

Requires Python 3.10+ (standard library only):

```sh
python3 -B bundles/06_chain_cf01/cf01_verify.py
python3 -B -m unittest discover -s bundles/06_chain_cf01 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The literal claim that `0` sun-like stars within `326.16 ly` have warm mid-IR excess is falsified by `82` clean (`cc_flags = 0000`) Gaia DR3 × AllWISE G-dwarfs, `9` high-latitude clean stars in the top 15 (`<= 4.18x`), and published nearby G-dwarf debris disks (`HD 69830`, `HD 61005`, `HD 107146`, `HD 377`).
- **What We Cannot Say:** This census does not prove every one of the `82` catalog-clean excess stars hosts a circumstellar debris disk without high-resolution MIRI/ALMA imaging; some may host sub-beam background galaxies. In the restricted context of clean high-latitude G-dwarfs with `W4 >= 10x`, the count is indeed `0` (maybe in that narrowed context the null holds; we cannot generalize from catalog cuts alone).
- **What We Cannot Falsify:** The presence of optically obscured or cooler (`< 80 K`) dust/structures undetectable at WISE `22 µm` sensitivity or behind saturated `Ks < 4.5` cores (`certifies_zero_unknowns: false`).
