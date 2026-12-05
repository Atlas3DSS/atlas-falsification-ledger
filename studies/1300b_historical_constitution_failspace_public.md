# 4,000-Year Human Historical Rules and Constitutional Failspace Sweep (v2)

## Executive Verdicts

All datasets, v2 pre-registration specifications (`PRE_REGISTERED_1300B.md`), and analysis code (`PRE_EXECUTION_CODE_SHA256.txt`) were locked by SHA-256 prior to executing against four open primary datasets spanning 4,000+ years of recorded human governance: Seshat Global History Databank (Equinox 2020, CC-BY-4.0, `372` unique polities / `262` historical states `-2500..1900 CE`), Comparative Constitutions Project Chronology v6.0 and Characteristics v5.0 (`1,041` national constitutional systems, `192` active right-censored and `849` replaced/terminated, `1789–2025`), V-Dem Country-Year v16 (CC-BY-SA-4.0, `28,092` country-years, `1,883` political regime spells: `1,071` adverse coercive breakdowns, `631` peaceful/guided transitions, `181` ongoing, `1789–2025`), and Swissvotes (`719` federal popular votes, `1848–2026`). Every number in this report is emitted verbatim from one sealed JSON artifact (`historical_constitution_failspace_1300b.json`).

This v2 release incorporates two substantive survival-coding corrections over the initial draft: (1) proper CCP right-censoring of `159` active national constitutions whose annual `non-event` series ended in `2019–2024` (bringing total living right-censored systems to `192`), and (2) explicit V-Dem competing-risk separation of coercive/adverse regime breakdowns (`v2regendtype in 0..8`, primary endpoint) from peaceful institutional transitions (`v2regendtype in 9..12`, censored as competing risks), alongside a full side-by-side all-transition sensitivity audit.

| Hypothesis | Pre-Registered Verdict | Quantitative Empirical Outcome |
|---|---|---|
| `H_HIST1` (Rule Complexity & Rigidity vs. Endurance) | **`H_HIST1_COMPLEXITY_HELPS_ENDURANCE`** | Naive minimalism / rule-bloat collapse is decisively falsified on properly right-censored modern constitutions (`n = 669`, `492` replacements). Every `10x` increase in enactment word count reduces replacement hazard by `58%–62%` (`HR = 0.381` unadjusted, `p = 5.66e-15`; `HR = 0.421` era-adjusted, `p = 2.53e-11`; `HR = 0.417` Era+Region+GDP-adjusted, `p = 4.94e-8`). Long constitutions (`>= 9,250` words) reach `20y` median / `36.3%` 50-year survival vs. `11y` / `16.1%` for short texts (log-rank `chi2 = 35.46`, `p = 2.61e-9`). Formal rigidity shows zero linear penalty (`HR = 0.973`, `p = 0.566`), while realized first-decade amendment activity cuts post-decade hazard (`HR = 0.895`, `p = 0.0074`) alongside length (`HR = 0.478`, `p = 2.86e-4`). |
| `H_HIST2` (4 Error-Correction Channels vs. Adverse Collapse) | **`H_HIST2_MODERN_ONLY_PREMODERN_FALSIFIED`** *(All-transitions sensitivity: `H_HIST2_FALSIFIED_OR_CONFOUNDED`)* | Under competing-risk adverse collapse (`v2regendtype in 0..8`, `n = 1,578`, `916` breakdowns), Era+Region+GDP-adjusted V-Dem `channels_4_per_025` reduces coercive collapse hazard to `HR = 0.7477` (`p = 2.00e-9`), driven almost entirely by lived Rule of Law (`v2x_rule HR = 0.609`, `p = 7.20e-10`) and GDP per capita (`HR = 0.666`, `p = 1.18e-6`), while conditional courts (`p = 0.223`), legislative (`p = 0.898`), and electoral/expression (`p = 0.074`) channels add zero net protection. Concave hybrid-regime instability persists (`channels_4_c_sq beta = -6.916`, `z = -7.99`, `p = 1.35e-15`). De jure parchment checks (`CCP`) remain statistically null (`HR = 0.925`, `p = 0.159`). Pre-modern Seshat 4-channel correlation is negative unadjusted (`rho = -0.171`, `p = 0.0064`) and null adjusted (`p = 0.606`). |
| `H_HIST3` (Hostile Confound & Survivorship Audit) | **`H_HIST3_SEVERE_CONFOUND_AND_BREAK_CONFIRMED`** | Seshat archaeological horizon bias inflates the apparent negative duration slope `2.5x` (`rho = -0.433` across all `372` polities vs. `-0.171` in `262` historical states; `Start` vs. `PropCoded` `rho = +0.183`, `p = 3.97e-4`; HC3 `start_millennium beta = -0.174`, `p = 0.0019` wipes out `seshat_4ch_mean` to `p = 0.606`). A severe pre-1789 vs. post-1789 resolution and churn break separates Seshat pre-1789 states (`149.0y` median) from post-1789 V-Dem adverse breakdowns (`6.0y`, KS `D = 0.909`, `p <= 1e-50`) and ended CCP constitutions (`6.0y`, KS `D = 0.906`, `p <= 1e-50`). V-Dem adverse hazard violates proportional hazards (`Schoenfeld rho = -0.099`, `p = 0.0027`): protection strengthens post-year 10 (`HR = 0.803` early vs. `0.655` late). |

![4,000-Year Constitutional Failspace Sweep v2](../figures/fig_historical_constitution_failspace_1300b.png)

*Figure 1: Four-panel empirical summary rendered directly from `historical_constitution_failspace_1300b.json` (`4620 x 3180` px, 300 DPI, 0 layout overlaps, 0 PNG metadata chunks). Panel A plots properly right-censored CCP Kaplan-Meier survival curves split by median enactment word count (`9,250` words) and formal rigidity (`<= 1` vs. `>= 3`). Panel B shows Era+Region+GDP-adjusted V-Dem competing-risk coercive breakdown hazard ratios across 4-channel quartiles (`Q1` ref = `1.00`) and the high-veto/low-rule gridlock stratum (`n = 52`). Panel C exposes Seshat archaeological horizon bias comparing all `372` unfiltered polities against the `262` historical states (`-2500..1900 CE`). Panel D compares unadjusted versus Era+Region+GDP-adjusted Cox log-hazard coefficients across V-Dem adverse collapse and CCP models.*

---

## 1. H_HIST1: Constitutional Complexity, Rigidity, and Realized Flexibility (Properly Right-Censored)

Right-censoring active national constitutions (each country's chronologically latest `systid` with `observed_end_year >= 2019` and `last_ev != 'suspension'`, totaling `192` living constitutions including `159` observed through `2019–2024`) removes `146` false replacements from the complete-case cohort (`n = 669`, `492` true replacements instead of `638`). Both specificity and active early revision strongly increase modern constitutional survival, replicating Elkins, Ginsburg, and Melton (2009).

### 1.1 Kaplan-Meier Survival Landmarks (CCP `1789–2025`, `192` Active Right-Censored)

| Stratum (Enactment-Year Coding) | `N` (`Replaced`) | Median Survival | Mean Obs. Duration | 10-Yr Surv. | 20-Yr Surv. | 50-Yr Surv. | 100-Yr Surv. | Log-Rank Comparison |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Short (`< 9,250` words) | `337` (`295`) | `11.0 yr` | `20.93 yr` | `50.1%` | `32.0%` | `16.1%` | `7.0%` | **`chi2 = 35.46`, `p = 2.61e-9`** |
| Long (`>= 9,250` words) | `338` (`202`) | **`20.0 yr`** | `24.16 yr` | `64.0%` | `49.9%` | **`36.3%`** | **`28.0%`** | reference above |
| Flexible (`rigidity <= 1`) | `334` (`262`) | `12.0 yr` | `21.86 yr` | `53.6%` | `39.0%` | `22.7%` | `12.3%` | `chi2 = 1.38`, `p = 0.2407` (vs. `>= 3`) |
| Moderate (`rigidity == 2`) | `215` (`153`) | `16.0 yr` | `26.19 yr` | `59.8%` | `42.9%` | `29.7%` | `17.0%` | intermediate peak |
| Rigid (`rigidity >= 3`) | `120` (`77`) | `16.0 yr` | `18.41 yr` | `62.1%` | `43.1%` | `22.5%` | `22.5%` | matches Flexible at 50y |

### 1.2 Cox Proportional Hazards Models (CCP `1789–2025` and Seshat Pre-Modern Check)

| Model Specification | `N` (`Events`) | `C`-Index | Predictor | `beta` | `HR` (`95%` CI) | Wald `z` | Two-Sided `p` |
|---|---:|---:|---|---:|---|---:|---:|
| CCP Unadjusted | `669` (`492`) | `0.601` | `log10_length` | `-0.966` | **`0.381`** (`0.299–0.485`) | `-7.81` | **`5.66e-15`** |
| CCP Unadjusted | `669` (`492`) | `0.601` | `rigidity_index` | `-0.063` | `0.939` (`0.858–1.028`) | `-1.36` | `0.1748` |
| CCP Era-Adjusted (Primary) | `669` (`492`) | `0.611` | `log10_length` | `-0.865` | **`0.421`** (`0.327–0.543`) | `-6.67` | **`2.53e-11`** |
| CCP Era-Adjusted (Primary) | `669` (`492`) | `0.611` | `rigidity_index` | `-0.028` | `0.973` (`0.885–1.069`) | `-0.57` | `0.5655` |
| CCP Rigidity Quadratic (Era Adj.) | `669` (`492`) | `0.614` | `rigidity_c_sq` | `+0.080` | `1.083` (`0.998–1.176`) | `+1.90` | `0.0570` |
| CCP Full FE (`Era+Region+GDP`) | `622` (`467`) | `0.650` | `log10_length` | `-0.874` | **`0.417`** (`0.305–0.571`) | `-5.45` | **`4.94e-8`** |
| CCP Full FE (`Era+Region+GDP`) | `622` (`467`) | `0.650` | `rigidity_index` | `-0.030` | `0.970` (`0.874–1.077`) | `-0.57` | `0.5687` |
| CCP Full FE (`Era+Region+GDP`) | `622` (`467`) | `0.650` | `log1p_gdppc` | `-0.394` | `0.675` (`0.557–0.818`) | `-4.01` | `6.01e-5` |
| CCP 10-Yr Landmark (post-yr 10) | `397` (`227`) | `0.624` | `n_amend_first10yr` | `-0.111` | **`0.895`** (`0.825–0.971`) | `-2.68` | **`0.0074`** |
| CCP 10-Yr Landmark (post-yr 10) | `397` (`227`) | `0.624` | `log10_length` | `-0.738` | **`0.478`** (`0.321–0.712`) | `-3.63` | **`2.86e-4`** |

Proper right-censoring resolves proportional-hazards violations in the CCP models (`Schoenfeld p = 0.391` unadjusted, `0.298` era-adjusted, `0.175` full FE), yields realistic mild confound attenuation (`+9.51%` for `log10_length`), and confirms that both enactment specificity (`HR = 0.478`) and realized first-decade amendment flexibility (`HR = 0.895`) independently predict survival beyond year 10. Pre-modern Seshat complexity remains null (`AdmLev`: `n = 244`, `rho = -0.040`, `p = 0.531`; `inst_rule_count`: `n = 208`, `rho = -0.089`, `p = 0.201`).

### 1.3 Swissvotes Longitudinal Case Audit (`1848–2026`, Peaceful Constitutional Amendment)

Across `719` federal popular votes (`710` realized decisions, `333` passed, `46.90%` overall pass rate) during `178` years of uninterrupted Swiss constitutional continuity:

| Instrument (`rechtsform`) | Total Votes | Realized | Passed | Pass Rate | Median Turnout |
|---|---:|---:|---:|---:|---:|
| Mandatory constitutional amendment (`1`) | `202` | `202` | `151` | **`74.75%`** | `42.63%` |
| Optional legislative referendum (`2`) | `222` | `219` | `128` | `58.45%` | `46.56%` |
| Popular constitutional initiative (`3`) | `248` | `246` | `27` | `10.98%` | `47.03%` |
| Direct counter-proposal (`4`) | `43` | `43` | `27` | `62.79%` | `44.81%` |
| Tie-breaker / scheduled (`5`) | `4` | `0` | `0` | `n/a` | `n/a` |

---

## 2. H_HIST2: Competing-Risk Adverse Collapse vs. All Transitions, Non-Linearity, and Counterexamples

Across all `1,883` V-Dem regime spells (`1789–2025`), `1,071` end in coercive/adverse breakdowns (`v2regendtype in 0..8`: `271` code 0, `124` code 1, `130` code 2, `28` code 3, `18` code 4, `72` code 5, `201` code 6, `129` code 7, `98` code 8), `631` end in peaceful institutional transitions (`231` code 9, `340` code 10, `31` code 11, `29` code 12), and `181` remain ongoing (code 13). Separating coercive collapse from peaceful liberalization sharpens the modern institutional signal while exposing three durable empirical limits.

### 2.1 Primary Competing-Risk Adverse Collapse (`0..8`) vs. All-Transitions Sensitivity (`0..12`)

| Model | Primary Adverse Collapse (`0..8`) | All-Transitions Sensitivity (`0..12`) |
|---|---|---|
| Unadjusted `channels_4_per_025` (`n = 1,812`) | `ev = 1,016`, `C = 0.580`, **`HR = 0.662`** (`p = 3.92e-27`) | `ev = 1,632`, `C = 0.535`, `HR = 0.789` (`p = 5.51e-17`) |
| Era-Adjusted `channels_4_per_025` (`n = 1,812`) | `C = 0.589`, `HR = 0.677` (`p = 5.10e-24`) | `C = 0.543`, `HR = 0.803` (`p = 1.39e-14`) |
| Era+Region-Adjusted (`n = 1,812`) | `C = 0.618`, `HR = 0.671` (`p = 1.48e-19`) | `C = 0.565`, `HR = 0.783` (`p = 2.55e-13`) |
| **Full FE (`Era+Region+GDP`, `n = 1,578`)** | `ev = 916`, `C = 0.632`, **`HR = 0.748`** (`0.680–0.822`, `p = 2.00e-9`) | `ev = 1,428`, `C = 0.579`, `HR = 0.856` (`0.795–0.922`, `p = 4.00e-5`) |
| Full FE `log1p_gdppc` (`n = 1,578`) | **`HR = 0.701`** (`0.605–0.811`, `p = 1.90e-6`) | `HR = 0.725` (`0.647–0.813`, `p = 3.39e-8`) |
| **Joint 4-Channel `ch1_rule` (`n = 1,379`)** | `ev = 786`, `C = 0.659`, **`HR = 0.609`** (`0.520–0.713`, `p = 7.20e-10`) | `ev = 1,230`, `C = 0.597`, `HR = 0.753` (`0.667–0.851`, `p = 4.78e-6`) |
| Joint 4-Channel `ch2_courts` (`v2x_jucon`) | `HR = 1.092` (`0.948–1.259`, `p = 0.2233`) | `HR = 1.144` (`1.021–1.281`, `p = 0.0200`) |
| Joint 4-Channel `ch3_legis` (`v2xlg_legcon`) | `HR = 1.007` (`0.901–1.127`, `p = 0.8976`) | `HR = 0.990` (`0.906–1.081`, `p = 0.8207`) |
| Joint 4-Channel `ch4_exit` (elec.+expr.) | `HR = 1.162` (`0.986–1.369`, `p = 0.0741`) | `HR = 0.994` (`0.874–1.130`, `p = 0.9203`) |
| Joint 4-Channel `log1p_gdppc` | **`HR = 0.666`** (`0.566–0.785`, `p = 1.18e-6`) | `HR = 0.706` (`0.623–0.800`, `p = 5.03e-8`) |
| **Quadratic `channels_4_c_sq`** | `C = 0.643`, **`beta = -6.916`** (`z = -7.99`, `p = 1.35e-15`) | `C = 0.609`, `beta = -6.182` (`z = -9.88`, `p = 4.88e-23`) |
| **Quartiles (`Q2` / `Q3` / `Q4` vs. `Q1` ref)** | `1.147` (`p=0.122`) / `1.063` (`p=0.509`) / **`0.606`** (`p=1.02e-5`) | `1.308` (`p=3.56e-4`) / `1.360` (`p=5.11e-5`) / `0.819` (`p=0.026`) |
| High-Veto / Low-Rule Gridlock (`n = 52`) | `ev = 32`, med `10y`, **`HR = 1.422`** (`0.988–2.047`, `p = 0.0582`) | `ev = 43`, med `7y`, `HR = 1.068` (`0.780–1.463`, `p = 0.6804`) |

Under primary competing-risk adverse collapse, consolidated `Q4` democracies (`channels_4_mean > 0.500`, `n = 453`, `174` breakdowns) achieve a **`44.0 yr`** median coercive-collapse survival (`50yr` surv `48.7%`, `100yr` surv `40.9%`) versus `11.0 yr` in `Q1` (`50yr` `13.5%`), `9.0 yr` in `Q2` (`50yr` `13.9%`), and `11.0 yr` in `Q3` (`50yr` `21.2%`). Three core constraints hold nonetheless:
1. **Lived Rule of Law plus GDP account for the entire linear protection:** Conditional on `v2x_rule` (`HR = 0.609`, `p = 7.20e-10`) and `log1p_gdppc` (`HR = 0.666`, `p = 1.18e-6`), judicial (`p = 0.223`), legislative (`p = 0.898`), and electoral/expression (`p = 0.074`) scores add no independent linear reduction in adverse collapse hazard.
2. **Concave hybrid-regime vulnerability and borderline veto-without-law fragility persist:** The concave quadratic hazard peak (`beta = -6.916`, `z = -7.99`, `p = 1.35e-15`) remains highly significant, and regimes combining strong legislative veto (`>= 0.70`) with weak rule of law (`< 0.50`, `n = 52`) show an elevated adverse-collapse point estimate (`HR = 1.422`, `p = 0.0582`).
3. **Parchment declarations remain null on properly right-censored CCP systems:** `ccp_dejure_4_per_025` yields `HR = 0.995` (`p = 0.918`, `n = 673`, `495` replacements) alone and `HR = 0.925` (`p = 0.159`, `n = 626`, `470` replacements) alongside V-Dem de facto checks (`HR = 0.802`, `p = 7.14e-4`) and GDP (`HR = 0.691`, `p = 1.88e-4`). CCP `>= 3` approval-veto constitutions (`n = 47`, med `11y`) do not differ significantly from `1–2` veto systems (`n = 492`, med `16y`, log-rank `chi2 = 0.032`, `p = 0.859`).

### 2.2 Algorithmic Counterexamples (Disambiguated Rosters, Zero Cherry-Picking)

In V-Dem (`1789–2025`), `31` low-check regimes (`channels_4_mean < 0.25`) survived `>= 50` years, while `35` high-check spells (`channels_4_mean >= 0.70`) experienced genuine coercive breakdown (`v2regendtype in 0..8`; zero peaceful transitions included):

| Top 10 V-Dem Low-Check Durable Regimes (`< 0.25`) | Span (`Dur.`, `ET`) | `4-Ch` (`Exit`) | Top 10 V-Dem High-Check Rapid Adverse Collapses (`>= 0.70`, `ET 0..8`) | Span (`Dur.`, `ET`) | `4-Ch` |
|---|---|---:|---|---|---:|
| Indonesia (colonial) | `1816–1941` (`126y`, `6`) | `0.080` (`0.052`) | Switzerland (Helvetic coup) | `1800–1800` (`1y`, `1`) | `0.752` |
| Cuba (colonial) | `1789–1897` (`109y`, `6`) | `0.212` (`0.129`) | Switzerland (Helvetic coup) | `1801–1801` (`1y`, `1`) | `0.749` |
| South Korea (Joseon) | `1789–1896` (`108y`, `10`) | `0.117` (`0.043`) | Hungary (1848 invasion) | `1848–1848` (`1y`, `5`) | `0.704` |
| Russia (Imperial) | `1801–1905` (`105y`, `8`) | `0.079` (`0.053`) | Uruguay (Terra self-coup) | `1932–1932` (`1y`, `2`) | `0.806` |
| Saudi Arabia (ongoing) | `1932–2025` (`94y*`, `13`) | `0.139` (`0.023`) | Estonia (war/invasion) | `1918–1919` (`2y`, `5`) | `0.760` |
| Japan (Tokugawa) | `1789–1867` (`79y`, `3`) | `0.168` (`0.082`) | France (Second Republic coup) | `1848–1850` (`3y`, `1`) | `0.757` |
| North Korea (ongoing) | `1950–2025` (`76y*`, `13`) | `0.053` (`0.065`) | Suriname (military coup) | `1987–1989` (`3y`, `0`) | `0.713` |
| Namibia (Mandate/SA) | `1915–1988` (`74y`, `7`) | `0.241` (`0.066`) | Belgium (WWI occupation) | `1914–1917` (`4y`, `6`) | `0.734` |
| Guinea-Bissau (colonial) | `1900–1972` (`73y`, `5`) | `0.167` (`0.040`) | Belgium (WWII occupation) | `1940–1943` (`4y`, `6`) | `0.729` |
| Mexico (PRI) | `1928–1999` (`72y`, `9`) | `0.228` (`0.250`) | Lithuania (1926 coup) | `1921–1925` (`5y`, `0`) | `0.724` |

In Seshat (`seshat_hist_4000yr`), separating genuinely low-overall-score polities (`seshat_4ch_mean < 0.35`, `15` surviving `>= 200` years) from high-capacity bureaucratic/legal autocracies (`seshat_4ch_mean >= 0.65` with weak normative ruler constraint `s4_ruler_norm < 0.35`, `34` polities total) prevents mislabeling imperial states as low-check overall:

| Roster A: Top 10 Seshat Low Overall 4-Channel (`< 0.35`) | Span (`Dur.`) | `4-Ch` (`Norm`) | Roster B: Top 10 Bureaucratic/Legal Autocracies (`4-Ch >= 0.65`, `Norm < 0.35`) | Span (`Dur.`) | `4-Ch` (`Norm`) |
|---|---|---:|---|---|---:|
| Monte Alban V (`MxAlb5*`) | `900..1520` (`620y`) | `0.100` (`0.100`) | Kansai - Heian Period (`JpHeian`) | `794..1184` (`390y`) | `0.708` (`0.333`) |
| Kansai - Yayoi Period (`JpYayoi`) | `-300..249` (`549y`) | `0.025` (`0.100`) | Vijayanagara Empire (`InVijay`) | `1337..1646` (`309y`) | `0.825` (`0.333`) |
| Tairona (`CoTairo`) | `1050..1524` (`474y`) | `0.117` (`0.300`) | Satavahana Empire (`InSataL`) | `-100..203` (`303y`) | `0.761` (`0.333`) |
| Erligang (`CnErlig`) | `-1650..-1251` (`399y`) | `0.125` (`0.100`) | Medang Kingdom (`IdMedng`) | `732..1019` (`287y`) | `0.771` (`0.333`) |
| Monte Alban IIIB and IV (`MxAlb3B`) | `500..899` (`399y`) | `0.308` (`0.333`) | Early Angkor (`KhAngkE`) | `802..1079` (`277y`) | `0.721` (`0.333`) |
| Wari Empire (`PeWari*`) | `650..999` (`349y`) | `0.100` (`0.100`) | Wei State - Warring States (`CnWeiWS`) | `-488..-223` (`265y`) | `0.740` (`0.333`) |
| Monte Alban II (`MxAlb2*`) | `-100..199` (`299y`) | `0.300` (`0.300`) | Tokugawa Shogunate (`JpTokgw`) | `1603..1868` (`265y`) | `0.750` (`0.333`) |
| Monte Alban III (`MxAlb3A`) | `200..499` (`299y`) | `0.308` (`0.333`) | Hellenistic Crete (`GrCrHel`) | `-323..-69` (`254y`) | `0.667` (`0.000`) |
| Geometric Crete (`GrCrGeo`) | `-1000..-711` (`289y`) | `0.050` (`0.100`) | Byzantine Empire I (`TrByzM1`) | `632..866` (`234y`) | `0.771` (`0.333`) |
| Kansai - Kofun Period (`JpKofun`) | `250..537` (`287y`) | `0.050` (`0.100`) | Majapahit Kingdom (`IdMajap`) | `1291..1518` (`227y`) | `0.813` (`0.333`) |

---

## 3. H_HIST3: Hostile Confound, Archival Survivorship, and Structural-Break Audit

### 3.1 Seshat Archaeological Horizon Bias and Confound Attenuation

| Seshat Cohort / Tier | Low Checks (`< 0.35`) Median (`n`) | Mid Checks (`0.35–0.65`) Median (`n`) | High Checks (`>= 0.65`) Median (`n`) | Spearman `4-Ch` vs. Duration (`n`, `p`) |
|---|---:|---:|---:|---|
| All Unfiltered (`n = 372`, incl. prehistoric) | `249.0y` (`112`) | `151.0y` (`64`) | `139.0y` (`159`) | **`rho = -0.433`** (`335`, `p = 9.65e-17`) |
| Historical States (`n = 262`, `-2500..1900 CE`) | `180.5y` (`40`) | `147.5y` (`54`) | `138.5y` (`158`) | `rho = -0.171` (`252`, `p = 0.0064`) |

Including prehistoric horizons inflates Seshat's negative duration slope by `2.5x`, while coding completeness increases systematically toward modern eras (`Start` vs. `PropCoded`: `n = 372`, `rho = +0.183`, `p = 3.97e-4`). Within `hist_4000yr` (`n = 183`, `R^2 = 0.201`), HC3-robust OLS on `log(duration)` controlling for `start_millennium`, `PropCoded`, `Pop`, and `World Region` eliminates `seshat_4ch_mean` (`beta = -0.130`, `SE_HC3 = 0.251`, `t = -0.52`, `p = 0.606`), leaving `start_millennium` as the sole statistically significant trend (`beta = -0.174`, `t = -3.16`, `p = 0.0019`). In modern panels, full Era+Region+GDP adjustment attenuates V-Dem adverse 4-channel log-hazard by **`29.47%`** (`-0.412 -> -0.291`), attenuates CCP `log10_length` by **`9.51%`** (`-0.966 -> -0.874`), and attenuates null CCP `rigidity_index` by `51.85%` (`-0.063 -> -0.030`).

### 3.2 Pre-1789 vs. Post-1789 Structural Break and Proportional-Hazards Non-Stationarity

| Era / Dataset Cohort | `N` | Median Duration | IQR (`25%–75%`) | Structural-Break Test |
|---|---:|---:|---|---|
| Seshat Ancient States (`< 500 CE`) | `121` | `167.0 yr` | `108.0–250.0 yr` | Pre-1789 pooled (`n = 256`, med `149.0y`) |
| Seshat Medieval/Early Mod (`500–1788 CE`) | `135` | `139.0 yr` | `95.5–192.5 yr` | reference above |
| V-Dem Adverse Breakdowns (`1789–1945`) | `695` | `6.0 yr` | `2.0–16.0 yr` | Pre-1789 vs. V-Dem Adverse (`n = 1,071`, med `6.0y`): |
| V-Dem Adverse Breakdowns (`1946–1989`) | `275` | `5.0 yr` | `2.0–12.0 yr` | **KS `D = 0.9090`, `p <= 1e-50`** (MW `U = 271,294`) |
| V-Dem Adverse Breakdowns (`1990–2025`) | `101` | `6.0 yr` | `3.0–10.0 yr` | Pre-1789 vs. V-Dem All (`n = 1,702`): KS `D = 0.8988` |
| CCP Replaced Constitutions (`1789–1945`) | `386` | `6.0 yr` | `3.0–15.0 yr` | Pre-1789 vs. CCP Replaced (`n = 849`, med `6.0y`): |
| CCP Replaced Constitutions (`1946–1989`) | `361` | `6.0 yr` | `3.0–14.0 yr` | **KS `D = 0.9061`, `p <= 1e-50`** |
| CCP Replaced Constitutions (`1990–2025`) | `102` | `5.0 yr` | `2.2–10.0 yr` | `159` living `2019–2024` systems right-censored |

Within V-Dem adverse breakdowns, proportional hazards are violated (`Schoenfeld rho = -0.0991`, `p = 0.0027`): during years `<= 10` (`n = 1,578`, `639` breakdowns), `channels_4_per_025` yields `HR = 0.803` (`p = 2.31e-4`), strengthening after year 10 (`n = 573`, `277` breakdowns) to `HR = 0.655` (`p = 6.69e-7`), while `log1p_gdppc` remains stable across both horizons (`HR = 0.698` early vs. `0.725` late).

---

## 4. Deep-Time Scope Boundary, Missing Archives, and Descriptive Ancient Anchor Table

### 4.1 Explicit Four-Step Empirical Limit (`certifies_zero_unknowns = false`)

The `H_HIST3` structural-break (`KS D = 0.909` adverse / `0.899` all-transitions between pre-1789 and post-1789 regimes) and Seshat horizon-confound (`start_millennium` `p = 0.0019` reducing `seshat_4ch_mean` to `p = 0.606`) impose a hard empirical boundary on what current open datasets can establish:

1. **Dense quantitative institutional coding covers only ~236 years (`1789–2025`).** CCP, V-Dem, and Swissvotes provide annual resolution across the modern constitutional era, whereas pre-1789 Seshat polities remain century-binned, sparse, and archaeologically horizon-biased; we therefore cannot yet empirically model deep-time institutional failure across millennia.
2. **No universal Minimal Viable Law or Minimal Viable Proposal can be empirically identified from existing open data.** Because pre-modern failure hazards remain empirically unidentifiable (`H_HIST2 = H_HIST2_MODERN_ONLY_PREMODERN_FALSIFIED`), we cannot yet establish minimal-rule sufficiency thresholds across pre-industrial governance regimes.
3. **By extension, no universal Minimal Viable Contract or Minimal Viable Constitution can be certified across millennia.** Modern constitutional durability (`1789–2025`) favors operational specificity (`HR = 0.417`), early amendment revision (`HR = 0.895`), lived rule of law (`HR = 0.609`), and material wealth (`HR = 0.666`), not parchment minimalism (`p = 0.159`), and does not generalize empirically before `1789` (`certifies_zero_unknowns = false`).
4. **Exact missing data required to close this empirical gap:** Dense, annual- or reign-resolution, machine-readable pre-1789 administrative and legal-code failure archives — most notably China's ~3,000-year continuous written record (the *Twenty-Four Histories*, Tang/Ming/Qing statutory codes, and open biographical/geospatial databases such as CBDB and CHGIS) alongside Ottoman, Roman/Byzantine, and South Asian deep-time legal-administrative corpora.

### 4.2 Primary Ancient Legal Codes Structural Anchor Table (`~2100 BCE – 1789 CE`, Strictly Descriptive)

Strictly descriptive typology (`inferential_p_values_computed = false`). Zero p-values or survival fits were computed on these 12 entries.

| Code / Charter | Approx. Year | Polity / Region | Formal Code / Courts | Ruler Check | Peaceful Amendment / Exit | Dominant Outcome or Failure Shape |
|---|---:|---|---|---|---|---|
| Code of Ur-Nammu | `-2100` | Third Dynasty of Ur | Yes / Yes | Weak (divine royal mandate) | None | External Elamite/Amorite invasion (~2004 BCE) |
| Laws of Eshnunna | `-1930` | Kingdom of Eshnunna | Yes / Yes | Weak (city-king decree) | None | Conquered by Hammurabi (~1762 BCE) |
| Code of Hammurabi | `-1750` | First Babylonian Dynasty | Yes / Yes | Weak (status-stratified justice) | None | Dynastic shrinkage and Hittite sack (~1595 BCE) |
| Hittite Laws | `-1650` | Hittite Kingdoms | Yes / Yes | Moderate (early *pankus* assembly) | Recorded fee/penalty revisions | Late Bronze Age systemic collapse (~1180 BCE) |
| Twelve Tables | `-450` | Roman Republic | Yes / Yes | Strong (consuls, tribune veto, Senate) | Statutory assemblies | Elite civil wars and military autocracy (~49–27 BCE) |
| Edicts of Ashoka | `-260` | Maurya Empire | Yes / Yes | Normative (*dhamma*, no veto) | None | Post-Ashoka fragmentation and Shunga coup (~185 BCE) |
| Tang Code | `653` | Tang Dynasty | Yes / Yes | Bureaucratic (Censorate, imperial supremacy) | Imperial statutory revision | An Lushan rebellion and warlordism (907 CE) |
| Magna Carta | `1215` | Kingdom of England | Yes / Yes | Baronial council clause 61 (reissued) | Evolved parliamentary consent | Immediate Barons War (1215), later durable anchor |
| Golden Bull of 1222 | `1222` | Kingdom of Hungary | Yes / Yes | Noble right of resistance | Annual Diet (weak enforcement) | Oligarchic fragmentation and Ottoman conquest (1526) |
| Henrician Articles & *Liberum Veto* | `1573` | Polish-Lithuanian Commonwealth | Yes / Yes | Extreme (single-deputy unanimity veto) | Paralyzed by unanimity (1652–1791) | Veto-gridlock paralysis and Partitions (1772–1795) |
| English Bill of Rights | `1689` | England / Great Britain | Yes / Yes | Strong (parliamentary supremacy) | Flexible parliamentary statute | Continuous constitutional evolution (336+ years) |
| United States Constitution | `1787` | United States | Yes / Yes | Strong (separation of powers, review) | Article V supermajority (27 amend.) | Civil War rupture (1861–1865), durable (236+ years) |

---

## 5. Verification and Reproducibility Audit

| Verification Gate | Measured Result | Artifact |
|---|---|---|
| Pre-registration & pre-execution code SHA-256 locks | `PRE_REGISTERED_1300B.md` (`1/1 OK`), `PRE_EXECUTION_CODE_SHA256.txt` (`4/4 OK`), `data/DATA_SHA256SUMS.txt` (`9/9 OK`) verified prior to execution | `PRE_EXECUTION_CODE_SHA256.txt`, `data/DATA_SHA256SUMS.txt` |
| Strict clean-subprocess zero-pragma coverage (`>= 95.0%`) | **`97.89%`** combined (`historical_constitution_failspace_1300b.py`: `767/782 = 98.08%`; `plot_historical_constitution_failspace_1300b.py`: `209/215 = 97.21%`); `0` pragmas (`ZERO_PRAGMA_OK`); `0` AST test-double hits; `4/4` unit tests `OK` | `coverage_audit_1300b.json` |
| 300-DPI figure determinism, reactivity, layout, and metadata | `4620 x 3180` px; pixel-exact regen (`0` diffs, `regen_sha_match = true`); mutated-JSON reactivity `311,509` diffs (`mutated_layout_clean = true`); `75` visible texts, `0` text/clipped/bar/line overlaps (`pad = 0.0`); `0` PNG text chunks, `0` metadata leaks | `figure_audit_1300b.json` |
| Single-source-of-truth & completeness | All report figures and tables drawn strictly from `historical_constitution_failspace_1300b.json`; `certifies_zero_unknowns = false` | `historical_constitution_failspace_1300b.json` |
