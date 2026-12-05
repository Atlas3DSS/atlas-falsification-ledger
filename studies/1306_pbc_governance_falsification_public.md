# Hostile Falsification & Mechanism-Design Break-Test of the PBC-for-Open-ML Governance Proposal

- **Prior:** `ASSUME_FALSE` (every clause in `PROPOSAL_INPUT_v1.md` is treated as broken or exploitable until historical data and multi-agent simulation establish an explicit survival region).
- **Zero-Unknowns Certification:** `certifies_zero_unknowns = false`.
- **Headline Result:** Across 12 pre-registered falsification tests covering clauses `F0`–`F10` and three hidden structural breaks (Cold-Start Empty Room, Weimar Art. 48 Emergency Loophole, and 15-Day Walk-Away Arbitrage), **12 of 12 clauses shatter or fail unconditionally as drafted (`0/12` unconditional survival)**. Seven clauses fail outright across their baseline specifications (`F1`, `F3`, `F4`, `F6`, `F8`, `F9`/`F9a`, `F10`), and five survive only inside narrow quantitative parameter boundaries after structural ratchets (`F0`, `F2`, `F5`, `F7`, and the Emergency Brake).
- **Frozen Blueprint:** `PROPOSAL_INPUT_v1.md` (`sha256: 72596e2f8d756f5d99515ab2c08da9ac3368649e055d0be11ba6916105a81ce4`).
- **Pre-Execution Code Lock:** `PRE_EXECUTION_CODE_SHA256.txt` sealed at `2026-12-05T08:23:43Z` strictly before execution; zero post-run edits (`sha256sum -c` passes 5/5).
- **Primary Artifact & Figure:** `pbc_falsification_1306_results.json` (`250` stochastic seeds per parameter cell, `master_seed = 20261306`) and `fig_pbc_falsification_1306.png` (`4620x3180`, 300 DPI, `layout_clean = true`, `0` text/bar/line overlaps, `0` PNG metadata text chunks).

---

## 1. Master 12-Clause Falsification Scorecard

| Clause / Hidden Break | Verdict | Headline Measured Metric | Exact Break Boundary / Condition | Quantitative Ratchet Required |
|---|---|---|---|---|
| **`F0` Over-Complexity** | `SHATTERED_VS_UNPATCHED_FULL_PBC` | Median overhead ratio `0.1475` (`$2.77M` vs `$18.65M/yr`); narrow beats unpatched full in `96.0%` of seeds (`0.7936` vs `0.6020`) | Narrow foundation dominates unpatched 4-leg PBC (`98.8%` prob overhead `< 25%`); only ratcheted full PBC (`0.8585`) exceeds narrow | Phase-gate launch as a `$3M/yr` Apache-2.0 + VL Audit Foundation; unlock bicameral/civic layers only after revenue and adoption milestones |
| **`F1` + 15-Day Walk-Away** | `SHATTERED` | `60.8%` `$1T` incumbent defection at `(r_open=0.80, tau_VL=10%)` under 15-day exit | 15-day exit `50%` boundary `tau_VL* = 11.11%–12.23%`; 180-day VL cliff lowers boundary to `8.43%–10.10%` (`40.4%` defection at `r_open=0.80, tau_VL=10%`) | Replace 15-day notice with a 180-day VL safe-harbor standing cliff plus multi-year audit escrow; do not assume retention below `tau_VL >= 10%` |
| **`F2` Funding Starvation** | `SHATTERED_FOR_FRONTIER_TRAINING_SURVIVES_FOR_VL_AUDIT` | `0.0%` survival at `$50M`, `$150M`, and `$500M/yr` (`$22.86M–$23.26M` median raised vs `$42.74M–$43.44M` uncapped potential) | Survives at `$5M/yr` (`100.0%`, median `$11.46M`) and `$15M/yr` (`91.2%`, median `$21.01M`); fails completely at `>= $50M/yr` | Decouple the `$5M–$15M/yr` VL audit foundation from `$50M–$500M/yr` frontier pretraining, which is unfundable under a `15%` cap + 30-day Apache-2.0 release |
| **`F3` Commodity VL Ceiling** | `SHATTERED` | `51.08%` mean false-green escape (`p90 = 60.0%`, `100.0%` fail `> 20%`) on frontier covert backdoors at `4` GPU-hours | Single commodity GPU (`1–4` GPU-h) passes routine lint (`3.18%–2.19%`), hits `24.39%–16.13%` on code sabotage, and fails frontier backdoors until `256–1,024` GPU-h (`19.77%–15.30%`) | Adopt a two-tier VL stack: deterministic schema/repro floor on `24–48 GB` commodity GPUs plus randomized consortium-pooled `>= 256–1,024` GPU-h frontier red-team audits |
| **`F4` Goodhart & Auditor Drift** | `SHATTERED` | `30.92 pp` mean 4-gen Goodhart gap (`p90 = 32.82 pp`, `100.0%` fail `> 15 pp`) at `rho_private = 0.0, p_reaudit = 0.0` | `min_rho_private_for_lt10pct_fail = null` across the entire grid: even at `rho_private = 0.70` and `p_reaudit = 0.50`, mean gap stays `16.82 pp` (`84.4%` fail) | Static-distribution private splits are insufficient over 4 optimization generations; require fresh out-of-distribution task synthesis and continuous adversarial suite generation alongside `>= 50%` private holdouts + re-audits |
| **`F5` Institutional Entropy** | `SHATTERED_UNPAID_SURVIVES_WITH_STIPEND_CLERKSHIP` | `100.0%` procedural capture (`97.56%` Chamber 1 text share, `84.10%` proxy share, `16.43%` turnout) under unpaid 1-yr cliff | Stipend without clerkship still fails (`$50K` + `0` clerks = `100.0%` capture; `$160K` + `0` clerks = `28.8%`); `$80K` + `0.50` clerks drops capture to `0.0%` (`64.18%` C1 share), while turnout still rots to `24.68%` (`52.8%` `< 25%`) | Mandate `>= $80K–$120K` ring-fenced civic stipends, `>= 0.50 FTE` independent legal/technical clerkship, staggered 2–3 yr terms, and ballot throttling / sortition to curb voter turnout decay |
| **`F6` Sovereign Reality** | `SHATTERED` | `84.96%` mean sovereign override risk at `p_gov = 0.0` (`57.2%` lab quorum) | Override risk drops below `20%` (`19.75%`) only at `p_gov = 1.0` (full statutory safe-harbor recognition); `36.44%` even at `p_gov = 0.75` | Drop the claim that private VL eliminates state dictation; position VL receipts as verifiable compliance evidence inside negotiated statutory safe harbors |
| **`F7` Bounty Farming** | `SHATTERED_WEAK_GATE_SURVIVES_STRICT_VL` | `26.32%` median spam capture (`p95 = 32.32%`, `66.0%` fail `> 25%`) at weak false-accept `q_fa = 0.20` (`38.82%` at `q_fa = 0.35`) | Crosses below `10%` median spam at `q_fa <= 0.05` (`8.11%`); strict VL `q_fa <= 0.03` holds median at `4.93%` (`p95 = 7.16%`, `0.0%` fail) | Keep payouts strictly fee-for-service VL-verified bounties (not retail equity) gated by `q_fa <= 0.03` deterministic verification |
| **`F8` Alaska Denominator** | `SHATTERED` | `$0.0594/yr` gross and `-$0.9111/yr` net payout per holder at `$1B` surplus over `8B` humans | Even `$100B` over `8B` yields `$4.8966/yr` net (`0.0%` `>= $25/yr`); exact minimum annual surplus for `$25/yr` net is `$436.8B/yr` (`8B`), `$54.6B/yr` (`1B`), `$54.6M/yr` (`1M`) | Eliminate universal `8B`-human cash dividends; hold a compounding endowment until distributable net yield exceeds `$25/yr` per verified active contributor |
| **`F9` + `F9a` Circuit-Breaker** | `SHATTERED` | Swissvotes optional-ref `>= 75%` No fires in `3.20%` (`7/219`); `$100K` Sybil attack succeeds `100.0%` on `$0` proof-of-use and `$0.50` SMS | Optional-ref hits `10.05%` at `66.7%` and `19.18%` at `60.0%`; `$100K` breaks `$5` heuristics via denominator poisoning (`100.0%` at `75%`); `$25` ZK-ID survives `$100K` (`2.0%` at `75%`, `0.0%` at `66.7%`) but breaks at `$500K` (`84.8%`) | Replace `$0` proof-of-use `75%` ballot with `60.0%–66.7%` supermajority bound to `>= $25–$100/Sybil` cryptographic uniqueness (ZK-passport / hardware eID) plus a 72-hour zero-day carveout |
| **`F10` + Cold-Start Empty Room** | `SHATTERED` | `100.0%` Charter-First empty-room failure (`tau_VL <= 15%`) and `100.0%` Apache-tools-only EEE failure across all `tau_VL` | Bait + non-forkable external VL trust crosses quorum viability at `tau_VL = 10%` (`70.4%`, `3.17` labs) and reaches `97.6%` at `15%`, `100.0%` at `>= 20%` | Never launch Charter-First or Apache-tools-only; ship free Apache-2.0 tooling coupled to non-forkable external `author != auditor` VL receipts before seating governance chambers |
| **Hidden Break 2: Weimar Art. 48** | `SHATTERED_UNCHECKED_SURVIVES_RATIFIED` | Among `N = 705` CCP emergency-clause spells, unchecked lock (`< 0.50`) yields Cox `HR = 1.6239` (`95% CI [1.3432, 1.9633]`, `p = 5.534e-07`, KM median `6.0` vs `13.0 yr`) | Written CCP approval clauses alone are null (`HR = 1.0201, p = 0.8218`); full V-Dem entry executive concentration (`+0.25`) raises hazard (`HR = 1.2432, p = 0.0130`) | Bind the 30-day Charter-Floor Emergency Brake to non-renewable auto-sunset, disinterested VL-receipt adjudication within 14 days, and concurrent bicameral supermajority to extend |

---

## 2. Engine 1: Real Empirical Historical Baselines

All empirical analyses read frozen archival datasets directly without modification and verified source SHA-256 digests at runtime (`sha256_match = true` for all three archives).

![Hostile Falsification 4-Panel Empirical and Simulation Summary](../figures/fig_pbc_falsification_1306.png)

### 2.1 Swissvotes Federal Popular Votes (`1848–2026`, `N = 710` completed votes; `N = 691` with turnout)

**`F9` Supermajority Dead-Letter Test (Figure Panel A).** The proposal's `75%` Human Circuit-Breaker is empirically near-unreachable on defensive vetoes of institutional legislation. Across all `219` completed Swiss optional referendums (`rechtsform = 2`, the direct analog of a citizen veto against an enacted institutional rule), voters achieved `>= 75.0%` No in only **`3.20%`** of ballots (`7/219`, 95% Wilson CI `[1.56%, 6.45%]`; either-side landslide `6.85%`, `15/219`). Lowering the bar to `66.7%` triples activation to **`10.05%`** (`22/219`), `60.0%` reaches **`19.18%`** (`42/219`), and `55.0%` reaches **`27.85%`** (`61/219`).

| Swissvotes Subset | `N` | `>= 55.0%` No | `>= 60.0%` No | `>= 66.7%` No | `>= 75.0%` No (`95%` Wilson CI) | `>= 75.0%` Either Side |
|---|---|---|---|---|---|---|
| Optional Referendum (`rf = 2`) | `219` | `27.85%` (`61`) | `19.18%` (`42`) | `10.05%` (`22`) | **`3.20%`** (`7`, `[1.56%, 6.45%]`) | `6.85%` (`15`) |
| Mandatory Constitutional (`rf = 1`) | `202` | `14.36%` (`29`) | `5.45%` (`11`) | `1.98%` (`4`) | **`0.50%`** (`1`, `[0.09%, 2.75%]`) | `21.78%` (`44`) |
| Popular Initiative (`rf = 3`) | `246` | `78.86%` (`194`) | `66.67%` (`164`) | `45.12%` (`111`) | `19.11%` (`47`, `[14.68%, 24.48%]`) | `19.51%` (`48`) |
| Citizen Challenges (`rf = 2, 3`) | `465` | `54.84%` (`255`) | `44.30%` (`206`) | `28.60%` (`133`) | `11.61%` (`54`, `[9.01%, 14.84%]`) | `13.55%` (`63`) |
| All Completed Votes | `710` | `41.55%` (`295`) | `31.69%` (`225`) | `20.00%` (`142`) | **`8.03%`** (`57`, `[6.25%, 10.26%]`) | `16.62%` (`118`) |
| Post-1971 Universal Suffrage | `482` | `41.49%` (`200`) | `32.99%` (`159`) | `20.95%` (`101`) | `7.88%` (`38`, `[5.80%, 10.64%]`) | `16.39%` (`79`) |

Popular initiatives (`rf = 3`) reach `>= 75%` No more often (`19.11%`, `47/246`) because voters reject extreme outside petitions, whereas `>= 75%` Yes on popular initiatives occurred once in 178 years (`0.41%`, `1/246`). For stopping a bad governance decision adopted by an institutional board (`rf = 1` or `rf = 2`), `75%` functions as a dead letter (`0.50%–3.20%`).

**`F5` Turnout Distribution and Ballot-Load Voter Fatigue.** Across 691 votes with recorded turnout (1879–2026), median participation is 45.65% (mean 47.65%, IQR 40.39%–53.22%, 10th percentile 35.72%, min 26.72%, max 86.26%). Nearly two-thirds (65.85%) fell below 50% turnout, and 23.59% fell below 40%. Under universal suffrage (post-1971, `N = 482`), median turnout is **44.32%** (mean 44.38%).

- **Secular trend with postal-voting rebound:** Full-history turnout declines at **-1.0942 pp/decade** (OLS `r = -0.3869`, `p = 4.322e-26`; Spearman `rho = -0.2052`, `p = 5.29e-08`), falling from a 1930s mean of 62.65% to a 1980s trough of 40.58%, before recovering modestly in the 2000s–2020s (45.54%, 46.83%, 50.49%) as universal postal voting lowered participation friction.
- **Ballot-load fatigue:** Single-item voting days average **53.74%** turnout compared with **45.01%** on 4+-item ballot days (-8.73 pp, Mann-Whitney `U = 22159.0`, `p = 7.092e-10`; Spearman `rho = -0.2069`, `p = 4.054e-08`).

### 2.2 V-Dem v16 + CCP v5 Emergency-Powers Survival Analysis (Weimar Art. 48 Break)

From `28,092` V-Dem country-years (`1,883` distinct `v2regidnr` regime spells), we linked `705` spells carrying an explicit CCP constitutional emergency-powers clause (`em = 1`, `593` adverse breakdowns) and fitted Breslow partial-likelihood Cox proportional-hazards models plus Kaplan-Meier log-rank tests (Figure Panel B).

| Model / Exposure | Sample (`N` / Events) | Adjusted Cox `HR` | `95% CI` | Wald `p` | Kaplan-Meier Comparison |
|---|---|---|---|---|---|
| **CCP `em = 1`: Unchecked Lock (`ratification_lock < 0.50`)** | `705` / `593` | **`1.6239`** | `[1.3432, 1.9633]` | `5.534e-07` | Median **`6.0 yr`** (`92.78%` fail, `N=443`) vs **`13.0 yr`** (`69.47%` fail, `N=262`), `log-rank p = 9.328e-16` |
| **CCP `em = 1`: De Jure Written Approval Clause (`emappr`)** | `705` / `593` | **`1.0201`** | `[0.8580, 1.2127]` | `0.8218` | Null effect once de facto judicial+legislative lock is controlled |
| **CCP `em = 1`: Written Rights-Suspension Clause (`emrights`)** | `705` / `593` | `1.0174` | `[0.8588, 1.2053]` | `0.8419` | Null effect once de facto lock and GDP/capita (`HR=0.6375, p=3.024e-11`) are controlled |
| **Full V-Dem: Entry Executive Concentration (`+0.25` `v2xnp_pres`)** | `1,382` / `1,233` | **`1.2432`** | `[1.0470, 1.4762]` | `0.0130` | High-exec unchecked median `6.0 yr` (`94.08%`, `N=692`) vs `8.0 yr` (`84.35%`, `N=690`), `log-rank p = 2.639e-09` |
| **Full V-Dem: Entry De Facto Lock (`+0.25` `jucon+legcon`)** | `1,382` / `1,233` | `1.0691` | `[0.8876, 1.2878]` | `0.4815` | Absorbed by collinearity with entry presidentialism (`r` negative) and `log1p_gdppc` (`HR=0.7717, p=1.745e-07`) |
| **Within-Spell Drift (`dur >= 3 yr`, `delta_pres >= 0.10` or `delta_rescon <= -0.50` `[C1]`)** | `1,022` / `874` | **`0.6387`** | `[0.5025, 0.8118]` | `2.481e-04` | Median `22.0 yr` (`69.09%`, `N=110`) vs `10.0 yr` (`87.50%`, `N=912`), `log-rank p = 2.995e-08` |

Two mechanisms stand out in the real historical record:
1. **Parchment Paradox Confirmed Directly on Emergency Clauses:** Written constitutional approval requirements (`HR = 1.0201, p = 0.8218`) do not reduce breakdown hazard. Real-world survival separates strictly on de facto judicial and legislative ratification locks (`ratification_lock >= 0.50` doubles median survival from `6.0` to `13.0` years; unchecked emergency clauses carry `HR = 1.6239, p = 5.534e-07`). An unratified 30-day Charter-Floor Emergency Brake reproduces the unchecked regime failure mode unless bounded by automatic non-renewable sunset and independent adjudication.
2. **Transparent Methodological Confound on Within-Spell Drift (`HR = 0.6387`):** Flagging spells by an observed multi-year executive expansion (`art48_expand_flag`) produces an apparent *lower* breakdown hazard (`KM median 22.0` vs `10.0 yr`) for two reasons: (a) immortal-time / length-biased selection, because measuring multi-year within-spell drift conditions on spells that already survived early breakdown, and (b) autocratic entrenchment, because `v2regendtype` records regime *replacement* rather than silent authoritarian consolidation. In `art48_within_spell_expansion`, higher de facto `ratification_lock` remains strongly protective (`HR = 0.8296` per `+0.25`, `p = 5.766e-07`).

---

## 3. Engine 2: Hostile Multi-Agent Mechanism-Design & Adversarial Break Simulations

Every cell below is evaluated over `n_seeds = 250` stochastic seeds (`master_seed = 20261306`).

### 3.1 `F1` + Hidden Break 3: 15-Day Walk-Away Arbitrage (Figure Panel C)

We modeled a `$1T` closed-silicon incumbent (`$50B/yr` (`$12.5B/q`, `[C1]` code-aligned) baseline revenue, `20`-quarter DCF) choosing between staying inside the PBC (paying dues and contributing Apache-2.0 software that accelerates open rivals by `r_open in [0.50..1.20]`) versus invoking the charter's 15-day notice exit (cloning the Apache-2.0 stack behind proprietary silicon and absorbing lost external VL safe-harbor demand `tau_VL in [0.00..0.40]` on the regulated revenue share).

- **Charter 15-Day Exit (`SHATTERED`):** At mid-tier assumptions (`r_open = 0.80, tau_VL = 10%`), incumbent defection probability is **`60.8%`** (`>= 50%` kill-switch triggered). Defection is `100.0%` at `tau_VL = 0%` and `98.0%–100.0%` at `tau_VL = 5%` across all `r_open`. The exact `50%` phase boundary `tau_VL*` rises gently from **`11.11%`** (`r_open = 0.50`) to **`11.24%`** (`r_open = 0.80`), **`11.49%`** (`r_open = 0.90`), and **`12.23%`** (`r_open = 1.20`).
- **Mechanism Behind the Upward `r_open` Drift:** Higher open-engine competitiveness does **not** automatically retain a closed-silicon monopolist. Because staying inside the PBC creates open-code spillover onto rivals (`1.0 * open_pressure + spillover_loss`) whereas exiting lets the incumbent free-ride on the last Apache-2.0 snapshot behind closed silicon (`0.85 * open_pressure`, zero spillover), stronger open competition slightly *increases* the required VL trust premium `tau_VL*` by `+1.12 pp`.
- **180-Day VL Cliff + Audit Escrow Ratchet:** Replacing 15-day exit with a 180-day safe-harbor standing cliff plus audit escrow cuts defection at `(r_open = 0.80, tau_VL = 10%)` from **`60.8%` to `40.4%`**, shifting the `50%` boundary down to **`tau_VL* = 8.43%–10.10%`** (`8.92%` at `r_open = 0.80`, `9.30%` at `r_open = 1.00`) and achieving `0.0%` defection at `tau_VL = 20%` (`r_open <= 1.00`).

### 3.2 `F2` Funding Starvation, `F7` Bounty Farming, and `F8` Alaska Denominator Math

**`F2` Non-Monopoly Coalition Viability (`15%` Single-Funder Cap + `30`-Day Apache-2.0 Free-Riding):**
Across `30` non-monopoly stakeholders (`4` merchant-silicon vendors, `12` enterprise deployers, `6` sovereign/academic HPC centers, `8` commercial open-hosters), uncapped coalition willingness has a median of `$42.65M–$43.44M/yr`. Enforcing the `15%` cap plus `30`-day Apache-2.0 free-riding compresses realized funding to **`$11.46M–$23.26M/yr`** median:
- **`$5M/yr` (VL audit core):** **`100.0%`** survival (median `$11.46M`, `p10 = $8.59M`, `p90 = $14.47M`).
- **`$15M/yr` (VL audit + lean tooling):** **`91.2%`** survival (median `$21.01M`, `p10 = $15.43M`).
- **`$50M/yr`, `$150M/yr`, `$500M/yr` (frontier tooling / pretraining):** **`0.0%`** survival (`p90` raised `<= $31.88M/yr`). The PBC governance shell cannot fund frontier training runs without breaking its own `15%` dominance cap.

**`F7` Civic Equity & Bounty Farming:**
Under weak review (`q_fa = 0.20`), spam/low-effort submissions capture a median **`26.32%`** of the bounty pool (`p95 = 32.32%`, `66.0%` exceed the `25%` falsifier; at `q_fa = 0.35`, median **`38.82%`**, `100.0%` fail). Tightening the deterministic VL acceptance gate suppresses farming monotonically: `q_fa = 0.10` (`15.46%` median), `q_fa = 0.05` (`8.11%`), **`q_fa = 0.03` (`4.93%` median, `p95 = 7.16%`)**, and `q_fa = 0.01` (`1.70%`).

**`F8` Universal `1 Human = 1 Stake` Alaska Denominator Math:**
Retaining `50%` of annual surplus in the Alaska Principal Lock, deducting `$0.50–$1.50/holder/yr` in identity/Sybil verification overhead, and allowing `2%–8%` residual Sybil dilution yields the following exact payout grid:

| Annual PBC Surplus | `1M` Holders (Net Med.) | `10M` Holders (Net Med.) | `100M` Holders (Net Med.) | `1B` Holders (Net Med.) | `8B` Holders (Gross / Net Med.) | `P(Net >= $25)` at `8B` |
|---|---|---|---|---|---|---|
| `$1M` | `-$0.56` | `-$0.93` | `-$0.99` | `-$0.98` | `$0.0001` / `-$0.97` | `0.0%` |
| `$10M` | `$3.81` | `-$0.51` | `-$0.93` | `-$0.99` | `$0.0006` / `-$0.97` | `0.0%` |
| `$100M` | `$46.69` | `$3.71` | `-$0.52` | `-$1.00` | `$0.0059` / `-$0.95` | `0.0%` |
| **`$1B` (Headline)** | `$476.15` | `$46.63` | `$3.73` | `-$0.50` | **`$0.0594` / `-$0.9111`** | **`0.0%`** |
| `$10B` | `$4,759.35` | `$475.46` | `$46.70` | `$3.74` | `$0.5941` / `-$0.38` | `0.0%` |
| `$100B` | `$47,575.88` | `$4,762.63` | `$475.02` | `$46.72` | `$5.9416` / **`$4.90`** | **`0.0%`** |

At `$1B` surplus over `8B` humans, distributing cash destroys net value (`-$0.9111/holder/yr`). Reaching the `$25/yr` felt-agency threshold requires an analytical minimum annual surplus of **`$436.8B/yr`** for `8B` holders (`$54.6B/yr` for `1B`, `$5.46B/yr` for `100M`, `$546M/yr` for `10M`, `$54.6M/yr` for `1M`).

### 3.3 `F3` Commodity VL Ceiling & `F4` Multi-Generation Goodhart Drift

Calibrated directly to audited local-worker false-green baselines (`20.0%` on 35B and `23.33%` on 4B) and the `25.0%` (`34/136`) public-vs-hidden Goodhart gap:

- **`F3` Commodity `24–48 GB` GPU Ceiling (`SHATTERED` for frontier threats):**
  - *Routine schema / reproducibility lint:* `3.18%` mean escape at `1` GPU-h, **`2.19%`** at `4` GPU-h (`0.0%` exceed `20%`). Commodity hardware is sufficient for deterministic baseline verification.
  - *Red-team code sabotage:* **`24.39%`** mean escape at `1` GPU-h (`69.6%` fail `> 20%`), **`16.13%`** at `4` GPU-h (`24.0%` fail), `10.22%` at `16` GPU-h (`2.8%` fail), and `3.75%` at `1,024` GPU-h (`0.0%` fail).
  - *Frontier covert backdoors:* `67.92%` at `1` GPU-h, **`51.08%`** at `4` GPU-h (`p90 = 60.0%`, **`100.0%`** fail `> 20%`), `37.07%` at `16` GPU-h (`99.2%` fail), `27.78%` at `64` GPU-h (`87.2%` fail), crossing below `20%` mean only at **`256` GPU-h (`19.77%` mean, `43.2%` still fail)** and reaching `15.30%` mean (`15.2%` fail) at **`1,024` GPU-h**.
- **`F4` Multi-Generation Goodhart Collapse (`SHATTERED` even with high static private splits):**
  - At `rho_private = 0.0, p_reaudit = 0.0`, 4-generation optimization opens a **`30.92 pp`** mean public-vs-hidden gap (`p90 = 32.82 pp`, `100.0%` fail `> 15 pp`).
  - Crucially, **`min_rho_private_for_lt10pct_fail` is `null` across the entire tested grid (`rho_private in [0.00..0.70]` x `p_reaudit in [0.00, 0.25, 0.50]`)**. Even at `rho_private = 0.70` and `p_reaudit = 0.50`, mean 4-generation Goodhart drift remains **`16.82 pp`** (`p90 = 19.30 pp`, **`84.4%`** exceed `15 pp`; `19.33 pp` / `96.0%` at `p_reaudit = 0.25`; `21.77 pp` / `98.8%` at `p_reaudit = 0.00`). Holding drift below `15 pp` over repeated lab training generations requires **fresh out-of-distribution task synthesis**, not merely withholding a larger fixed fraction of a static benchmark distribution.

### 3.4 `F5` Institutional Entropy 10-Year Dynamical System

Anchored to the post-1971 Swissvotes turnout median (`44.32%`), we simulated 10-year governance dynamics between full-time paid Chamber 1 corporate counsel and Chamber 2 civic representatives:

| Governance Regime | Final C1 Text Share (Mean / `p90`) | `P(Capture > 75%)` | Final Proxy Share | Final Turnout Mean | `P(Turnout < 25%)` |
|---|---|---|---|---|---|
| Unpaid 1-yr Cliff (`$0`, `0` clerkship) | **`97.56%`** / `97.61%` | **`100.0%`** | `84.10%` | `16.43%` | `98.8%` |
| Stipend Only (`$50K`, `0` clerkship, 2-yr stagger) | **`86.18%`** / `88.21%` | **`100.0%`** | `30.83%` | `16.58%` | `98.0%` |
| Charter v1 (`$80K`, `0.50` clerkship, 2-yr stagger) | **`64.18%`** / `66.08%` | **`0.0%`** | `7.41%` | `24.68%` | **`52.8%`** |
| Ratcheted (`$120K`, `0.80` clerkship, 3-yr stagger) | **`51.77%`** / `53.24%` | **`0.0%`** | `3.41%` | `24.47%` | **`51.6%`** |

The `6 x 4` stipend-by-clerkship phase surface (`$0..$160K` x `0.00..0.80 FTE` clerkship under 2-year stagger) reveals that **independent legal/technical clerkship is the primary phase-boundary variable**:
- With `0.00` clerkship, procedural capture remains `100.0%` up to `$80K`, `66.4%` at `$120K`, and `28.8%` even at `$160K`.
- With `0.25` clerkship, capture drops from `91.6%` (`$50K`) to **`1.6%`** at `$80K` and `0.0%` at `>= $120K`.
- With `0.50` clerkship, capture drops to `2.0%` at `$25K` and **`0.0%`** at `>= $50K` (while `$0` pay still fails `100.0%` at `0.50` and `52.4%` even at `0.80` clerkship).
- **Residual Unfixed Failure:** Board pay and clerkship do **not** arrest grassroots voter turnout decay (`24.47%–24.68%` mean at year 10, `> 51%` probability below `25%`). Preventing low-turnout ballot capture requires limiting referendum frequency and using stratified sortition rather than frequent mass votes.

### 3.5 `F9a` Bot-Farm & Denominator-Poisoning Attacks (`N = 100,000` Verified Humans, Figure Panel D)

Because blocking a `75%` supermajority requires injecting only one-third as many fake "Yes/Abstain" accounts as forging a `75%` block outright, **denominator poisoning is strictly cheaper to execute than vote forging**:

| Sybil Defense Tier (Unit Cost / Detect Rate) | `$10K` Poison `75%` | `$100K` Poison `75%` | `$100K` Poison `66.7%` | `$100K` Forge `75%` | `$500K` Poison `75%` | `$1M` Poison `75%` |
|---|---|---|---|---|---|---|
| Unverified Proof-of-Use (`$0.05` / `25%`) | **`100.0%`** | **`100.0%`** | `100.0%` | **`100.0%`** | `100.0%` | `100.0%` |
| CAPTCHA + SMS (`$0.50` / `40%`) | **`100.0%`** | **`100.0%`** | `100.0%` | **`100.0%`** | `100.0%` | `100.0%` |
| Usage-History Heuristic (`$5.00` / `55%`) | `1.6%` | **`100.0%`** | `82.4%` | `0.0%` | `100.0%` | `100.0%` |
| ZK-Passport / Civic ID (`$25.00` / `75%`) | `0.0%` | **`2.0%`** | **`0.0%`** | `0.0%` | **`84.8%`** | `98.8%` |
| Hardware eID / Biometric (`$100.00` / `85%`) | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `2.0%` | **`10.4%`** |

A `$0` proof-of-use circuit-breaker collapses completely at a **`$10K`** adversarial spend (`200,000` Sybils, `100.0%` forged block and `100.0%` denominator poisoning). Even `$5/Sybil` behavioral heuristics collapse `100.0%` to `$100K` denominator poisoning. Surviving a `$100K` attacker requires at least **`$25/Sybil` ZK-passport cryptographic uniqueness** (`2.0%` poison at `75%`, `0.0%` at `66.7%`), and surviving `$500K–$1M` attackers requires **`$100/Sybil` hardware eID/biometric attestation** (`2.0%–10.4%` at `75%`, `0.0%–0.4%` at `66.7%`; breaks at `$10M`, `95.6%`).

### 3.6 `F10` Cold-Start Empty Room & EEE, `F6` Sovereign Reality, and `F0` Complexity Benchmark

- **`F10` + Hidden Break 1 (Cold-Start & EEE):** Launching **Charter-First** produces **`100.0%`** empty-room failure for `tau_VL <= 15%` (`99.6%` at `20%`, `98.0%` at `30%`, `94.4%` even at `40%`). Launching **Bait-Tools-Only** (free Apache-2.0 stack with no non-forkable external VL trust) produces **`100.0%`** Embrace-Extend-Extinguish free-riding across all `tau_VL`. Only **Bait + Non-Forkable External `author != auditor` VL Trust** crosses quorum viability: `0.0%` at `tau_VL = 0%`, `13.6%` at `5%` (`1.25` labs), **`70.4%`** at `10%` (`3.17` labs), **`97.6%`** at `15%` (`4.74` labs), and **`100.0%`** at `>= 20%` (`5.77–6.00` labs).
- **`F6` Sovereign Reality Check:** When statutory regulators refuse private VL safe harbor (`p_gov = 0.0`), mean sovereign override risk is **`84.96%`** (lab quorum `57.2%`). Risk declines linearly across `p_gov = 0.25` (`68.74%`), `0.50` (`51.50%`), and `0.75` (`36.44%`), dropping below `20%` (`19.75%`) only under full statutory recognition (`p_gov = 1.0`).
- **`F0` Over-Complexity Benchmark:** A narrow Apache-2.0 + Rotating-Seed VL Audit Foundation operates at median coordination overhead **`$2.77M/yr`** versus **`$18.65M/yr`** for the full 4-leg PBC (median ratio **`0.1475`**, `98.8%` probability `< 0.25`), while scoring higher on anti-capture resistance than the unpatched full PBC (**`0.7936`** vs **`0.6020`**, winning `96.0%` of seeds). Only the fully ratcheted 4-leg PBC (`0.8585`) outperforms the narrow foundation (`+0.0649`), at `6.73x` the annual governance overhead.

---

## 4. Verification, Code Hygiene, and Scope Limitations

- **Pre-Registration & Post-Run Code Integrity:** `PRE_REGISTERED_1306.md`, `pbc_falsification_1306.py` (internal prompt blueprint excluded from public repository `[C5]`), `plot_pbc_falsification_1306.py`, and `test_pbc_falsification_1306.py` were SHA-256 locked in `PRE_EXECUTION_CODE_SHA256.txt` before execution (`2026-12-05T08:23:43Z`) and verified unchanged after execution (`5/5 OK`).
- **Strict Zero-Pragma Coverage & Zero-Mock Audit (`coverage_audit_1306.json`):** Executed in a fresh subprocess with zero `# pragma: no cover` exclusions (`ZERO_PRAGMA_OK`, `0` findings across `3` files) and `0` AST mocks/test doubles (`ast_hits: []`). Line coverage: **`99.47%`** (`567/570`) on `pbc_falsification_1306.py`, **`96.53%`** (`195/202`) on `plot_pbc_falsification_1306.py`, **`98.70%`** combined (`COVERAGE_OK`); `3/3` unit tests pass.
- **Figure Audit (`figure_audit_1306.json`):** `fig_pbc_falsification_1306.png` passes `4620x3180` (`300.0 DPI`), `layout_clean = true` (`82` visible texts, `0` overlaps, `0` clipped texts, `0` bar/line overlaps), `0` PNG metadata text chunks (`png_info_keys = []`, `png_metadata_leaks = []`), bit-identical regeneration (`regen_sha_match = true`, `regen_pixel_diffs = 0`), reactive rendering on mutated JSON (`mutated_pixel_diffs = 152629`, `mutated_layout_clean = true`), and direct visual inspection.
- **Explicit Limitations (`certifies_zero_unknowns = false`):** Engine 1 grounds `F5`, `F9`, and Hidden Break 2 in historical Swiss and cross-national constitutional records; analogies to private ML consortium governance remain structural rather than exact causal identifications. Engine 2 phase boundaries depend on explicit economic and adversarial parameterizations (`$50B/yr` (`$12.5B/q`, `[C1]` code-aligned) incumbent revenue, `100K` verified human voters, calibrated `20%–25%` VL escape/Goodhart anchors) and establish exact break surfaces under those models rather than universal impossibility proofs across all conceivable legal or cryptographic designs.
