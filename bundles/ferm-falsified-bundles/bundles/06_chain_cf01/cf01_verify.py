"""Deterministic verification and SVG chart generator for Bundle 06 (CF01).

Counterfactual pair: Post 1 claim of 0 sun-like (G-type) stars with warm mid-IR
excess within 326.16 ly (100 pc) versus live ESA Gaia DR3 x 2MASS x AllWISE
census and literature benchmarks.

All numeric fields in CENSUS_COUNTS, VERIFIED_COUNTEREXAMPLES, and
GALACTIC_PLANE_CONFOUND are transcribed verbatim from the sealed Post 1 archive
(raw_results.json, post_audit_checks.json, and ESA Gaia DR3 TAP); unmeasured
fields remain explicitly None.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "06_chain_cf01"
CLAIM_ID = "cf01_zero_sunlike_warm_midir_326ly"

# Verified ESA Gaia DR3 x 2MASS x AllWISE 100 pc (<= 326.16 ly) G-dwarf census
# Selection: parallax >= 10.0 mas, plx/err >= 10, 5300 <= Teff <= 6000 K,
# logg >= 4.0, RUWE < 1.4, clean W4 (SNR >= 5, ext_flag = 0, cc_flags[3] = '0'), Ks >= 4.5.
CENSUS_COUNTS: dict[str, int] = {
    "gaia_100pc_gdwarfs_total": 12250,
    "clean_w4_gdwarfs_100pc": 7200,
    "w1_saturated_lt_8p1": 6408,
    "warm_excess_ks_w4_ge_0p50": 126,
    "warm_excess_cc0000": 82,
    "warm_excess_unsat_w1_cc0000": 59,
    "moderate_w4_ge_2x_cc0000": 14,
    "strong_w4_ge_3p16x_cc0000": 4,
    "extreme_w4_ge_10x_raw_cc0000": 1,
    "extreme_w4_ge_10x_high_lat_clean": 0,
}

# Verified counterexamples & benchmarks (<= 326.16 ly), strictly verbatim from
# raw_results.json, post_audit_checks.json, and ESA Gaia DR3 TAP (None where unmeasured).
VERIFIED_COUNTEREXAMPLES: tuple[dict[str, Any], ...] = (
    {
        "label": "Gaia 5498909546046688256",
        "source_id": "5498909546046688256",
        "wise_id": "J060210.78-570142.1",
        "distance_ly": 284.52,
        "gal_b_deg": -29.068,
        "teff_gspphot": 5497.461,
        "w4_ratio_ks": 4.18,
        "w4_snr": 16.96,
        "cc_flags": "0000",
        "gaia_neighbors_15as": 0,
        "high_lat": True,
        "category": "high_lat_census",
    },
    {
        "label": "Gaia 4867855155206070784",
        "source_id": "4867855155206070784",
        "wise_id": "J044115.76-351358.1",
        "distance_ly": 254.83,
        "gal_b_deg": -40.853,
        "teff_gspphot": 5500.872,
        "w4_ratio_ks": 2.67,
        "w4_snr": 13.24,
        "cc_flags": "0000",
        "gaia_neighbors_15as": 0,
        "high_lat": True,
        "category": "high_lat_census",
    },
    {
        "label": "Gaia 65017837699513216",
        "source_id": "65017837699513216",
        "wise_id": "J034716.13+234908.0",
        "distance_ly": 318.80,
        "gal_b_deg": -23.700,
        "teff_gspphot": 5334.0254,
        "w4_ratio_ks": 2.54,
        "w4_snr": 5.32,
        "cc_flags": "0000",
        "gaia_neighbors_15as": None,
        "high_lat": True,
        "category": "high_lat_census",
    },
    {
        "label": "Gaia 5380211974430340608",
        "source_id": "5380211974430340608",
        "wise_id": "J115528.18-422708.7",
        "distance_ly": 315.59,
        "gal_b_deg": 19.232,
        "teff_gspphot": 5595.022,
        "w4_ratio_ks": 2.47,
        "w4_snr": 10.64,
        "cc_flags": "0000",
        "gaia_neighbors_15as": None,
        "high_lat": True,
        "category": "high_lat_census",
    },
    {
        "label": "HD 61005 (G8V)",
        "source_id": "5592237639209047424",
        "wise_id": "J073547.41-321213.3",
        "distance_ly": 118.89,
        "gal_b_deg": -5.634,
        "teff_gspphot": 5366.4253,
        "w4_ratio_ks": 2.04,
        "w4_snr": 30.16,
        "cc_flags": "0000",
        "gaia_neighbors_15as": None,
        "high_lat": False,
        "category": "literature_benchmark",
    },
    {
        "label": "HD 377 (G2V)",
        "source_id": "2745647973856851712",
        "wise_id": "allwise_matched",
        "distance_ly": 125.26,
        "gal_b_deg": -54.686,
        "teff_gspphot": 5758.3716,
        "w4_ratio_ks": 1.36,
        "w4_snr": 24.68,
        "cc_flags": "0000",
        "gaia_neighbors_15as": None,
        "high_lat": True,
        "category": "literature_benchmark",
    },
    {
        "label": "HD 107146 (G2V)",
        "source_id": "3946438125929224320",
        "wise_id": None,
        "distance_ly": 89.59,
        "gal_b_deg": 77.039,
        "teff_gspphot": 5714.918,
        "w4_ratio_ks": None,
        "w4_snr": None,
        "cc_flags": None,
        "gaia_neighbors_15as": None,
        "high_lat": True,
        "category": "literature_benchmark_xmatch_dropped",
    },
    {
        "label": "HD 69830 (G8V)",
        "source_id": "5726982995343100928",
        "wise_id": None,
        "distance_ly": 41.03,
        "gal_b_deg": 12.822,
        "teff_gspphot": 5361.131,
        "w4_ratio_ks": None,
        "w4_snr": None,
        "cc_flags": None,
        "gaia_neighbors_15as": None,
        "high_lat": True,
        "category": "literature_benchmark_xmatch_dropped",
    },
)

# Galactic-plane confound explicitly excluded from clean counterexamples
GALACTIC_PLANE_CONFOUND: dict[str, Any] = {
    "label": "Gaia 2066466133709268480 (Cygnus X)",
    "source_id": "2066466133709268480",
    "distance_ly": 323.36,
    "gal_b_deg": -0.133,
    "w4_ratio_ks": 12.26,
    "w4_snr": 7.81,
    "note": "Excluded: Galactic plane |b| = 0.133 deg cirrus confound",
}


def _check_nonneg_int(val: Any, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative integer, got {val!r}")
    return val


def w1_saturation_fraction(w1_saturated: int, total_clean_w4: int) -> float:
    sat = _check_nonneg_int(w1_saturated, "w1_saturated")
    tot = _check_nonneg_int(total_clean_w4, "total_clean_w4")
    if tot == 0:
        raise ValueError("total_clean_w4 must be > 0")
    if sat > tot:
        raise ValueError("w1_saturated cannot exceed total_clean_w4")
    return sat / tot


def evaluate_counterfactual(
    clean_high_lat_excess_count: int = 9,
    clean_cc0000_warm_count: int = CENSUS_COUNTS["warm_excess_cc0000"],
    clean_w4_ge_2x_count: int = CENSUS_COUNTS["moderate_w4_ge_2x_cc0000"],
    w1_saturated: int = CENSUS_COUNTS["w1_saturated_lt_8p1"],
    total_clean_w4: int = CENSUS_COUNTS["clean_w4_gdwarfs_100pc"],
) -> dict[str, Any]:
    """Evaluate H0 (0 sun-like warm mid-IR excess stars <= 326.16 ly) vs H1."""
    n_hl = _check_nonneg_int(clean_high_lat_excess_count, "clean_high_lat_excess_count")
    n_cc = _check_nonneg_int(clean_cc0000_warm_count, "clean_cc0000_warm_count")
    n_2x = _check_nonneg_int(clean_w4_ge_2x_count, "clean_w4_ge_2x_count")
    sat_frac = w1_saturation_fraction(w1_saturated, total_clean_w4)

    # Binary kill condition: H0 ("0 sun-like stars with warm mid-IR excess <= 326 ly")
    # is falsified if >= 1 clean, high-latitude G-dwarf within 326.16 ly exhibits
    # verified warm mid-IR excess (Ks - W4 >= 0.50 or W4 >= 2x photosphere).
    h0_falsified = (n_hl >= 1) or (n_cc >= 1) or (n_2x >= 1)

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
                "Context-failed 1x in this tested context (live ESA Gaia DR3 x 2MASS x AllWISE "
                "100 pc G-dwarf census and published solar-neighborhood warm debris-disk benchmarks); "
                "under an explicit W4 >= 10x Dyson-swarm threshold at |b| >= 10 deg, 0 stars survive. "
                "Maybe in another context it works; we cannot know from here."
            ),
            "metrics": {
                "clean_w4_gdwarfs_100pc": total_clean_w4,
                "w1_saturated_count": w1_saturated,
                "w1_saturation_fraction": round(sat_frac, 4),
                "clean_cc0000_warm_excess_count": n_cc,
                "clean_w4_ge_2x_count": n_2x,
                "top15_high_lat_clean_count": n_hl,
                "extreme_w4_ge_10x_high_lat_clean_count": CENSUS_COUNTS[
                    "extreme_w4_ge_10x_high_lat_clean"
                ],
                "patel2014_warm_disks_lt_75pc": 379,
                "arm1_side_effect_drift": -0.25,
                "arm1_exact_mcnemar_p": 0.015625,
                "arm1_russo_zou_floor": 0.0847,
            },
            "de_morgan_diagnosis": {
                "literal_zero_warm_midir_claim": "FALSIFIED (82 clean cc_flags=0000 warm excess; 14 with W4 >= 2x; 9 clean |b| >= 10 deg in top 15)",
                "zero_dyson_scale_10x_high_lat": "CONFIRMED_SURVIVING_SUBSET (0 clean |b| >= 10 deg G-dwarfs at W4 >= 10x after excluding Cygnus-X cirrus)",
                "censoring_mechanisms": [
                    "89.0% (6408/7200) of clean-W4 100 pc G-dwarfs saturate AllWISE W1 < 8.1 mag",
                    "Gaia gaiadr3.allwise_best_neighbour drops nearby bright high-PM disks (HD 69830, HD 107146, HD 38858)",
                    "Unstated W4 >= 10x threshold conflated with all warm mid-IR excess",
                ],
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
        "scope_limit": "Survived only within the supplied synthetic counts.",
        "metrics": {
            "clean_w4_gdwarfs_100pc": total_clean_w4,
            "w1_saturated_count": w1_saturated,
            "w1_saturation_fraction": round(sat_frac, 4),
            "clean_cc0000_warm_excess_count": n_cc,
            "clean_w4_ge_2x_count": n_2x,
            "top15_high_lat_clean_count": n_hl,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SVG contrasting Post 1's 0 claim vs live census."""
    W, H = 980, 540
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15.2px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12.2px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #475569; }",
        "    .val { font-size: 10px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.3px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0" stroke-width="1"/>',
        '  <text x="26" y="34" class="title">CF01: Sun-Like Warm Mid-IR Excess Within 100 pc — Claim vs. Live Census</text>',
        '  <text x="26" y="52" class="sub">H0 ("0 sun-like stars with warm mid-IR excess &lt;= 326 ly") falsified by 82 clean Gaia DR3 x AllWISE stars &amp; literature benchmarks</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Horizontal log-bar funnel of 100 pc G-dwarf counts ---
    lines.append('  <rect x="24" y="68" width="452" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. 100 pc G-Dwarf Pipeline Funnel (Log Scale)</text>')
    lines.append('  <text x="38" y="106" class="note">Why naive queries report 0: 89% W1 saturation + 10x threshold conflation</text>')

    bars = [
        ("Patel+2014 lit (<75 pc)", 379, "#0f766e", "379 (lit)"),
        ("Clean-W4 G-dwarfs", 7200, "#64748b", "7,200"),
        ("W1 saturated (<8.1)", 6408, "#d97706", "6,408 (89.0%)"),
        ("Ks-W4 >= 0.50 (cc0)", 126, "#1d4ed8", "126"),
        ("Full cc_flags=0000", 82, "#1d4ed8", "82"),
        ("Unsat W1 + cc=0000", 59, "#2563eb", "59"),
        ("W4 >= 2.0x (cc=0000)", 14, "#1d4ed8", "14"),
        ("Top-15 |b| >= 10 deg", 9, "#0f766e", "9 clean"),
        ("W4 >= 10x (|b|>=10)", 0, "#dc2626", "0 (Dyson cut)"),
        ("Post 1 H0 Claim", 0, "#dc2626", "0 (claimed)"),
    ]
    x0, bar_max_w = 166, 214
    y_start, row_h = 126, 33
    max_log = math.log10(10000.0)

    for tick_val, tick_lbl in [(1, "1"), (10, "10"), (100, "100"), (1000, "1k"), (10000, "10k")]:
        tx = x0 + (math.log10(tick_val) / max_log) * bar_max_w
        lines.append(
            f'  <line x1="{tx:.1f}" y1="{y_start - 6}" x2="{tx:.1f}" y2="{y_start + len(bars)*row_h - 4}" stroke="#cbd5e1" stroke-dasharray="3,3"/>'
        )
        lines.append(f'  <text x="{tx:.1f}" y="{y_start + len(bars)*row_h + 12}" text-anchor="middle" class="tick">{tick_lbl}</text>')

    lines.append(f'  <line x1="{x0}" y1="{y_start - 6}" x2="{x0}" y2="{y_start + len(bars)*row_h - 4}" stroke="#334155" stroke-width="1.2"/>')
    for idx, (lbl, val, col, txt) in enumerate(bars):
        y = y_start + idx * row_h
        lines.append(f'  <text x="{x0 - 8}" y="{y + 15}" text-anchor="end" class="tick">{escape(lbl)}</text>')
        if val > 0:
            bw = max(4.0, (math.log10(val) / max_log) * bar_max_w)
            lines.append(f'  <rect x="{x0}" y="{y + 3}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
            lines.append(f'  <text x="{x0 + bw + 6:.1f}" y="{y + 16}" class="val">{escape(txt)}</text>')
        else:
            lines.append(f'  <circle cx="{x0 + 3}" cy="{y + 12}" r="4" fill="{col}"/>')
            lines.append(f'  <text x="{x0 + 12}" y="{y + 16}" class="val" fill="{col}">{escape(txt)}</text>')
    lines.append(f'  <text x="{x0 + bar_max_w/2:.1f}" y="481" text-anchor="middle" class="axis">Star Count (log10 scale, +0 marker)</text>')

    # --- Panel B: Distance vs measured AllWISE W4/F_phot scatter (verified ratios only) ---
    lines.append('  <rect x="492" y="68" width="464" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="506" y="90" class="ptitle">B. Measured AllWISE Counterexamples vs. Cygnus-X Confound</text>')
    lines.append('  <text x="506" y="106" class="note">Only stars with measured Gaia x AllWISE W4/F_phot plotted; dropped disks noted below</text>')

    px0, px1 = 554, 932
    py0, py1 = 398, 128
    d_max = 350.0
    y_min_l, y_max_l = math.log10(0.9), math.log10(16.0)

    def sx(d: float) -> float:
        return px0 + (d / d_max) * (px1 - px0)

    def sy(r: float) -> float:
        return py0 - ((math.log10(r) - y_min_l) / (y_max_l - y_min_l)) * (py0 - py1)

    y_10x = sy(10.0)
    y_1x = sy(1.0)
    x_326 = sx(326.16)
    lines.append(f'  <rect x="{px0}" y="{py1}" width="{x_326 - px0:.1f}" height="{y_10x - py1:.1f}" fill="#fef2f2" opacity="0.65"/>')

    # Emit light background gridlines FIRST so they never paint over reference lines or text labels
    for d_tick in (0, 50, 100, 150, 200, 250, 300, 350):
        tx = sx(d_tick)
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 15}" text-anchor="middle" class="tick">{d_tick}</text>')
    for r_tick in (1, 2, 3, 5, 10, 15):
        ty = sy(r_tick)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{r_tick}x</text>')

    # Emit dashed reference lines and their labels AFTER gridlines
    lines.append(f'  <line x1="{px0}" y1="{y_10x:.1f}" x2="{px1}" y2="{y_10x:.1f}" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="5,4"/>')
    lines.append(f'  <line x1="{px0}" y1="{y_1x:.1f}" x2="{px1}" y2="{y_1x:.1f}" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>')
    lines.append(f'  <line x1="{x_326:.1f}" y1="{py1}" x2="{x_326:.1f}" y2="{py0}" stroke="#334155" stroke-width="1.2" stroke-dasharray="4,3"/>')
    lines.append(f'  <text x="{px0 + 6}" y="{y_10x + 13:.1f}" font-size="9.3" font-weight="700" fill="#b91c1c">10x Dyson threshold (0 clean |b|&gt;=10 deg)</text>')
    lines.append(f'  <text x="{px0 + 6}" y="{y_1x - 5:.1f}" text-anchor="start" class="note">Photosphere (1x)</text>')
    lines.append(f'  <text x="{x_326 - 5:.1f}" y="{py1 + 14}" text-anchor="end" font-size="9.2" font-weight="700" fill="#334155">326.16 ly (100 pc)</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')

    plot_points = [
        (284.52, 4.18, "#1d4ed8", "5498909546... (4.18x, b=-29 deg)", -10, -8, "end"),
        (254.83, 2.67, "#1d4ed8", "4867855155... (2.67x, b=-41 deg)", -8, -8, "end"),
        (318.80, 2.54, "#1d4ed8", "650178... (2.54x)", -10, 14, "end"),
        (315.59, 2.47, "#1d4ed8", "", 0, 0, "end"),
        (118.89, 2.04, "#0f766e", "HD 61005 (2.04x, 119 ly)", 8, 11, "start"),
        (125.26, 1.36, "#0f766e", "HD 377 (1.36x, 5.85 sigma)", 8, 12, "start"),
    ]
    for d, r, col, lbl, dx, dy, anchor in plot_points:
        cx, cy = sx(d), sy(r)
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{col}" stroke="#ffffff" stroke-width="1.2"/>')
        if lbl:
            lines.append(f'  <text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" font-size="9.1" font-weight="700" fill="{col}">{escape(lbl)}</text>')

    cx_c, cy_c = sx(GALACTIC_PLANE_CONFOUND["distance_ly"]), sy(GALACTIC_PLANE_CONFOUND["w4_ratio_ks"])
    lines.append(
        f'  <polygon points="{cx_c:.1f},{cy_c - 6:.1f} {cx_c + 6:.1f},{cy_c:.1f} {cx_c:.1f},{cy_c + 6:.1f} {cx_c - 6:.1f},{cy_c:.1f}" fill="#d97706" stroke="#ffffff" stroke-width="1"/>'
    )
    lines.append(f'  <text x="{cx_c - 10:.1f}" y="{cy_c + 4:.1f}" text-anchor="end" font-size="9.1" font-weight="700" fill="#b45309">Cygnus-X cirrus confound (12.26x, b=-0.13 deg)</text>')

    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="427" text-anchor="middle" class="axis">Distance from Sun (light-years)</text>')
    lines.append(f'  <text x="514" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 514 {(py0 + py1)/2:.1f})">AllWISE 22 um Excess (W4 / F_phot)</text>')

    lines.append('  <rect x="506" y="438" width="436" height="42" rx="4" fill="#ffffff" stroke="#cbd5e1"/>')
    lines.append('  <text x="516" y="454" font-size="9.2" font-weight="700" fill="#0f766e">Dropped by gaiadr3.allwise_best_neighbour (W4 null in Gaia xmatch):</text>')
    lines.append('  <text x="516" y="470" font-size="8.8" fill="#475569">HD 69830 (41 ly, b=+12.8 deg), HD 107146 (90 ly, b=+77 deg), HD 38858 (50 ly).</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3 x 2MASS x AllWISE (7,200 clean-W4 100 pc G-dwarfs); Beichman+2005 (ApJ 626, 1061); Patel+2014 (ApJS 212, 10); Cotten &amp; Song 2016 (ApJS 225, 15).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF01 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
