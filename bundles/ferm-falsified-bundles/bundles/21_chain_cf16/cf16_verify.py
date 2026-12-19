"""Deterministic verification and SVG chart generator for Bundle 21 (CF16).

Counterfactual pair: Post 4 claim that Gaia DR3 1227155036451758208 shows a
Boyajian-like '10x deeper secular dimming bowl' with aperiodic 20-28% plunges
on a quiescent continuum identifying an extreme debris disk (C3, C5, C7, arm1,
arm2, arm5) versus stationary Damped Random Walk (DRW) red noise (tau = 232.8 d,
drw_p_bowl = 0.398), autocorrelation-adjusted 30-day block McNemar (p = 0.0156),
continuous pre-ZTF variability, and uneliminated Class III / RZ Psc-like disks.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

BUNDLE_ID = "21_chain_cf16"
CLAIM_ID = "cf16_boyajian_bowl_drw_rednoise_and_edd_classification"

# Exact ZTF DR23 yearly medians (catflags == 0, excluding corrupted expid 154841694)
ZTF_YEARLY_MEDIANS: dict[str, tuple[tuple[int, float, int], ...]] = {
    "zg": (
        (2018, 14.7131, 28),
        (2019, 14.8118, 46),
        (2020, 14.8079, 66),
        (2021, 14.8520, 120),
        (2022, 14.7781, 90),
        (2023, 14.6233, 74),
        (2024, 14.5906, 90),
        (2025, 14.5804, 37),
    ),
    "zr": (
        (2018, 13.3395, 46),
        (2019, 13.4041, 46),
        (2020, 13.4334, 107),
        (2021, 13.3916, 195),
        (2022, 13.3516, 128),
        (2023, 13.2547, 132),
        (2024, 13.2183, 85),
        (2025, 13.2337, 19),
    ),
    "zi": (
        (2018, 12.6780, 9),
        (2019, 12.7677, 19),
        (2020, 12.7557, 24),
        (2021, 12.7875, 36),
        (2022, 12.7367, 28),
        (2023, 12.6707, 27),
        (2024, 12.5743, 17),
    ),
}

# Exact 2023-2025 multi-year recovery medians from Post 4 raw_results.json & supplementary_diagnostics.json
# (same reference baseline used for the README bowl-depth table: -18.8% zg, -13.4% zr, -10.0% zi, -2.0% W1)
RECOVERY_2023_2025_MEDIANS: dict[str, float] = {
    "zg": 14.6071,
    "zr": 13.2518,
    "zi": 12.6589,
    "W1": 10.0270,
}

# Exact 2019-2021 pooled bowl medians from Post 4 supplementary_diagnostics.json
BOWL_2019_2021_MEDIANS: dict[str, float] = {
    "zg": 14.8333,
    "zr": 13.4079,
    "zi": 12.7730,
    "W1": 10.0485,
}

# Verified NEOWISE-R W1 visit medians (selected yearly averages 2014-2024, N=302 clean)
NEOWISE_W1_YEARLY: tuple[tuple[float, float], ...] = (
    (2014.3, 10.021),
    (2015.3, 10.032),
    (2016.3, 10.014),
    (2017.3, 10.023),
    (2018.3, 10.024),
    (2019.3, 10.059),
    (2020.3, 10.043),
    (2021.3, 10.058),
    (2022.3, 10.039),
    (2023.3, 10.039),
    (2024.3, 10.001),
)

DRW_AND_AUTOCORR: dict[str, Any] = {
    "drw_tau_days": 232.82,
    "drw_sigma_mag": 0.0862,
    "obs_yearly_median_span_zr_mag": 0.2151,
    "drw_mc_n": 200,
    "drw_mc_bowl_span_median_mag": 0.1962,
    "drw_mc_bowl_span_p95_mag": 0.3258,
    "drw_p_bowl_ge_observed": 0.3980,
    "ztf_lag1_rho": 0.960,
    "n_eff_approx": 14,
    "block_30d_mcnemar_pos_neg": (7, 0),
    "block_30d_mcnemar_p": 0.015625,
    "fold1_holm_cutoff": 0.0002,
    "empirical_ctrl2_vs_ctrl1_false_dips_of_1354": 0,
    "ps1_g_2010_2013_median": 14.6164,
    "vbroad_km_s": 12.38,
    "marton2016_class_iii_yso": True,
}


def _check_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f):
        raise ValueError(f"{name} must be finite, got {val!r}")
    return f + 0.0


def _check_prob(val: Any, name: str) -> float:
    f = _check_finite(val, name)
    if f < 0.0 or f > 1.0:
        raise ValueError(f"{name} must lie in [0, 1], got {val!r}")
    return f


def mag_to_rel_flux_pct(mag: float, ref_mag: float) -> float:
    m = _check_finite(mag, "mag")
    r = _check_finite(ref_mag, "ref_mag")
    return 100.0 * (10.0 ** (-0.4 * (m - r)))


def zr_yearly_span_mag() -> float:
    mags = [m for _, m, _ in ZTF_YEARLY_MEDIANS["zr"]]
    return max(mags) - min(mags)


def evaluate_counterfactual(
    drw_p_bowl: float = DRW_AND_AUTOCORR["drw_p_bowl_ge_observed"],
    block_30d_mcnemar_p: float = DRW_AND_AUTOCORR["block_30d_mcnemar_p"],
    fold1_holm_cutoff: float = DRW_AND_AUTOCORR["fold1_holm_cutoff"],
    competing_class_iii_eliminated: bool = False,
) -> dict[str, Any]:
    """Evaluate H0 (Boyajian-analog secular bowl beats stationary DRW & isolates EDD) vs H1."""
    p_drw = _check_prob(drw_p_bowl, "drw_p_bowl")
    p_blk = _check_prob(block_30d_mcnemar_p, "block_30d_mcnemar_p")
    holm = _check_prob(fold1_holm_cutoff, "fold1_holm_cutoff")
    if not isinstance(competing_class_iii_eliminated, bool):
        raise ValueError("competing_class_iii_eliminated must be bool")

    # Binary kill condition: H0 is falsified if stationary DRW reproduces the bowl at p >= 0.05,
    # OR autocorrelation-adjusted 30-day block McNemar fails Fold-1 Holm cutoff,
    # OR competing evolved Class III / RZ Psc-like disk hypothesis remains uneliminated.
    drw_fails = p_drw >= 0.05
    autocorr_fails = p_blk > holm
    edd_unproven = not competing_class_iii_eliminated
    h0_falsified = drw_fails or autocorr_fails or edd_unproven

    if h0_falsified:
        return {
            "schema": "ferm_counterfactual_record/v1",
            "bundle_id": BUNDLE_ID,
            "claim_id": CLAIM_ID,
            "counterfactual_pairs_tested": 1,
            "verdict": "FALSIFIED",
            "bucket": "context_failed_1x",
            "stamp": "[x] 1x",
            "certifies_zero_unknowns": False,
            "scope_limit": (
                "Context-failed 1x in this tested context (ZTF DR23 2018-2025, PS1 g 2010-2013, "
                "ATLAS 2015-2017, Gaia DR3 2014-2017, NEOWISE-R 2014-2024): optical dimming vs "
                "quiet field controls is physically real (0/1,354 control-vs-control false dips), "
                "but severe autocorrelation (rho1=0.96, tau=232.8 d) deflates 30d-block McNemar "
                "to 7/0 (p=0.0156 > 0.0002 Holm), a stationary DRW produces an equally deep bowl "
                "39.8% of the time (p=0.398), pre-ZTF data show continuous variability unlike "
                "Boyajian's flat 100.0%+/-0.1% continuum, and vbroad=12.38 km/s + flat NEOWISE + "
                "Marton+2016 Class III leave a young evolved Class III / RZ Psc disk uneliminated. "
                "Note: Post 4 arm1/arm5 raw i.i.d. PASS_SCREEN is invalid due to autocorrelation; "
                "arm2 hard-failed on unmasked Palomar 1-day diurnal alias (alias-masked max R^2<=0.057). "
                "Maybe longer multi-decade baselines + spectroscopy establish an EDD; we cannot know here."
            ),
            "metrics": {
                "drw_tau_days": DRW_AND_AUTOCORR["drw_tau_days"],
                "drw_sigma_mag": DRW_AND_AUTOCORR["drw_sigma_mag"],
                "obs_yearly_span_zr_mag": round(zr_yearly_span_mag(), 4),
                "drw_mc_median_span_mag": DRW_AND_AUTOCORR["drw_mc_bowl_span_median_mag"],
                "drw_mc_p95_span_mag": DRW_AND_AUTOCORR["drw_mc_bowl_span_p95_mag"],
                "drw_p_bowl_ge_observed": p_drw,
                "block_30d_mcnemar_p": p_blk,
                "fold1_holm_cutoff": holm,
                "zg_bowl_flux_pct_vs_2023_2025_rec": round(
                    mag_to_rel_flux_pct(BOWL_2019_2021_MEDIANS["zg"], RECOVERY_2023_2025_MEDIANS["zg"]), 2
                ),
                "zr_bowl_flux_pct_vs_2023_2025_rec": round(
                    mag_to_rel_flux_pct(BOWL_2019_2021_MEDIANS["zr"], RECOVERY_2023_2025_MEDIANS["zr"]), 2
                ),
                "zi_bowl_flux_pct_vs_2023_2025_rec": round(
                    mag_to_rel_flux_pct(BOWL_2019_2021_MEDIANS["zi"], RECOVERY_2023_2025_MEDIANS["zi"]), 2
                ),
                "w1_bowl_flux_pct_vs_2023_2025_rec": round(
                    mag_to_rel_flux_pct(BOWL_2019_2021_MEDIANS["W1"], RECOVERY_2023_2025_MEDIANS["W1"]), 2
                ),
                "empirical_ctrl_vs_ctrl_false_dips": 0,
            },
        }

    return {
        "schema": "ferm_counterfactual_record/v1",
        "bundle_id": BUNDLE_ID,
        "claim_id": CLAIM_ID,
        "counterfactual_pairs_tested": 1,
        "verdict": "SURVIVED",
        "bucket": "survived",
        "stamp": None,
        "certifies_zero_unknowns": False,
        "scope_limit": "Survived only within supplied synthetic non-DRW inputs.",
        "metrics": {
            "drw_p_bowl_ge_observed": p_drw,
            "block_30d_mcnemar_p": p_blk,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel multi-year light curve & DRW null SVG for CF16."""
    W, H = 980, 540
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12.2px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #475569; }",
        "    .val { font-size: 9.8px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.4px; fill: #475569; }",
        "    .foot { font-size: 9.2px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF16: Boyajian-Analog "10x Secular Bowl" &amp; EDD Claim vs. Stationary DRW Red Noise</text>',
        '  <text x="26" y="52" class="sub">Real optical excursion is chromatic vs. flat NEOWISE W1; stationary DRW (tau=233 d) matches bowl depth 39.8% of the time</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Multi-year flux % normalized to 2023-2025 multi-year recovery medians ---
    lines.append('  <rect x="24" y="68" width="528" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Yearly Median Flux (2011-2025; 2023-2025 Recovery = 100%)</text>')
    lines.append('  <text x="38" y="106" class="note">2019-2021 bowl vs. 2023-2025 median: zg -18.8%, zr -13.4%, zi -10.0%, W1 -2.0%</text>')

    px0, px1 = 84, 532
    py0, py1 = 406, 134
    yr_min, yr_max = 2011.0, 2025.5
    fl_min, fl_max = 75.0, 112.0

    def sx(yr: float) -> float:
        return px0 + ((yr - yr_min) / (yr_max - yr_min)) * (px1 - px0)

    def sy(fl: float) -> float:
        return py0 - ((fl - fl_min) / (fl_max - fl_min)) * (py0 - py1)

    for fv in (75, 80, 85, 90, 95, 100, 105, 110):
        ty = sy(fv)
        col = "#334155" if fv == 100 else "#cbd5e1"
        dash = "" if fv == 100 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{fv}%</text>')
    for yv in (2012, 2014, 2016, 2018, 2020, 2022, 2024):
        tx = sx(yv)
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 16}" text-anchor="middle" class="tick">{yv}</text>')

    # Shaded 2019-2021 optical bowl window
    lines.append(f'  <rect x="{sx(2018.8):.1f}" y="{py1}" width="{sx(2021.3) - sx(2018.8):.1f}" height="{py0 - py1}" fill="#fef2f2" opacity="0.55"/>')
    lines.append(f'  <text x="{sx(2020.05):.1f}" y="{py1 + 14}" text-anchor="middle" font-size="9" font-weight="700" fill="#b91c1c">2019-2021 bowl</text>')

    # NEOWISE W1 normalized to exact 2023-2025 recovery median (10.0270)
    w1_ref = RECOVERY_2023_2025_MEDIANS["W1"]
    w1_pts = " ".join(f"{sx(yr):.1f},{sy(mag_to_rel_flux_pct(m, w1_ref)):.1f}" for yr, m in NEOWISE_W1_YEARLY)
    lines.append(f'  <polyline points="{w1_pts}" fill="none" stroke="#0f766e" stroke-width="2.2" stroke-dasharray="5,3"/>')
    for yr, m in NEOWISE_W1_YEARLY:
        lines.append(f'  <circle cx="{sx(yr):.1f}" cy="{sy(mag_to_rel_flux_pct(m, w1_ref)):.1f}" r="3.2" fill="#0f766e"/>')

    # PS1 g (2010-2013 median 14.6164 vs 2023-2025 zg recovery median 14.6071)
    ps1_fl = mag_to_rel_flux_pct(14.6164, RECOVERY_2023_2025_MEDIANS["zg"])
    lines.append(f'  <circle cx="{sx(2011.8):.1f}" cy="{sy(ps1_fl):.1f}" r="4.8" fill="#1d4ed8" stroke="#ffffff" stroke-width="1"/>')
    lines.append(f'  <text x="{sx(2011.8) + 6:.1f}" y="{sy(ps1_fl) + 15:.1f}" font-size="8.8" font-weight="700" fill="#1d4ed8">PS1 g ({ps1_fl:.1f}%)</text>')

    # ZTF zg, zr, zi normalized to exact 2023-2025 multi-year recovery medians
    ztf_styles = [
        ("zg", RECOVERY_2023_2025_MEDIANS["zg"], "#1d4ed8", 2.4),
        ("zr", RECOVERY_2023_2025_MEDIANS["zr"], "#dc2626", 2.2),
        ("zi", RECOVERY_2023_2025_MEDIANS["zi"], "#d97706", 1.9),
    ]
    for band, ref_m, col, sw in ztf_styles:
        pts = " ".join(f"{sx(yr):.1f},{sy(mag_to_rel_flux_pct(m, ref_m)):.1f}" for yr, m, _ in ZTF_YEARLY_MEDIANS[band])
        lines.append(f'  <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw}"/>')
        for yr, m, _ in ZTF_YEARLY_MEDIANS[band]:
            lines.append(f'  <circle cx="{sx(yr):.1f}" cy="{sy(mag_to_rel_flux_pct(m, ref_m)):.1f}" r="3.4" fill="{col}"/>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    # Legend
    lines.append('  <line x1="42" y1="452" x2="62" y2="452" stroke="#1d4ed8" stroke-width="2.4"/><text x="68" y="456" class="tick">ZTF zg (475 nm)</text>')
    lines.append('  <line x1="172" y1="452" x2="192" y2="452" stroke="#dc2626" stroke-width="2.2"/><text x="198" y="456" class="tick">ZTF zr (636 nm)</text>')
    lines.append('  <line x1="302" y1="452" x2="322" y2="452" stroke="#d97706" stroke-width="1.9"/><text x="328" y="456" class="tick">ZTF zi (796 nm)</text>')
    lines.append('  <line x1="42" y1="470" x2="62" y2="470" stroke="#0f766e" stroke-width="2.2" stroke-dasharray="5,3"/><text x="68" y="474" class="tick">NEOWISE W1 (3.35 um, flat within 2%)</text>')
    lines.append(f'  <text x="44" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 44 {(py0 + py1)/2:.1f})">Relative Flux (% of Recovery)</text>')

    # --- Panel B: Two-quantile lognormal parametric approximation to DRW MC null ---
    lines.append('  <rect x="568" y="68" width="388" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="582" y="90" class="ptitle">B. Stationary DRW Null vs. Observed Bowl</text>')
    lines.append('  <text x="582" y="106" class="note">Two-quantile lognormal approx. to DRW MC (med=0.196, p95=0.326)</text>')

    bx0, bx1 = 620, 932
    by0, by1 = 320, 146
    span_max = 0.40

    def sx_d(m: float) -> float:
        return bx0 + (m / span_max) * (bx1 - bx0)

    # Smooth illustrative DRW density envelope pinned to exact MLE quantiles (median=0.196, p95=0.326)
    # Using exact lognormal matching median 0.1962 and p95 0.3258: mu = ln(0.1962), sig = ln(0.3258/0.1962)/1.64485
    mu_ln = math.log(0.1962)
    sig_ln = math.log(0.3258 / 0.1962) / 1.64485
    xs = [0.02 + k * 0.008 for k in range(47)]
    pdfs = []
    for x in xs:
        val = (1.0 / (x * sig_ln * math.sqrt(2.0 * math.pi))) * math.exp(-((math.log(x) - mu_ln) ** 2) / (2.0 * sig_ln ** 2))
        pdfs.append(val)
    p_max = max(pdfs)

    def sy_d(p: float) -> float:
        return by0 - (p / (p_max * 1.15)) * (by0 - by1)

    for tv in (0.0, 0.1, 0.2, 0.3, 0.4):
        tx = sx_d(tv)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by1}" x2="{tx:.1f}" y2="{by0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{by0 + 16}" text-anchor="middle" class="tick">{tv:.1f}</text>')

    # Shaded upper tail >= observed 0.2151 mag (p = 0.398)
    tail_poly = [f"{sx_d(0.2151):.1f},{by0:.1f}"]
    for x, p in zip(xs, pdfs):
        if x >= 0.2151:
            tail_poly.append(f"{sx_d(x):.1f},{sy_d(p):.1f}")
    tail_poly.append(f"{sx_d(xs[-1]):.1f},{by0:.1f}")
    lines.append(f'  <polygon points="{" ".join(tail_poly)}" fill="#fca5a5" opacity="0.6"/>')

    full_pts = " ".join(f"{sx_d(x):.1f},{sy_d(p):.1f}" for x, p in zip(xs, pdfs))
    lines.append(f'  <polyline points="{full_pts}" fill="none" stroke="#1d4ed8" stroke-width="2.2"/>')

    # Vertical lines first, then opaque pill-backed labels AFTER all lines (zero line-over-text occlusion)
    ref_specs = [
        (0.1962, "#1d4ed8", "DRW med 0.196", 156, "end", 94.0),
        (0.2151, "#dc2626", "Obs zr 0.215 (p=0.398)", 172, "start", 136.0),
        (0.3258, "#64748b", "p95 = 0.326", 190, "end", 78.0),
    ]
    for xv, col, _, _, _, _ in ref_specs:
        lx = sx_d(xv)
        lines.append(f'  <line x1="{lx:.1f}" y1="{by1}" x2="{lx:.1f}" y2="{by0}" stroke="{col}" stroke-width="1.6" stroke-dasharray="4,3"/>')
    for xv, col, lbl, y_lbl, anc, pw in ref_specs:
        lx = sx_d(xv)
        dx = -5 if anc == "end" else 5
        rx = (lx + dx - pw + 4.0) if anc == "end" else (lx + dx - 4.0)
        lines.append(f'  <rect x="{rx:.1f}" y="{y_lbl - 10.5:.1f}" width="{pw:.1f}" height="13.5" rx="3" fill="#ffffff" fill-opacity="0.92"/>')
        lines.append(f'  <text x="{lx + dx:.1f}" y="{y_lbl}" text-anchor="{anc}" font-size="9.2" font-weight="700" fill="{col}">{lbl}</text>')

    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="{bx1}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{(bx0 + bx1)/2:.1f}" y="{by0 + 32}" text-anchor="middle" class="axis">7-Year zr Span (mag; parametric approx.)</text>')

    # Audit summary box below Panel B curve
    lines.append('  <rect x="582" y="368" width="360" height="106" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
    lines.append('  <text x="592" y="386" font-size="9.8" font-weight="700" fill="#1e293b">Autocorrelation &amp; Competing-Hypothesis Audit:</text>')
    lines.append('  <text x="592" y="403" font-size="8.8" fill="#475569">1. Lag-1 rho=0.96 (n_eff~10-17): 30d McNemar 7/0 (p=0.0156).</text>')
    lines.append('  <text x="592" y="419" font-size="8.8" fill="#475569">2. ctrl2-vs-ctrl1 = 0/1,354 false dips (dimming is real).</text>')
    lines.append('  <text x="592" y="435" font-size="8.8" fill="#475569">3. Pre-ZTF Gaia/ATLAS vary continuously (not flat Boyajian).</text>')
    lines.append('  <text x="592" y="451" font-size="8.8" fill="#475569">4. vbroad=12.4 km/s + Marton+16 keep young disk open.</text>')
    lines.append('  <text x="592" y="466" font-size="8.8" fill="#475569">5. arm2 failed Palomar 1-d alias (masked max R^2&lt;=0.057).</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: IRSA ZTF DR23, NEOWISE-R, MAST PS1; Kelly, Bechtold &amp; Siemiginowska (2009, ApJ 698, 895); Meng+2017 (ApJ 847, 131); Boyajian+2018 (ApJL 853, L8).</text>'
    )
    lines.append("</svg>\n")
    return "\n".join(lines)


def write_outputs(out_dir: Path) -> dict[str, Any]:
    record = evaluate_counterfactual()
    (out_dir / "figure.svg").write_text(generate_svg(), encoding="utf-8")
    bucket_dir = out_dir / record["bucket"]
    bucket_dir.mkdir(parents=True, exist_ok=True)
    (bucket_dir / f"{CLAIM_ID}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify CF16 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
