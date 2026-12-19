"""Deterministic verification and SVG chart generator for Bundle 14 (CF09).

Counterfactual pair: Selective omission audit of Post 2 Star #2 (Gaia DR3
6369814255228361216, J210357.04-745533.6), displayed in the 4-star figure but
omitted from the text's photobomber list, as an uncontaminated unexplained
22 um excess around a mature star (C07).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "14_chain_cf09"
CLAIM_ID = "cf09_star2_selective_omission_audit"

# Exact raw measurements from Post 2 raw_results.json (unWISE W3/W4 FITS, 2.75"/px)
# and direct 5x5 aperture photometry on evidence/star2_ls_dr10.fits (0.262"/px, CRPIX=80.5).
STAR2_AUDIT: dict[str, Any] = {
    "gaia_source_id": "6369814255228361216",
    "wise_id": "J210357.04-745533.6",
    "dist_ly": 288.34,
    "v_tan_km_s": 35.44,
    "bensby_td_over_d": 0.0143,
    "delta_m_g_vs_ms": -0.28,
    "ebv_sfd": 0.0531,
    "iras_100um_mjy_sr": 2.59,
    "catalog_neighbors_le_15as": 0,  # Retracted frozen NED self-match bug (0.07", 0.87")
    "w3_snr": 14.5,
    "w3_center_val": 2538.027,
    "w3_peak_val": 3929.784,
    "w3_annulus_median": -93.703,
    "w3_annulus_iqr": 463.482,
    "w3_peak_de_arcsec": -1.375,  # -0.5 px at 2.75"/px (-1.38" in raw JSON)
    "w3_peak_dn_arcsec": -1.375,  # -0.5 px at 2.75"/px (-1.38" in raw JSON, SW)
    "w4_snr": 3.4,
    "w4_sigmpro": 0.319,
    "w4_center_val_pixel": 8797.835,
    "w4_center_val_bilinear": 8747.5,  # 4-pixel bilinear interpolation at sub-pixel center
    "w4_peak_val": 15467.827,
    "w4_annulus_median": 255.924,
    "w4_annulus_iqr": 4510.745,
    "w4_peak_de_arcsec": 4.125,  # +1.5 px at 2.75"/px (+4.13" in raw JSON, SE)
    "w4_peak_dn_arcsec": -4.125,  # -1.5 px at 2.75"/px (-4.13" in raw JSON, SE)
    "uncatalogued_ls_dr10_sources_in_12as": (
        {
            "label": "LS #1 (57,89)",
            "dir": "NE",
            "de": 5.90,
            "dn": 2.49,
            "z_mag": 20.90,
            "r_minus_z": 1.25,
        },
        {
            "label": "LS #2 (109,89)",
            "dir": "NW",
            "de": -7.73,
            "dn": 2.49,
            "z_mag": 21.47,
            "r_minus_z": 2.56,
        },
        {
            "label": "LS #3 (107,65)",
            "dir": "SW",
            "de": -7.21,
            "dn": -3.80,
            "z_mag": 22.00,
            "r_minus_z": 0.85,
        },
    ),
}


def _check_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f):
        raise ValueError(f"{name} must be finite, got {val!r}")
    return f + 0.0


def _check_positive_finite(val: Any, name: str) -> float:
    f = _check_finite(val, name)
    if f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f


def _check_nonneg_finite(val: Any, name: str) -> float:
    f = _check_finite(val, name)
    if f < 0.0:
        raise ValueError(f"{name} must be finite and >= 0, got {val!r}")
    return f


def angular_separation_arcsec(de_arcsec: float, dn_arcsec: float) -> float:
    """Exact tangent-plane radial separation sqrt(dE^2 + dN^2) in arcseconds."""
    de = _check_finite(de_arcsec, "de_arcsec")
    dn = _check_finite(dn_arcsec, "dn_arcsec")
    return math.hypot(de, dn)


def contrast_iqr(signal_val: float, annulus_median: float, annulus_iqr: float) -> float:
    """Exact unWISE background-subtracted contrast in annulus IQR units."""
    sig = _check_finite(signal_val, "signal_val")
    med = _check_finite(annulus_median, "annulus_median")
    iqr = _check_positive_finite(annulus_iqr, "annulus_iqr")
    return (sig - med) / iqr


def count_sources_within_radius(
    sources: tuple[dict[str, Any], ...] | list[dict[str, Any]],
    radius_arcsec: float = 12.0,
) -> int:
    """Count optical sources whose tangent-plane separation lies inside radius_arcsec."""
    rad = _check_positive_finite(radius_arcsec, "radius_arcsec")
    count = 0
    for src in sources:
        sep = angular_separation_arcsec(src["de"], src["dn"])
        if sep <= rad:
            count += 1
    return count


def evaluate_counterfactual(
    w4_peak_de_arcsec: float = STAR2_AUDIT["w4_peak_de_arcsec"],
    w4_peak_dn_arcsec: float = STAR2_AUDIT["w4_peak_dn_arcsec"],
    w4_center_val_bilinear: float = STAR2_AUDIT["w4_center_val_bilinear"],
    w4_annulus_median: float = STAR2_AUDIT["w4_annulus_median"],
    w4_annulus_iqr: float = STAR2_AUDIT["w4_annulus_iqr"],
    w4_snr: float = STAR2_AUDIT["w4_snr"],
    ls_dr10_sources: tuple[dict[str, Any], ...] | list[dict[str, Any]] = STAR2_AUDIT[
        "uncatalogued_ls_dr10_sources_in_12as"
    ],
) -> dict[str, Any]:
    """Evaluate H0 (omitted Star #2 survives as clean centered uncontaminated W4 anomaly) vs H1."""
    w4_sep = angular_separation_arcsec(w4_peak_de_arcsec, w4_peak_dn_arcsec)
    w4_ctr_bilinear = contrast_iqr(w4_center_val_bilinear, w4_annulus_median, w4_annulus_iqr)
    w4_ctr_pixel = contrast_iqr(
        STAR2_AUDIT["w4_center_val_pixel"],
        STAR2_AUDIT["w4_annulus_median"],
        STAR2_AUDIT["w4_annulus_iqr"],
    )
    w4_peak_ctr = contrast_iqr(
        STAR2_AUDIT["w4_peak_val"],
        STAR2_AUDIT["w4_annulus_median"],
        STAR2_AUDIT["w4_annulus_iqr"],
    )
    w3_sep = angular_separation_arcsec(
        STAR2_AUDIT["w3_peak_de_arcsec"], STAR2_AUDIT["w3_peak_dn_arcsec"]
    )
    w3_ctr_center = contrast_iqr(
        STAR2_AUDIT["w3_center_val"],
        STAR2_AUDIT["w3_annulus_median"],
        STAR2_AUDIT["w3_annulus_iqr"],
    )
    w3_ctr_peak = contrast_iqr(
        STAR2_AUDIT["w3_peak_val"],
        STAR2_AUDIT["w3_annulus_median"],
        STAR2_AUDIT["w3_annulus_iqr"],
    )
    snr = _check_nonneg_finite(w4_snr, "w4_snr")
    n_opt_in_12as = count_sources_within_radius(ls_dr10_sources, radius_arcsec=12.0)

    # Preregistered kill condition (Factor A2 + direct LS-DR10 FITS check):
    # H0 is falsified if unWISE W4 peak is offset > 3.5", OR bilinear center contrast < 3.0 IQR,
    # OR AllWISE W4 SNR < 5.0 with uncatalogued optical neighbors inside the 12" beam.
    offset_fail = w4_sep > 3.5
    contrast_fail = w4_ctr_bilinear < 3.0
    low_snr_neighbor_fail = (snr < 5.0) and (n_opt_in_12as >= 1)
    h0_falsified = offset_fail or contrast_fail or low_snr_neighbor_fail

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
                "Context-failed 1x in this tested context (AllWISE, unWISE FITS, and DESI LS-DR10 "
                "FITS inspection of Star #2, Gaia DR3 6369814255228361216); audit retracts frozen "
                "NED self-match bug (true catalog neighbors <= 15\" = 0), but Factor A2 fails cleanly "
                "(W4 peak offset 5.83\" SE > 3.5\", center contrast 1.88 IQR bilinear / 1.89 pixel < 3.0 "
                "vs W3 center contrast 5.68 IQR, borderline w4snr = 3.4, plus 3 uncatalogued faint red "
                "LS-DR10 sources at 6.40\", 8.12\", 8.15\"). Maybe in deeper high-resolution MIRI imaging "
                "an intrinsic warm disk exists; we cannot know from marginal AllWISE W4 data."
            ),
            "metrics": {
                "ebv_sfd": STAR2_AUDIT["ebv_sfd"],
                "iras_100um_mjy_sr": STAR2_AUDIT["iras_100um_mjy_sr"],
                "catalog_neighbors_le_15as_corrected": 0,
                "w3_snr": STAR2_AUDIT["w3_snr"],
                "w3_peak_sep_arcsec": round(w3_sep, 2),
                "w3_center_contrast_iqr": round(w3_ctr_center, 2),
                "w3_peak_contrast_iqr": round(w3_ctr_peak, 2),
                "w4_snr": snr,
                "w4_peak_sep_arcsec": round(w4_sep, 2),
                "w4_center_contrast_iqr_pixel": round(w4_ctr_pixel, 2),
                "w4_center_contrast_iqr_bilinear": round(w4_ctr_bilinear, 2),
                "w4_peak_contrast_iqr": round(w4_peak_ctr, 2),
                "uncatalogued_ls_dr10_sources_in_12as": n_opt_in_12as,
                "bensby_td_over_d": STAR2_AUDIT["bensby_td_over_d"],
            },
            "failed_predicates": {
                "w4_centered_le_3p5as": not offset_fail,
                "w4_contrast_ge_3_iqr": not contrast_fail,
                "high_snr_and_empty_12as_optical_beam": not low_snr_neighbor_fail,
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
        "scope_limit": "Survived only within supplied synthetic clean W4 inputs.",
        "metrics": {
            "w4_peak_sep_arcsec": round(w4_sep, 2),
            "w4_center_contrast_iqr_bilinear": round(w4_ctr_bilinear, 2),
            "w4_snr": snr,
            "uncatalogued_ls_dr10_sources_in_12as": n_opt_in_12as,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel beam map & W3/W4 diagnostic SVG for CF09."""
    W, H = 980, 540
    w3_sep = angular_separation_arcsec(
        STAR2_AUDIT["w3_peak_de_arcsec"], STAR2_AUDIT["w3_peak_dn_arcsec"]
    )
    w3_ctr = contrast_iqr(
        STAR2_AUDIT["w3_center_val"],
        STAR2_AUDIT["w3_annulus_median"],
        STAR2_AUDIT["w3_annulus_iqr"],
    )
    w4_sep = angular_separation_arcsec(
        STAR2_AUDIT["w4_peak_de_arcsec"], STAR2_AUDIT["w4_peak_dn_arcsec"]
    )
    w4_ctr = contrast_iqr(
        STAR2_AUDIT["w4_center_val_bilinear"],
        STAR2_AUDIT["w4_annulus_median"],
        STAR2_AUDIT["w4_annulus_iqr"],
    )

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
        '  <text x="26" y="34" class="title">CF09: Omitted Star #2 (Gaia 6369814255228361216) — 12&quot; W4 Beam Audit</text>',
        '  <text x="26" y="52" class="sub">Lowest-dust sky patch (E(B-V)=0.053), yet W4 peaks 5.83&quot; SE (center 1.88 IQR, SNR 3.4) with 3 LS-DR10 neighbors inside 12&quot;</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: 12" sky-plane map centered on Star #2 ---
    lines.append('  <rect x="24" y="68" width="454" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Sky-Plane Map Inside WISE W4 12&quot; Beam (Star #2)</text>')
    lines.append('  <text x="38" y="106" class="note">Exact unWISE &amp; LS-DR10 FITS offsets (0 catalogued NED/Gaia neighbors &lt;=15&quot;)</text>')

    cx0, cy0 = 250.0, 286.0
    scale = 11.2  # px per arcsec -> 12" radius = 134.4 px
    lines.append(f'  <circle cx="{cx0}" cy="{cy0}" r="{12.0*scale:.1f}" fill="#eff6ff" fill-opacity="0.45" stroke="#94a3b8" stroke-dasharray="4,3"/>')
    lines.append(f'  <circle cx="{cx0}" cy="{cy0}" r="{6.0*scale:.1f}" fill="none" stroke="#64748b" stroke-dasharray="3,3"/>')
    lines.append(f'  <circle cx="{cx0}" cy="{cy0}" r="{3.5*scale:.1f}" fill="#f0fdfa" fill-opacity="0.7" stroke="#0f766e" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{cx0 - 142}" y1="{cy0}" x2="{cx0 + 142}" y2="{cy0}" stroke="#cbd5e1"/>')
    lines.append(f'  <line x1="{cx0}" y1="{cy0 - 142}" x2="{cx0}" y2="{cy0 + 142}" stroke="#cbd5e1"/>')
    lines.append(f'  <text x="{cx0}" y="{cy0 - 146}" text-anchor="middle" class="tick">N (+12&quot;)</text>')
    lines.append(f'  <text x="{cx0}" y="{cy0 + 156}" text-anchor="middle" class="tick">S (-12&quot;)</text>')
    lines.append(f'  <text x="{cx0 - 150}" y="{cy0 + 4}" text-anchor="end" class="tick">E</text>')
    lines.append(f'  <text x="{cx0 + 150}" y="{cy0 + 4}" text-anchor="start" class="tick">W</text>')
    lines.append(f'  <text x="{cx0}" y="{cy0 - 3.5*scale - 6:.1f}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#0f766e">3.5&quot; gate</text>')
    lines.append(f'  <text x="{cx0 + 12.0*scale - 8:.1f}" y="{cy0 - 102}" text-anchor="end" font-size="8.8" fill="#64748b">12&quot; W4 beam</text>')

    # Standard sky orientation: East is left (-dx), North is up (-dy)
    def sky_xy(de: float, dn: float) -> tuple[float, float]:
        return cx0 - de * scale, cy0 - dn * scale

    # Star #2 at origin
    lines.append(f'  <circle cx="{cx0}" cy="{cy0}" r="5.5" fill="#0f172a"/>')
    lines.append(f'  <text x="{cx0 - 8}" y="{cy0 - 8}" text-anchor="end" font-size="9.2" font-weight="700" fill="#0f172a">Star #2</text>')

    # Exact W3 peak (dE=-1.375", dN=-1.375" SW -> sep 1.94")
    wx3, wy3 = sky_xy(STAR2_AUDIT["w3_peak_de_arcsec"], STAR2_AUDIT["w3_peak_dn_arcsec"])
    lines.append(f'  <circle cx="{wx3:.1f}" cy="{wy3:.1f}" r="4.2" fill="#0f766e" stroke="#ffffff" stroke-width="1"/>')
    lines.append(f'  <text x="{wx3 + 8:.1f}" y="{wy3 + 4:.1f}" font-size="8.8" font-weight="700" fill="#0f766e">W3 peak ({w3_sep:.2f}&quot; SW)</text>')

    # Exact W4 peak (dE=+4.125", dN=-4.125" SE -> sep 5.83")
    wx4, wy4 = sky_xy(STAR2_AUDIT["w4_peak_de_arcsec"], STAR2_AUDIT["w4_peak_dn_arcsec"])
    lines.append(f'  <line x1="{cx0}" y1="{cy0}" x2="{wx4:.1f}" y2="{wy4:.1f}" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="3,2"/>')
    lines.append(f'  <circle cx="{wx4:.1f}" cy="{wy4:.1f}" r="5.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.2"/>')
    lines.append(f'  <text x="{wx4 - 8:.1f}" y="{wy4 + 16:.1f}" text-anchor="end" font-size="9.4" font-weight="700" fill="#b91c1c">unWISE W4 peak</text>')
    lines.append(f'  <text x="{wx4 - 8:.1f}" y="{wy4 + 28:.1f}" text-anchor="end" font-size="8.8" fill="#b91c1c">{w4_sep:.2f}&quot; SE (&gt; 3.5&quot; fail)</text>')

    # Exact 3 uncatalogued LS-DR10 faint red sources from star2_ls_dr10.fits (5x5 aperture)
    opt_placements = [
        (STAR2_AUDIT["uncatalogued_ls_dr10_sources_in_12as"][0], -6, -12, "end"),
        (STAR2_AUDIT["uncatalogued_ls_dr10_sources_in_12as"][1], 14, -22, "middle"),
        (STAR2_AUDIT["uncatalogued_ls_dr10_sources_in_12as"][2], 6, 16, "end"),
    ]
    for src, dx, dy, anc in opt_placements:
        ox, oy = sky_xy(src["de"], src["dn"])
        sep_s = angular_separation_arcsec(src["de"], src["dn"])
        name_short = f'{src["label"].split(" ")[0]} {src["label"].split(" ")[1]}'
        lbl_1 = f'{name_short} ({sep_s:.2f}")'
        lbl_2 = f'z={src["z_mag"]:.1f}, r-z={src["r_minus_z"]:.2f}'
        lines.append(f'  <polygon points="{ox:.1f},{oy-5:.1f} {ox+5:.1f},{oy:.1f} {ox:.1f},{oy+5:.1f} {ox-5:.1f},{oy:.1f}" fill="#d97706" stroke="#ffffff" stroke-width="1"/>')
        lines.append(f'  <text x="{ox + dx:.1f}" y="{oy + dy:.1f}" text-anchor="{anc}" font-size="8.4" font-weight="700" fill="#b45309">{escape(lbl_1)}</text>')
        lines.append(f'  <text x="{ox + dx:.1f}" y="{oy + dy + 10:.1f}" text-anchor="{anc}" font-size="8.0" fill="#b45309">{escape(lbl_2)}</text>')

    lines.append('  <text x="38" y="476" class="note">Star #2 is also ordinary thin disk (v_tan=35.4 km/s, TD/D=0.0143, Delta M_G=-0.28).</text>')

    # --- Panel B: Center-to-center W3 vs W4 quality diagnostics against preregistered gates ---
    lines.append('  <rect x="494" y="68" width="462" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="508" y="90" class="ptitle">B. W3 (Clean) vs. W4 (Failed) Center-Matched Gates</text>')
    lines.append('  <text x="508" y="106" class="note">Normalized to preregistered thresholds (1.0 = gate; both contrasts center-to-center)</text>')

    x0_b, bw_max = 674, 218
    y0_b, rh = 138, 60
    gates = [
        ("AllWISE W3 SNR\n(gate >= 5.0)", STAR2_AUDIT["w3_snr"] / 5.0, "#0f766e", "14.5 (PASS)"),
        ("AllWISE W4 SNR\n(gate >= 5.0 clean)", STAR2_AUDIT["w4_snr"] / 5.0, "#dc2626", "3.4 (borderline)"),
        ("unWISE W3 Center Ctr\n(gate >= 3.0 IQR)", w3_ctr / 3.0, "#0f766e", f"{w3_ctr:.2f} IQR (PASS)"),
        ("unWISE W4 Center Ctr\n(gate >= 3.0 IQR)", w4_ctr / 3.0, "#dc2626", f"{w4_ctr:.2f} IQR (FAIL)"),
        ("unWISE W4 Peak Sep\n(gate <= 3.5\" max)", w4_sep / 3.5, "#dc2626", f"{w4_sep:.2f}\" (1.67x FAIL)"),
    ]
    r_cap = 3.2
    x_one = x0_b + (1.0 / r_cap) * bw_max
    for rv in (0, 1, 2, 3):
        tx = x0_b + (rv / r_cap) * bw_max
        col = "#334155" if rv == 1 else "#cbd5e1"
        dash = "" if rv == 1 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0_b - 8}" x2="{tx:.1f}" y2="{y0_b + len(gates)*rh - 14}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{tx:.1f}" y="{y0_b + len(gates)*rh + 2}" text-anchor="middle" class="tick">{rv}x</text>')
    lines.append(f'  <text x="{x_one:.1f}" y="{y0_b - 13}" text-anchor="middle" font-size="9" font-weight="700" fill="#334155">1.0x gate</text>')

    for i, (lbl, ratio, col, vtxt) in enumerate(gates):
        y = y0_b + i * rh
        lparts = lbl.split("\n")
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 11}" text-anchor="end" class="tick">{escape(lparts[0])}</text>')
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 24}" text-anchor="end" class="note">{escape(lparts[1])}</text>')
        bw = min(bw_max, (ratio / r_cap) * bw_max)
        lines.append(f'  <rect x="{x0_b}" y="{y + 4}" width="{bw:.1f}" height="22" rx="3" fill="{col}"/>')
        if bw > 118:
            lines.append(f'  <text x="{x0_b + bw - 6:.1f}" y="{y + 19}" text-anchor="end" font-size="9.3" font-weight="700" fill="#ffffff">{escape(vtxt)}</text>')
        else:
            pw = len(vtxt) * 9.8 * 0.65 + 10.0
            lines.append(f'  <rect x="{x0_b + bw + 3:.1f}" y="{y + 8:.1f}" width="{pw:.1f}" height="14" rx="3" fill="#ffffff"/>')
            lines.append(f'  <text x="{x0_b + bw + 6:.1f}" y="{y + 19}" class="val" fill="{col}">{escape(vtxt)}</text>')

    lines.append('  <text x="508" y="464" class="note">Separate peak contrasts: W3 peak=8.68 IQR, W4 peak=3.37 IQR (at 5.83&quot; SE).</text>')
    lines.append('  <text x="508" y="478" class="note">Audit note: frozen NED self-match bug retracted; Factor A2 independently kills H0.</text>')
    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3, IRSA AllWISE/SFD/IRAS 100 um, unWISE W3/W4 FITS, DESI Legacy Survey DR10 FITS (0.262&quot;/px).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF09 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
