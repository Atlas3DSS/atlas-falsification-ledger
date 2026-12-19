"""Deterministic verification and SVG chart generator for Bundle 16 (CF11).

Counterfactual pair: Cross-post physical replication consensus (Post 3 C01, C02,
C04, C06 & Post 4 C6) that Gaia DR3 1227155036451758208 (WISE J141635.61+135935.0)
is a real nearby (344.13 ly, b=+66.19 deg) cool dwarf with verified 8-10% Gaia
scatter and a clean, star-centered ~190 K 12-22 um thermal excess (16.6-23.4x W4).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "16_chain_cf11"
CLAIM_ID = "cf11_gaia_1227155036451758208_star_and_22um_excess_consensus"

LY_PER_PC = 3.261563777
H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23

TARGET_STAR: dict[str, Any] = {
    "gaia_dr3_id": "1227155036451758208",
    "allwise_id": "J141635.61+135935.0",
    "twomass_id": "14163558+1359354",
    "tic_id": "310417927",
    "parallax_mas": 9.477586,
    "parallax_err_mas": 0.015553,
    "gal_b_deg": 66.1926,
    "ruwe": 0.992506,
    "non_single_star": 0,
    "teff_gspphot_k": 4171.2,
    "v_bp_pct": 9.887,
    "v_g_pct": 8.106,
    "v_rp_pct": 7.447,
    "gaia_vari_summary_rows": 0,
    "allwise_ph_qual": "AAAA",
    "allwise_cc_flags": "0000",
    "allwise_ext_flg": 0,
    "w3_snr": 44.9,
    "w4_snr": 17.8,
    "w4_rchi2": 0.864,
    "gaia_allwise_pm_offset_arcsec": 0.0263,
    "unwise_post3_w3_offset_arcsec": 0.169,
    "unwise_post3_w4_offset_arcsec": 0.269,
    "unwise_post4_w3_minus_w1_arcsec": 0.223,
    "unwise_post4_w4_minus_w1_arcsec": 0.692,
    "radio_detections_first_nvss_vlass": 0,
    "xray_detections_rosat_2rxs": 0,
    "t_dust_k": 190.0,
    "l_ir_over_lstar_flame_pct": 1.51,
    "l_ir_over_lstar_tic_pct": 1.72,
    "l_ir_over_lstar_ag0_pct": 2.40,
    "w1_anchor_lambda_um": 3.3526,
    "w1_anchor_flux_mjy": 29.889,
    # Exact 8-band observed fluxes verbatim from Post 3 raw_results.json sed_analysis.observed_flux_jy
    # (Gaia G = 13.4028 mag converted with 2861 Jy Vega zero-point -> 12.457 mJy).
    "observed_sed_bands": (
        {"band": "G", "lambda_um": 0.6220, "obs_mjy": 12.457},
        {"band": "J", "lambda_um": 1.2350, "obs_mjy": 59.771},
        {"band": "H", "lambda_um": 1.6620, "obs_mjy": 71.236},
        {"band": "Ks", "lambda_um": 2.1590, "obs_mjy": 55.301},
        {"band": "W1", "lambda_um": 3.3526, "obs_mjy": 29.889},
        {"band": "W2", "lambda_um": 4.6028, "obs_mjy": 17.179},
        {"band": "W3", "lambda_um": 11.5608, "obs_mjy": 9.219},
        {"band": "W4", "lambda_um": 22.0883, "obs_mjy": 19.551},
    ),
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def _check_nonneg_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f < 0.0:
        raise ValueError(f"{name} must be finite and >= 0, got {val!r}")
    return f + 0.0


def parallax_to_distance_ly(parallax_mas: float) -> float:
    plx = _check_positive_finite(parallax_mas, "parallax_mas")
    return (1000.0 / plx) * LY_PER_PC


def _planck_b_nu_relative(lambda_um: float, temp_k: float) -> float:
    lam_m = _check_positive_finite(lambda_um, "lambda_um") * 1e-6
    t = _check_positive_finite(temp_k, "temp_k")
    x = (H_PLANCK * C_LIGHT) / (lam_m * K_BOLTZ * t)
    return (1.0 / (lam_m ** 3)) / math.expm1(x)


def planck_photosphere_mjy(
    lambda_um: float,
    teff_k: float = TARGET_STAR["teff_gspphot_k"],
    anchor_lambda_um: float = TARGET_STAR["w1_anchor_lambda_um"],
    anchor_flux_mjy: float = TARGET_STAR["w1_anchor_flux_mjy"],
) -> float:
    """Exact W1-anchored analytical Planck blackbody F_nu(lambda) in mJy."""
    f_anc = _check_positive_finite(anchor_flux_mjy, "anchor_flux_mjy")
    return f_anc * (
        _planck_b_nu_relative(lambda_um, teff_k)
        / _planck_b_nu_relative(anchor_lambda_um, teff_k)
    )


def compute_sed_model_table(
    teff_k: float = TARGET_STAR["teff_gspphot_k"],
) -> list[dict[str, Any]]:
    """Compute exact analytical W1-anchored Planck photosphere across all 8 observed bands."""
    rows: list[dict[str, Any]] = []
    for b in TARGET_STAR["observed_sed_bands"]:
        phot = planck_photosphere_mjy(b["lambda_um"], teff_k=teff_k)
        rows.append(
            {
                "band": b["band"],
                "lambda_um": b["lambda_um"],
                "obs_mjy": b["obs_mjy"],
                "phot_mjy": round(phot, 3),
                "obs_over_phot": round(b["obs_mjy"] / phot, 3),
            }
        )
    return rows


def evaluate_counterfactual(
    parallax_mas: float = TARGET_STAR["parallax_mas"],
    w3_snr: float = TARGET_STAR["w3_snr"],
    w4_snr: float = TARGET_STAR["w4_snr"],
    w4_obs_mjy: float = 19.551,
    teff_k: float = TARGET_STAR["teff_gspphot_k"],
    unwise_w4_offset_arcsec: float = TARGET_STAR["unwise_post4_w4_minus_w1_arcsec"],
    radio_xray_detections: int = 0,
) -> dict[str, Any]:
    """Evaluate H0 (Gaia DR3 1227155036451758208 has real star-centered ~190 K 12-22 um excess) vs H1."""
    dist_ly = parallax_to_distance_ly(parallax_mas)
    s3 = _check_positive_finite(w3_snr, "w3_snr")
    s4 = _check_positive_finite(w4_snr, "w4_snr")
    f4_o = _check_positive_finite(w4_obs_mjy, "w4_obs_mjy")
    f4_p = planck_photosphere_mjy(22.0883, teff_k=teff_k)
    f3_p = planck_photosphere_mjy(11.5608, teff_k=teff_k)
    f2_p = planck_photosphere_mjy(4.6028, teff_k=teff_k)
    off4 = _check_nonneg_finite(unwise_w4_offset_arcsec, "unwise_w4_offset_arcsec")
    if isinstance(radio_xray_detections, bool) or not isinstance(radio_xray_detections, int) or radio_xray_detections < 0:
        raise ValueError("radio_xray_detections must be a non-negative integer")

    w4_ratio = f4_o / f4_p
    w3_ratio = 9.219 / f3_p
    # Binary kill condition: H0 survives iff parallax distance matches 344.1 ly within 1%,
    # AllWISE W3/W4 are clean high-SNR (SNR >= 10), W4/F_phot >= 10x, linear unWISE W4 centroid
    # locks within <= 1.5" of star, and zero radio/X-ray AGN counterparts exist.
    h0_survived = (
        abs(dist_ly - 344.13) / 344.13 <= 0.01
        and s3 >= 10.0
        and s4 >= 10.0
        and w4_ratio >= 10.0
        and off4 <= 1.5
        and radio_xray_detections == 0
    )

    if h0_survived:
        return {
            "schema": "ferm_counterfactual_record/v1",
            "bundle_id": BUNDLE_ID,
            "claim_id": CLAIM_ID,
            "counterfactual_pairs_tested": 1,
            "verdict": "SURVIVED",
            "bucket": "survived",
            "stamp": None,
            "certifies_zero_unknowns": False,
            "scope_limit": (
                "Survived independent replication by both mutually blind Post 3 and Post 4 pipelines: "
                "Gaia DR3 1227155036451758208 lies at 344.13 ly (b=+66.19 deg, RUWE=0.993) with "
                "clean AllWISE AAAA/0000/ext=0 excess (W3 SNR=44.9, W4 SNR=17.8, W4=17.59x analytical "
                "W1-anchored Planck / 21.0-23.4x PM13 MS, T_dust~190 K, linear unWISE W4 offset "
                "0.27-0.69\", 0 radio/X-ray). Caveats: GSP-Phot A_G=0.498 inflates Teff from ~3880 K "
                "(K9V/M0V) to 4171 K (overpredicting G-band Planck flux and shifting L_IR/L* across "
                "1.3-2.4%); a <1.5\" chance-aligned obscured galaxy behind the saturated optical core "
                "remains testable only with JWST/ALMA."
            ),
            "metrics": {
                "distance_ly": round(dist_ly, 2),
                "w3_snr": s3,
                "w4_snr": s4,
                "w2_phot_planck_w1_mjy": round(f2_p, 3),
                "w3_phot_planck_w1_mjy": round(f3_p, 3),
                "w4_phot_planck_w1_mjy": round(f4_p, 3),
                "w4_excess_ratio_planck_w1": round(w4_ratio, 3),
                "w4_excess_ratio_empirical_ms": 21.034,
                "w3_excess_ratio_planck_w1": round(w3_ratio, 3),
                "gaia_to_allwise_pm_offset_arcsec": TARGET_STAR["gaia_allwise_pm_offset_arcsec"],
                "unwise_w3_offset_post3_post4_arcsec": [0.169, 0.223],
                "unwise_w4_offset_post3_post4_arcsec": [0.269, off4],
                "radio_xray_detections": radio_xray_detections,
                "v_bp_g_rp_pct": [9.887, 8.106, 7.447],
            },
        }

    return {
        "schema": "ferm_counterfactual_record/v1",
        "bundle_id": BUNDLE_ID,
        "claim_id": CLAIM_ID,
        "counterfactual_pairs_tested": 1,
        "verdict": "FALSIFIED",
        "bucket": "context_failed_1x",
        "stamp": "[x] 1x",
        "certifies_zero_unknowns": False,
        "scope_limit": "Failed within supplied synthetic inputs; maybe in another context it works.",
        "metrics": {
            "distance_ly": round(dist_ly, 2),
            "w4_excess_ratio_planck_w1": round(w4_ratio, 3),
            "unwise_w4_offset_arcsec": off4,
            "radio_xray_detections": radio_xray_detections,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SED + astrometric centroid lock SVG for CF11."""
    W, H = 980, 540
    w3_p = planck_photosphere_mjy(11.5608)
    w4_p = planck_photosphere_mjy(22.0883)
    w3_rat = 9.219 / w3_p
    w4_rat = 19.551 / w4_p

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
        '  <text x="26" y="34" class="title">CF11: Physical Consensus — Gaia DR3 1227155036451758208 (344.13 ly) &amp; 22 um Excess</text>',
        '  <text x="26" y="52" class="sub">Replicated by blind Post 3 &amp; Post 4 runs: clean AAAA/0000 12-22 um excess (190 K) locked within 0.27-0.69&quot; of star</text>',
        '  <rect x="836" y="18" width="120" height="26" rx="13" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.2"/>',
        '  <text x="896" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#0f766e">SURVIVED</text>',
    ]

    # --- Panel A: Log-log SED (8 observed bands + continuous W1-anchored analytical Planck curve) ---
    lines.append('  <rect x="24" y="68" width="496" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. 8-Band SED vs. W1-Anchored Analytical Planck (4171 K)</text>')
    lines.append(f'  <text x="38" y="106" class="note">W3 = {w3_rat:.2f}x (SNR 44.9) &amp; W4 = {w4_rat:.2f}x Planck / 21.0x PM13 MS (SNR 17.8), T_dust ~ 190 K</text>')

    px0, px1 = 84, 496
    py0, py1 = 414, 134
    lx_min, lx_max = math.log10(0.45), math.log10(30.0)
    ly_min, ly_max = math.log10(0.6), math.log10(120.0)

    def sx(lam: float) -> float:
        return px0 + ((math.log10(lam) - lx_min) / (lx_max - lx_min)) * (px1 - px0)

    def sy(mjy: float) -> float:
        return py0 - ((math.log10(mjy) - ly_min) / (ly_max - ly_min)) * (py0 - py1)

    for lam_t in (0.5, 1, 2, 5, 10, 22):
        tx = sx(lam_t)
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 16}" text-anchor="middle" class="tick">{lam_t} um</text>')
    for f_t in (1, 3, 10, 30, 100):
        ty = sy(f_t)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{f_t}</text>')

    # Continuous analytical Planck curve from 0.55 um to 26 um (W1-anchored at 3.3526 um, T=4171.2 K)
    grid_lams = [0.55 * ((26.0 / 0.55) ** (k / 70.0)) for k in range(71)]
    phot_pts = " ".join(f"{sx(l):.1f},{sy(planck_photosphere_mjy(l)):.1f}" for l in grid_lams)
    obs_pts = " ".join(f"{sx(b['lambda_um']):.1f},{sy(b['obs_mjy']):.1f}" for b in TARGET_STAR["observed_sed_bands"])
    lines.append(f'  <polyline points="{phot_pts}" fill="none" stroke="#64748b" stroke-width="2" stroke-dasharray="5,3"/>')
    lines.append(f'  <polyline points="{obs_pts}" fill="none" stroke="#1d4ed8" stroke-width="2.2"/>')

    # Excess vertical bars at W3 and W4
    x_w3, y_w3p, y_w3o = sx(11.5608), sy(w3_p), sy(9.219)
    x_w4, y_w4p, y_w4o = sx(22.0883), sy(w4_p), sy(19.551)
    lines.append(f'  <line x1="{x_w3:.1f}" y1="{y_w3p:.1f}" x2="{x_w3:.1f}" y2="{y_w3o:.1f}" stroke="#0f766e" stroke-width="2.2"/>')
    lines.append(f'  <line x1="{x_w4:.1f}" y1="{y_w4p:.1f}" x2="{x_w4:.1f}" y2="{y_w4o:.1f}" stroke="#0f766e" stroke-width="2.6"/>')

    for b in TARGET_STAR["observed_sed_bands"]:
        cx, cy = sx(b["lambda_um"]), sy(b["obs_mjy"])
        col = "#0f766e" if b["band"] in ("W3", "W4") else "#1d4ed8"
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="{col}" stroke="#ffffff" stroke-width="1"/>')

    # Opaque white pill backgrounds behind W3/W4 callouts so neither SED polyline nor Planck curve crosses text
    lines.append(f'  <rect x="{x_w3 - 134:.1f}" y="{y_w3o - 21:.1f}" width="130" height="14" rx="3" fill="#ffffff" stroke="#ccfbf1" stroke-width="0.7"/>')
    lines.append(f'  <text x="{x_w3 - 8:.1f}" y="{y_w3o - 10.5:.1f}" text-anchor="end" font-size="9.3" font-weight="700" fill="#0f766e">W3: 9.22 mJy ({w3_rat:.2f}x)</text>')
    lines.append(f'  <rect x="{x_w4 - 144:.1f}" y="{y_w4o - 21:.1f}" width="140" height="14" rx="3" fill="#ffffff" stroke="#ccfbf1" stroke-width="0.7"/>')
    lines.append(f'  <text x="{x_w4 - 8:.1f}" y="{y_w4o - 10.5:.1f}" text-anchor="end" font-size="9.3" font-weight="700" fill="#0f766e">W4: 19.55 mJy ({w4_rat:.2f}x)</text>')
    lines.append(f'  <rect x="{x_w4 - 116:.1f}" y="{y_w4p + 4:.1f}" width="112" height="13.5" rx="3" fill="#ffffff" fill-opacity="0.92"/>')
    lines.append(f'  <text x="{x_w4 - 8:.1f}" y="{y_w4p + 14:.1f}" text-anchor="end" class="note">Planck W4: {w4_p:.2f} mJy</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append('  <line x1="94" y1="366" x2="118" y2="366" stroke="#1d4ed8" stroke-width="2.2"/><text x="124" y="370" class="tick">Observed flux (G, J, H, Ks, W1-W4)</text>')
    lines.append('  <line x1="94" y1="384" x2="118" y2="384" stroke="#64748b" stroke-width="2" stroke-dasharray="5,3"/><text x="124" y="388" class="tick">Analytical Planck (4171 K, W1-anchored)</text>')
    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="448" text-anchor="middle" class="axis">Wavelength (microns, log scale)</text>')
    lines.append(f'  <text x="44" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 44 {(py0 + py1)/2:.1f})">Flux Density F_nu (mJy, log scale)</text>')
    lines.append('  <text x="38" y="476" class="note">G=12.46 mJy (2861 Jy ZP) lies below 4171 K Planck (line blanketing + A_G=0.498 Teff bias).</text>')

    # --- Panel B: Astrometric centroid lock vs nearby optical sources & 12" W4 beam ---
    lines.append('  <rect x="536" y="68" width="420" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="550" y="90" class="ptitle">B. Multi-Survey Astrometric Lock vs. Beam Neighbors</text>')
    lines.append('  <text x="550" y="106" class="note">Linear unWISE W3/W4 centroids lock (&lt;0.7&quot;), excluding 5-9&quot; neighbors</text>')

    x0_b, bw_max = 708, 212
    y0_b, rh = 130, 42
    offsets = [
        ("Gaia->AllWISE (2010.5)", 0.026, "#0f766e", "0.026\" (0.55 sigma)"),
        ("unWISE W3 (Post 3)", 0.169, "#0f766e", "0.169\""),
        ("unWISE W3-W1 (Post 4)", 0.223, "#0f766e", "0.223\""),
        ("unWISE W4 (Post 3)", 0.269, "#1d4ed8", "0.269\""),
        ("unWISE W4-W1 (Post 4)", 0.692, "#1d4ed8", "0.692\" (0.25 px)"),
        ("DECaLS dirty halo*", 5.404, "#d97706", "5.40\" (excluded)"),
        ("Faint SDSS/DECam", 8.760, "#d97706", "7.76-8.76\" (excl.)"),
    ]
    s_max = 10.0
    x_1p5 = x0_b + (1.5 / s_max) * bw_max
    for sv in (0, 2, 4, 6, 8, 10):
        tx = x0_b + (sv / s_max) * bw_max
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0_b - 6}" x2="{tx:.1f}" y2="{y0_b + len(offsets)*rh - 12}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{y0_b + len(offsets)*rh + 4}" text-anchor="middle" class="tick">{sv}&quot;</text>')
    lines.append(f'  <line x1="{x_1p5:.1f}" y1="{y0_b - 6}" x2="{x_1p5:.1f}" y2="{y0_b + len(offsets)*rh - 12}" stroke="#0f766e" stroke-dasharray="4,3" stroke-width="1.2"/>')
    lines.append(f'  <text x="{x_1p5 + 4:.1f}" y="{y0_b - 10}" font-size="8.8" font-weight="700" fill="#0f766e">1.5&quot; lock gate</text>')
    lines.append(f'  <line x1="{x0_b}" y1="{y0_b - 6}" x2="{x0_b}" y2="{y0_b + len(offsets)*rh - 12}" stroke="#334155" stroke-width="1.2"/>')

    for i, (lbl, sep, col, vtxt) in enumerate(offsets):
        y = y0_b + i * rh
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 17}" text-anchor="end" class="tick">{escape(lbl)}</text>')
        bw = max(3.5, (sep / s_max) * bw_max)
        lines.append(f'  <rect x="{x0_b}" y="{y + 5}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
        if sep > 6.5:
            lines.append(f'  <text x="{x0_b + bw - 5:.1f}" y="{y + 17}" text-anchor="end" font-size="9.2" font-weight="700" fill="#ffffff">{escape(vtxt)}</text>')
        else:
            pw = len(vtxt) * 9.8 * 0.65 + 10.0
            lines.append(f'  <rect x="{x0_b + bw + 3:.1f}" y="{y + 6.5:.1f}" width="{pw:.1f}" height="14" rx="3" fill="#ffffff"/>')
            lines.append(f'  <text x="{x0_b + bw + 6:.1f}" y="{y + 17}" class="val" fill="{col}">{escape(vtxt)}</text>')

    lines.append('  <text x="550" y="460" class="note">*DECaLS 8000411129002194 (fclean=0); FIRST/NVSS/VLASS=0, ROSAT=0.</text>')
    lines.append('  <text x="550" y="475" class="note">Sub-1.5&quot; obscured galaxy behind optical core remains open for JWST/ALMA.</text>')
    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3, 2MASS, AllWISE, unWISE FITS, DECaLS South VII/292/south, FIRST/NVSS/VLASS, ROSAT 2RXS; Pecaut &amp; Mamajek (2013, ApJS 208, 9).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF11 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
