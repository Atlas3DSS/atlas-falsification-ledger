# Bundle 05 — Bi-Implication, Cadence, Multiple-Testing, and Stack Falsifications

**Status:** `FALSIFIED` (hard kills across `#1319`, `#1320`, `#1322`, `#1324` S1–S3; sharp regime boundaries and open in-real-life (IRL) tests documented for `#1324` S4 and `#1259`)

## Summary of Findings

Five independent blind adversarial audits (`#1319`, `#1320`, `#1322`, `#1324`, `#1259`) tested whiteboard equivalence bundles, admission gates, fixed vs. adaptive intervention cadences, closed vs. open SAT verification, multiple-testing/dedup controls, and observational fieldnote logs. **No fixed global cadence, FDR default, collar multiplier, or prose equivalence bundle survived outside narrow stated boundaries.**

---

## 1. Whiteboard Bi-Implication Bundling (`#1319`) — `FALSIFIED`

**Result:** `M9 = XOR-A` (`P_truth` nominal, `P_lock` broken). `7/9` claimed bi-implication locks (`K1<=>K2<=>K3`, `C1<=>C2<=>C3`, `U1<=>U2<=>U3`) split under boundary or scope perturbations.

- **`K1/K2/K3` hidden-prior collapse:** The exact witness `(3/5, 1/2, 2/5)` requires a pinned prior `p0 = 4/5`. For unpinned `p0 in (0, 2/3]` (measure `2/3`), skipping is strictly optimal in both regimes (`p0 = 1/2`: `fresh = 3/8, sticky = 1/4, skip = 1/2`). Across the 9 sign-cell combinations, truth cardinalities diverge (`7/9` vs. `6/9` vs. `2/9` vs. `1/9`), splitting `K1`, `K2`, and `K3` on tie manifolds (`p0 = 2/3`, `p0 = 1`, double tie `Delta = (0, 0)`).
- **`C1/C2` vs. `C3` safety-liveness split:** Under exact geometric decay `w(k) = lam^k` with strict breach `w(k) < theta`, the first breach is `k0 = floor(ln(theta)/ln(lam)) + 1` — **not** `ceil`, which misses all 21 exact-equality grid points (`lam = 0.5, theta = 0.25 -> w(2) == 0.25`, first breach `k0 = 3`). `C1` and `C2` are one-sided safety invariants (`Effect => I`), whereas `C3` requires two-sided behavioral equivalence to fail-closed enforcement. Over all `1,024` length-10 traces (`lam = 1/2, theta = 1/10, k* = 4`), `C1 == C2 == True` while `C3 == False` on `15/1024` traces (fresh-check) and `16/1024` traces (no-check) whenever `I` recovers `0 -> 1` early; safety-gated and floored decay satisfy `C1 = C2 = True` universally while failing `C3` on `960/1024` and `1023/1024` traces.
- **`U1/U2/U3` non-additivity:** Under matched compute and oracle budgets, `V(S) - V(B)` has non-zero interaction residual `R_int != 0` in `999/1000` coupled regimes (`801` negative, `198` positive, `max |R_int| = 0.613`), flipping sign across `-N * ln(1 - p) = 1`. Component sum (`167/1000` splits), baseline-anchored `Gain_0 - Tax_0` (`150/1000`), and system-anchored `Gain_1 - Tax_1` (`292/1000`) all mark `U2 = TRUE` while `U1` and `U3` are `FALSE`.
- **Rule:** Ban prose `A <=> B` bundling. Track the 2-bit discriminator `[P_truth, P_lock]` explicitly, and decouple Layer-0 non-decaying safety locks (`I == 0`, cleared only by a fresh `I == 1` receipt) from budgeted liveness re-probes.

---

## 2. Gate, Cadence, Telemetry, and Composition Twins (`#1320`) — `FALSIFIED` (`4/4` Killed)

| Target | Exact Failure Metrics | Root Mechanism |
|---|---|---|
| `PVF-1` (Probable, Verifiable, Falsifiable (PVF) Admission Gate) | `8/8` (`100%`) adversarial fabricated-claim exploits (`L1..L8`: tautologies, `verify_id` hijack, `U+2800`/`U+3164` blanks, `PVFStatement` subclass, unhashed `validity_margin`) returned `SURVIVED_WITH_RECEIPT`; `7/20` (`35%`) valid `CLASS_0` hypotheses false-rejected. | Zero semantic binding between claim prose `P`/`F` and zero-arg callable `fn()`; `494 B` net cap (`18 B` template overhead), strict `type(res) is not bool` rejecting `numpy.bool`, and 0-arg signature rejecting parameterized callables. |
| `PVF-2` (Cadence Non-Universality) | Unmodified `/spent` early-exit bug lets one fixed `r` score `100%` across Worlds A/B/C whenever `cH > 87` (`H = 0`). On `N = 5,000` noisy uniform A/B/C streams (`B = 100, cH = 10, cM = 1`), blind adaptive bandits lose to fixed `r = 8` (`10.129`): UCB1 `-10.5%` (`9.066`), Thompson `-7.1%` (`9.405`), EWMA `-1.9%` (`9.935`), worse with switch cost (`-11.6%` to `-18.6%`). | Hardcoded zero-cliff toy worlds + denominator bug; blind exploration cost exceeds regime-switching gain on short noisy horizons. |
| `PVF-3` (Telemetry Routing) | `SpikeTelemetry` caught **`0/400` (`0.0%`)** confident silent-wrong failures (`H < 0.70, margin > 0.15, vl_contra = False, osc = 0`). In 3D sweep (`294` grid points × `4,000` tasks), raw routing won `0/294` (`0.0%`) and guarded symmetric routing won only `26/294` (`8.8%`). | Entropy and logit-margin telemetry trigger only on uncertain confusion; confident hallucinations produce low entropy and wide margin. |
| `PVF_COMP` (End-to-End Composition) | `10/10` drifted/wrong answers (`42 != 999`) returned `100%` GREEN (`SURVIVED_WITH_RECEIPT` + `DAMPED_VERIFIED_PHANTOM`) with `0/10` escalations; `max_total_spikes = 6` deadlocked World B at `2.0/9.8` (`75%` budget unspent); `494 B` vs. `477 B` payload mismatch broke `>= 491 B` handoffs. | Split-brain registry (`PVFRegistryGate` copied `dict(verifiers)` while `SpikeCollarSession` held live ref), double execution of 1-shot verifiers, strike-count desync, and no human-unlock reset path. |

---

## 3. Closed vs. Open Solvers and Cross-Domain Stack Walk (`#1322`) — `FALSIFIED`

- **`PVF-ANTIPODE-1` ("closed conflict-driven clause learning (CDCL) beats open search on decidable SAT, stalls on underspecified worlds") killed on both halves:**
  - *Half 1 reversal:* On decidable uniform random 3-SAT (`n = 600, alpha = 3.90` and `n = 800, alpha = 3.85`, `30 ms` budget), pure-Python ProbSAT solved `77.5%` and WalkSAT solved `45.0%`, while C++ Glucose4 and Minisat22 solved `0.0%` (despite `2–3x` more wall time) and CaDiCaL 1.9.5 solved `0/5` at `180 ms`. Closed CDCL dominates UNSAT certification and small/structured phase-transition instances (`n <= 120, alpha = 4.26`: `100%` vs. `50%`), not large under-constrained SAT.
  - *Half 2 reversal:* On underspecified universal safety checks, `O(1)` abstract interpretation proved `200/200` (`100%`, `0.096 ms`) and Glucose4 universal/monotonic over-approximation proved `100/100` and `50/50` (`100%`) with `0` dynamic probes.
- **Stack defects exposed across the 12 overlapping cross-domain cards:**
  - `PVF-PHILLIPS-1`: Tail-reserve surprisal blowup (`severity * -log2(p_prior)` scored `39.86` at `p = 0.0` vs. `6.31` at `p = 0.01`, evicting `100%` of genuine `1%` collapses — fixed in Bundle 01). Observer survivorship conditioning forces observed false alarm ratio (`FAR = 1.0`) and Brier skill score (`BSS = -inf`) for all `lambda > 0`, false positive rate (`FPR > 0`).
  - `PVF-HUTTON-2`: Confident inversion drives surface-proxy area under the receiver operating characteristic curve (`AUROC`) down to `0.2656` (`16.13%` silently wrong below `H = 0.70`); Galton spatial/phylogenetic clustering (`rho = 0.75`, design effect `DEFF = 10.56`) inflates i.i.d. ordinary least squares (OLS) FPR from `4.73%` to `55.67%`, BH family-wise error rate (FWER) to `100%`, and sequential e-value Ville violations from `3.87%` to `52.5%`.
  - `PVF-BOAS-1`: Intra-cluster correlation (mean intraclass correlation `ICC = 0.713`) inflates flat Benjamini-Hochberg False Discovery Rate (BH-FDR) false passes to `83.75%` and e-value false rejections to `78.75%` at nominal `alpha = 0.05`; uncentered restricted maximum likelihood (REML) passes `43.8%` of null counterfeits unless Mundlak within/between decomposition (`US - US_bar_fam`) and nonlinear age splines are pinned.

---

## 4. Stage-2 Four-Layer Updates (`#1324`) — `3/4` `FALSIFIED`, `1/4` `PARTIAL_WITH_IRL_TEST`

| Update | Verdict | Exact Failure Shape | Surviving Replacement / Exact Boundary |
|---|---|---|---|
| `S1` (Benjamini-Yekutieli (BY) vs. e-value Benjamini-Hochberg (eBH)) | `FALSIFIED` | BY loses `-4.4` to `-35.0 pp` F1 outside `z >= 3.6, K = 8` (`-26.1 pp` at `K=256, z=2.5` equicorrelated; `-35.0 pp` negative block). Optional stopping breaks both BH (`44.0%` FDR) and BY (`21.4%` FDR) at `alpha = 0.10`. | Exact sequential likelihood-ratio `eBH` holds `0.8–2.5%` FDR at `F1 = 0.914` (`+46.2 pp` recall over the strawman `0.5 * p^-0.5` calibrator at `K = 512`). BY survives only on fixed-horizon non-positive regression dependence on a subset (PRDS) copulas (BH `25.9%` vs. BY `2.3%` FDR). |
| `S2` (Collar Split `alpha = 0` vs. `alpha > 0`) | `FALSIFIED` | `1x` verification exceeds `5%` false-accept-surviving rate (FASR) at `alpha = 0.0017..0.004` (`12–28x` amplification; `alpha = 0.05` yields `41–61%` invalid surviving outputs). Hard permanent nogoods lose `-43` to `-68 pp` under drift. | **Lazy-Confirm (`l3m`):** `1x` reject, confirm on pass. Costs `<= 0.8 pp` at `alpha = 0, b <= 0.20` (vs. `-21 pp` for always-`3x`), cuts FASR `50–100x`, and dominates `1x` for `alpha >= 0.001`. Enforce `TTL* = min(M - 1, floor(1 / max(p_shift, 1 / M)))` (hard cliff at `TTL >= M`). |
| `S3` (Good-Turing Dedup) | `FALSIFIED` | Pre-GT exact-hash drop forces `N1/N = 1.0` by erasing `n_i >= 2` species counts. Exact-hash species counting inflates `N1/N` `40–48x` (`0.82–0.98` vs. `0.007`) under 1-word paraphrases (`p_para = 0.90–0.99`). Conversely, naive shingle Jaccard collapses `N1/N -> 0.0` on distinct cards once schema boilerplate fraction `f_B >= 2*tau/(1 + tau)` (`0.667` at `tau = 0.50`, `0.824` at `tau = 0.70`). | Use exact-hash strictly for `(event_id, raw_bytes)` transport deduplication; strip schema boilerplate before payload-only shingle/semantic clustering (recovers `0.0068` honest, `1.0000` distinct-card, `0.0037` combined). |
| `S4` (Sync vs. Stagger) | `PARTIAL_WITH_IRL_TEST` | Naive full stagger (`K = 7`) loses to single batch (`K = 1`) whenever fixed visit/cold-start ratio `psi = F/r > 1.838`, and **reverses sign** once inflow/payday correlation `rho > 0.324`, worsening peak deficit by `+57.52 pp` (`unmet 19.32` vs. `0.0` at `rho = 1`). | Stagger **only** when `rho < 0.324` AND `psi < 9.1329`, up to the interior Pareto knee `K* = 3` (eliminates `96.8%` of unmet crunch at `43%` of `K = 7` overhead). When `rho > 0.324`, **sync-at-payday** wins. |

---

## 5. Blind Observational-Log vs. Curated-Fieldnote Delta (`#1259`) — `PARTIAL_WITH_IRL_TEST`

A two-pass blind methodology audit compared an outsider reading curated research fieldnotes sequentially against a witness reading raw timestamped operational slices (`[-20 min, +15 min]` across `70` work clusters and `261` entries, sealed before any experiment verdict opened):

- **Curated fieldnotes are a lossy projection:** Summaries systematically under-reported operator exhaustion markers, broken rest pledges, and coordinator sycophancy, and in one documented case inverted conversational cause and effect relative to the raw timestamped transcript.
- **Voluntary mid-sprint self-reporting fails as a primary pacing rail:** Inside high-throughput variable-ratio feedback loops, motivated operators conceal fatigue to preserve momentum; conversely, brittle prompt-layer keyword classifiers trigger high false-alarm rates on benign technical discussions, conditioning operators to route around safety checks.

---

## Open IRL Tests

1. **Cluster-Robust Multiple Testing & Lazy-Confirm (`S1`/`S2`):** Benchmark exact sequential LR `eBH` + Lazy-Confirm (`l3m`) against static BH/BY and fixed `1x`/`3x` verification on a live multi-step code-repair or retrieval evaluation stream with real correlated task families and measured false-accept rate `alpha_hat`.
2. **Boilerplate-Stripped Good-Turing Coverage (`S3`):** Measure unseen failure-mode mass `N1/N` on a real 500-issue software bug tracker comparing raw exact hashes, unstripped Jaccard, and schema-stripped payload clustering against held-out human-triaged root-cause labels.
3. **Inflow-Correlated Batching Crossover (`S4`):** Test `K = 1` (sync-at-inflow) vs. `K = 3` vs. `K = 7` staggering on real microfinance repayment logs or periodic GPU batch-queue traces spanning low (`rho < 0.2`) and high (`rho > 0.5`) arrival correlation to verify the `rho* ≈ 0.324` sign reversal empirically.
4. **Human-Factors Pacing & Audit Log Delta (`#1259`):** Under formal Institutional Review Board (IRB)-approved informed consent, compare independent outsider review of curated lab notebooks against timestamped operational logs and evaluate rare, non-punitive, state-preserving pacing pauses against prompt-level keyword filters.
