"""Deterministic verification and SVG chart generator for Bundle 19 (CF14).

Counterfactual pair: Post 3 claim that a computer-vision cutout vetter measuring
'63.8x above bg' in 22 um proves no background contaminant exists inside WISE's
12-arcsec W4 beam (C07 + arm2) versus direct linear unWISE W3/W4 FITS photometry
(W4 = 20.42x vs W3 = 66.60x conflation) and arm2 (n = 500) showing 100% (250/250)
of compact sub-beam Hot DOGs (r <= 3.5\") pass contrast/roundness cutout vetting.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "19_chain_cf14"
CLAIM_ID = "cf14_cv_cutout_contrast_and_subbeam_hotdog_pass"

UNWISE_FITS_MEASUREMENTS: dict[str, Any] = {
    "claimed_22um_contrast_above_bg": 63.8,
    "measured_w4_peak_over_mad_sigma": 20.42,
    "measured_w4_peak_over_std": 19.00,
    "allwise_w4_snr": 17.8,
    "allsky_w4_snr": 21.2,
    "measured_w3_peak_over_mad_sigma": 66.60,
    "measured_w3_peak_over_std": 50.66,
    "allwise_w3_snr": 44.9,
    "decals_south_nearest_halo_arcsec": 5.404,
    "decals_south_nearest_id": "8000411129002194",
    "decals_south_pstar": 0.007,
    "decals_south_zphot": 0.827,
}

ARM2_SUBBEAM_HOTDOG: dict[str, Any] = {
    "n_total": 500,
    "pos_flips": 250,
    "neg_flips": 250,
    "exact_mcnemar_p": 1.0,
    "disk_contrast_median": 65.66,
    "disk_pass_rate": 1.0,
    "dog_contrast_median": 63.03,
    "dog_axis_ratio_p95": 1.0232,
    "subbeam_dog_false_pass_rate": 1.0,
    "sanity_dust_wall_rejected": True,
    "sanity_wide_12as_neighbor_rejected": True,
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def _check_prob(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f < 0.0 or f > 1.0:
        raise ValueError(f"{name} must lie in [0, 1], got {val!r}")
    return f + 0.0


def evaluate_counterfactual(
    claimed_w4_contrast: float = UNWISE_FITS_MEASUREMENTS["claimed_22um_contrast_above_bg"],
    measured_w4_contrast: float = UNWISE_FITS_MEASUREMENTS["measured_w4_peak_over_mad_sigma"],
    subbeam_hotdog_fpr: float = ARM2_SUBBEAM_HOTDOG["subbeam_dog_false_pass_rate"],
) -> dict[str, Any]:
    """Evaluate H0 (CV cutout contrast 63.8x at 22 um rules out sub-beam contaminants) vs H1."""
    c_w4 = _check_positive_finite(claimed_w4_contrast, "claimed_w4_contrast")
    m_w4 = _check_positive_finite(measured_w4_contrast, "measured_w4_contrast")
    fpr = _check_prob(subbeam_hotdog_fpr, "subbeam_hotdog_fpr")

    w4_overstatement_factor = c_w4 / m_w4
    # Binary kill condition: H0 is falsified if claimed W4 contrast disagrees with linear unWISE
    # W4 FITS by > 50% (factor > 1.5x) OR compact sub-beam Hot DOGs (r <= 3.5") pass CV
    # contrast/roundness vetting at FPR > 10%.
    contrast_mismatch = abs(c_w4 - m_w4) / m_w4 > 0.50
    subbeam_blind = fpr > 0.10
    h0_falsified = contrast_mismatch or subbeam_blind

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
                "Context-failed 1x in this tested context (unWISE W3/W4 FITS linear photometry "
                "and arm2 n=500 sub-beam Hot DOG simulation inside WISE's 12\" W4 FWHM): linear W4 "
                "contrast is 20.42x above bg_MAD (not 63.8x; W3 is 66.60x — W3 conflated with W4), "
                "and 250/250 (100%) compact sub-beam Hot DOGs (r <= 3.5\", FWHM 0.5-2.5\") pass "
                "cutout contrast/roundness vetting (axis ratio p95 = 1.023). Note surviving subset: "
                "dust walls & wide 12\" neighbors ARE rejected, W3/W4 centroids lock to star "
                "(0.17\"/0.27\"), and FIRST/NVSS/VLASS=0. Maybe for resolved >10\" contaminants "
                "cutout CV works; it cannot rule out sub-beam Hot DOGs."
            ),
            "metrics": {
                "claimed_w4_contrast": c_w4,
                "measured_unwise_w4_over_mad": m_w4,
                "measured_unwise_w3_over_mad": UNWISE_FITS_MEASUREMENTS["measured_w3_peak_over_mad_sigma"],
                "w4_overstatement_factor": round(w4_overstatement_factor, 2),
                "arm2_subbeam_hotdog_fpr": fpr,
                "arm2_disk_contrast_median": ARM2_SUBBEAM_HOTDOG["disk_contrast_median"],
                "arm2_dog_contrast_median": ARM2_SUBBEAM_HOTDOG["dog_contrast_median"],
                "arm2_dog_axis_ratio_p95": ARM2_SUBBEAM_HOTDOG["dog_axis_ratio_p95"],
                "decals_south_dirty_halo_sep_arcsec": UNWISE_FITS_MEASUREMENTS["decals_south_nearest_halo_arcsec"],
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
        "scope_limit": "Survived only within supplied synthetic low-FPR inputs.",
        "metrics": {
            "w4_overstatement_factor": round(w4_overstatement_factor, 2),
            "arm2_subbeam_hotdog_fpr": fpr,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel W3/W4 contrast conflation + arm2 Hot DOG SVG."""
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
        '  <text x="26" y="34" class="title">CF14: CV Cutout Contrast ("63.8x above bg") &amp; Sub-Beam Hot DOG Non-Identifiability</text>',
        '  <text x="26" y="52" class="sub">Linear unWISE W4 is 20.4x (W3 = 66.6x conflated), and 100% (250/250) of sub-beam Hot DOGs (r &lt;= 3.5&quot;) pass cutout vetting</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Claimed 63.8x vs actual linear unWISE W4 & W3 contrast ---
    lines.append('  <rect x="24" y="68" width="466" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. W3 vs. W4 Signal-to-Background Conflation (unWISE FITS)</text>')
    lines.append('  <text x="38" y="106" class="note">Post 3 reported 63.8x at 22 um; actual W4 is 20.4x while W3 (12 um) is 66.6x</text>')

    px0, px1 = 90, 468
    py0, py1 = 414, 134
    y_max = 80.0

    def sy(v: float) -> float:
        return py0 - (v / y_max) * (py0 - py1)

    for tv in (0, 20, 40, 60, 80):
        ty = sy(tv)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{tv}x</text>')

    bars_a = [
        ("Post 3 Claim\n(claimed W4)", 63.8, "#dc2626", "63.8x"),
        ("unWISE W4\n(W4 / MAD)", 20.42, "#1d4ed8", "20.4x"),
        ("AllWISE W4\n(cat SNR)", 17.8, "#1d4ed8", "17.8"),
        ("unWISE W3\n(W3 / MAD)", 66.60, "#0f766e", "66.6x"),
        ("AllWISE W3\n(cat SNR)", 44.9, "#0f766e", "44.9"),
    ]
    cw = (px1 - px0) / len(bars_a)
    for i, (lbl, val, col, vtxt) in enumerate(bars_a):
        cx = px0 + (i + 0.5) * cw
        top = sy(val)
        bh = py0 - top
        lines.append(f'  <rect x="{cx - 22:.1f}" y="{top:.1f}" width="44" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" class="val" fill="{col}">{vtxt}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{py0 + 16 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="46" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 46 {(py0 + py1)/2:.1f})">Peak / Background Sigma (or SNR)</text>')
    lines.append('  <text x="38" y="476" class="note">3.12x overstatement at 22 um; W3 contrast (66.6x) was misattributed to W4.</text>')

    # --- Panel B: Arm 2 sub-beam Hot DOG pass rate vs dust-wall/wide-neighbor rejection ---
    lines.append('  <rect x="506" y="68" width="450" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="520" y="90" class="ptitle">B. Arm 2 Cutout Vetter Pass Rates (n = 500, 12&quot; W4 Beam)</text>')
    lines.append('  <text x="520" y="106" class="note">CV rejects extended cirrus &amp; 12&quot; blends, but passes 100% of r &lt;= 3.5&quot; Hot DOGs</text>')

    x0_b, bw_max = 688, 224
    y0_b, rh = 136, 56
    rows_b = [
        ("True Centered Disk\n(median 65.7x)", 100.0, "#0f766e", "100% pass (250/250)"),
        ("Sub-Beam Hot DOG\n(r<=3.5\", 63.0x, ax 1.02)", 100.0, "#dc2626", "100% FP (250/250)"),
        ("Extended Dust Wall\n(sanity control)", 0.0, "#1d4ed8", "0% pass (rejected)"),
        ("Wide 12\" Neighbor\n(sanity control)", 0.0, "#1d4ed8", "0% pass (rejected)"),
    ]
    for tv in (0, 25, 50, 75, 100):
        tx = x0_b + (tv / 100.0) * bw_max
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0_b - 6}" x2="{tx:.1f}" y2="{y0_b + len(rows_b)*rh - 14}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{y0_b + len(rows_b)*rh + 4}" text-anchor="middle" class="tick">{tv}%</text>')
    lines.append(f'  <line x1="{x0_b}" y1="{y0_b - 6}" x2="{x0_b}" y2="{y0_b + len(rows_b)*rh - 14}" stroke="#334155" stroke-width="1.2"/>')

    for i, (lbl, pct, col, vtxt) in enumerate(rows_b):
        y = y0_b + i * rh
        lparts = lbl.split("\n")
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 11}" text-anchor="end" class="tick">{escape(lparts[0])}</text>')
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 24}" text-anchor="end" class="note">{escape(lparts[1])}</text>')
        if pct > 0:
            bw = (pct / 100.0) * bw_max
            lines.append(f'  <rect x="{x0_b}" y="{y + 4}" width="{bw:.1f}" height="22" rx="3" fill="{col}"/>')
            lines.append(f'  <text x="{x0_b + bw - 6:.1f}" y="{y + 19}" text-anchor="end" font-size="9.5" font-weight="700" fill="#ffffff">{escape(vtxt)}</text>')
        else:
            lines.append(f'  <circle cx="{x0_b + 3}" cy="{y + 15}" r="4" fill="{col}"/>')
            lines.append(f'  <text x="{x0_b + 12}" y="{y + 19}" class="val" fill="{col}">{escape(vtxt)}</text>')

    lines.append('  <rect x="520" y="384" width="422" height="72" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
    lines.append('  <text x="530" y="402" font-size="10" font-weight="700" fill="#1e293b">Physical Limits of Single-Frame WISE Cutout Vetting:</text>')
    lines.append('  <text x="530" y="418" class="note">1. Sub-beam Hot DOGs (r &lt;= 3.5&quot;) remain round (axis ratio p95 = 1.023).</text>')
    lines.append('  <text x="530" y="433" class="note">2. DECaLS South VII/292/south shows dirty halo 8000411129002194 at 5.40&quot;.</text>')
    lines.append('  <text x="530" y="448" class="note">3. Sub-arcsecond ruling out requires JWST/MIRI or ALMA, not W4 contrast.</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: unWISE W3/W4 FITS (cutout_unwise-w3w4.fits); AllWISE; DECaLS South VII/292/south; Ren, Garrett &amp; Siemion (2024, arXiv:2405.14921); Zackrisson+2026 (arXiv:2607.09460).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF14 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
