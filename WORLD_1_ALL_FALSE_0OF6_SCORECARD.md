# WORLD_1_ALL_FALSE (0/6) Simultaneous Unseal Scorecard

- **Observed Outcome:** **`0 / 6`** positive settlements (`0` UP ratchets / `0` ROOM_POOF exits; **`4.10`** expected under locked pre-unseal priors)
- **Proper Scoring Rules (Under Independence):** Joint probability `P(0/6) = 0.0008859`, total surprisal **`10.1405 bits`**, mean Brier score **`0.4717`** (strictly worse than a `0.50` coin-flip baseline `0.2500`)
- **Binding Governance Rule (`NO_NARRATED_VICTORY`):** `epistemic_prior = ASSUME_FALSE`, `certifies_zero_unknowns = false`. All `12` pre-unseal JSON seals (`347c5089` through `d22e6c4e`) were locked before any target outcome was read; `0/6` is recorded directly as a forecasting and engineering loss, never re-narrated as a victory for the verification pipeline.

## 1. Per-Fuse Locked Priors, Brier Penalties, and Audited Settlements

| Fuse ID | Study | Pre-Unseal `P(Positive)` | Observed | Settlement | Surprisal (bits) | Brier | Measured Failure Boundary |
|---|---|---:|---:|---|---:|---:|---|
| `F13_1336_LOCALMAXXING_MTP_PLE` | [Study 1336](studies/1336_localmaxxing_mtp_lazyple_public.md) | `0.65` | `0` | `HOLD_MODEST_SPEEDUP_NO_RATCHET` | `1.5146` | `0.4225` | Mean C3/C0 = 1.4382x (< 1.50x UP gate); pure MTP = 1.4323x |
| `F15_1339_LOOP4HC_SELECTIVE_HP1` | [Study 1339](studies/1339_loop4hc_nvml_selective_gate_public.md) | `0.55` | `0` | `COLLAPSE_FLAT` | `1.1520` | `0.3025` | Net J cut = 1.93% prompt / 1.91% arm (< 20% collapse floor); +7586.6 J probe eats 82.4% of gross skip savings |
| `F17_1341_LYRA_TWIN_CANDLE_ZERO_POINT` | [Study 1341](studies/1341_lyra_twin_candle_public.md) | `0.70` | `0` | `COLLAPSE_FLAT` | `1.7370` | `0.4900` | Both twins breach < 0.50x G3 collapse floor (SmolLM2 head 0.4929x, Pythia mid 0.4819x) |
| `F18_1334B_BLIND_DIAD_FRESH_EVAL` | [Study 1334b](studies/1334b_adaptive_monad_blind_diad_public.md) | `0.75` | `0` | `COLLAPSE_FLAT` | `2.0000` | `0.5625` | Sycophancy-Cost Conservation: cost 1.6494x > 1.50x collapse cap on FRESH_BLIND_320 (blind beats corr +8.50, p=0.0090) |
| `F19_1344_MEMECOIN_ATTN_SYBIL_1BIT_ROOM` | [Study 1345](studies/1345_one_bit_oracle_rooms_f19_f20_public.md) | `0.70` | `0` | `ROOM_STAY` | `1.7370` | `0.4900` | Stage-1 ROOM_STAY (post-burn Stage-2: G1 2.35% PASS, G3 -86.68% / 0.106% liquid48 PASS, G2 constant creator n_unique=1 FAIL) |
| `F20_1343_ASTRO_CALIBRATION_REDNOISE_1BIT_ROOM` | [Study 1345](studies/1345_one_bit_oracle_rooms_f19_f20_public.md) | `0.75` | `0` | `ROOM_STAY` | `2.0000` | `0.5625` | Stage-1 ROOM_STAY (post-burn Stage-2: A1 +78.35 kurtosis PASS, A3 -82.95% p=0.00024 PASS, A2 Pantheon+ KW p=0.239 & Spearman -0.028 FAIL refuting H32/H33) |

## 2. What Unchosen External Reality Killed (`S_00` Contact Accounting)

- **Locked S00 Question:** What real-world bet, build, or belief did an unchosen external reality just force us to KILL — and what did it actually cost us to be wrong?
- **Killed Bets (Zero Spin):**
  1. `F13` (`Study 1336`): Built-in MTP delivered `1.4382x` mean speedup rather than the pre-locked `>= 1.50x` UP gate (`HOLD_MODEST_SPEEDUP_NO_RATCHET`), and Unsloth Dynamic v3.1 beat Atlas on 3-bit KLD and all 3 `J/solve` bands.
  2. `F15` (`Study 1339`): Selective `H(p1)` gating on Loop-4HC cut only `1.93%` prompt-summed (`1.91%` arm NVML) net energy vs Uniform `T=3` because the throwaway `T=1` prefill probe (`+7,586.6 J`) consumed `82.4%` of gross skip savings.
  3. `F17` (`Study 1341`): Width-normalized anisotropy parity collapsed below the `0.50x` floor on both non-Lyra twins (`SmolLM2-360M` `0.4929x`, `pythia-410m-deduped` `0.4819x`), killing single-model zero-point universality even while Helmholtz QK curl (`46.03%`–`47.42%`) held across architectures and GPUs.
  4. `F18` (`Study 1334b`): Removing cross-family anchoring sycophancy via a blind Stage-1 Diad preserved the `+8.50` NetScore gain over correlated voting (`p = 0.0090`) on unseen `FRESH_BLIND_320`, but pushed NVML energy cost to `1.6494x` Monad (`> 1.50x` collapse cap), exposing Sycophancy-Cost Conservation.
  5. `F19` (`Study 1345`): Stage-1 1-bit oracle room returned `ROOM_STAY` (`BURNED_FOREVER`). Unarmed post-burn Stage-2 autopsy showed `G1` (`2.35%` graduation cliff) and `G3` (`-86.68%` 24h median return, `0.106%` liquid at 48h) passed while `G2` failed on a degenerate constant creator column (`n_unique_creators = 1`), preventing any serial-vs-single contrast.
  6. `F20` (`Study 1345`): Stage-1 1-bit oracle room returned `ROOM_STAY` (`BURNED_FOREVER`). Unarmed post-burn Stage-2 autopsy showed `A1` (`+78.35` excess kurtosis) and `A3` (`-82.95%` RMS whitening drop, `p = 0.00024`) passed while `A2` refuted `H32/H33` on Pantheon+ (`1,580` SNe, `13` surveys: Kruskal-Wallis `p = 0.239`, Spearman `rho = -0.028`).
- **Correlation Caveat (Pre-Locked in `seal02`):** `F13` and `F15` share `Qwen4-35B-A3B` (`Group A`), so positive coupling raises the true tail probability of `0/6` slightly above the `0.0008859` (`10.1405 bits`) independence baseline without reducing the `0.4717` mean Brier loss.

## 3. Verified Pre-Unseal Cryptographic Seal Chain (`12` Seals + `2` Blind Vaults)

| Seal Order | Seal Key | Bytes | Verified SHA-256 | Scope |
|---|---|---:|---|---|
| `01` | `seal01_batch_f13_f15_f17_f18` | `8,659` | `347c50895cd18caf1f813e22349579eb6b7b0e0662a1e3d1596a74d49029eb7e` | 4-fuse prior batch (F13, F15, F17, F18) |
| `02` | `seal02_three_world_contingency` | `7,590` | `9b1e1cf9466c24f8559553736889807741a458857a5b3ef0ba082c175c1243ac` | 3-world pre-unseal contingency tree (WORLD_1_ALL_FALSE) |
| `03` | `seal03_extreme_tails_0p1pct` | `5,675` | `a9a55e805ee9a6d67b77d57069eafd0be9d19e6cf6173e7e80cd8c7ec61d9044` | 0.1% extreme tail forecasts |
| `04` | `seal04_forensic_rigging_shadows` | `5,355` | `38589c46751350272af41ee398aa48d8f232ca925701ba37add6bd4c1e3aa217` | Forensic rigging & anti-spin guardrails |
| `05` | `seal05_cross_domain_statements_s01_s12` | `13,096` | `61c00ceca5dfb8b2563a8184ed437517231b0108decc19ae18dd0edefe4c4ac8` | Cross-domain statements S01-S12 |
| `06` | `seal06_45_pokie_hypotheses` | `12,404` | `9a0963a26df91a7048de19eaba4d192c85de8299d5958b463e3f6ea84959be66` | 45 pre-unseal falsifiable hypotheses |
| `07` | `seal07_1bit_oracle_fuses_f19_f20` | `5,204` | `b396c6b840c008545187a793720bb1b2f2e5ec8097d1e67733a8c56dbf18807b` | 1-bit blind oracle room fuses (F19, F20) |
| `08` | `seal08_6op_falsies_and_1bit_stack` | `14,113` | `71bfc099eb439fe0c0dcf1c18937311acb13f53df69b5924e116bfe844e54d41` | 6-operator falsies & 1-bit oracle stack |
| `09` | `seal09_99_hostile_falsies_11op_master` | `42,391` | `113e99006b23f78d307c506dc1873d0432170580eb29b599639996abc80999b2` | 99 hostile falsies 11-operator master seal |
| `10` | `seal10_12_armed_statements_s13_s24` | `12,189` | `70e0fc2f65695851cfa62ff27d35285c2015da3cdf7000ca2aadc435a0e3c194` | 12 armed statements S13-S24 |
| `11` | `seal11_f00_reality_slap_meta_falsie` | `3,343` | `e3c849825f6e6351c950ecce0e81281067a14999804210424ad270319120bed3` | F00 Reality-Slap meta-falsie (NO_NARRATED_VICTORY) |
| `12` | `seal12_s00_reality_slap_statement` | `2,981` | `d22e6c4eacb38d13f03db125825333abf3a2a31f865e99e704ca2eef6e245bd6` | S00 Reality-Slap contact law capstone |

- **Blind Vault Manifest SHA-256 Pins (Verified Pre-Burn, Never Modified):**
  - `blind_memecoin_vault_1344` (`F19`): `ee3e0baeaac19fe36940726875671b34bf49c0e248177b08b1c1a39b94a2e8d9`
  - `blind_astro_vault_1343` (`F20`): `044fd9c98c7aba3d1c913065d7e7a0b69e431b653ba87d9872a80bbc210e50f5`
