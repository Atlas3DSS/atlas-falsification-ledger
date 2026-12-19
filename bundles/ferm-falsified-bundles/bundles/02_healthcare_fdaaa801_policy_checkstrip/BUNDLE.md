# Bundle 02 — Healthcare & FDAAA-801 Policy Verification Suite and Probable, Verifiable, Falsifiable (PVF) `PVF-TH-CTV2` Confound Critique

**Status:** `PARTIAL_WITH_IRL_TEST` (15/15 deterministic verifier tests pass; `#1326` blind audit revoked premature `CLASS_0` falsification claims on ClinicalTrials.gov v2 and single-issuer Centers for Medicare & Medicaid Services (CMS) Medical Loss Ratio (MLR) difference-in-differences (DiD) and identified 8 statutory/power defects blocking execution of `PVF-TH-CTV2`)

## Summary of Findings

Two public-data healthcare response cards (`hc01_issuer_67369_did_spec`, `hc11_unadjusted_regional_trial_gap`) failed blind adversarial audit (`#1326 R2_did_ctgov_pair_twin`):

1. **Circular secondary-prose evidence (`E-ACT4-03` / CMS MLR Issuer 67369):** Target document, claimed `CLASS_0` proof, and glass-resolution artifact all pointed to the identical SHA-256 of an internal Stage-2 markdown summary (`UNIFIED_4TRACK_HEALTHCARE_POLICY_SUBTHESIS.md`) rather than raw CMS 2015–2017 Large-Group MLR CSVs. The logged reproduction ran `sha256sum -c` and substituted editorial prose for verbatim stdout, while mixing two incompatible estimands (within-issuer across states vs. cross-issuer against peers).
2. **Underpowered confound overclaimed as falsification (`E-ACT4-04` / ClinicalTrials.gov v2):** A convenience sample of `n = 480` studies (`12 countries × 40 studies`, default API order) showed industry posting `53.6%` vs. non-industry `14.7%` and non-significant regional coefficients (`South Asia: beta = -0.1328, p = 0.6755`; `Sub-Saharan Africa: beta = +0.3149, p = 0.2479`). Reconstructing Wald standard errors from the reported output shows `South Asia OR = 0.876` (`95% CI [0.470, 1.631]`), corresponding to a risk difference of `-3.3 pp` (`95% CI [-18.4 pp, +11.7 pp]`) at the `53.6%` industry baseline. Calling this "the regional gap vanishes" commits the absence-of-evidence fallacy: an `18.4 pp` South Asia reporting deficit remains fully consistent with the sample.
3. **API-order collider and multiregional duplication:** Default ClinicalTrials.gov v2 ordering tracks `LastUpdatePostDate`. Because posting results updates `LastUpdatePostDate`, taking the top 40 completed studies per country selects on a post-outcome collider. Exact `n = 480 = 12 × 40` with zero drop-off also indicates un-deduplicated Multiregional Clinical Trials (MRCTs) appearing across both High-Income and low- and middle-income country (LMIC) strata, mechanically attenuating regional contrasts toward zero.

## Why `PVF-TH-CTV2` Was Rejected Before Execution

The proposed follow-up hypothesis (`PVF-TH-CTV2`: industry Phase 2–4 trials `> 365 d` post-completion, within-sponsor and therapeutic-class stratified, kill if SSA/South Asia lags High-Income by `> 5 pp` at `p < 0.01`) failed both power and statutory audits:

### Power, Unit-of-Analysis, and Decision-Rule Defects (`CTV2-P1..P5`)
- **Unworkable sample size (`CTV2-P1`):** At `alpha = 0.01` and baseline `p_HI = 0.50..0.65`, proving a true lag of `6 pp` exceeds `5 pp` requires `28,844–73,861` independent LMIC trials (`3,241–8,161` for a true `8 pp` lag) *before* fixed-effects attrition or sponsor clustering — exceeding the historical FDAAA-applicable within-sponsor universe in SSA and South Asia.
- **Site vs. trial unit mismatch (`CTV2-P2`):** ClinicalTrials.gov results posting is a single trial-level (`NCT`) binary outcome, not a site-level outcome. Most global pharma Phase 2–4 trials with SSA/South Asia sites are MRCTs that also include U.S./EU sites and share one identical outcome bit.
- **Within-sponsor × therapeutic-class collapse (`CTV2-P3`):** Conditioning simultaneously on sponsor and therapeutic class discards every concordant stratum and every sponsor lacking both LMIC-only and High-Income-only trials in the same class. Free-text `leadSponsor.name` strings (parent vs. local affiliates) fragment strata unless entity-resolved.
- **Asymmetric kill rule & opposite-sign pooling (`CTV2-P4`, `CTV2-P5`):** Testing only `lag > 5 pp (p < 0.01)` without a two one-sided tests (TOST) non-inferiority bound (`CI_upper <= margin`) or `INCONCLUSIVE_UNDERPOWERED` state lets low-N nulls falsely pass. Pooling South Asia (`-0.1328`) and Sub-Saharan Africa (`+0.3149`) risks sign-cancellation bias.

### Eight Missing FDAAA-801 / 42 CFR Part 11 Statutory Exemptions (`FDAAA-E1..E8`)
1. **U.S. jurisdiction nexus (`42 CFR § 11.22(b)`):** Phase 2–4 industry trials are Applicable Clinical Trials (ACTs) only with `>= 1` U.S./territory site, an FDA IND/IDE, or a U.S.-manufactured exported drug/biologic/device (`isFdaRegulatedDrug`, `isFdaRegulatedDevice`, `isUsExport`). Purely foreign trials registered on ClinicalTrials.gov are legally exempt.
2. **Certifications of Delay (`42 CFR § 11.44(b)–(c)`):** Unapproved products or new-use filings with a timely certification (`delayedPosting` / `dispositionFirstSubmitDate`) legally extend the deadline up to `+2` years beyond certification.
3. **Good-cause and secondary-outcome extensions (`42 CFR § 11.44(e)`, `§ 11.44(a)(2)`):** NIH/NLM extensions defer posting beyond 365 days without non-compliance.
4. **Clock trigger, submit vs. post date, and date imprecision (`42 CFR § 11.44(a)`, `§ 11.52`):** The statutory clock starts at Primary Completion Date (not Study Completion Date), compliance is judged on `resultsFirstSubmitDate` (with a 30-day NLM QA/posting window -> `395 d` audit lag), month-only `YYYY-MM` dates map to month-end, and ClinicalTrials.gov v2 history snapshots must pin initial vs. revised PCD.
5. **Study type and Phase-NA device trials (`42 CFR § 11.22(b)(1)–(2)`):** A raw `Phase 2–4` filter includes exempt behavioral/dietary/observational studies while excluding FDAAA-applicable pivotal medical device trials coded `Phase: NA`, and fails to filter out exempt small device feasibility studies.
6. **Final Rule cutoff (`2017-01-18`) and 2007 grandfathering:** Mandatory `isFdaRegulated*` fields begin with the Final Rule; pooling pre- and post-2017 cohorts contaminates ACT classification.
7. **`TERMINATED` vs. `WITHDRAWN` (`42 CFR § 11.42`, `§ 11.44`):** `WITHDRAWN` trials (0 enrolled) are exempt; `TERMINATED` trials (`>= 1` enrolled) are legally required to report and carry strong selective non-reporting bias if excluded.
8. **Cross-registry selection:** ClinicalTrials.gov v2 excludes offshored trials registered exclusively in CTRI (India), PACTR/SANCTR (Africa), EUCTR/CTIS, or WHO ICTRP.

## Included Deterministic Verifier (`hc_policy_checkstrip.py`)

`hc_policy_checkstrip.py` implements four exact `Decimal`-arithmetic statutory and analytical sensitivity models (Python 3 standard library only, zero protected health information (PHI), zero fabricated empirical data):

1. `mlr_vertical_transfer_sensitivity` — ACA `45 CFR § 158.210` (`80%` / `85%` floors) reported vs. consolidated MLR under affiliated transfer markup.
2. `prior_auth_attrition_tax` — Homogeneous upper bound (`1.00x`) and explicit `[0.25x..1.00x]` adverse-selection corridor.
3. `fdaaa801_reporting_compliance` — Exhaustive 2×2 statutory partition (`COMPLIANT`, `LATE_REPORTED`, `WITHIN_WINDOW`, `OVERDUE_UNREPORTED`) with exact day-365 transition.
4. `capital_solvency_corridor_check` — National Association of Insurance Commissioners (NAIC) Risk-Based Capital (RBC) underwriting margin corridor (`< 2%`, `2%–6%`, `> 6%`) free of IEEE-754 drift (`1.0 - (0.80 + 0.14) == 0.06` exact).

*Known numerical boundary caveat (`#1329 Z2_XOR`):* extreme synthetic inputs such as `--premium 1e-300 --external-claims 1e300` overflow `float(Decimal)` to `Infinity` in JSON output because `json.dumps` does not enforce `allow_nan=False`. Realistic financial inputs are unaffected, and callers ingesting untrusted ranges should wrap CLI output with strict JSON parsing (`parse_constant` rejection, see Bundle 01).

## Reproduction

```sh
python3 -B -m unittest discover -s bundles/02_healthcare_fdaaa801_policy_checkstrip -p 'test_*.py' -v
python3 -B bundles/02_healthcare_fdaaa801_policy_checkstrip/hc_policy_checkstrip.py mlr --premium 1000 --external-claims 500 --internal-transfer-claims 300 --transfer-markup-pct 25 --statutory-floor 0.80
python3 -B bundles/02_healthcare_fdaaa801_policy_checkstrip/hc_policy_checkstrip.py fdaaa801 --days 366 --unposted
```

## Open In-Real-Life (IRL) Test (Redesigned Statutory FDAAA-801 Protocol)

Execute on a frozen, SHA-256-pinned full-corpus ClinicalTrials.gov v2 / AACT snapshot (not `pageSize=40` default-sorted pages):

1. **Cohort A (Strict Post-Final-Rule FDAAA-801 ACTs):** `studyType == INTERVENTIONAL`, `status in {COMPLETED, TERMINATED}` with `enrollment > 0`, `PCD >= 2017-01-18` and `PCD <= snapshot_date - 395d`, explicit ACT predicate (`isFdaRegulatedDrug` or `isFdaRegulatedDevice` plus U.S. nexus / IND / `isUsExport`), Phase 2–4 drugs/biologics plus non-feasibility Phase-NA devices, accounting for Certifications of Delay (`dispositionFirstSubmitDate`) and v2 history-pinned PCD.
2. **Cohort B (Non-ACT / Cross-Registry Sensitivity):** Non-U.S.-nexus and non-industry trials linked across WHO ICTRP / CTRI / PACTR to measure offshoring outside U.S. statutory jurisdiction.
3. **Unit & Geographic Strata:** Trial (`NCT`) level with four mutually exclusive strata: `High-Income-only`, `Multiregional (HI + LMIC)` (plus continuous LMIC site-share covariate), `South-Asia-only`, and `SSA-only`. Keep South Asia and SSA separate with Holm multiplicity adjustment.
4. **Sponsor Normalization & Decision Rule:** Entity-resolve corporate parent sponsors before estimating both marginal and within-sponsor models with sponsor-clustered SEs. Pre-compute Minimum Detectable Effect on actual discordant stratum counts and use a 3-outcome TOST decision rule (`NON_INFERIOR`, `DEFICIT_CONFIRMED`, or `INCONCLUSIVE_UNDERPOWERED`).
