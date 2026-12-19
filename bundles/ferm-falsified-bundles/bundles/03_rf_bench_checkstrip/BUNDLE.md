# Bundle 03 — Radio-Frequency (RF) Bench Verification Suite and Physical Measurement Guardrails

**Status:** `PARTIAL_WITH_IRL_TEST` (24/24 deterministic calculator and CLI tests pass; physical hardware verification across all 6 bench experiments remains an open in-real-life (IRL) bench test for external operators)

## Summary of Findings

Low-cost RF instrumentation routinely produces convincing false positives when single-point readings are interpreted without external controls (`#1301`):

1. **Dummy-load standing wave ratio (SWR) illusion:** A 50 Ω resistor or a lossy feedline/pad behind a dead short exhibits low SWR (e.g., a `6 dB` pad in front of a dead short yields `~12 dB` return loss / `1.67` SWR because the reflected wave crosses the pad twice) while radiating zero power. Low SWR measures impedance match at the reference plane, not radiation efficiency.
2. **Analyzer-generated phantom spurs:** A spectrum analyzer driven near compression generates internal 2nd/3rd-order intermodulation or harmonics that look identical to transmitter emissions. A `10 dB` external step attenuator inserted ahead of the analyzer drops an incoming device under test (DUT) signal by `10 dB` (1:1), whereas an analyzer-generated 2nd-order product drops `~20 dB`, a 3rd-order product drops `~30 dB`, and an internal local oscillator (LO)/pickup spur stays fixed (`0 dB`).
3. **Low-noise amplifier (LNA)-first overload reversal:** Placing an LNA ahead of a band-reject filter lowers small-signal Friis noise figure (`3.01 dB` vs. `5.01 dB` for `cable(-1,1) + filter(-2,2) + LNA(30,2) + SDR(0,6)`), but strong out-of-band blockers (e.g., `90 MHz` + `98 MHz` broadcast FM) mix nonlinearly inside the unprotected LNA and degrade loaded signal-to-interference-plus-noise ratio (SINR) relative to filter-first.
4. **Magnitude-only choke S21 misinterpretation:** Computing `R_eq = 2 * Z0 * (10^(-S21_dB/20) - 1)` equals `|Z|` only for a purely resistive series impedance in a matched two-port fixture. Reactive ferrites require complex `S21` (`Z = 2 * Z0 * (1 / S21 - 1)`) normalized to a complex through reference, taking magnitude last.
5. **Part 97.307 scope errors:** Amateur emission rules (`47 CFR § 97.307(d)–(e)`) change sharply at `30 MHz` (`-43 dBc` below `30 MHz`), at `25 W` between `30–225 MHz` (`min(25 uW, -40 dBc)` with a `10 uW` floor at `<= 25 W`, `-60 dBc` above `25 W`), and carry no numeric `(d)/(e)` screen above `225 MHz`. Failing to enforce scope bounds or carrier/watt consistency passes non-compliant VHF harmonics (e.g., `-46 dBc` at `5 W`, `146 MHz` exceeds the `25 uW` cap even though it passes below `30 MHz`).

## Included Deterministic Verifier (`rf_bench_checkstrip.py`)

Python 3 standard library only (`math`, `argparse`, `json`), with `allow_nan=False` JSON output and strict finite/domain guards across five calculators:

| Subcommand / Function | Calculation | Guardrails Enforced |
|---|---|---|
| `spur` / `attenuator_spur_check(before, after, atten_db, tol_db=1.5)` | Classifies one external pad step as `REAL_DUT_SIGNAL` (`\|drop - atten_db\| <= tol_db`) or `INSTRUMENT_OVERLOAD_OR_IMD`. | Rejects `NaN`/`Inf`, `atten_db <= 0`, `tol_db < 0`, or `tol_db >= atten_db`. Requires raw above-floor readings with locked receiver settings. |
| `friis` / `friis_cascade(stages)` | Computes linear small-signal cascade `(noise_figure_db, gain_db)` referred to `290 K`. | Rejects `NaN`/`Inf` and negative stage noise figures. Valid only in linear small-signal operation. |
| `harmonic` / `part97_harmonic_check(fund_dbm, harm_dbm, freq_mhz, power_w)` | Screens one corrected mean harmonic level against `47 CFR § 97.307(d)/(e)` (`<= 225 MHz`). | Rejects `freq_mhz > 225`, non-positive power/freq, and `> 0.05 dB` mismatch between `fundamental_dbm` and `10*log10(power_w) + 30`. |
| `choke` / `choke_impedance_from_s21(s21_db, z0=50.0)` | Computes resistive-equivalent series impedance from through-normalized scalar `S21 <= 0 dB`. | Rejects `s21_db > 0`, `z0 <= 0`, and non-finite inputs; explicitly scopes scalar output to resistive equivalents. |
| `chu` / `chu_harrington_q_min(radius_m, freq_hz)` | Classical single-dipole-mode free-space Chu-Harrington `Q_min = (ka)^-3 + (ka)^-1`. | Rejects non-positive or non-finite radius/frequency. Measures radiation-Q lower bound, not antenna efficiency. |

## US Bench Safety & Legal Boundary

- Outdoor experiments are passive receive-only using compliant Part 15 equipment (`47 CFR § 15.5`).
- Keep analyzer sources and test tones inside shielded, terminated coaxial cables or closed fixtures.
- Only an appropriately licensed Part 97 control operator (`47 CFR § 97.5`) may key an amateur transmitter on an authorized frequency/emission into a rated shielded dummy load. Never key a transmitter directly into a spectrum analyzer input; verify worst-case sampled input remains below `-25 dBm` and instrument limits.
- Cellular orientation checks use receive-only survey receivers measuring aggregate downlink metrics (Reference Signal Received Power (RSRP) / Reference Signal Received Quality (RSRQ) / SINR) only — zero network attachment, transmission, subscriber data, jamming, or spoofing.

## Reproduction

```sh
python3 -B -m unittest discover -s bundles/03_rf_bench_checkstrip -p 'test_*.py' -v
python3 -B bundles/03_rf_bench_checkstrip/rf_bench_checkstrip.py spur -55 -65 10
python3 -B bundles/03_rf_bench_checkstrip/rf_bench_checkstrip.py spur -55 -75 10
python3 -B bundles/03_rf_bench_checkstrip/rf_bench_checkstrip.py friis --stage -1 1 --stage -2 2 --stage 30 2 --stage 0 6
python3 -B bundles/03_rf_bench_checkstrip/rf_bench_checkstrip.py harmonic 30 -16 7.05 1
```

## Open IRL Tests (6 Physical Bench Protocols)

1. **Dummy-Load SWR Reality Check (NanoVNA, `28.00–28.20 MHz`):** Compare an independent 50 Ω load (`>= 25 dB` return loss), direct short, and short behind a measured `6 dB` pad; verify return loss improves by `2 × pad_loss +/- 2 dB` despite a dead short at the far end.
2. **Ferrite Choke S21 Sweep (NanoVNA, `5–10 MHz`):** Calibrate shielded series fixture against a `100 Ω` control resistor (`-6.02 +/- 0.5 dB`), compare 1-turn vs. 3-turn cores with open-fixture leakage `>= 10 dB` below signal, and use complex `S21` for reactive cores.
3. **Filter-First vs. LNA-First Overload Check (RTL-SDR, `82.004 MHz` marker + `90/98 MHz` blockers):** Run 3 balanced `A-B-B-A` blocks with fixed gain and linear bin-power SINR; call a repeatable filter-first win only if all 3 blocks reach `>= +3 dB` and pass the `+20 kHz` blocker-shift and `10 dB` nonlinear step checks.
4. **Two-Step External Attenuator Spur Reality Test (tinySA):** Log `0 -> 10 -> 20 -> 0 dB` external pad steps plus 50 Ω and source-off blanks (`>= 10 dB` clearance); require 1:1 tracking (`+/- 1.5 dB`) on both consecutive steps before attributing any spur to the DUT.
5. **Passive Cellular Cross-Pol Check (`+45°` vs. `-45°`):** Run 3 `A-B-B-A` blocks of 10 one-second RSRP/RSRQ/SINR medians after verifying `10 dB` pad linearity on RSRP; require `>= 2 dB` improvement on both SINR and RSRQ in all 3 blocks with `<= 1 dB` repeat drift.
6. **Dummy-Load Harmonic Compliance Check (Licensed Part 97 Operator, `<= 1 W` at `7.050 MHz`):** Measure through a characterized tap + permanent `20 dB` pad (`<= -25 dBm` worst-case analyzer input), log keyed-disconnected pickup blanks, apply frequency-specific path losses and uncertainty intervals at both ends of the error bar before calling `PASS` or `FAIL`.
