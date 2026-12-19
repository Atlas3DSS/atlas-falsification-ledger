# Bundle 10 (CF05) — Two-Band Mid-IR Waste-Heat Identifiability and Hot DOG Beam-Confusion PPV

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C8` & `Arm 3`): fitting 2-component blackbody waste-heat models (`T*, T_DS, gamma`) to Gaia/2MASS/AllWISE broadband photometry plus optical/WISE cutouts (`"Unresolved Dyson Anomaly"` / `"12 um & 22 um waste-heat glow lighting up at the reticle"`). Note Post 1's closing caveat (*"probably just dust and background galaxies"*).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Model claim under test):** Two-band WISE `W3/W4` blackbody fitting plus visual optical/WISE cutouts reliably identifies stellar waste-heat anomalies over modified-blackbody dust (`beta > 0`) and `12"` W4 beam-confused Hot Dust-Obscured Galaxies (Hot DOGs).
- **`H1` (Null counterfactual):** Fitting 2 free excess parameters (`T_DS`, `gamma`) to 2 excess bands (`W3, W4`) has `0` degrees of freedom (exact degeneracy across `beta in {0, 1, 2}`); WISE W4's `113.1 arcsec^2` beam is `100x` larger than LS-DR10's optical PSF (`1.13 arcsec^2`), collapsing Hot DOG PPV to `15.0%` at `2"` (`99%` specificity, `565.5` raw alignments in `5M` stars); and even in 3-band (`W2+W3+W4`) fits (`Arm 3`), pure `beta = 0` blackbodies pass `45.7%` (`137/300`) of natural southern AGB/YSO/AGN interlopers.
- **Binary Kill Condition:** Kill `H0` if the 2-band excess fit has `dof <= 0`, OR Hot DOG Poisson PPV at `r = 2"` (`99%` specificity, `5M` stars) drops below `50%`, OR natural mid-IR excess interlopers pass the `beta = 0` blackbody criterion at FPR `> 10%`.

## 2. Key Result & Figure

All three kill conditions fire simultaneously. On two mid-IR excess bands (`W3 = 12 µm`, `W4 = 22 µm`), pure blackbody (`beta = 0`), thin dust (`beta = 1`), and small-grain dust (`beta = 2`) all achieve exact `chi^2 = 0` (`dof = 2 - 2 = 0`). At Ren et al.'s (2024) Hot DOG sky density (`Sigma = 9.0e-6 arcsec^-2`), screening `5 x 10^6` stars yields `141.4` raw chance alignments within `1"` and `565.5` within `2"` (`5.65` survivors at `99%` specificity -> `PPV = 15.0%` for 1 true signal).

![CF05 Hot DOG PPV collapse and Arm 3 natural interloper FPR](figure.svg)

| Metric | Measured Value | Mechanism |
|---|---:|---|
| 2-band (`W3, W4`) excess fit `dof` | `0` | Exact interpolation across `beta in {0, 1, 2}` |
| WISE W4 (`12.0"`) / LS-DR10 (`1.2"`) PSF area ratio | `100.0x` | `113.1` vs `1.131 arcsec^2` mixed-pixel ambiguity |
| Hot DOG raw chance alignments (`r = 1" / 2" / 3" / 6"`) | `141 / 565 / 1272 / 5089` | `N = 5M`, `Sigma = 9e-6 arcsec^-2` |
| Hot DOG PPV at `99%` specificity (`r = 1" / 2" / 3" / 6"`) | `41.4% / 15.0% / 7.3% / 1.9%` | Base-rate PPV collapse |
| `Arm 3` pure `beta = 0` pass rate on natural excess sources | `45.7%` (`137/300`) | Optically thick AGBs (SMC/LMC), YSOs (Chamaeleon), AGNs |

**Audit disclosure on `Arm 3`:** Under zero-discretion `frm_ratchet.py`, `Arm 3` cleared `PASS_SCREEN` (`58` vs `6` flips, `p = 9.03e-12`) against single-T `beta = 1` dust (`28.3%`). Cross-matching those 300 `gaiadr1.allwise_original_valid` southern polar sources (`Dec in [-86.5°, -72.4°]`) to Gaia DR3 revealed `59.2%` (`173/292`) have `parallax < 0.2 mas` (extragalactic/SMC/LMC/giants) and `118/300` lie in Chamaeleon/SMC/LMC. Natural optically thick/multi-temperature emitters fit a pure `beta = 0` blackbody nearly half the time, confirming a high false-positive rate rather than waste-heat specificity. All three Candidate F `beta in {0, 1, 2}` solutions (`111.3 K / 4.48%`, `96.7 K / 3.53%`, `87.5 K / 2.89%`) are recomputed consistently with verified Wright et al. (2010) Table 1 constants (`chi^2 = 0.00`).

## 3. Verified Historical Data & Literature Comparison

- **Ren, Garrett & Siemion (2024)** (`arXiv:2405.14921`): Derived the Hot DOG areal density (`~9e-6 arcsec^-2`) showing background dust-obscured galaxies plausibly explain all 7 original Project Hephaistos candidates.
- **Zackrisson et al. (2026)** (`arXiv:2607.09460`): Confirmed with JWST/MIRI (`FWHM ~ 0.4"–0.7"`) that Hephaistos Candidates D and E are unrelated background galaxies (`z ~ 0.9` Hot DOG and `z ~ 0.4` starburst) projected within `~1"` of foreground M-dwarfs.
- **Suazo et al. (2024)**, *MNRAS* 531, 695 (`DOI: 10.1093/mnras/stae1186`; `arXiv:2405.02927`): Screened `~5 million` stars in Gaia DR3 + 2MASS + WISE.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/10_chain_cf05/cf05_verify.py
python3 -B -m unittest discover -s bundles/10_chain_cf05 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Two-band WISE `W3/W4` blackbody fitting plus coarse optical/WISE cutouts cannot uniquely distinguish stellar waste heat from modified-blackbody dust, optically thick AGB/YSO/AGN emission, or sub-beam Hot DOGs.
- **What We Cannot Say:** Post 1 explicitly hedged its figure title with *"probably just dust and background galaxies"*; our falsification applies to the model/cutout identifiability claim, not to whether individual objects deserve JWST/MIRI follow-up.
- **What We Cannot Falsify:** High-resolution mid-IR spectroscopy (`JWST/MIRI`, `ALMA`) adds dozens of spectral channels and sub-arcsecond spatial resolution (`dof >> 0`); maybe in that observational regime waste-heat spectra are cleanly separable — we cannot know from broadband WISE alone (`certifies_zero_unknowns: false`).
