# Atlas Public Falsification Ledger

Public, reproducible scientific record for inference verification, Verified Ledger memory, quantization Pareto frontiers, modularity falsification, and institutional governance stress-tests (`Commit #4`).

- **Core Guarantee:** Every negative result, falsified hypothesis, and verbatim audit caveat is published intact without softening or cherry-picking.
- **Non-Certification Notice:** `certifies_zero_unknowns = false`. Absence of an automated alarm or failure in any test cell is never proof of completeness.
- **Inventory (`Commit #4`):** `43` audited studies (`24` Commit #3 baseline + `19` newly audited Commit #4 studies across 3 research waves), `2` still-in-flight sealed pre-registrations (`Study 1273`, `Study 1274`), `23` audited PNG figures (metadata-stripped pixel-identical where audited), `tools/atlas_quant_detect/` Apache-2.0 release, and Wave 4 shipped production artifacts.

---

## 1. Commit #4 New Audited Studies (19 Studies Across 3 Waves)

| Study | Wave | Title | Verdict & Key Measured Boundary | Public Report |
|---|---|---|---|---|
| `Study 1272` | Wave 1: Hallucination / Verifier / Anti-Scammer | Mega-Scale Closed-Book Hallucination Elimination & Verified Ledger (N=6,418, Blackwell PRO 6000) | `PASS WITH CAVEATS (G1/G2/G3 CLOSED-BOOK FALSIFIED; G4 SYCOPHANCY CONFIRMED; G5 VERIFIED LEDGER SUPPORTED)` | [1272 report](studies/1272_super_big_hallucination_public.md) |
| `Study 1314` | Wave 1: Hallucination / Verifier / Anti-Scammer | Cross-Model 1.0x Free Logprob Triage & Bayes Break-Even Scaling Law | `PASS WITH NOTE [M1] (H_BAYES_LAW CONFIRMED; H_VL_DOMINANCE CONFIRMED; H_1X_TRIAGE FALSIFIED ON PREFIX-CACHED JOULES)` | [1314 report](studies/1314_cross_model_1x_logprob_bayes_public.md) |
| `Study 1275` | Wave 1: Hallucination / Verifier / Anti-Scammer | Google FRAMES & LiveCodeBench Adversarial Anti-Scammer Gauntlet | `PASS WITH CAVEATS [C1]-[C8] (4 GATES FALSIFIED; S_LCB1a REPLICATED_ON_CODE; S_LCB2 PARTIAL_TELEMETRY)` | [1275 report](studies/1275_frames_lcb_anti_scammer_public.md) |
| `Study 1266` | Wave 1: Hallucination / Verifier / Anti-Scammer | Official SemiAnalysis AgentX Info-Theoretic Hostile Falsification (6/7 Falsified -> PR 151 & PR 153) | `PASS WITH CAVEATS [C1]-[C5] (6/7 HYPOTHESES FALSIFIED; 1/7 H_AX4d CONFIRMED -> MOTIVATED MERGED PR 151 & PR 153)` | [1266 report](studies/1266_agentx_info_theoretic_falsification_public.md) |
| `Study 1253` | Wave 1: Hallucination / Verifier / Anti-Scammer | 7-Point Blackwell PRO 6000 Speed-Bits-Joules Pareto Sweep (Qwen4-35B-A3B FP8 through IQ2_XXS) | `PASS WITH CAVEATS (ALL 3 PRE-REGISTERED GATES H1/H2/H3 HONESTLY FALSIFIED)` | [1253 report](studies/1253_blackwell_speed_bits_pareto_public.md) |
| `Study 1305` | Wave 1: Hallucination / Verifier / Anti-Scammer | Flint-v1.1 Independent Architecture Hive-Mind Falsification (1,400 Calls + 1,000 BPB Spans) | `PASS WITH CAVEATS (H_FLINT1 FALSIFIED_REDUNDANT; H_FLINT4 HARDWARE-DEFERRED TO BLACKWELL; H_FLINT5a/5b/7b CONFIRMED)` | [1305 report](studies/1305_flint_v1_1_hivemind_public.md) |
| `Study 1299` | Wave 1: Hallucination / Verifier / Anti-Scammer | Minimal-Witness U-Curve, Detected Erasure vs Silent False-Green, and Sahai-Mitter Anytime Control | `PASS WITH CAVEATS [C1]-[C3] (H_MVG1, H_MVG2, H_MVG3 CONFIRMED; MULTI_FILE_TRUNCATION_BREAK BOUNDARY)` | [1299 report](studies/1299_mvg_anytime_falsification_public.md) |
| `Study 1302b` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | Welch Bound, Effective Rank Collapse (K_eff=4.11, K*=3-4), and Nadeau-Bengio DPP Correction | `PASS (H_ORTH1 PARTIAL; H_ORTH2a CONFIRMED; H_ORTH2b FALSIFIED 0/8; H_ORTH3 PARTIAL; ALL 8 ROUND-1 CAVEATS CLOSED)` | [1302b report](studies/1302b_orthogonal_mve_welch_dpp_public.md) |
| `Study 1310` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | Anytime Loop & SwiGLU Cleave EOS-Collapse Energy Inversion (Synthetic vs Real) | `PASS WITH CAVEATS [C1]-[C4] (F_LOOP_OPT1/2/3 FALSIFIED; F_SYNTH_VS_REAL CONFIRMED: EOS-COLLAPSE ENERGY INVERSION)` | [1310 report](studies/1310_anytime_loop_cleave_public.md) |
| `Study 1303b` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | Toy Transformer Frozen-Trunk Molt/Bolt-On Kill-Switch Falsification (0/5 Confirmed) | `PASS (HONEST TOY-SCALE FALSIFICATION: 0/5 MOLT/BOLT-ON GATES CONFIRMED ON FROM-SCRATCH TRANSFORMER)` | [1303b report](studies/1303b_toy_molt_bolton_public.md) |
| `Study 1307` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | Pretrained Qwen3.5-0.8B Frozen-Trunk Molt/Bolt-On Scale Contrast (3/5 Confirmed, Shared-Adapter Falsification) | `PASS WITH CAVEATS (3/5 CONFIRMED: TAX/CLEAVE/RATIO; H_MOLT_TRIVIAL FALSIFIED; H_MOLT_HOTSWAP PARTIAL)` | [1307 report](studies/1307_pretrained_llm_molt_bolton_public.md) |
| `Study 1312b` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | D0_STRUCT Judo Pivot & Zero-Label int3 No-Prose Router (CEGIS v2 Honest Falsification) | `PASS (CEGIS v2 ZERO-LEAK REMEDIATION: ALL 4 GATES HONESTLY FALSIFIED ON CAPABILITY/RECOVERY THRESHOLDS)` | [1312b report](studies/1312b_judo_pivot_noprose_router_public.md) |
| `Study 1447` | Wave 2: Orthogonality / Molt / Anytime Loop / Hardware | Combined A+B OasisKV Sub-Page Radius, RoPE Divergence & Pinned H2D / DFlash2 Lookahead | `PASS WITH CAVEATS [C1]-[C5] (H_OASIS1/1b/2/5 FALSIFIED; H_OASIS3 CONFIRMED_PRACTICAL; H_OASIS4 CONFIRMED)` | [1447 report](studies/1447_oasiskv_radius_public.md) |
| `Study 1300b` | Wave 3: Governance / History / On-Chain | Historical Constitutional Failspace across CCP, V-Dem, Swissvotes, and Seshat (with [M1] ET Fix) | `PASS WITH MINOR CAVEAT [M1] (ALL 4 ROUND-1 BLOCKERS CLOSED; H_HIST1 COMPLEXITY HELPS; H_HIST2 PREMODERN FALSIFIED; H_HIST3 CONFOUND CONFIRMED)` | [1300b report](studies/1300b_historical_constitution_failspace_public.md) |
| `Study 1304b` | Wave 3: Governance / History / On-Chain | Pre-1789 Princeton Geniza Project & CBDB Archival Density Pilot (Derived Summary Only, Zero Raw NC Data) | `PASS (DERIVED SUMMARY ONLY, ZERO RAW NC DATA; H_DEEP1a FALSIFIED ON PGP LEG; H_DEEP1b & H_DEEP2 CONFIRMED)` | [1304b report](studies/1304b_pre1789_geniza_cbdb_summary_public.md) |
| `Study 1308` | Wave 3: Governance / History / On-Chain | Partial Rule-of-Law Multi-Scale Failure Loops (3/4 Falsified, 1/4 Confirmed) | `PASS (3/4 FALSIFIED: H_PLO1, H_PLO2, H_PLO3; 1/4 CONFIRMED: H_PLO4 MULTISCALE SUBOPTIMAL LOOPS)` | [1308 report](studies/1308_partial_rule_of_law_loops_public.md) |
| `Study 1306` | Wave 3: Governance / History / On-Chain | Hostile PBC Constitutional Stress-Test: 0/12 Unconditional, 7/12 Shattered (PROPOSAL_INPUT_v1 Excluded, [C1] Aligned) | `PASS WITH CAVEATS [C1]-[C5] (0/12 UNCONDITIONAL SURVIVAL; 7/12 SHATTERED; 5/12 SHATTERED WITHOUT RATCHET)` | [1306 report](studies/1306_pbc_governance_falsification_public.md) |
| `Study 1301` | Wave 3: Governance / History / On-Chain | Live LLM Constitutional Sweep: 0/48 SQLite Verified-Ledger Escapes vs 2.98x Prose Bloat | `PASS (0/48 SQLITE VL ESCAPES VS 22.92% PROMPT-ONLY; +43.75 PP BENIGN REFUSAL TAX FROM BLOAT; 0 BLOCKERS)` | [1301 report](studies/1301_live_llm_constitution_sweep_public.md) |
| `Study 1289` | Wave 3: Governance / History / On-Chain | On-Chain Hum Detrended Bandpass Calibration & Single-Episode Shock Localization (Table 5.1 Aligned per [C1]) | `PASS WITH CAVEATS [C1]-[C4] (H_HUM1 NULL; H_HUM2 BANDPASS SUPERIOR; H_HUM3 USD1 k=4 PULSE LOBE DETECTED)` | [1289 report](studies/1289_hum_bandpass_calibration_public.md) |

---

## 2. Highlights & Exact Audit Corrections Preserved in Commit #4

1. **Hallucination / Verifier / Anti-Scammer Wave:**
   - **Study 1272:** Across `6,418` closed-book eval items (`+ 818` disjoint cal) on Blackwell PRO 6000 (`Atlas-Q4_K_M` & `Atlas-IQ3_M`), `B1` abstention is **FALSIFIED** on `G1`/`G2`/`G3`, `B4` sycophancy (`G4`) falsely flips `83.3%–90.0%` of right answers, while SQLite `Verified Ledger` (`G5`) scores `0/1,120` empty false commits, `24/24` tamper catches, and `+135.0` to `+164.8` Net Score swing.
   - **Study 1314:** `H_BAYES_LAW` (`0` violations across `8` cells, `rho=0.9762`) and `H_VL_DOMINANCE` (`6/6`, `0.057 ms`/`2.31 mJ`) **CONFIRMED**; `H_1X_TRIAGE` **FALSIFIED** on `4/6` NVML `<=20%` (`96.297%` AUROC retention, `llama-server` `cache_prompt=True` `22.25%`).
   - **Study 1275:** Preserves audited exact corrections `[C1]`–`[C3]`: DeLong `p = 0.6868` (`z = 0.4031`, tie-averaged `B1` AURC `0.6845` vs `0.6703` naive), `4,511,388` tokens / `5,425` live calls, `800`-char FTS5 chunks (`~4.8 KB`), `41%` (`82/200`) per-hit SHA-256 tamper catch (`59%` latent store gap without whole-ledger Merkle checks), and `25%` (`34/136`) public-to-hidden Goodhart overfitting gap on `LiveCodeBench` (`VL-Exec k=5` `68.0%` public vs `51.0%` hidden, `+13.0 pp` lift).
   - **Study 1266:** `6/7` AgentX hypotheses **FALSIFIED** (`H_AX1`–`H_AX4c`; only `H_AX4d` `c_verify` crossover confirmed), directly motivating merged `Atlas3DSS/atlas-ingine` `PR 151` & `PR 153`.
   - **Study 1253:** Solo Blackwell 7-point Pareto sweep (`Full-FP8` `3,105.8 J/net-solve` -> `Atlas-Q3_K_M` knee `287.4 J/net-solve` = `10.8x` below FP8 at `169.14 tok/s`, `PPL 7.2326` -> `Atlas-IQ2_XXS` `1,287.4 J/net-solve` = `4.48x` upward energy cliff, `14/18`); all 3 pre-registered gates (`H1`/`H2`/`H3`) **FALSIFIED**.
   - **Study 1305 & Study 1299:** `Flint-v1.1` redundant under best-of-2 (`+1` rescue, `p=1.0`, `53.33%` thinking-tax truncation, hardware gate cleanly deferred to Blackwell); `MVG` `H_MVG1`/`H_MVG2`/`H_MVG3` **CONFIRMED** (`-87.46%` Class-1 miss reduction under Sahai-Mitter 2-priority queue).
2. **Orthogonality / Molt / Anytime Loop / Hardware Wave:**
   - **Study 1302b & Study 1310:** `K_eff=4.11` (`K*=3–4`) on homogeneous code suites, Welch bound + Nadeau-Bengio overlap correction (`H_ORTH2a` `3/8`, `H_ORTH2b` **FALSIFIED** `0/8`); pure-inference `F_LOOP_OPT1/2/3` **FALSIFIED** with `SwiGLU` cleave `EOS`-collapse energy inversion (`Qwen3.5-0.8B` `0.9785 -> 2.5343..2.6183 kJ`, `2.59x-2.68x (+159.00%..+167.58%)`; `Qwen3.5-4B` `2.6715 -> 5.6159..6.0952 kJ`, `2.10x-2.28x (+110.21%..+128.15%)`, acc `20.00% -> 0.00%` / `-20.00 pp`, copy-conditioned `AUROC 0.1604`).
   - **Study 1303b, Study 1307, & Study 1312b:** Controlled scale contrast from toy from-scratch (`0/5` confirmed) -> pretrained `Qwen3.5-0.8B` (`3/5` confirmed, `72.14%` vs `44.27%` `p=2.11e-27`, `0.655x` NVML J, `K_eff_dW=4.000`, `0.00 pp` forgetting, `H_MOLT_TRIVIAL` **FALSIFIED** vs shared `r=16` LoRA) -> `D0_STRUCT` Judo Pivot (`K_eff` `1.95 -> 3.13`, exact `1.9525 -> 3.1322`, zero-label `int3` router `94.07%` purity, all 4 gates **FALSIFIED** on recovery thresholds).
   - **Study 1447:** `H_OASIS1/1b/2/5` **FALSIFIED** (RoPE radius inverse scaling `1.780x`, `R_raw_0.50=-0.0972`, per-KV-head LRU reversal `+0.0044 nats`), while `H_OASIS3` (`1.48x`/`0.296 ms`) and `H_OASIS4` (`96.64%` live DFlash2 top-K) **CONFIRMED**.
3. **Governance / History / On-Chain Wave:**
   - **Study 1300b:** Applies `[M1]` 2-digit ET code fixes (`Joseon` `6 -> 10`, `Imperial Russia` `7 -> 8`) in public report.
   - **Study 1304b:** **Derived summary ONLY (`ZERO` raw NC/PGP/CBDB data staged)**; strictly binary `H_DEEP1a` **FALSIFIED** (PGP `9.00x < 10x`, CBDB `60.79x`/`232.88x`), full CC-BY-NC-4.0 / Zenodo DOI `10.5281/zenodo.15839055` attribution preserved.
   - **Study 1308, Study 1306, Study 1301, & Study 1289:** Multi-scale governance loops (`3/4` falsified, `1/4` confirmed); PBC stress-test `0/12` unconditional / `7/12` shattered (internal `PROPOSAL_INPUT_v1.md` **excluded**, `[C1]` `$50B/yr` aligned); live LLM sweep `0/48` SQLite VL escapes vs `2.98x`–`3.47x` prose bloat / `+43.75 pp` refusal tax; on-chain hum calibration (`USD1 k=4 Z=42.89`, `Table 5.1` aligned per `[C1]` to `build_series_bundle()`: `84.81%` USD1, `40.51%` WLFI).

---

## 3. Shipped Production Artifacts & Live Pre-Committed Hashes

- **LocalMaxxing 3rd-Party Approved Verification (`Study 1281B`):** `Atlas3D/Qwen4-35B-A3B-GGUF (Atlas-IQ3_M)` single-tenant RTX 3090 achieved **`94.31 tok/s`** (`16.06 GB` peak VRAM, `278.9 W`), with sharded evals: `humaneval-plus` `75.61%` (`124/164`), `gsm8k` `96.04%` (`97/101`), `mbpp-plus` `75.39%` (`144/191`), `arc-challenge` `95.17%` (`276/290`).
- **`Atlas3DSS/atlas-ingine` Merged Pull Requests (`PR 149`–`PR 153`):**
  - **PR 149 (`af0ea3cd47cd884085a0da0521871b34b5093696`):** C++ --ple-overlay + hardened HTTP /v1/ple-overlay (initial security fail fixed in Commit 2 + doc Commit 3) — 39,277 active evictions 0/3,973,120 diffs; exact .pleovl bytes 16,664/33,304/66,584 B; 8/8 held-out 0 diffs; blind Verified Ledger 24/24.
  - **PR 150 (`6153c3fd`):** Standalone pure-stdlib Apache-2.0 CLI tools/atlas_ple_overlay.py — Bit-for-bit C++20 harness identity; 92/92 live adversarial security checks PASS; 98.84% strict coverage.
  - **PR 151 (`0afb34992790d11353985d0af73cf9c8f93949ba`):** --mtp-max-concurrency N batched speculative cutoff — C=1 +42.06% (87.97 tok/s), C=4 +27.74% (148.25 tok/s, -21.1% J/tok), C=8 +55.50% HTTP / +67.74% bench (207.97 / 235.00 tok/s, -32.6% J/tok).
  - **PR 152 (`35c8029ded75543ffe34c99ea2b8698d615e8687`):** Native Windows 11 Pro MSVC + CUDA 12.8 sm_89 port (CEGIS v2, all 7 Round-1 blockers closed) — Clean Windows CPU 323/323 & CUDA sm_89 273/273 builds; 10/10 Windows CUDA CTests PASS; 0 Linux/HIP regressions.
  - **PR 153 (`caf5e135f0528d2c6bf2d370a53cf44c55b35e04`):** CEGIS v2 hardened qwen4exp prefix reuse (security & VRAM fixes after Round-1 leak rejection) — 52,844/53,052 = 99.61% prefix reuse; 15.08x mean / 160.7x host-parked replay TTFT speedup; 11/11 greedy parity; 0 cross-tenant bypass leaks.
- **`Mutable Verified Engram PR 1` (`commit 5a309f637613b84c9f7839d6bb13f8d006470471`):** 50/50 + 10/10 SQLite BEGIN IMMEDIATE CAS races -> 0 double wins; verify_chain() tamper detection; protected var immutability; 10/10 zero-mock tests; 99.30% strict cov.
- **Live `Prospective Triad (Study 1309C)` Pre-Committed SHA-256 Pins (`99.51%` strict coverage, zero-LLM stdlib+numpy+scipy):**
  - `PRE_REGISTERED_1309.md`: `e59e13bf760cf23e25e6d02baf64e5db57871dca2f8794b4d7cd0a3c51178f7e`
  - `BLOCK_ANCHOR_1309.json`: `491a604614aa49dff8373a14c11abab89e9ff8e65bf450a3df2d51bf4d9f1693`
  - `prospective_triad_runner_1309.py`: `a0361fb1ad96ae7e0613214c8a45cd4be2c7221feb2479a7b152c86a8f042fe0`
  - `verification_1309rc.json`: `78e2340a10828df9263165d4c92b50cd0fdb14034630878763ebd17c909ea6fa`

---

## 4. Commit #3 Baseline Studies (`24` Preserved) & In-Flight Locks (`Study 1273`, `Study 1274`)

All `24` Commit #3 audited studies, standalone hardened `tools/atlas_quant_detect/`, `LICENSE`, and all `3` Commit #3 PNG figures remain preserved in `ledger_public.json` and `figures/`. Studies `1272`, `1266`, and `1275` are promoted from in-flight to Section 1 above; `Study 1273` and `Study 1274` remain `IN-FLIGHT (SEALED BEFORE RESULTS)` inside `in_flight_preregistrations`.

---

## 5. Verification Contract and Integrity

- Every file in `staged_repo/` is verified by `audit_staged_tree()` rejecting internal hostnames, local filesystem paths, GPU hardware UUIDs, scheduler IDs, agent handles, credentials, raw weights/databases/CSVs, `PROPOSAL_INPUT_v1.md`, unexpected PNG text metadata chunks, broken relative Markdown image links, and promotions of still-in-flight studies.
- Verify all staged files locally with `sha256sum -c SHA256SUMS.txt`.
