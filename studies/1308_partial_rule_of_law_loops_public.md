# Partial Rule-of-Law Erosion Cost and Multi-Scale Suboptimal-Loop Falsification

Testing partial and asymmetric rule-of-law erosion across **28,092 V-Dem v16 country-years** (`202` countries, `1,883` political regime spells: `1,071` coercive breakdowns `ET 0..8`, `631` peaceful transitions `ET 9..12`, `181` ongoing `ET 13`, `1789–2025`), **1,041 Comparative Constitutions Project (CCP) constitutional systems**, **33,468 pre-1789 CBDB official postings with valid durations** (strictly aggregate counts, zero raw rows emitted), and **pinned audited digital-commons and agent-fleet summary anchors** evaluates four pre-registered, strictly binary hypotheses under an `ASSUME_FALSE` prior.

`certifies_zero_unknowns = false`; `cross_scale_composite_computed = false`. Every number, table row, and `v2regendtype` code count in this report is emitted programmatically from `results_1308.json` and verified by an automated parity check.

![Partial Rule-of-Law Erosion Cost and Multi-Scale Suboptimal-Loop Falsification](../figures/fig_partial_rule_of_law_loops_1308.png)

## 1. Pre-Registered Binary Verdict Summary

| Hypothesis | Pre-Registered Strictly Binary Gate | Measured Outcome | Verdict |
|---|---|---|---|
| `H_PLO1` (Macro Partial/Asymmetric Erosion Cost) | Adjusted `asym_exec_gap_z` increases `v2x_corr` (`p<0.01`), either primary gap (`asym_exec_gap_z` or `gap_parchment_law_z`) raises `ET 0..8` hazard (`HR>1, p<0.01`), and adjusted `log1p(e_gdppc)` drops (`p<0.01`) or KM median trails Sym-High by `>=5y` | Corruption `beta = +0.02506` (`SE = 0.01267`, `p = 0.0494`); Asym-Exec `HR = 1.0335` (`0.9338`–`1.1439`, `p = 0.5242`); Parchment-Law `HR = 1.1892` (`1.1054`–`1.2794`, `p = 3.39e-06`); GDP `beta = +0.10080` (`SE = 0.03308`, `p = 0.0026`); KM median Sym-Hi `not reached` vs Asym `13.0y` | **FALSIFIED** |
| `H_PLO2` (Macro Non-Monotone Inverted-U Churn Hump) | Adjusted `adverse_replacements_per_50cy ~ v2x_rule + v2x_rule^2` (country-clustered) satisfies `beta_2 < 0 (p<0.01)`, `x*` inside `[p10, p90]`, and Lind-Mehlum `slope(p10)>0 (p<0.05)` + `slope(p90)<0 (p<0.05)` | `beta_2 = -2.3887` (`p = 0.0742`), `x* = -0.1427` (in `[0.121, 0.955]`: `False`), `slope(p10) = -1.260` (`p = 0.8639`), `slope(p90) = -5.244` (`p = 1.30e-05`) | **FALSIFIED** |
| `H_PLO3` (High-Check Anatomy, Counting-Process Cox) | Within-spell `tau>=2` lagged 1-3y erosion predicts `ET 0..2` coups (`HR>1`, Holm `p<0.01`), keeps `HR>1` in `Q4`, and satisfies specificity `HR_internal > HR_external` | Strongest signal `erosion_v2cltrnslw`: `ET 0..2 HR = 1.5025` (Holm `p = 0.4164`), `Q4 HR = 1.1484`, `ET 6..7 HR = 2.0699` | **FALSIFIED** |
| `H_PLO4` (Multi-Scale Suboptimal-Loop Synthesis) | All 4 scales verified with strict units/denominators (`no composite score`), raw pre-1789 CBDB `<=1y` churn `chi2 p<0.01`, and terminal-30y Holm `p<0.01` | All 4 scales verified (`cross_scale_composite_computed = false`); CBDB pre-1789 `<=1y` churn `chi2 = 2237.06` (`p = 1.00e-50`), min terminal-30y Holm `p = 1.50e-19` | **CONFIRMED** |

### 1.1 Variable Definitions, Native Scales, and Standardization Units

| Variable / Construct | Source | Native Scale / Formula | Analysis Unit |
|---|---|---|---|
| `v2x_rule`, `v2x_jucon`, `v2xlg_legcon`, `v2x_corr`, `v2xnp_pres` | V-Dem v16 | Bounded `[0, 1]` indices (`v2x_corr`: higher = more corrupt) | Native `[0, 1]` & panel `z`-score (`SD`) |
| `v2cltrnslw`, `v2exrescon`, `v2juaccnt` | V-Dem v16 | Bayesian IRT latent interval scales (approx. `[-4, +4]`) | Panel `z`-score (`SD`); raw IRT diff logged as sensitivity |
| `asym_exec_gap_z` & `mean_law_exec_z` | V-Dem v16 | `z(v2cltrnslw) - z(v2exrescon)` & orthogonal `0.5*(z_law + z_exec)` | Standardized `SD` difference (`z-diff`) |
| `gap_parchment_law_z` & `mean_parch_law_z` | CCP v5 + V-Dem | `z(ccp_dejure_4) - z(v2cltrnslw)` & orthogonal `0.5*(z_dj + z_law)` | Standardized `SD` difference (`z-diff`) |
| `e_gdppc` / `log1p(e_gdppc)` | V-Dem / Maddison | Thousands of constant international USD | `log(1 + e_gdppc)` |
| `v2regendtype` (`ET 0..13`) | V-Dem v16 | Adverse `0..8` (`0..2` coups/self-coups, `6..7` external war/interv., `5` civil war, `3,4,8` other); censored `9..13` | Competing-risk event indicator (`0/1`) |
| `adverse_replacements_per_50cy` / `rapid_coup_loop_per_50cy` | V-Dem v16 | Non-overlapping 20-yr blocks (`>= 10` obs yr), normalized `50 * count / n_yr` | Events per `50` country-years |
| `ccp_rewrites_per_50cy` | CCP Chron. v6 | `evnttype in {new, interim, reinstated}` in blocks with `>= 10` CCP-obs yr | Rewrites per `50` CCP country-years |
| CBDB `short_tenure_le1yr_pct` | CBDB SQLite (`<=1789`) | `0 <= (c_lastyear - c_firstyear) <= 1` / valid `[0, 40]` durations | `%` of valid pre-1789 postings |

## 2. H_PLO1: Macro Partial and Asymmetric Rule-of-Law Erosion Cost (V-Dem v16 + CCP)

All gap predictors are standardized in panel-wide SD units (`z-diff`) so `[0, 1]` indices (`v2x_rule`, `v2x_jucon`, `v2x_corr`, `ccp_dejure_4`) and V-Dem IRT latent variables (`v2cltrnslw`, `v2exrescon`, `v2juaccnt`) are never subtracted in mismatched native units. Every model adjusts for the orthogonal symmetric institutional level (`0.5 * (z_A + z_B)`), `Era`, `Region6`, and `log1p(e_gdppc)` (thousands of constant international USD, except when `log1p(e_gdppc)` is the outcome), with exact country-clustered standard errors.

| Model / Gap Specification (Units: per `+1 SD` gap) | Sample (`N`, Clusters) | Primary Estimate (Country-Clustered) | Orthogonal Level Control Estimate |
|---|---:|---|---|
| Corruption `v2x_corr` (`[0, 1]`) on `asym_exec_gap_z` (`z(v2cltrnslw) - z(v2exrescon)`) | `21,025` cy (`189`) | `beta = +0.02506` (`SE = 0.01267`, `p = 0.0494`) | `beta = -0.17016` (`SE = 0.01191`, `p = 8.08e-32`) |
| GDP/capita `log1p(e_gdppc)` on `asym_exec_gap_z` (`implied +10.61%`/SD) | `21,136` cy (`189`) | `beta = +0.10080` (`SE = 0.03308`, `p = 0.0026`) | `beta = +0.29673` (`SE = 0.03663`, `p = 6.77e-14`) |
| Adverse Breakdown (`ET 0..8`) Cox on `asym_exec_gap_z` | `1,562` spells (`905` ev, `188` cl) | `HR = 1.0335` (`0.9338`–`1.1439`, `p = 0.5242`) | `HR = 0.7068` (`0.6307`–`0.7921`, `p = 2.38e-09`) |
| Adverse Breakdown (`ET 0..8`) Cox on `gap_parchment_law_z` (`z(ccp_dejure_4) - z(v2cltrnslw)`) | `1,065` spells (`605` ev, `167` cl) | `HR = 1.1892` (`1.1054`–`1.2794`, `p = 3.39e-06`) | `HR = 0.6984` (`0.5975`–`0.8165`, `p = 6.62e-06`) |
| Adverse Breakdown (`ET 0..8`) Cox on `asym_jucon_gap_z` (`z(v2cltrnslw) - z(v2x_jucon)`) | `1,567` spells (`910` ev, `188` cl) | `HR = 0.9824` (`0.8753`–`1.1025`, `p = 0.7626`) | `HR = 0.6935` (`0.6163`–`0.7805`, `p = 1.25e-09`) |
| Adverse Breakdown (`ET 0..8`) Cox on `asym_juaccnt_gap_z` (`z(v2cltrnslw) - z(v2juaccnt)`) | `1,591` spells (`931` ev, `189` cl) | `HR = 0.9923` (`0.9103`–`1.0817`, `p = 0.8609`) | `HR = 0.6939` (`0.6160`–`0.7816`, `p = 1.79e-09`) |

| Regime Stratum (Spell Entry `year <= start_year + 2`) | Spells (`Events ET 0..8`) | KM Median Survival | 10-Yr Collapse Risk (`1 - S(10y)`) | Mean `e_gdppc` (`$k` USD) |
|---|---:|---:|---:|---:|
| Symmetric High Rule-of-Law (`z_law >= 0.5` and `z_exec >= 0.5`) | `224` (`71`) | `not reached` | `18.44%` | `11.731` |
| Asymmetric Rule-by-Law (`z_law >= 0.0` and `z_law - z_exec >= 0.5`) | `204` (`113`) | `13.0 yr` | `43.26%` | `9.012` |
| Symmetric Low Rule-of-Law (`z_law < 0.0` and `z_exec < 0.0`) | `918` (`603`) | `9.0 yr` | `53.23%` | `6.262` |

## 3. H_PLO2: Macro Non-Monotone Suboptimal-Loop / Churn Hump (V-Dem v16 + CCP)

Across **1,387 non-overlapping 20-year country blocks** (`>= 10` observed V-Dem country-years per block; CCP rewrite rates restricted to blocks with `>= 10` CCP-observed country-years), formal Lind-Mehlum (2010) two-endpoint inverted-U tests evaluate whether intermediate rule-of-law levels generate strictly higher churn than both endpoints after controlling for `Era + Region6 + log1p(e_gdppc)` with country-clustered SEs:

| `v2x_rule` Quintile (`[lo, hi]`) | 20-Yr Blocks (`Country-Yrs`) | Adverse Breakdowns (`ET 0..8 / 50 cy`) | Rapid `<10y` Coup Loops (`/ 50 cy`) | CCP Rewrites (`/ 50 CCP cy`) |
|---|---:|---:|---:|---:|
| `Q1` (`[0.019, 0.201]`) | `274` (`5,263`) | `2.945` | `1.074` | `3.087` |
| `Q2` (`[0.201, 0.354]`) | `273` (`5,238`) | `2.396` | `0.859` | `2.774` |
| `Q3` (`[0.354, 0.561]`) | `274` (`5,262`) | `2.423` | `0.656` | `3.142` |
| `Q4` (`[0.561, 0.811]`) | `273` (`5,245`) | `1.306` | `0.238` | `1.908` |
| `Q5` (`[0.811, 0.998]`) | `274` (`5,337`) | `0.497` | `0.019` | `0.740` |

| Adjusted Country-Clustered Lind-Mehlum U-Test (`Era + Region6 + log1p(e_gdppc)`) | `beta_2` (`p_cluster`) | Vertex `x*` (Inside `[p10, p90]`?) | Left Slope at `p10` (`p_left`) | Right Slope at `p90` (`p_right`) | Inverted-U? |
|---|---:|---|---:|---:|---|
| Primary: Adverse Breakdowns vs `v2x_rule` | `-2.3887` (`0.0742`) | `-0.1427` (`False`) | `-1.260` (`0.8639`) | `-5.244` (`1.30e-05`) | `False` |
| Sensitivity: Adverse Breakdowns vs `v2cltrnslw` | `-0.0324` (`0.3869`) | `-5.4838` (`False`) | `-0.247` (`0.9283`) | `-0.492` (`0.0018`) | `False` |
| Sensitivity: Adverse Breakdowns vs `v2exrescon` | `-0.0959` (`0.0436`) | `-2.5863` (`False`) | `-0.150` (`0.7718`) | `-0.895` (`7.03e-06`) | `False` |
| Secondary: Rapid `<10y` Coup Loops vs `v2x_rule` | `+0.0256` (`0.9734`) | `26.3000` (`False`) | `-1.339` (`0.9721`) | `-1.296` (`0.0253`) | `False` |
| Secondary: CCP Rewrites vs `v2x_rule` | `-4.1131` (`0.0255`) | `0.3151` (`True`) | `+1.650` (`0.1439`) | `-5.325` (`0.0013`) | `False` |

| Parchment-vs-Enforcement 2x2 Bucket (Median Split `ccp_dejure_4` x `v2cltrnslw`) | Blocks (`CY`) | Adverse (`ET 0..8 / 50 cy`) | Rapid Loops (`/ 50 cy`) | CCP Rewrites (`/ 50 CCP cy`) |
|---|---:|---:|---:|---:|
| Low Parchment / Low Law | `94` (`1,870`) | `3.449` | `1.310` | `3.091` |
| High Parchment / Low Law (Parchment Gap) | `256` (`4,989`) | `3.407` | `1.273` | `3.585` |
| Low Parchment / High Law | `137` (`2,703`) | `0.943` | `0.111` | `1.103` |
| High Parchment / High Law | `214` (`4,180`) | `0.993` | `0.144` | `1.340` |

## 4. H_PLO3: Residual High-Check Breakdown Anatomy (Zero Immortal-Time Bias)

Decomposing high-check adverse collapses (`channels_4 >= 0.70`: `35` breakdowns across `171` spells; `Q4 >= 0.4998`: `175` breakdowns across `453` spells) strictly by V-Dem v16 `v2regendtype` codebook categories separates endogenous internal coups/self-coups (`ET 0, 1, 2`) from external inter-state wars/foreign interventions (`ET 6, 7`), civil wars (`ET 5`), and other domestic coercive/leader losses (`ET 3, 4, 8`):

| Competing-Risk End-Type Group (V-Dem v16 Codebook) | `channels_4 >= 0.70` (`n`, `%`) | `Q4` High-Check (`n`, `%`) | `>=0.70` Prior Hollowing (`tau>=2`, `<= y-1`) | `Q4` Prior Hollowing (`tau>=2`, `<= y-1`) |
|---|---:|---:|---:|---:|
| Internal Coups & Self-Coups (`ET 0, 1, 2`) | `20` (`57.14%`) | `104` (`59.43%`) | `3/17` (`17.6%`) | `11/90` (`12.2%`) |
| External War & Foreign Intervention (`ET 6, 7`) | `12` (`34.29%`) | `53` (`30.29%`) | `1/12` (`8.3%`) | `2/47` (`4.3%`) |
| Civil War (`ET 5`) | `2` (`5.71%`) | `9` (`5.14%`) | `0/1` (`0.0%`) | `1/7` (`14.3%`) |
| Assassination / Leader Death / Uprising (`ET 3, 4, 8`) | `1` (`2.86%`) | `9` (`5.14%`) | `0/1` (`0.0%`) | `0/4` (`0.0%`) |

Note on instant `tau = 1` breakdowns (zero within-spell lag available): `4` in `>=0.70` (leaving `4/31` = `12.90%` prior-hollowed at `tau>=2`), and `27` in `Q4` (`14/148` = `9.46%` prior-hollowed at `tau>=2`). Cross-reference `ET 5..6` subtotal: `13` (`37.14%`) in `>=0.70` and `45` (`25.71%`) in `Q4`.

Strictly time-varying counting-process Cox (`start = tau - 1`, `stop = tau`, left-truncated `tau >= 2`, `26,169` spell-year intervals, country-clustered Lin-Wei SEs, adjusted for lagged level `y-1` + `Era` + `Region6` + lagged `log1p(e_gdppc)`, zero immortal-time bias):

| Lagged 1–3 Yr Erosion Signal (`+1 SD` Deterioration Strictly `<= y-1`) | Internal Coups `ET 0..2` (All Spells, Holm `p`) | External War `ET 6..7` (All Spells) | `Q4` High-Check `ET 0..2` | Country-History `tau>=1` Sensitivity `ET 0..2` |
|---|---|---|---|---|
| Executive respects constitution (drop) (`erosion_v2exrescon`) | `HR = 1.0485` (`0.7434`–`1.4787`, `p = 0.7872`) [Holm `1.0000`] | `HR = 1.1920` (`0.6162`–`2.3058`, `p = 0.6018`) | `HR = 1.1154` (`0.5226`–`2.3808`, `p = 0.7777`) | `HR = 0.9294` (`0.7636`–`1.1312`, `p = 0.4651`) |
| Transparent predictable law (drop) (`erosion_v2cltrnslw`) | `HR = 1.5025` (`0.9478`–`2.3819`, `p = 0.0833`) [Holm `0.4164`] | `HR = 2.0699` (`0.9706`–`4.4144`, `p = 0.0597`) | `HR = 1.1484` (`0.4443`–`2.9684`, `p = 0.7751`) | `HR = 1.1030` (`0.8530`–`1.4262`, `p = 0.4548`) |
| Political corruption (surge) (`erosion_v2x_corr`) | `HR = 1.0127` (`0.5681`–`1.8053`, `p = 0.9659`) [Holm `1.0000`] | `HR = 0.4806` (`0.2156`–`1.0716`, `p = 0.0733`) | `HR = 0.4781` (`0.2046`–`1.1169`, `p = 0.0883`) | `HR = 1.0193` (`0.6887`–`1.5084`, `p = 0.9240`) |
| Judicial accountability (drop) (`erosion_v2juaccnt`) | `HR = 0.9132` (`0.5991`–`1.3920`, `p = 0.6728`) [Holm `1.0000`] | `HR = 0.4753` (`0.2289`–`0.9869`, `p = 0.0460`) | `HR = 0.6006` (`0.2542`–`1.4190`, `p = 0.2451`) | `HR = 0.9478` (`0.6490`–`1.3842`, `p = 0.7813`) |
| Presidentialism / exec. conc. (surge) (`erosion_v2xnp_pres`) | `HR = 1.3573` (`0.8584`–`2.1462`, `p = 0.1913`) [Holm `0.7652`] | `HR = 1.7776` (`0.9548`–`3.3096`, `p = 0.0697`) | `HR = 0.9569` (`0.3272`–`2.7986`, `p = 0.9359`) | `HR = 1.0320` (`0.7668`–`1.3888`, `p = 0.8355`) |

## 5. H_PLO4: Multi-Scale Suboptimal-Loop Synthesis (Zero Cross-Scale Conflation)

No cross-scale composite score is computed (`cross_scale_composite_computed = false`). Each row below preserves its native unit, denominator, sample size, provenance status (`RAW_PRIMARY_PANEL` vs `AUDITED_EXTERNAL_STUDY_ANCHOR`), and explicit non-equivalence boundaries.

### 5.1 Meso-1 Raw Pre-1789 CBDB Short-Tenure (`<= 1 yr`) Posting Churn (Strictly Aggregate SQL Counts)

| Pre-1789 Dynasty (`Native`) | Valid Duration Postings (`<= 1789`) | Short-Tenure `<= 1 yr` (`n`, `%`) | Known-Outcome `辭不就` (`n / known`, `%`) | Exact 30-Yr Terminal `<= 1 yr` Shift (Mid -> End30, Holm `p`) |
|---|---:|---:|---:|---|
| Tang (唐) (`618-907`) | `4,184` | `1,646` (`39.34%`) | `5/13,329` (`0.038%`) | `40.50% -> 33.75%` (`-6.75 pp`, Holm `p = 0.0092`) |
| Song (宋) (`960-1279`) | `21,183` | `11,383` (`53.74%`) | `31/1,248` (`2.484%`) | `54.08% -> 59.70%` (`+5.61 pp`, Holm `p = 1.52e-04`) |
| Yuan (元) (`1234-1367`) | `203` | `36` (`17.73%`) | `6/138` (`4.348%`) | `15.82% -> 0.00%` (`-15.82 pp`, Holm `p = 0.2264`) |
| Ming (明) (`1368-1644`) | `6,720` | `2,229` (`33.17%`) | `80/9,767` (`0.819%`) | `31.45% -> 51.80%` (`+20.35 pp`, Holm `p = 1.50e-19`) |
| Qing pre-1789 (清, <=1789) (`1644-1789`) | `1,178` | `1,156` (`98.13%`) | `29/2,828` (`1.025%`) | not applicable (post-1789 dynasty end) |

### 5.2 Side-by-Side Four-Scale Loop Evidence Table (Strictly Non-Equivalent Scales)

| Scale & System | Provenance Status | Exact Unit & Denominator | Sample `N` | Measured Loop / Friction Metric | Non-Equivalence Boundary |
|---|---|---|---:|---|---|
| **Macro:** V-Dem v16 + CCP (`1789–2025`) | `RAW_PRIMARY_PANEL` | Coercive breakdown `ET 0..8` (`1 - KM S(10y)`) per spell | `204` asym / `224` sym-hi spells | Asym. Rule-by-Law `43.26%` vs Sym-High `18.44%` 10-yr collapse risk | Sovereign regime survival, multi-decade political shocks |
| **Meso-1:** CBDB Imperial Bureaucracy (`<= 1789`) | `RAW_PRIMARY_PANEL` | Short-tenure `<= 1 yr` share of valid `[0, 40]` posting durations | `33,468` pre-1789 postings | Late-Ming `1615–1644` `31.45% -> 51.80%` (Holm `p = 1.50e-19`); cross-dynasty `chi2 = 2237.06` | Archival biographical survival & source-coding censoring |
| **Meso-2A:** Wikipedia Edit Governance | `AUDITED_EXTERNAL_STUDY_ANCHOR` | Reverted edits / total edits in tier or onset window | `11,302` screened / `5,870` structured / `49` onsets | Screened `22.47%` vs Structured `0.73%`; protection onset `68.63% -> 22.35%` (`p = 1.94e-08`, `45.45%` median survival) | Volunteer encyclopedia moderation, short edit windows |
| **Meso-2B:** X Community Notes Bridging | `AUDITED_EXTERNAL_STUDY_ANCHOR` | Median time-to-CRH (hours) on paired notes; CRH share of notes | `47,908` paired notes (`250,000` core) | Bridging `7.79 hr` vs naive majority `1.16 hr` (`6.71x` latency friction); inverted-U peak `17.74%` at decile `6` (`z = -21.69`) | Crowd-rating matrix factorization consensus, hours scale |
| **Micro-A:** Production Agent Fleet Corpus | `AUDITED_EXTERNAL_STUDY_ANCHOR` | Failed jobs / total jobs; failed CPU-min / total CPU-min; retry sequences | `11,302` jobs (`8,183` sequences) | `41.40%` job failure (`666,138.6` failed CPU-min = `34.85%`, `58,957.4` failed GPU-min); `21.95%` retry sequences (`k=2` success `47.55%`) | Automated compute scheduler & software-engineering jobs |
| **Micro-B:** Local Verification Worker (`Qwen`) | `AUDITED_EXTERNAL_STUDY_ANCHOR` | False-green escapes / total tasks (and / verifier passes) | `30` tasks x 2 models (`85` attempts) | Thin-test false-green escapes: `23.33%` (`7/30`, `31.82%` of passes) on 4B; `20.00%` (`6/30`, `21.43%` of passes) on 35B (`0` monotonic regressions) | Small controlled code-verification task benchmark |
| **Micro-C:** LiveCodeBench Critique vs Exec | `AUDITED_EXTERNAL_STUDY_ANCHOR` | Extra tokens, false flips, and hidden-test gap on coding tasks | `200` tasks (`136` k=5 public passes) | Ungrounded verbal critique B4 (`k=3`): `+636,651` extra tokens (`435.90 kJ`), `+2.50 pp` hidden pass@1 (McNemar `p = 0.4244`), `10` right-to-wrong false flips; `k=5` public-test execution `25.00%` (`34/136`) hidden-test gap | Single-model competitive-programming evaluation |

## 6. Limitations, Provenance, and Attribution (`certifies_zero_unknowns = false`)

- **Observational macro inference:** V-Dem country-year coding aggregates expert ratings that can reflect retrospective knowledge; using entry-window averages (`H_PLO1`), 20-year blocks (`H_PLO2`), and strictly lagged `<= y - 1` counting-process intervals (`H_PLO3`) eliminates mechanical immortal-time bias and collapse-year contamination, but does not establish randomized causality.
- **Non-equivalence across scales:** Macro regimes, pre-modern imperial biographies, online encyclopedias, and LLM agent loops operate under distinct actors, incentives, and timescales; Table 5.2 juxtaposes structural mechanisms without collapsing them into a synthetic index.
- **Data attribution and local-only quarantine:** V-Dem Country-Year Dataset v16 (CC-BY-SA-4.0, DOI `10.23696/vdemds26`); Comparative Constitutions Project Chronology v6.0 & Characteristics v5.0 (Elkins, Ginsburg, & Melton); China Biographical Database (`cbdb_20261128.sqlite3`, Fairbank Center for Chinese Studies at Harvard University, Institute of History and Philology at Academia Sinica, and Center for Research on Ancient Chinese History at Peking University; local-only non-commercial aggregate counts, zero raw rows emitted).
