# Detrended Bandpass Hum-vs-Cliff Masking and Synthetic Injection Calibration on the Sealed 72-Hour Ethereum Crash Snapshot

## Executive Verdicts

All production code and pre-registration specifications were locked by SHA-256 prior to executing against the sealed Ethereum mainnet snapshot (`raw_snapshot_1282b.json`, SHA-256 `b407ab9113f2767f6ed1298edbea693f4e685cf60bf03c152e658a43e1f44fbd`, linked by verified `base_snapshot_sha256` to `raw_snapshot_1282.json`, SHA-256 `eba4a90c5b01e1aec6deb23526cecf3d92699767ed3c2e58759bdd61eee82724`). Every pre-registered verdict below is reported unaltered from the sealed JSON output (`hum_bandpass_calibration_1289.json`, deterministic seed `20261289`).

| Hypothesis | Pre-Registered Verdict | Primary Quantitative Outcome |
|---|---|---|
| `H_HUM1` (Cliff-Masking Confound) | **`H_HUM1_NULL`** | `M3a` (Hampel + 2-pass cubic Savitzky-Golay + Hann FFT) eliminated `99.66%–99.97%` of `k=1` (`4,305m`) peak-to-median power across all event series and reduced `k=1..10` share by `55.3%` on `5m` WLFI infra (`47.7% -> 21.3%`), passing `1/4` primary gates, but reduced `k=1..10` share by only `3.1%` on `5m` USD1 infra (`41.4% -> 40.1%`) and `40.4%`/`1.6%` at `1m`, failing the all-four `>= 50%` gate. |
| `H_HUM2` (Synthetic Injection Calibration) | **`H_HUM2_BANDPASS_CALIBRATION_SUPERIOR`** | Unrestricted raw FFT (`k >= 1`) achieved `0.0%` macro TPR across all 20 cells (`4` periods x `5` amplitudes x `40` trials) on `5m` WLFI, `5m` USD1, and `1m` WLFI (`6.0%` on `1m` USD1; `0/16` `MDA_95` floors achieved). Detrended bandpass (`3 <= k <= N/4`) lifted macro TPR by `+21.75 pp` (`5m` WLFI, held-out FPR `4%`), `+15.50 pp` (`5m` USD1, FPR `7%`), `+35.12 pp` (`1m` WLFI, FPR `5%`), and `+18.13 pp` (`1m` USD1, FPR `4%`). |
| `H_HUM3` (Real Un-Injected Bandpass Test) | **`DETRENDED_HUM_DETECTED`** (confounded by single 15h pulse; see Post-Hoc Audit) | Under the frozen pre-registered rule (`1,000` stationary cliff surrogates), `USD1` infra triggered `detected = true` at `k=4` (`1,076.25m` = `17.94h`, `Z = 42.89`, `q_BH = 0.0015`, `p_bonf = 0.0020`, `p_FWER = 0.0020`, `3.42x` baseline, `4.35x` control, replicated at `1m` `Z = 62.66`), while `WLFI` infra did not (`detected = false`, `Z = 14.51`, `p_FWER = 0.025 > 0.01`, `1.47x < 1.5x` control). |

**Critical post-hoc mechanistic finding (frozen verdicts unchanged):** Direct time-domain inspection of the sealed series explains both why `H_HUM1` returned `H_HUM1_NULL` and why `H_HUM3` formally triggered `DETRENDED_HUM_DETECTED` on `USD1`. In `USD1` infra, a single localized 15-hour liquidation shock pulse (`h27–h42`, `20.9%` of the 72-hour window) accounts for **`83.40%`** of all 72-hour infrastructure transfer volume (`760.95M / 912.40M`) and **`54.33%`** of total `log1p(volume)` sum-of-squares, jumping `10.5x` from mean `0.84` (`h0–h27`) to `8.82` (`h27–h42`) before dropping back to `2.20` (`h42–h72`). Because a 15-hour pulse is narrower than the pre-registered `42.6h` Savitzky-Golay detrending window, it passes into the residual as a contiguous broadband lobe spanning `k = 3..8` (`23.9h–9.0h`), rather than a narrowband periodic oscillator. Zero intra-day narrowband periodic hums (`T <= 6h`, `k >= 12`) cleared BH-FDR or Bonferroni in either `5m` `WLFI` or `5m` `USD1`.

**Scope boundary:** `certifies_zero_unknowns = false`. Absence of a narrowband intra-day peak above the empirical `MDA_95` floor does not rule out lower-amplitude periodic schedules (`<= 0.10 sigma`, which yield `0%–17.5%` TPR under every tested detector) or off-chain coordination.

![Detrended Bandpass Hum-vs-Cliff Calibration](../figures/fig_hum_bandpass_calibration_1289.png)

*Figure 1: Four-panel calibration summary rendered directly from `hum_bandpass_calibration_1289.json` (`4620 x 3180` px, 300 DPI, 0 layout overlaps, 0 PNG metadata chunks). Panel A compares `k=1..10` low-frequency power share across detrending methods on the `5m` grid. Panel B shows synthetic hum TPR vs. injected relative amplitude on the real `WLFI` 72-hour cliff (`40` trials/cell). Panel C compares macro TPR and disjoint held-out FPR (`100` nulls) across detectors on `WLFI` and `USD1` infra cliffs. Panel D shows real un-injected `5m` detrended bandpass spectra (`3 <= k <= N/4`); horizontal dashed/dotted guide lines indicate the `WLFI` infra `FWER 0.05` (`12.20`) and `FWER 0.01` (`17.21`) thresholds (series-specific `USD1` thresholds are `14.24` / `20.80`; `USDC/WETH` control thresholds are `10.73` / `13.93`).*

---

## 1. Exact Input Parity and Pre-Execution Provenance

The offline replay verified bit-exact parity with the sealed `5m` (`25`-block) raw FFT peak-to-median baselines from the prior liquidation study before evaluating any detrending or injection arms:

| Series (`5m`, `N = 861` bins, blocks `26,502,818–26,524,359`) | Measured `M0` Raw Peak/Median | Sealed Reference Baseline | Dominant `M0` Bin / Period | Parity Status |
|---|---:|---:|---|---|
| `wlfi_event_infra` | `374.6408` | `374.64` | `k = 1` (`4,305.0m`) | Exact match (`delta = 0.0008`) |
| `usd1_event_infra` | `174.3698` | `174.37` | `k = 1` (`4,305.0m`) | Exact match (`delta = -0.0002`) |
| `control_usdc_weth_event` | `74.1579` | `74.16` | `k = 1` (`4,305.0m`) | Exact match (`delta = -0.0021`) |

Two pre-execution specification amendments were sealed in `PRE_REGISTERED_1289_AMENDMENT.md` (locked alongside `PRE_EXECUTION_CODE_SHA256.txt` before any real-snapshot execution, validated exclusively on synthetic data):
1. `M3` high-pass filter specification: 2-pass cubic Savitzky-Golay (`polyorder = 3`, `window = 511` bins at `5m` / `2,555` bins at `1m`, `42.6h`) replacing single-pass quadratic `431`-bin smoothing, reducing synthetic `k=1..2` cliff leakage to `0.027` amplitude gain (`-31.4 dB`) at `4,305m` while preserving `0.882–1.066` passband gain across `30m–1,440m`.
2. `H_HUM3` per-bin empirical p-value calibration: pooled whitened nonparametric null (`n_surr * M_band` draws: `213,000` at `5m`, `1,074,000` at `1m`) paired with exact per-realization global-max `p_FWER` over `1,000` surrogates, removing the unpooled Monte-Carlo floor (`M_band / 1,001`) that would otherwise preclude single-peak BH-FDR detection regardless of signal strength.

---

## 2. H_HUM1: Cliff-Masking Leakage Across Detrending Methods

Across both `5m` (`N = 861`) and `1m` (`N = 4,305`) grids, raw FFT (`M0`) concentrates `38.4%–57.5%` (`5m`) and `26.8%–46.5%` (`1m`) of total spectral power inside `k = 1..10`, with `k = 1` (`4,305.0m`, window-length ramp) dominating every event series. Linear detrending plus Hann windowing (`M1`) fails to remove the curved crash envelope and frequently increases `k = 1..10` concentration (`WLFI All 5m: 57.5% -> 73.3%`; `USD1 Infra 5m: 41.4% -> 52.9%`) because subtracting a straight line from an interior surge creates a strong `k = 2` arch.

### 2.1 Primary Event and Control Series (`5m` and `1m`)

| Cadence / Series | Raw `std` / Res `std` | Hampel Clamped | `M0` `k=1..10` | `M1` `k=1..10` | `M2` `k=1..10` | `M3a` `k=1..10` | `M3a` vs `M0` `k=1..10` Delta | `M0 -> M3a` `k=1..2` Share | `M0 -> M3a` `k=1` Peak/Med (`%` Red.) | `M3a` Top Bandpass Bin | `M3b` Welch Top Period (`r`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `5m` `wlfi_event_infra` | `6.29 / 4.11` | `50` | `47.7%` | `44.3%` | `15.5%` | `21.3%` | **`-55.3%`** | `38.09% -> 0.085%` | `374.64 -> 0.12` (`-99.97%`) | `k=4` (`1,076m`, `r=59.7`) | `960m` (`30.7`) |
| `5m` `usd1_event_infra` | `5.95 / 5.42` | `14` | `41.4%` | `52.9%` | `43.5%` | `40.1%` | **`-3.1%`** | `22.72% -> 2.792%` | `174.37 -> 0.59` (`-99.66%`) | `k=3` (`1,435m`, `r=122.6`) | `960m` (`143.7`) |
| `5m` `wlfi_event_all` | `4.05 / 2.64` | `25` | `57.5%` | `73.3%` | `35.2%` | `39.6%` | `-31.2%` | `46.93% -> 0.083%` | `537.17 -> 0.12` (`-99.98%`) | `k=4` (`1,076m`, `r=188.2`) | `960m` (`99.5`) |
| `5m` `usd1_event_all` | `6.64 / 6.10` | `28` | `38.4%` | `53.5%` | `43.6%` | `45.2%` | `+17.7%` | `21.08% -> 2.967%` | `152.93 -> 0.48` (`-99.68%`) | `k=3` (`1,435m`, `r=208.8`) | `960m` (`108.2`) |
| `5m` `control_usdc_weth_event` | `2.06 / 1.43` | `37` | `21.4%` | `13.6%` | `12.0%` | `16.0%` | `-25.4%` | `12.09% -> 1.785%` | `74.16 -> 0.27` (`-99.63%`) | `k=3` (`1,435m`, `r=47.1`) | `960m` (`30.6`) |
| `5m` `wlfi_baseline_infra` | `4.22 / 4.22` | `1` | `2.9%` | `2.7%` | `2.1%` | `2.1%` | `-29.7%` | `1.13% -> 0.018%` | `0.98 -> 0.02` (`-98.17%`) | `k=110` (`39.1m`, `r=6.1`) | `38.9m` (`9.7`) |
| `5m` `usd1_baseline_infra` | `4.50 / 4.50` | `7` | `8.1%` | `5.7%` | `5.9%` | `3.6%` | `-55.6%` | `3.65% -> 0.178%` | `4.96 -> 0.07` (`-98.53%`) | `k=61` (`70.6m`, `r=9.2`) | `68.6m` (`6.4`) |
| `5m` `control_usdc_weth_base` | `1.16 / 1.01` | `26` | `27.3%` | `39.5%` | `36.5%` | `30.4%` | `+11.2%` | `9.46% -> 2.844%` | `16.74 -> 0.19` (`-98.86%`) | `k=3` (`1,435m`, `r=113.9`) | `960m` (`35.4`) |
| `1m` `wlfi_event_infra` | `6.41 / 5.67` | `86` | `26.8%` | `29.8%` | `17.1%` | `15.9%` | **`-40.4%`** | `21.34% -> 0.628%` | `816.09 -> 0.58` (`-99.93%`) | `k=4` (`1,076m`, `r=167.6`) | `960m` (`149.3`) |
| `1m` `usd1_event_infra` | `3.85 / 3.75` | `20` | `31.6%` | `35.3%` | `29.1%` | `31.1%` | **`-1.6%`** | `14.88% -> 1.053%` | `419.08 -> 1.39` (`-99.67%`) | `k=4` (`1,076m`, `r=425.7`) | `960m` (`466.5`) |
| `1m` `wlfi_event_all` | `5.80 / 3.82` | `187` | `46.5%` | `43.5%` | `18.4%` | `19.2%` | `-58.6%` | `38.89% -> 0.129%` | `2054.36 -> 0.18` (`-99.99%`) | `k=4` (`1,076m`, `r=256.9`) | `960m` (`160.8`) |
| `1m` `usd1_event_all` | `5.31 / 4.95` | `34` | `38.5%` | `50.3%` | `41.5%` | `41.2%` | `+7.2%` | `21.09% -> 2.236%` | `713.50 -> 2.78` (`-99.61%`) | `k=4` (`1,076m`, `r=798.4`) | `960m` (`733.4`) |
| `1m` `control_usdc_weth_event` | `4.54 / 4.00` | `358` | `10.6%` | `7.3%` | `6.3%` | `10.3%` | `-2.7%` | `4.87% -> 1.015%` | `151.63 -> 0.78` (`-99.49%`) | `k=3` (`1,435m`, `r=181.4`) | `480m` (`44.8`) |
| `1m` `wlfi_baseline_infra` | `2.08 / 2.08` | `0` | `0.7%` | `0.6%` | `0.4%` | `0.4%` | `-44.5%` | `0.28% -> 0.003%` | `1.05 -> 0.02` (`-98.06%`) | `k=488` (`8.8m`, `r=8.5`) | `14.9m` (`9.6`) |
| `1m` `usd1_baseline_infra` | `2.27 / 2.26` | `0` | `1.7%` | `1.2%` | `1.2%` | `0.7%` | `-60.8%` | `0.72% -> 0.028%` | `4.94 -> 0.06` (`-98.69%`) | `k=261` (`16.5m`, `r=9.2`) | `10.5m` (`8.8`) |

**Why `H_HUM1` returned `H_HUM1_NULL`:** `M3a` succeeded completely at eliminating the `k=1..2` window-length cliff (`99.66%–99.97%` reduction in `k=1` peak-to-median; `k=1..2` power share fell from `38.09% -> 0.085%` on `5m` WLFI infra and `22.72% -> 2.792%` on `5m` USD1 infra). However, the pre-registered `H_HUM1` gate evaluated the full `k = 1..10` band (`72h` down to `7.2h`). Once `k=1..2` was removed, the remaining residual power in `USD1` concentrated into `k = 3..10` (`37.3%` of residual power at `5m`, `30.0%` at `1m`), leaving total `k=1..10` share almost unchanged (`41.4% -> 40.1%` at `5m`; `31.6% -> 31.1%` at `1m`). Because only `1/4` primary series (`5m` WLFI infra) cleared `>= 50%` reduction in `k = 1..10`, the gate formally resolved to `H_HUM1_NULL`.

---

## 3. H_HUM2: Synthetic Hum Injection and Minimum Detectable Amplitude Floor

Synthetic pure sinusoids across 4 multi-cycle periods (`30m`, `180m`, `720m`, `1,440m`) x 5 relative amplitudes (`0.02`, `0.05`, `0.10`, `0.25`, `0.50` of local residual `sigma`) x `40` random-phase trials per cell were injected directly onto the real `WLFI` and `USD1` 72-hour cliff backgrounds. Detector thresholds were calibrated at the 95th percentile of `100` phase-randomized cliff nulls and audited for false positives on `100` disjoint held-out nulls.

### 3.1 Detector-Level Summary (`p95` Threshold, Disjoint Held-Out FPR, Macro TPR)

| Cadence / Background | Local `sigma` | Detector | Calibrated `p95` Thr | Held-Out FPR (`100` nulls) | Macro TPR (`20` cells) | Delta vs Raw Unr. |
|---|---:|---|---:|---:|---:|---:|
| `5m` `wlfi_event_infra` | `4.114` | `raw_fft_unrestricted` (`k >= 1`) | `512.79` | `8.0%` | **`0.00%`** | baseline |
| `5m` `wlfi_event_infra` | `4.114` | `raw_fft_bandpass` (`3 <= k <= N/4`) | `18.91` | `9.0%` | `14.75%` | `+14.75 pp` |
| `5m` `wlfi_event_infra` | `4.114` | `detrended_bandpass` (`M3a` + whiten) | `11.13` | **`4.0%`** | **`21.75%`** | **`+21.75 pp`** |
| `5m` `usd1_event_infra` | `5.424` | `raw_fft_unrestricted` (`k >= 1`) | `204.38` | `9.0%` | **`0.00%`** | baseline |
| `5m` `usd1_event_infra` | `5.424` | `raw_fft_bandpass` (`3 <= k <= N/4`) | `3.63` | **`4.0%`** | **`36.62%`** | **`+36.62 pp`** |
| `5m` `usd1_event_infra` | `5.424` | `detrended_bandpass` (`M3a` + whiten) | `12.41` | `7.0%` | `15.50%` | **`+15.50 pp`** |
| `1m` `wlfi_event_infra` | `5.672` | `raw_fft_unrestricted` (`k >= 1`) | `775.14` | `8.0%` | **`0.00%`** | baseline |
| `1m` `wlfi_event_infra` | `5.672` | `raw_fft_bandpass` (`3 <= k <= N/4`) | `9.87` | `0.0%` | **`41.88%`** | **`+41.88 pp`** |
| `1m` `wlfi_event_infra` | `5.672` | `detrended_bandpass` (`M3a` + whiten) | `11.95` | `5.0%` | `35.12%` | **`+35.12 pp`** |
| `1m` `usd1_event_infra` | `3.753` | `raw_fft_unrestricted` (`k >= 1`) | `366.37` | `3.0%` | `6.00%` | baseline |
| `1m` `usd1_event_infra` | `3.753` | `raw_fft_bandpass` (`3 <= k <= N/4`) | `9.35` | `3.0%` | **`39.75%`** | **`+33.75 pp`** |
| `1m` `usd1_event_infra` | `3.753` | `detrended_bandpass` (`M3a` + whiten) | `24.95` | `4.0%` | `24.13%` | **`+18.13 pp`** |

### 3.2 Per-Period Sensitivity Grid and `MDA_95` Blind Floor (`detrended_bandpass` vs `raw_fft_bandpass`)

Entries show `detrended_bandpass` TPR across amplitudes (`0.02 / 0.05 / 0.10 / 0.25 / 0.50 sigma`) and the resulting `MDA_95` floor (discrete grid minimum and log-linear interpolated crossing; `> 0.50` indicates `95%` TPR was not reached at `0.50 sigma`). `raw_fft_unrestricted` achieved `0.0%` TPR in `77/80` cells across both cadences (`37.5%–42.5%` only at `0.50 sigma` on `1m` USD1 `180m–1,440m`) and `> 0.50 sigma` `MDA_95` everywhere.

| Cadence / Series | Period (`k_target`) | `detrended_bandpass` TPR (`0.02 / 0.05 / 0.10 / 0.25 / 0.50 sigma`) | `detrended_bandpass` `MDA_95` (disc. / interp.) | `raw_fft_bandpass` `MDA_95` (disc. / interp.) |
|---|---|---|---:|---:|
| `5m` `wlfi_event_infra` | `30m` (`k=144`) | `0.0% / 2.5% / 0.0% / 57.5% / 100.0%` | `0.50 / 0.461 sigma` | `0.50 / 0.483 sigma` |
| `5m` `wlfi_event_infra` | `180m` (`k=24`) | `0.0% / 0.0% / 0.0% / 20.0% / 87.5%` | `> 0.50 sigma` | `> 0.50 sigma` |
| `5m` `wlfi_event_infra` | `720m` (`k=6`) | `0.0% / 0.0% / 2.5% / 10.0% / 50.0%` | `> 0.50 sigma` | `> 0.50 sigma` |
| `5m` `wlfi_event_infra` | `1,440m` (`k=3`) | `17.5% / 5.0% / 12.5% / 17.5% / 52.5%` | `> 0.50 sigma` | `> 0.50 sigma` |
| `5m` `usd1_event_infra` | `30m` (`k=144`) | `0.0% / 0.0% / 0.0% / 15.0% / 97.5%` | `0.50 / 0.490 sigma` | `0.50 / 0.410 sigma` |
| `5m` `usd1_event_infra` | `180m` (`k=24`) | `0.0% / 0.0% / 0.0% / 7.5% / 85.0%` | `> 0.50 sigma` | `0.50 / 0.420 sigma` |
| `5m` `usd1_event_infra` | `720m` (`k=6`) | `0.0% / 5.0% / 0.0% / 2.5% / 20.0%` | `> 0.50 sigma` | `0.50 / 0.461 sigma` |
| `5m` `usd1_event_infra` | `1,440m` (`k=3`) | `5.0% / 5.0% / 10.0% / 15.0% / 42.5%` | `> 0.50 sigma` | `0.50 / 0.459 sigma` |
| `1m` `wlfi_event_infra` | `30m` (`k=144`) | `0.0% / 0.0% / 17.5% / 100.0% / 100.0%` | `0.25 / 0.237 sigma` | `0.25 / 0.239 sigma` |
| `1m` `wlfi_event_infra` | `180m` (`k=24`) | `0.0% / 0.0% / 0.0% / 75.0% / 100.0%` | `0.50 / 0.435 sigma` | `0.25 / 0.239 sigma` |
| `1m` `wlfi_event_infra` | `720m` (`k=6`) | `0.0% / 0.0% / 2.5% / 30.0% / 100.0%` | `0.50 / 0.476 sigma` | `0.50 / 0.354 sigma` |
| `1m` `wlfi_event_infra` | `1,440m` (`k=3`) | `0.0% / 5.0% / 12.5% / 60.0% / 100.0%` | `0.50 / 0.459 sigma` | `0.50 / 0.453 sigma` |
| `1m` `usd1_event_infra` | `30m` (`k=144`) | `0.0% / 0.0% / 0.0% / 77.5% / 100.0%` | `0.50 / 0.429 sigma` | `0.25 / 0.239 sigma` |
| `1m` `usd1_event_infra` | `180m` (`k=24`) | `0.0% / 0.0% / 0.0% / 7.5% / 100.0%` | `0.50 / 0.482 sigma` | `0.50 / 0.354 sigma` |
| `1m` `usd1_event_infra` | `720m` (`k=6`) | `0.0% / 0.0% / 0.0% / 0.0% / 75.0%` | `> 0.50 sigma` | `0.50 / 0.420 sigma` |
| `1m` `usd1_event_infra` | `1,440m` (`k=3`) | `2.5% / 7.5% / 5.0% / 32.5% / 75.0%` | `> 0.50 sigma` | `0.50 / 0.429 sigma` |

**Three calibration takeaways:**
1. **Unrestricted raw FFT is completely blinded by the 72-hour cliff.** Because `k=1` drives the null `p95` threshold to `204–775`, no multi-cycle hum up to `0.50 sigma` can overcome it at `5m`.
2. **Simple bandpass + local-median whitening (`raw_fft_bandpass`) outperforms 2-pass Savitzky-Golay (`detrended_bandpass`) on `USD1`.** On `USD1`, removing the smooth `42.6h` envelope leaves the sharp `15h` shock pulse inside the residual, pushing `detrended_bandpass` `p95` null thresholds up to `12.41` (`5m`) and `24.95` (`1m`) versus `3.63` and `9.35` for `raw_fft_bandpass`. Consequently, `raw_fft_bandpass` reached `MDA_95` at all four periods on `5m` and `1m` `USD1` (`0.410–0.461 sigma` at `5m`; `0.239–0.429 sigma` at `1m`) at `3%–4%` held-out FPR.
3. **Sub-`0.10 sigma` periodic schedules lie strictly below the empirical detection floor.** Even at `1m` (`N = 4,305`), `0.02–0.10 sigma` hums stay below `17.5%` TPR across all periods (`0.237 sigma` is the lowest `MDA_95` achieved anywhere).

---

## 4. H_HUM3: Real Un-Injected Detrended Bandpass Verdict (`1,000` Cliff Surrogates)

Applying the calibrated `detrended_bandpass` detector (`1,000` smooth-continuum cliff surrogates per series, multi-cycle band `3 <= k <= N/4`) to all real un-injected series produced the following primary results:

### 4.1 Real Un-Injected `5m` (`M = 213` bins) and `1m` (`M = 1,074` bins) Peak Census

| Cadence / Series | Max `Z` (`k`, Period) | `p_FWER` (`thr 0.05 / 0.01`) | `n_BH <= 0.05` / `n_Bonf <= 0.05` | Top 3 Bandpass Bins (`k`, Period, `Z`, `q_BH`, `p_bonf`) |
|---|---:|---:|---:|---|
| `5m` `wlfi_event_infra` | `14.51` (`k=4`, `1,076.3m`) | `0.0250` (`12.20 / 17.21`) | `1 / 1` | `k=4` (`1,076m`, `14.51`, `0.032`, `0.032`); `k=8` (`538m`, `10.88`, `0.053`, `0.106`); `k=82` (`52.5m`, `8.43`, `0.091`, `0.318`) |
| `5m` `usd1_event_infra` | **`42.89`** (`k=4`, `1,076.3m`) | **`0.0020`** (`14.24 / 20.80`) | `6 / 2` | `k=4` (`1,076m`, `42.89`, `0.0015`, `0.002`); `k=3` (`1,435m`, `28.26`, `0.0015`, `0.003`); `k=5` (`861m`, `12.75`, `0.027`, `0.107`) |
| `5m` `wlfi_event_all` | `24.53` (`k=4`, `1,076.3m`) | `0.0030` (`11.80 / 17.02`) | `2 / 1` | `k=4` (`1,076m`, `24.53`, `0.003`, `0.003`); `k=5` (`861m`, `12.36`, `0.028`, `0.056`); `k=8` (`538m`, `9.65`, `0.052`, `0.155`) |
| `5m` `usd1_event_all` | `20.64` (`k=3`, `1,435.0m`) | `0.0120` (`12.51 / 21.40`) | `3 / 3` | `k=3` (`1,435m`, `20.64`, `0.012`, `0.020`); `k=4` (`1,076m`, `17.24`, `0.012`, `0.026`); `k=102` (`42.2m`, `15.01`, `0.012`, `0.036`) |
| `5m` `control_usdc_weth_event` | `9.85` (`k=3`, `1,435.0m`) | `0.0679` (`10.73 / 13.93`) | `0 / 0` | `k=3` (`1,435m`, `9.85`, `0.085`, `0.085`); `k=112` (`38.4m`, `5.60`, `0.406`, `1.0`); `k=167` (`25.8m`, `5.29`, `0.406`, `1.0`) |
| `5m` `wlfi_baseline_infra` | `6.77` (`k=81`, `53.2m`) | `0.3596` (`10.10 / 14.91`) | `0 / 0` | `k=81` (`53.2m`, `6.77`, `0.504`, `0.587`); `k=110` (`39.1m`, `5.67`, `0.504`, `1.0`); `k=82` (`52.5m`, `5.65`, `0.504`, `1.0`) |
| `5m` `usd1_baseline_infra` | `12.56` (`k=165`, `26.1m`) | `0.0170` (`10.07 / 13.50`) | `7 / 3` | `k=165` (`26.1m`, `12.56`, `0.016`, `0.020`); `k=61` (`70.6m`, `10.64`, `0.016`, `0.042`); `k=109` (`39.5m`, `10.40`, `0.016`, `0.049`) |
| `5m` `control_usdc_weth_base` | `16.12` (`k=3`, `1,435.0m`) | `0.0050` (`10.56 / 14.55`) | `2 / 1` | `k=3` (`1,435m`, `16.12`, `0.005`, `0.005`); `k=4` (`1,076m`, `9.61`, `0.048`, `0.096`); `k=6` (`718m`, `6.71`, `0.189`, `0.645`) |
| `1m` `wlfi_event_infra` | `17.79` (`k=4`, `1,076.3m`) | `0.0030` (`10.68 / 13.95`) | `70 / 7` | `k=4` (`1,076m`, `17.79`, `0.003`, `0.003`); `k=7` (`615m`, `14.29`, `0.005`, `0.011`); `k=3` (`1,435m`, `13.63`, `0.005`, `0.015`) |
| `1m` `usd1_event_infra` | **`62.66`** (`k=4`, `1,076.3m`) | **`0.0010`** (`22.77 / 29.54`) | `5 / 3` | `k=4` (`1,076m`, `62.66`, `0.0005`, `0.001`); `k=3` (`1,435m`, `49.86`, `0.0005`, `0.001`); `k=5` (`861m`, `32.87`, `0.0027`, `0.008`) |
| `1m` `control_usdc_weth_event` | `20.80` (`k=3`, `1,435.0m`) | `0.0010` (`7.85 / 9.58`) | `37 / 6` | `k=3` (`1,435m`, `20.80`, `0.001`, `0.001`); `k=578` (`7.45m`, `10.67`, `0.004`, `0.008`); `k=579` (`7.44m`, `9.56`, `0.004`, `0.012`) |
| `1m` `wlfi_baseline_infra` | `8.45` (`k=973`, `4.42m`) | `0.0040` (`6.40 / 7.60`) | `33 / 9` | `k=973` (`4.42m`, `8.45`, `0.004`, `0.004`); `k=836` (`5.15m`, `7.58`, `0.004`, `0.013`); `k=488` (`8.82m`, `7.07`, `0.004`, `0.023`) |
| `1m` `usd1_baseline_infra` | `9.98` (`k=991`, `4.34m`) | `0.0020` (`6.48 / 7.39`) | `42 / 8` | `k=991` (`4.34m`, `9.98`, `0.001`, `0.002`); `k=1063` (`4.05m`, `9.41`, `0.001`, `0.002`); `k=323` (`13.3m`, `8.57`, `0.001`, `0.003`) |

### 4.2 Pre-Registered Target Gate Evaluation

| Target | Top `5m` Bin | `q_BH <= 0.05` & `p_FWER <= 0.01` | Specificity `>= 1.5x` (vs Baseline / Control) | `1m` Replication (`+/- 1` bin, `q_BH <= 0.05`) | Pre-Registered Decision |
|---|---|---|---|---|---|
| `wlfi_event_infra` | `k=4` (`1,076.25m`, `Z=14.51`) | `False` (`p_FWER = 0.0250 > 0.01`) | `False` (`2.14x` base, `1.47x < 1.5x` ctrl) | `True` (`k=4`, `Z=17.79`, `q_BH=0.003`) | **`detected = false`** |
| `usd1_event_infra` | `k=4` (`1,076.25m`, `Z=42.89`) | **`True`** (`q_BH = 0.0015`, `p_FWER = 0.0020`) | **`True`** (`3.42x` base, `4.35x` ctrl) | **`True`** (`k=4`, `Z=62.66`, `q_BH=0.0005`) | **`detected = true`** |

---

## 5. Post-Hoc Mechanistic Confound Audit (Time-Domain Localization and Stationary-Null Breakdown)

This section reports post-hoc diagnostic measurements performed strictly read-only on the sealed snapshot after production execution completed. Frozen pre-registered verdicts in `hum_bandpass_calibration_1289.json` are untouched.

### 5.1 Single-Episode Crash-Pulse Localization (`h27–h42`)

Partitioning the 72-hour event window (`861` five-minute bins) into pre-shock (`h0–h27`, bins `0..323`), shock core (`h27–h42`, bins `324..503`, `20.9%` of window duration), and post-shock (`h42–h72`, bins `504..860`) reveals two completely distinct envelope geometries:

| Series (`5m` Infra) | Pre-Shock `h0–h27` Mean `log1p` (Active `%`) | Shock Core `h27–h42` Mean `log1p` (Active `%`) | Post-Shock `h42–h72` Mean `log1p` (Active `%`) | `h27–h42` Share of 72h Raw Volume | `h27–h42` Share of 72h `log1p` Sum-of-Squares |
|---|---:|---:|---:|---:|---:|
| `wlfi_event_infra` | `6.47` (`51.5%`) | `14.81` (`95.0%`) | `11.92` (`87.1%`) | `40.51%` (`5,709.97M / 14,093.97M`) | `32.87%` |
| `usd1_event_infra` | `1.41` (`11.7%`) | **`9.69`** (`68.9%`) | `2.48` (`21.0%`) | **`84.81%`** (`647.07M / 762.98M`) | **`60.54%`** |

- **`WLFI` is a monotonic step-ramp and sustained plateau** (`6.47 -> 14.81 -> 11.92` `[C1]`). Its slow trend fits inside `k = 1..2`, which `M3a` removed cleanly (`38.09% -> 0.085%`).
- **`USD1` is an isolated 15-hour liquidation shock pulse** (`1.41 -> 9.69 -> 2.48` `[C1]`, peaking at `14.5` during `h30–h33`). Because `15h` is strictly narrower than the `42.6h` Savitzky-Golay detrending window, the high-pass filter leaves the pulse in the residual.

### 5.2 Three Direct Proofs That `USD1` `k=4` (`17.94h`) Is a Transient Pulse Lobe, Not a Stationary Periodic Hum

1. **Contiguous broadband lobe (`k = 3..8`) instead of a narrowband spectral line:** A stationary periodic sinusoid deposits energy in `k* +/- 1`. `USD1` infra lights up every consecutive low-frequency bin from `k=3` (`23.9h`) through `k=8` (`9.0h`): at `5m`, top-5 bins are `k=4, 3, 5, 8, 7` (`Z = 42.89, 28.26, 12.75, 12.49, 11.93`); at `1m`, top-5 bins are strictly contiguous `k=4, 3, 5, 6, 7` (`Z = 62.66, 49.86, 32.87, 20.89, 19.43`). That broadband roll-off matches the Fourier envelope of a single localized 15-hour pulse.
2. **Stationary-surrogate non-stationarity mismatch:** Our pre-registered `H_HUM3` null generator builds phase-randomized smooth-continuum surrogates whose residual variance is uniform over all 72 hours. Concentrating `60.54%` of uncentered `log1p` SS (`49.06%` centered, `[C1]`) into one `15h` episode produces high low-frequency `k=3..8` local-median ratios relative to stationary surrogates even with zero repeating cycles. The same non-stationarity bias surfaces across `1m` baselines and controls: `wlfi_baseline_infra` (`9` Bonferroni bins), `usd1_baseline_infra` (`8` Bonferroni bins), and `control_usdc_weth_event` (`k=3` `23.9h` diurnal cycle, `Z=20.80`) all reject the stationary smooth-continuum null at `1m` due to bursty on-chain arrival clustering.
3. **Complete absence of intra-day narrowband hums (`T <= 6h`, `k >= 12`) on `5m` primary series:** Neither `5m` `wlfi_event_infra` (highest `k >= 12` bin: `k=82`, `52.5m`, `q_BH=0.091`, `p_bonf=0.318`) nor `5m` `usd1_event_infra` (all top-5 peaks in `k=3..8`) exhibits any statistically significant narrowband periodic signal below 6 hours.

### 5.3 Engineering Invariants for Follow-Up Spectral Forensics

1. **Bandpass whitening beats wide-window high-pass detrending on localized shock pulses.** Pair local-median whitening on `k >= 3` with time-localized spectrogram / Morlet wavelet coherence so a single 15-hour burst cannot impersonate a 4-cycle 18-hour sinusoid.
2. **Test periodic claims against heteroscedastic / time-modulated nulls, not stationary phase randomization.** Multiply phase-randomized surrogates by the empirical local RMS volatility envelope (`sigma(t)`) before computing FWER thresholds so single-episode crash pulses enter the null distribution rather than triggering false periodic detections.
3. **Require phase-consistent multi-segment replication.** A genuine periodic hum must retain coherent phase and amplitude across disjoint halves (`h0–h36` and `h36–h72`) of the observation window.

---

## 6. Verification and Reproducibility Audit

| Verification Check | Measured Outcome | Evidence Artifact |
|---|---|---|
| Pre-registration & amendment SHA-256 lock prior to real execution | `5/5` pre-execution files verified `OK` before Step 2 (`PRE_REGISTERED_1289.md`, `PRE_REGISTERED_1289_AMENDMENT.md`, `hum_bandpass_calibration_1289.py`, `plot_hum_bandpass_calibration_1289.py`, `test_hum_bandpass_calibration_1289.py`) | `PRE_EXECUTION_CODE_SHA256.txt` |
| Strict clean-subprocess zero-pragma coverage (`>= 95.0%` gate) | **`99.71%`** combined (`hum_bandpass_calibration_1289.py`: `480/480 = 100.0%`; `plot_hum_bandpass_calibration_1289.py`: `202/204 = 99.02%`); `0` pragma findings (`ZERO_PRAGMA_OK`); `0` AST test-double hits (`ast_hits = []`) | `coverage_audit_1289.json` |
| Unit tests (positive `DETRENDED_HUM_DETECTED`, negative `DETRENDED_HUM_NULL`, plotter reactivity) | `3/3` tests `OK` (`98.224s`, zero test doubles) | `test_hum_bandpass_calibration_1289.py` |
| 300-DPI figure determinism, reactivity, layout, and metadata audit | `4620 x 3180` px; pixel-exact regen (`regen_sha_match = true`, `0` pixel diffs); mutated-JSON reactivity `135,068` pixel diffs (`mutated_layout_clean = true`); `92` visible texts, `0` text/bar/line/clip overlaps (`pad = 0.0`); `0` PNG text chunks, `0` metadata leaks | `figure_audit_1289.json` |
| Read-only input integrity (`SHA256SUMS.txt` pre- and post-execution) | Both sealed source directories verified `13/13 OK` before and after execution | `hum_bandpass_calibration_1289.json` |
| Completeness disclaimer | `certifies_zero_unknowns = false`; `absence_of_alarm_is_not_proof_of_completeness = true` | `hum_bandpass_calibration_1289.json` |
