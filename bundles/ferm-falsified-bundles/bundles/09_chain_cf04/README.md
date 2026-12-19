# Bundle 09 (CF04) — Project Hephaistos 10-Star Cohort Resolution Accounting

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C6`): *"pulled the 2 still-unresolved project hephaistos stars (33x and 65x excess at 22 µm)"* (Candidates F and I).

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Claim under test):** Across the 10-star Project Hephaistos cohort (`A–J`), Candidates `F` and `I` are *"the 2 still-unresolved"* stars, implying the other 8 candidates (`A, B, C, D, E, G, H, J`) are resolved.
- **`H1` (Null counterfactual):** Only **3/10** candidates (`G` by e-MERLIN/EVN VLBI; `D` and `E` by JWST/MIRI) are definitively resolved; **7/10** lack definitive high-resolution confirmation (`B, C` carry significant archival flags; `A, H, J` carry only suggestive or marginal archival indications), and `F, I` are specifically the 2 objects lacking any archival contaminant flag in Ren et al. (2026).
- **Binary Kill Condition:** Kill `H0` if strictly more than 2 candidates in the published 10-star Project Hephaistos cohort (`A–J`) lack definitive high-resolution (VLBI/JWST) confirmation.

## 2. Key Result & Figure

Auditing the six published Project Hephaistos and follow-up papers (2024–2026) falsifies `H0`: **7/10** candidates lack definitive VLBI or JWST resolution (`3` definitively resolved: `G, D, E`; `2` significant archival flags: `B, C`; `3` suggestive/marginal archival flags: `A, H, J`; `2` zero archival flags: `F, I`). Describing `F` and `I` as *"the 2 still-unresolved"* overstates the resolution status of `A, H, J` (and archival-only `B, C`) by conflating "zero archival contaminant flags" with "only unresolved objects."

![CF04 Project Hephaistos 10-star cohort resolution accounting](figure.svg)

| Resolution Tier (2026-07 Record) | Count | Candidates | Primary Evidence |
|---|---:|---|---|
| Definitively resolved (VLBI / JWST) | `3` | `G, D, E` | `G`: VLBI AGN (`T_b > 10^8 K`, `arXiv:2501.05152`); `D, E`: JWST/MIRI `z~0.9` Hot DOG & `z~0.4` starburst (`arXiv:2607.09460`) |
| Significant archival contaminant flag | `2` | `B, C` | `B`: radio `0.4"`, `alpha = 0.63 ± 0.11`; `C`: NIR companion at `3.50"` (`arXiv:2607.03619`) |
| Suggestive / marginal archival flag | `3` | `A, H, J` | `A`: radio `4.9"`, `alpha = 0.40 ± 0.35`; `H, J`: marginal astrometric/centroid flags (`arXiv:2607.03619`) |
| Zero archival contaminant flags | `2` | `F, I` | No archival radio/NIR/centroid flags (`arXiv:2607.03619`, `2607.25701`) |

## 3. Verified Historical Data & Literature Comparison

- **Suazo et al. (2024)**, *MNRAS* 531, 695 (`DOI: 10.1093/mnras/stae1186`; `arXiv:2405.02927`): Project Hephaistos II — initial 7 M-dwarf Dyson-sphere candidates (`A–G`) from `~5 million` Gaia DR3 + 2MASS + WISE stars.
- **Ren, Garrett & Siemion (2024)** (`arXiv:2405.14921`): Archival radio cross-matches near `A, B, G` and Hot DOG background contamination rate.
- **Ren, Garrett & Siemion (2025)** (`arXiv:2501.05152`): e-MERLIN and EVN e-VLBI resolved Candidate `G`'s radio counterpart into a 3-component `T_b > 10^8 K` background AGN.
- **Ren et al. (2026-07-03)** (`arXiv:2607.03619`): Archival diagnostic audit of all 9 remaining objects (`A–F, H–J`), classifying `B, C` significant, `A` suggestive, `H, J` marginal, and `D, E, F, I` zero archival flags.
- **Zackrisson et al. (2026-07-10)** (`arXiv:2607.09460`): Project Hephaistos IV — JWST/MIRI definitively resolved `D` and `E` as background galaxies within `~1"`.
- **Korn et al. (2026-07-28)** (`arXiv:2607.25701`): Project Hephaistos III — expanded 10-star (`A–J`) stellar characterization.

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/09_chain_cf04/cf04_verify.py
python3 -B -m unittest discover -s bundles/09_chain_cf04 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** Claiming `F` and `I` are the only 2 unresolved Hephaistos candidates is falsified by the July 2026 literature record (`7/10` lack VLBI/JWST confirmation).
- **What We Cannot Say:** In the narrower sense of "zero archival contaminant flags after JWST resolved D and E," the count is indeed `2` (`F` and `I`). Archival flags on `B, C` are strong and may later be confirmed by JWST/VLBI; maybe in a future observation epoch only 2 remain unconfirmed, which we cannot know from archival data alone.
- **What We Cannot Falsify:** Papers published after July 2026 or unpublished proprietary JWST/ALMA follow-ups are outside this archived evidence freeze (`certifies_zero_unknowns: false`).
