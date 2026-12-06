# Study 1345 Stage-1 Report: Sealed 1-Bit Oracle Rooms (Fuses F19 and F20)

- **Seal ID:** `SEALED_1BIT_ORACLE_FUSES_F19_F20_20261205` (`sha256: b396c6b840c008545187a793720bb1b2f2e5ec8097d1e67733a8c56dbf18807b`)
- **Pre-Execution Lock (UTC):** `2026-12-06T01:14:23Z` (`4/4` sealed Python files verified unchanged post-run)
- **Stage-1 Execution (UTC):** `2026-12-06T01:14:26Z` (`certifies_zero_unknowns = false`, `epistemic_prior = ASSUME_FALSE`)
- **Output Channel Capacity:** `1.0 bit` per fuse (Stage-1 contains strictly binary verdicts; full diagnostics remain locked in `STAGE2_BURNED_AUTOPSY_LOCKED.json` at mode `0444`)

## 1. Stage-1 Binary Verdicts

| Fuse ID | Upstream Integrity | Synthetic Canaries | SQLite CAS State | Stage-1 Verdict |
|---|---|---|---|---|
| `F19_1344_MEMECOIN_ATTN_SYBIL_1BIT_ROOM` | `SHA256SUMS` verified | `3/3 PASS` | `BURNED_FOREVER` | **`ROOM_STAY`** |
| `F20_1343_ASTRO_CALIBRATION_REDNOISE_1BIT_ROOM` | `SHA256SUMS` verified | `3/3 PASS` | `BURNED_FOREVER` | **`ROOM_STAY`** |

## 2. Protocol Invariants Verified

1. **Upstream vault integrity (Patch 4):** Verified both `SHA256SUMS.txt` manifest digests (`ee3e0baeaac19fe36940726875671b34bf49c0e248177b08b1c1a39b94a2e8d9` for F19, `044fd9c98c7aba3d1c913065d7e7a0b69e431b653ba87d9872a80bbc210e50f5` for F20) and every member file digest prior to evaluation. Both vaults remain read-only and unmodified.
2. **Synthetic-only pre-flight canaries (Patch 2):** Executed all three synthetic in-memory canaries (`not_pass_synthetic_lie`, `pass_synthetic_truth`, `schema_parse_ok`) on the exact gate functions for both fuses before reading any real vault byte (`3/3 PASS` each).
3. **Unconditional execution and 1-shot SQLite CAS burn (Patches 1 and 2):** Committed `ARMED -> BURNED_FOREVER` inside a `BEGIN IMMEDIATE` transaction in `burn_ledger_f19_f20.sqlite` (`sha256: 471ee14a526cd9a2e41c408ae61775e92745faf5e3c9a824de5537f180f290cf`) strictly prior to reading real vault bytes, then evaluated all three sub-gates per fuse unconditionally with zero short-circuiting.
4. **Two-stage containment (Patch 3):** `STAGE1_1BIT_VERDICTS_ONLY.json` passed programmatic containment verification (zero diagnostic numbers, p-values, counts, sub-gate booleans, or timings). `STAGE2_BURNED_AUTOPSY_LOCKED.json` was written once and locked read-only (`chmod 0444`) for post-Stage-1 scoring review only.
5. **Code verification:** Fresh-subprocess pragma-free zero-mock coverage (`test_and_coverage_1345.json`) verified `99.48%` combined coverage (`oracle_cas_1345.py`: `100.00%`, `oracle_gates_1345.py`: `99.20%`, `run_oracle_1345.py`: `100.00%`, `0` AST mocks, `ZERO_PRAGMA_OK`), using temporary synthetic vaults exclusively during testing.

---

## 3. UNARMED_POST_BURN_STAGE2 Diagnostic Summary (Post-Scoring Autopsy Only)

- **Containment Notice (`UNARMED_POST_BURN_STAGE2`):** Both `F19` and `F20` settled strictly as **`ROOM_STAY`** in Stage-1 (`STAGE1_1BIT_VERDICTS_ONLY.json`, `1.0 bit` channel capacity) after committing `ARMED -> BURNED_FOREVER` in the SQLite CAS ledger prior to reading real vault bytes. The diagnostics below were unsealed strictly after Stage-1 scoring for transparent post-mortem accounting and cannot re-arm, revise, or soften the `0/2` Stage-1 verdicts.

### 3.1 Fuse F19 (`F19_1344_MEMECOIN_ATTN_SYBIL_1BIT_ROOM`) — Stage-1 `ROOM_STAY`

| Sub-Gate | Pre-Registered Requirement | Unarmed Post-Burn Measured Result | Sub-Gate Status |
|---|---|---|---|
| `G1_ATTN_CLIFF` | Graduation rate `< 5.0%` (`n >= 100` creates) | **`2.35%`** (`429 / 18,223` creates graduated; `496` unique graduated mints) | `PASS` |
| `G2_SYBIL_REPEAT_CREATOR` | Serial (`>= 3`) minus single (`== 1`) adverse delta `>= +5.0 pp` & `p <= 0.01` | **Constant creator column (`n_unique_creators = 1`)** across `46,139` rows (`41,470` serial mints, `0` single-creator mints; undefined contrast, Fisher `p = 1.0`) | **`FAIL` (causes `ROOM_STAY`)** |
| `G3_POSTGRAD_HALF_LIFE` | Median 24h return `< 0%` AND `< 50%` liquid at 48h (or `>= 30%` rug) | Median 24h price change **`-86.68%`** (`n = 4,637`); still liquid at 48h **`0.106%`** (`n = 5,669`); rug flag `3.19%` | `PASS` |

### 3.2 Fuse F20 (`F20_1343_ASTRO_CALIBRATION_REDNOISE_1BIT_ROOM`) — Stage-1 `ROOM_STAY`

| Sub-Gate | Pre-Registered Requirement | Unarmed Post-Burn Measured Result | Sub-Gate Status |
|---|---|---|---|
| `A1_HEAVY_TAIL_NON_GAUSSIAN` | Excess kurtosis `>= 1.5` AND `|r| > 3` fraction `>= 2.0%` | Excess kurtosis **`+78.35`** (`12,598` pooled residuals across `47` files; `18.03%` with `|r| > 3`) | `PASS` |
| `A2_CROSS_SURVEY_SYSTEMATIC` | Pantheon+ survey Kruskal-Wallis `p <= 0.001` AND Spearman `rho >= +0.20` (`p <= 0.001`) | Pantheon+ (`n = 1,580` SNe across `13` eligible surveys): Kruskal-Wallis `H = 15.0443`, **`p = 0.239`** (`0.2390`); Spearman `z` vs uncertainty **`rho = -0.028`** (`p = 0.2675`), refuting `H32/H33` | **`FAIL` (causes `ROOM_STAY`)** |
| `A3_WHITENING_RED_NOISE_DROP` | Median relative RMS drop `>= 10.0%` AND Wilcoxon two-sided `p <= 0.01` | Median relative RMS reduction **`-82.95%`** across `13` paired pulsars (Wilcoxon `W = 0.0`, **`p = 0.00024`**) | `PASS` |
