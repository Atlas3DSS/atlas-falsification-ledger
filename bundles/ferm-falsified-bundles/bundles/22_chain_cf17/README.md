# Bundle 22 (CF17) — Cross-Post Seam #2: Post 3's `"Sole Survivor"` Claim Refuted by 26 Stars, Including Post 1's Own Target

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Cross-Post Seam:** Post 3 (`2131875326892429718`, `C09`) claimed *"invent a new filter for dyson swarms ... out of the entire 435-light-year high-latitude sky, only one star survived"* (`Gaia DR3 1227155036451758208`). Aggregating Post 1 and Post 3 reveals that **Post 1's own JWST M-dwarf (`Gaia DR3 4936999799344230400`, `292.0 ly`, `b = -62.0°`) passes every single Post 3 catalog criterion — even at `|b| >= 60°`.**

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Novelty & uniqueness claim under test):** Combining Gaia `v_g > 3%` + isolated WISE `12–22 µm` excess + cutout vetting is a newly invented filter whose sole clean main-sequence survivor within `435 ly` at high Galactic latitude is `Gaia DR3 1227155036451758208`.
- **`H1` (Null counterfactual):** Every component of the filter predates Post 3 (Suazo et al. 2024 Hephaistos II; Contardo & Hogg 2024; Disk Detective; Barber & Mann 2023), and scanning all `100,734` Gaia DR3 stars (`d <= 435 ly`, `|b| >= 20°`, `v_g > 3%`) yields **`26` clean main-sequence survivors** (`|b| >= 20°`), **`12`** (`|b| >= 30°`), **`10`** absent from Gaia's variable catalog, **`7`** with monotonic `v_BP > v_G > v_RP`, **`4`** strict `AAAA / RUWE <= 1.1 / W1-W4 >= 3.0` (including dead-on K7V twin `Gaia DR3 4404112795931977984`), and **`2` even at `|b| >= 60°`** — the second being Post 1's own star `4936999799344230400`.
- **Binary Kill Condition:** Kill `H0` if `> 1` clean high-latitude main-sequence survivor exists inside `435 ly` OR published prior art already combines the claimed filter components.

## 2. Key Result & Figure

Both factors fail simultaneously, and cross-post aggregation exposes an internal self-contradiction between Post 1 and Post 3. Even tightening Galactic latitude all the way to `|b| >= 60°` alongside `cc_flags = 0000`, `ext_flag = 0`, `RUWE <= 1.1`, `W1 - W4 >= 3.0`, `v_BP > v_G > v_RP`, and `phot_variable_flag = NOT_AVAILABLE` retains **two** stars: Post 3's target (`1227155036451758208`, `344.1 ly`, `b = +66.2°`) **and Post 1's own JWST M-dwarf (`4936999799344230400`, `292.0 ly`, `b = -62.0°`, `v = 18.16% / 14.72% / 13.05%`, `W1 - W4 = 3.56`, `RUWE = 1.09`, already visually cutout-vetted in Post 1's own figure)**.

![CF17 435-ly survivor cascade and |b| >= 30 deg survivor scatter](figure.svg)

| Key Survivor (`d <= 435 ly`, `cc = 0000`, `ext = 0`, `NOT_AVAILABLE`) | `d` (ly) | `b` (deg) | `RUWE` | `W1 - W4` | `v_BP / v_G / v_RP` (%) | Role |
|---|---:|---:|---:|---:|---:|---|
| **`1227155036451758208`** (`AAAA`) | `344.1` | `+66.2` | `0.99` | `3.46` | `9.89 / 8.11 / 7.45` | Post 3 target |
| **`4936999799344230400`** (`AAAB`) | `292.0` | **`-62.0`** | `1.09` | `3.56` | `18.16 / 14.72 / 13.05` | **Post 1 JWST M-dwarf (`C5`)** |
| **`4404112795931977984`** (`AAAA`, `IRAS F15452-0120`) | `334.2` | `+38.8` | `1.06` | **`6.15`** | `4.22 / 3.51 / 3.32` | K7V twin (`BP-RP = 1.76`, `M_G = 7.91`) |

## 3. Verified Historical Data & Literature Comparison

- **Suazo et al. (2024)**, *MNRAS* 531, 695 (`DOI: 10.1093/mnras/stae1186`; `arXiv:2405.02927`): Already combined Gaia DR3 + 2MASS + WISE `12–22 µm` excess + CNN cutout vetting for Dyson spheres.
- **Contardo & Hogg (2024)**, *AJ* 168, 157 (`DOI: 10.3847/1538-3881/ad6b90`; `arXiv:2403.18941`): Data-driven Gaia DR3 + 2MASS + unWISE mid-IR excess screening across `~5M` FGK stars.
- **Silverberg et al. (2018)**, *ApJ* 868, 43 (`DOI: 10.3847/1538-4357/aae3e3`): Multi-survey WISE cutout vetting (Disk Detective).
- **Barber & Mann (2023)**, *ApJ* 953, 127 (`DOI: 10.3847/1538-4357/ace044`): Established Gaia `v_g` photometric scatter screening.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/22_chain_cf17/cf17_verify.py
python3 -B -m unittest discover -s bundles/22_chain_cf17 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Both the `"newly invented filter"` claim and the `"sole survivor across the 435-ly high-latitude sky"` claim are falsified by published prior art and `26` (`|b| >= 20°`) / `12` (`|b| >= 30°`) / `2` (`|b| >= 60°`) live clean survivors — including Post 1's own visually vetted star `4936999799344230400`.
- **What We Cannot Say:** Automated CV cutout vetting was not executed across all `25` non-target survivors; however, `4936999799344230400` was already cutout-vetted in Post 1, and `4404112795931977984` (`AAAA / 0000 / ext = 0`) is a verified clean K7V twin.
- **What We Cannot Falsify:** An undisclosed narrower threshold (for instance restricting simultaneously to `BP - RP in [1.80, 1.90]` AND `|b| > 65°`) could mathematically isolate `1` object post hoc; we cannot audit unpublished private query filters (`certifies_zero_unknowns: false`).
