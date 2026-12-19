# Bundle 12 (CF07) — Catalog-Clean AllWISE Dust-Wall and Cirrus Photobombers vs. Catalog-Only Screening

**Status:** `SURVIVED` -> `survived/` (`certifies_zero_unknowns: false`)  
**Source Claims:** Post 2 (`2131872636703506673`, `C02, C03, C04, C06` & `M2–M4`): all 4 targets replicate Gaia DR3 / AllWISE catalog hygiene (`AAAB/0000/ext=0`, `RUWE < 1.1`), while image-level cutouts expose `#1` (`Orion-Eridanus dust wall`, `PM = 157.4 mas/yr`) and `#4` (`Ophiuchus diffuse cirrus`) as interstellar photobombers that slip past catalog-only screening.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Operational claim under test):** Standard AllWISE catalog quality cuts (`ph_qual = AAAB`, `cc_flags = 0000`, `ext_flg = 0`, `RUWE < 1.1`, `W3 SNR >= 5`, `W4 SNR >= 3`) pass real interstellar dust-wall (`#1`) and Galactic cirrus (`#4`) photobombers, bypassing catalog-only filters (`M2–M4`) and requiring image-level unWISE/optical/dust cutouts.
- **`H1` (Null counterfactual):** Either the 4 targets fail standard AllWISE/Gaia catalog hygiene, or `#1` and `#4` lack elevated dust (`E(B-V) >= 0.25`, `I100 >= 15 MJy/sr`) and extended unWISE W4 emission (`frac_ann >= 0.50`, `contrast < 1.0 IQR`), or catalog-only screens cleanly filter them without image inspection.
- **Binary Kill Condition:** Kill `H0` if `< 4/4` stars clear catalog hygiene, OR either `#1` or `#4` fails the dust/extended-emission criteria, OR catalog-only screens (`M2–M4`) reject `#1` and `#4`.

## 2. Key Result & Figure

Post 2's core operational thesis **survives** live archival replication (`survived/`). All 4 Gaia DR3 IDs and 7 astrometric/photometric parameters replicate within `<= 0.05` (`RUWE = 0.981–1.083`, `nss = 0`, `plx/err = 309.9–1067.8`), and all 4 clear AllWISE `ph_qual = AAAB`, `cc_flags = 0000`, `ext_flg = 0`, `W3 SNR = 10.9–27.9`, `W4 SNR = 3.2–4.6`. Both `#1` (Orion-Eridanus `l = 206.55°, b = -25.82°`, `PM = 157.44 mas/yr = 4.72"/30 yr`, `E(B-V) = 0.3957`, `IRAS 100 µm = 17.04 MJy/sr`, `frac_ann = 0.579`, `contrast = 0.26 IQR`) and `#4` (Ophiuchus `l = 5.40°, b = +26.11°`, `E(B-V) = 0.3082`, `IRAS 100 µm = 20.11 MJy/sr`, `w4sky = 968.5`, `frac_ann = 0.582`, `contrast = 0.59 IQR`, plus optical-less cirrus knot `J162658.14-094248.2` at `8.25"`, `w4snr = 4.9`) are confirmed extended dust photobombers.

![CF07 Dust photobombers and catalog-only screening failures](figure.svg)

| Screen / Benchmark (`n = 600` Live Gaia × AllWISE) | Failure / Pass Rate | Audit Mechanism |
|---|---:|---|
| Stratum A raw M-dwarf W4 artifacts (`n = 500`) | `99.0%` (`495/500`) | Replicates Silverberg et al. (2018, `13/13 = 100%`) |
| `M2` Gaia→AllWISE PM/neighbor offset | `98.8%` missed (`489/495`) | W1/W2 anchor AllWISE astrometry (`0.01"–0.02"` offset on `#1, #3, #4`; `p = 0.289`) |
| `M3` `W3 SNR >= 5` (audited downgrade) | `67.1%` artifacts pass (`332/495`) | Combined `p = 7.98e-17` confounded by Stratum B `G < 11`; Stratum A Fisher `p = 0.179` NS; passes `4/4` Post 2 targets |
| `M4` `RUWE >= 1.4` or `abs(b) < 30°` | `37.1%` clean killed (`39/105`) | Hard side-effect fail (`OR = 0.88`, `p = 0.574`) |

**Audit disclosures:** Frozen `M3` carried a stale label (`& W1-W3 >= 0.5`, which kills `104/105` clean stars if implemented) and was downgraded on audit while preserving the immutable ratchet record. On Star `#4`, `J162658.14-094248.2` (`8.25"`, `w4snr = 4.9`) sits just below the `5.0` neighbor cutoff and has zero optical counterpart in `star4_ls_dr10.fits` (`max_snr <= 3.35`), confirming it is a cirrus knot.

## 3. Verified Historical Data & Literature Comparison

- **Silverberg et al. (2018)**, *ApJ* 868, 43 (`DOI: 10.3847/1538-4357/aae3e3`): Disk Detective high-resolution follow-up found **13/13 (100%)** of prior `W4 SNR > 3` M-dwarf excess candidates were false positives from blending, background galaxies, or WISE `12"` beam confusion.
- **Cutri et al. (2013)**, *Explanatory Supplement to the AllWISE Data Release Products*: Documents W4 (`12.0"` FWHM) cirrus background structure, `w4rchi2`, `cc_flags`, and upper-limit behavior.
- **Contardo & Hogg (2024)**, *AJ* 168, 157 (`DOI: 10.3847/1538-3881/ad6b90`; `arXiv:2403.18941`): Emphasized mandatory image-level and neighbor vetting beyond catalog flags.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/12_chain_cf07/cf07_verify.py
python3 -B -m unittest discover -s bundles/12_chain_cf07 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The null hypothesis that standard AllWISE catalog flags (`AAAB/0000/ext=0`) or catalog-only screens (`M2–M4`) suffice to reject dust-wall and Galactic cirrus W4 false positives is falsified.
- **What We Cannot Say:** This survival is strictly scoped to Post 2's catalog fidelity (`C02, C03`) and `#1`/`#4` dust forensics (`C04, C06`). It does not validate Post 2's `v_tan > 55 km/s` header (`CF06`), `#3`'s `"10\""` galaxy distance (`CF08`), `#2`'s omission (`CF09`), or the WISE circle legend (`CF10`).
- **What We Cannot Falsify:** Whether an advanced multi-band unWISE forced-photometry + Planck dust-map pipeline could automate part of this rejection across the full sky was not tested here (`certifies_zero_unknowns: false`).
