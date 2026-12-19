# Bundle 24 (CF19) — Post 1 `C1` Autonomous Lookup-Free Discovery Provenance (Gate 0 Non-Identifiability)

**Status:** `FALSIFIED` -> `context_failed_1x/` `[x]` `1x` (`certifies_zero_unknowns: false`)  
**Source Claim:** Post 1 (`2131870046297190460`, `C1`): Claim that an autonomous agent independently rediscovered three named mid-IR targets (`Candidate F`, `Candidate I`, `JWST GO 8301 Target #17`) without looking up prior literature.

## 1. Counterfactual Statement Pair (1 Pair Only)

- **`H0` (Provenance claim under test):** Post 1 provides verifiable evidence that its three named targets were discovered independently without prior literature lookup or training-data recall.
- **`H1` (Null counterfactual):** All three named targets were publicly available `4.5–31.2` months before Post 1 (`2026-12-12T21:53:21Z`), and zero signed tool-call transcripts or air-gapped knowledge-cutoff isolation logs were supplied, rendering lookup-free autonomous rediscovery non-identifiable at Gate 0.
- **Binary Kill Condition:** Kill `H0` if `>= 1` named target was publicly available before `2026-12-12T21:53:21Z` AND signed tool-call logs or verified knowledge-cutoff isolation are absent.

## 2. Key Result & Figure

Every named object in Post 1 had an established public archive record prior to `2026-12-12T21:53:21Z`, and no auditable execution trace accompanied the post.

![CF19 Prior public availability timeline for Post 1 targets](figure.svg)

| Public Record Preceding Post 1 (`2026-12-12T21:53:21Z`) | Date (UTC) | Exact Lead Time | Named Post 1 Target(s) |
|---|---|---:|---|
| **Suazo et al. (2024)**, *MNRAS* 531, 695 (`arXiv:2405.02927`) | `2024-05-06` | `-31.2 mo` | Candidate F (`2956570141274256512`) |
| **STScI JWST Cycle 4 GO 8301** (`8301.pdf`, PI Inseok Song) | `2025-06-01` | `-18.4 mo` | Target #17 (`4936999799344230400`) |
| **Ren et al. (2026)** (`arXiv:2607.03619`) | `2026-07-03` | **`-5.4 mo`** | Candidates F & I (`3854090071297359616`) |
| **Korn et al. (2026)** (`arXiv:2607.25701`) | `2026-07-28` | `-4.5 mo` | Candidates F & I (`3854090071297359616`) |

## 3. Verified Historical Data & Literature Comparison

- **Suazo et al. (2024)**, *MNRAS* 531, 695 (`DOI: 10.1093/mnras/stae1186`; `arXiv:2405.02927`).
- **STScI JWST Cycle 4 GO 8301** (`https://www.stsci.edu/jwst/phase2-public/8301.pdf`).
- **Ren et al. (2026)** (`arXiv:2607.03619`) and **Korn et al. (2026)** (`arXiv:2607.25701`).

## 4. Reproducible Deterministic Verification

```sh
python3 -B bundles/24_chain_cf19/cf19_verify.py
python3 -B -m unittest discover -s bundles/24_chain_cf19 -p 'test_*.py' -v
```

## 5. Epistemic Boundaries (`certifies_zero_unknowns: false`)

- **What We Can Falsify:** The claim that Post 1's published evidence establishes lookup-free autonomous rediscovery fails Gate 0 identifiability because all 3 named targets were public `4.5–31.2` months earlier and zero signed execution/cutoff logs exist.
- **What We Cannot Say:** Non-identifiability does not prove the agent cheated or performed web lookups; genuine independent rediscovery and recall/lookup are observationally indistinguishable from a public post without signed air-gapped logs.
- **What We Cannot Falsify:** Private execution logs or unreleased sandbox transcripts that were not published alongside Post 1 remain unobserved (`certifies_zero_unknowns: false`).
