# Bundle 23 (CF18) — `Gaia DR3 1227155036451758208` `"Zero Prior Papers / Uncataloged"` vs. Published Survey Catalogs and `ELG-4`

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claims:** Post 3 (`2131875326892429718`, `C08`) & Post 4 (`2131876974645608630`, `C2`): `Gaia DR3 1227155036451758208` is *"uncataloged"* with *"0 prior papers"* / *"still 0 prior papers on it."* (Post 1's distinct provenance and unnamed-galaxy claims are split into atomic bundles [24 — CF19](../24_chain_cf19/README.md) and [25 — CF20](../25_chain_cf20/README.md) to enforce strictly `<= 1` counterfactual pair per bundle.)

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Priority & catalog claim under test):** `Gaia DR3 1227155036451758208` is uncataloged with zero prior peer-reviewed publications or public anomaly releases before Post 3 (`2026-12-12T22:14:20Z`).
- **`H1` (Null counterfactual):** Coordinate cone matching (`<= 0.3"`) across VizieR and public repositories proves `Gaia DR3 1227155036451758208` appeared in **3 peer-reviewed survey catalog papers** flagging its mid-IR excess and chromatic optical variability (`Marton+2016`, `Heinze+2018`, `Chen+2020`) plus public GitHub anomaly release **`ELG-4`** (`pharaouk/elg-discoveries`) **58.56 hours before Post 3**.
- **Binary Kill Condition:** Kill `H0` if `>= 1` coordinate-matched peer-reviewed catalog publication OR prior public anomaly release for `Gaia DR3 1227155036451758208` precedes `2026-12-12T22:14:20Z`.

## 2. Key Result & Figure

String-searching only the Gaia DR3 integer ID or SIMBAD misses coordinate-matched survey catalog papers filed under `AllWISE`, `ATLAS`, and `ZTF` designations. Coordinate cross-matching establishes a `10.6`-year prior peer-reviewed catalog record plus a public GitHub anomaly release `58.56 hours` before Post 3.

![CF18 Prior literature and ELG-4 timeline for Gaia DR3 1227155036451758208](figure.svg)

| Prior Record for `1227155036451758208` | Date (UTC) | Lead Time Before Post 3 | Coordinate Match & Verified Content |
|---|---|---:|---|
| **Marton et al. (2016)**, *MNRAS* 458, 3479 | `2016-05-01` | `-10.6 yr` | `J141635.61+135935.0` (`0.28"`): AllWISE Class III / evolved YSO candidate |
| **Heinze et al. (2018)**, *AJ* 156, 241 | `2018-12-01` | `-8.0 yr` | `ATO J214.1484+13.9930` (`0.05"`, 175 epochs): ATLAS variable (`1.58x` chromatic) |
| **Chen et al. (2020)**, *ApJS* 249, 18 | `2020-07-01` | `-6.5 yr` | `ZTFJ141635.63+135934.8` (`0.05"`): ZTF variable (`gAmp = 0.164, rAmp = 0.162`) |
| **`pharaouk/elg-discoveries` (`ELG-4`)** | `2026-12-10 11:40:55Z` | **`-58.56 hr`** | `1227155036451758208` released as mid-IR + optical anomaly (`765cde4c63`) |

**Fair De Morgan credit:** `Gaia DR3 1227155036451758208` has `0` SIMBAD entries, `0` arXiv alias hits across 7 identifiers, `0` Gaia `vari_summary` / AAVSO VSX rows, and `0` dedicated single-object peer-reviewed papers. The three peer-reviewed hits are automated all-sky survey catalog papers, and `ELG-4` is a public GitHub release.

## 3. Verified Historical Data & Literature Comparison

- **Marton et al. (2016)**, *MNRAS* 458, 3479 (`DOI: 10.1093/mnras/stw398`, VizieR `J/MNRAS/458/3479/clasiii`).
- **Heinze et al. (2018)**, *AJ* 156, 241 (`DOI: 10.3847/1538-3881/aae47f`, VizieR `J/AJ/156/241/table4`).
- **Chen et al. (2020)**, *ApJS* 249, 18 (`DOI: 10.3847/1538-4365/ab9cae`, VizieR `J/ApJS/249/18`).
- **`pharaouk/elg-discoveries`** (`https://github.com/pharaouk/elg-discoveries`, commit `765cde4c6355b2308a438eca97aee9263aabab2c`).

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/23_chain_cf18/cf18_verify.py
python3 -B -m unittest discover -s bundles/23_chain_cf18 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The unqualified claims that `Gaia DR3 1227155036451758208` is uncataloged with `"0 prior papers"` and represents a first public anomaly release are falsified by `Marton+2016`, `Heinze+2018`, `Chen+2020`, and `ELG-4` (`58.56 hr` earlier).
- **What We Cannot Say:** Prior appearance in three all-sky survey catalogs and a GitHub repository does not mean `Gaia DR3 1227155036451758208` had ever received dedicated spectroscopic follow-up; it still has `0` SIMBAD entries and `0` dedicated single-object papers.
- **What We Cannot Falsify:** Additional unindexed survey tables outside VizieR, ADS, arXiv, and GitHub remain unobserved (`certifies_zero_unknowns: false`).
