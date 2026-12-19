# Bundle 25 (CF20) — Post 1 `C2` Unnamed Background-Galaxy Claim (Gate 0 Object Non-Identifiability)

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C2`): Claim that a fourth unnamed object in the autonomous run was identified as a *"background galaxy."*

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Object-identifiability claim under test):** Post 1 supplies sufficient sky-object identifiers (Gaia DR3 `source_id`, J2000 RA/Dec coordinates, or catalog designation) to resolve and independently verify the claimed background galaxy in public astronomical archives.
- **`H1` (Null counterfactual):** Post 1 supplies `0/4` object identifiers for `C2` (`gaia_source_id = null`, `ra_dec_or_catalog_id = null`, `cohort_or_program_label = null`, `numeric_sed_params_given = false`), unlike the three named Post 1 targets (`4/4` fields each), preventing live archival cross-matching at Gate 0.
- **Binary Kill Condition:** Kill `H0` if neither a Gaia `source_id` nor RA/Dec / catalog designation is supplied for `C2`.

## 2. Key Result & Figure

Independent archival verification requires resolving a claimed object to a sky position or catalog identifier. While Post 1's other three targets (`Candidate F`, `Candidate I`, `JWST GO 8301 Target #17`) carry full catalog identifiers (`4/4` fields), `C2` carries `0/4`. Because three distinct Project Hephaistos candidates were already resolved as background galaxies in prior literature (`G` via VLBI in Ren et al. 2025; `D` and `E` via JWST/MIRI in Zackrisson et al. 2026), an unnamed `"background galaxy"` cannot even be uniquely mapped onto the Hephaistos cohort without coordinates or a candidate letter.

![CF20 Gate 0 object identifiability audit for Post 1 C2](figure.svg)

| Post 1 Object | Gaia DR3 `source_id` | AllWISE / Coordinates | Cohort / Program Label | Resolvable at Gate 0 |
|---|---|---|---|---|
| Candidate F (`C3`) | `2956570141274256512` | `AllWISE J051346.50-251111.4` | Hephaistos Cand F | Yes (`4/4`) |
| Candidate I (`C4`) | `3854090071297359616` | `AllWISE J093954.31+070027.9` | Hephaistos Cand I | Yes (`4/4`) |
| JWST M-dwarf (`C5`) | `4936999799344230400` | `AllWISE J021423.69-501137.6` | JWST GO 8301 #17 | Yes (`4/4`) |
| **Unnamed BG Galaxy (`C2`)** | **`None`** | **`None`** | **`None`** | **No (`0/4`)** |

## 3. Verified Historical Data & Literature Comparison

- **Ren et al. (2025)** (`arXiv:2501.05152`): Resolved Hephaistos Candidate G as a radio-loud background AGN via EVN/e-MERLIN VLBI.
- **Zackrisson et al. (2026)** (`arXiv:2607.09460`): Resolved Hephaistos Candidates D (`z ~ 0.9` Hot DOG) and E (`z ~ 0.4` starburst galaxy) as projected background galaxies via JWST/MIRI.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/25_chain_cf20/cf20_verify.py
python3 -B -m unittest discover -s bundles/25_chain_cf20 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The archival verifiability of Post 1 `C2` as published is falsified at Gate 0 (`0/4` sky/catalog identifiers supplied).
- **What We Cannot Say:** Gate 0 non-identifiability does not prove the author's private run lacked a real background-galaxy candidate; it shows no external auditor can check an unnamed object.
- **What We Cannot Falsify:** Once a Gaia DR3 `source_id` or J2000 coordinate is disclosed, physical background-galaxy confirmation becomes directly testable in NED, DESI LS-DR10, unWISE, and VLBI/JWST archives (`certifies_zero_unknowns: false`).
