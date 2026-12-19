"""Deterministic verification and SVG chart generator for Bundle 13 (CF08).

Counterfactual pair: Post 2 Star #3 (Gaia DR3 1885383032540711680) claim of a
'bright infrared galaxy 10" away bleeding into its wise beam' (C05) versus
NED/AllWISE/unWISE FITS geometry showing the primary NED galaxy lies 14.33" NE
(1.92% point-source W4 Gaussian overlap < 5%), bridged by companion galaxy
2MASXi J2310480+292722 at 11.37" E (8.30% overlap) with negative Star #3 center flux.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "13_chain_cf08"
CLAIM_ID = "cf08_star3_galaxy_bleed_distance_and_two_galaxy_bridge"

WISE_W3_FWHM_ARCSEC = 6.5
WISE_W4_FWHM_ARCSEC = 12.0

STAR3_SYSTEM: dict[str, Any] = {
    "star_gaia_id": "1885383032540711680",
    "star_wise_id": "J231047.19+292718.8",
    "star_w4_mag": 8.223,
    "star_w4_snr": 3.9,
    "star_w4_rchi2": 1.588,
    "star_unwise_w4_center_4px_mean": -3569.0,
    "star_unwise_w4_center_4px_range": (-5177.0, -1447.0),
    "claimed_galaxy_sep_arcsec": 10.0,
    "primary_ned_galaxy": {
        "name": "WISEA J231047.65+292731.8",
        "ned_type": "G",
        "redshift_z": 0.064593,
        "sep_arcsec": 14.33,
        "w3_mag": 8.647,
        "w3_snr": 41.4,
        "w4_mag": 6.849,
        "w4_snr": 14.3,
        "ext_flg": 1,
    },
    "companion_bridge_galaxy": {
        "name": "2MASXi J2310480+292722",
        "ned_prefphytype": "",
        "sep_arcsec": 11.37,
        "unwise_w4_bridge_flux_range": (18690.0, 44569.0),
    },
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


def gaussian_psf_overlap(sep_arcsec: float, fwhm_arcsec: float = WISE_W4_FWHM_ARCSEC) -> float:
    """Exact Gaussian PSF wing amplitude exp(-4 ln(2) * (sep / FWHM)^2)."""
    sep = _check_nonneg_finite(sep_arcsec, "sep_arcsec")
    fwhm = _check_positive_finite(fwhm_arcsec, "fwhm_arcsec")
    return math.exp(-4.0 * math.log(2.0) * (sep / fwhm) ** 2)


def flux_ratio_from_mag(mag_bright: float, mag_faint: float) -> float:
    """Exact Pogson flux ratio 10^(0.4 * (mag_faint - mag_bright)); allows negative/zero magnitudes."""
    mb = _check_finite(mag_bright, "mag_bright")
    mf = _check_finite(mag_faint, "mag_faint")
    return 10.0 ** (0.4 * (mf - mb))


def evaluate_counterfactual(
    primary_galaxy_sep_arcsec: float = STAR3_SYSTEM["primary_ned_galaxy"]["sep_arcsec"],
    claimed_sep_arcsec: float = STAR3_SYSTEM["claimed_galaxy_sep_arcsec"],
    companion_sep_arcsec: float = STAR3_SYSTEM["companion_bridge_galaxy"]["sep_arcsec"],
    star_center_unwise_w4: float = STAR3_SYSTEM["star_unwise_w4_center_4px_mean"],
) -> dict[str, Any]:
    """Evaluate H0 (single bright IR galaxy ~10\" away drives >=5% point-PSF bleed) vs H1."""
    sep1 = _check_nonneg_finite(primary_galaxy_sep_arcsec, "primary_galaxy_sep_arcsec")
    sep_c = _check_positive_finite(claimed_sep_arcsec, "claimed_sep_arcsec")
    sep2 = _check_nonneg_finite(companion_sep_arcsec, "companion_sep_arcsec")
    if isinstance(star_center_unwise_w4, bool) or not isinstance(star_center_unwise_w4, (int, float)) or not math.isfinite(star_center_unwise_w4):
        raise ValueError("star_center_unwise_w4 must be a finite real number")

    ov_claimed = gaussian_psf_overlap(sep_c, WISE_W4_FWHM_ARCSEC)
    ov_primary = gaussian_psf_overlap(sep1, WISE_W4_FWHM_ARCSEC)
    ov_companion = gaussian_psf_overlap(sep2, WISE_W4_FWHM_ARCSEC)
    w4_flux_ratio = flux_ratio_from_mag(
        STAR3_SYSTEM["primary_ned_galaxy"]["w4_mag"],
        STAR3_SYSTEM["star_w4_mag"],
    )

    # Preregistered kill condition: H0 ("~10\" IR galaxy") requires primary galaxy within <= 12.0"
    # (within 20% of 10") AND point-source W4 Gaussian overlap >= 5% (0.05).
    h0_falsified = (sep1 > 12.0) or (ov_primary < 0.05)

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
                "Context-failed 1x via strict De Morgan split: the claimed '10\"' single-galaxy "
                "distance is falsified (NED galaxy WISEA J231047.65+292731.8 sits 14.33\" NE, 43% "
                "farther, with only 1.92% point-PSF W4 overlap < 5%), whereas physical extragalactic "
                "bleed IS confirmed (Star #3 unWISE W4 center is negative -3,569, bridged by "
                "extended companion galaxy 2MASXi J2310480+292722 at 11.37\" E with 8.30% overlap). "
                "Maybe in another context a single-galaxy approximation suffices; we cannot know from here."
            ),
            "metrics": {
                "claimed_sep_arcsec": sep_c,
                "primary_galaxy_sep_arcsec": sep1,
                "distance_error_pct": round(((sep1 - sep_c) / sep_c) * 100.0, 2),
                "w4_overlap_at_claimed_10as": round(ov_claimed, 4),
                "w4_overlap_primary_14p33as": round(ov_primary, 4),
                "w4_overlap_companion_11p37as": round(ov_companion, 4),
                "primary_to_star_w4_flux_ratio": round(w4_flux_ratio, 2),
                "star_unwise_w4_center_mean": float(star_center_unwise_w4),
                "star_w4_rchi2": STAR3_SYSTEM["star_w4_rchi2"],
            },
            "de_morgan_split": {
                "physical_extragalactic_bleed_confirmed": star_center_unwise_w4 < 0.0 and ov_companion >= 0.05,
                "single_galaxy_10arcsec_geometry_confirmed": False,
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
        "scope_limit": "Survived only within supplied synthetic galaxy separation.",
        "metrics": {
            "primary_galaxy_sep_arcsec": sep1,
            "w4_overlap_primary": round(ov_primary, 4),
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel PSF-overlap and Star #3 bleed geometry SVG."""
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
        '  <text x="26" y="34" class="title">CF08: Star #3 "10&quot; IR Galaxy" Beam Bleed — Geometry vs. Mechanism Split</text>',
        '  <text x="26" y="52" class="sub">Primary NED galaxy is 14.33&quot; NE (1.92% W4 wing); physical bleed via 11.37&quot; bridge &amp; -3,569 center</text>',
        '  <rect x="786" y="18" width="170" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="871" y="35" text-anchor="middle" font-size="10.5" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x (SPLIT)</text>',
    ]

    # --- Panel A: WISE W4 (12") & W3 (6.5") Gaussian PSF overlap curve ---
    lines.append('  <rect x="24" y="68" width="474" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. WISE W4 (12&quot;) &amp; W3 (6.5&quot;) Point-Source PSF Wing Profile</text>')
    lines.append('  <text x="38" y="106" class="note">exp(-4 ln 2 * (r / FWHM)^2) evaluated at claimed 10&quot;, 11.37&quot; bridge, 14.33&quot; NED</text>')

    px0, px1 = 84, 474
    py0, py1 = 414, 134
    r_max = 18.0

    def sx(r: float) -> float:
        return px0 + (r / r_max) * (px1 - px0)

    def sy(pct: float) -> float:
        return py0 - (pct / 100.0) * (py0 - py1)

    for pct in (0, 20, 40, 60, 80, 100):
        ty = sy(pct)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')
    for rv in (0, 3, 6, 9, 12, 15, 18):
        tx = sx(rv)
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 16}" text-anchor="middle" class="tick">{rv}"</text>')

    # 5% prereg threshold
    y5 = sy(5.0)
    lines.append(f'  <line x1="{px0}" y1="{y5:.1f}" x2="{px1}" y2="{y5:.1f}" stroke="#0f766e" stroke-dasharray="4,3" stroke-width="1.2"/>')
    lines.append(f'  <text x="{px0 + 6}" y="{y5 - 5:.1f}" text-anchor="start" font-size="9.2" font-weight="700" fill="#0f766e">5% PSF bleed threshold</text>')

    w4_pts = " ".join(f"{sx(k*0.2):.1f},{sy(gaussian_psf_overlap(k*0.2, 12.0)*100.0):.1f}" for k in range(91))
    w3_pts = " ".join(f"{sx(k*0.2):.1f},{sy(gaussian_psf_overlap(k*0.2, 6.5)*100.0):.1f}" for k in range(91))
    lines.append(f'  <polyline points="{w3_pts}" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,3"/>')
    lines.append(f'  <polyline points="{w4_pts}" fill="none" stroke="#1d4ed8" stroke-width="2.4"/>')

    # Vertical callouts at 10.0", 11.37", 14.33": draw all stems/circles/leaders first, then opaque pill-backed text
    markers = [
        (10.0, "#dc2626", "Claimed 10.0\"", "14.6%", -6, -34, "end", 138.0),
        (11.37, "#0f766e", "2MASXi 11.37\"", "8.3%", 6, -56, "start", 128.0),
        (14.33, "#b45309", "NED G 14.33\"", "1.9% (<5%)", 72, -38, "end", 150.0),
    ]
    for rv, col, _, _, dx, dy, _, _ in markers:
        ov = gaussian_psf_overlap(rv, 12.0) * 100.0
        mx, my = sx(rv), sy(ov)
        lines.append(f'  <line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{py0}" stroke="{col}" stroke-dasharray="2,2" stroke-width="1.2"/>')
        lines.append(f'  <circle cx="{mx:.1f}" cy="{my:.1f}" r="5" fill="{col}" stroke="#ffffff" stroke-width="1.2"/>')
        lx_end = mx + (dx if abs(dx) <= 12 else 0.0)
        lines.append(f'  <line x1="{mx:.1f}" y1="{my:.1f}" x2="{lx_end:.1f}" y2="{my + dy + 4:.1f}" stroke="{col}" stroke-width="0.9"/>')
    for rv, col, l1, l2, dx, dy, anc, pw in markers:
        ov = gaussian_psf_overlap(rv, 12.0) * 100.0
        mx, my = sx(rv), sy(ov)
        tx = mx + dx
        ty = my + dy
        rx = (tx - pw + 4.0) if anc == "end" else (tx - 4.0)
        lines.append(f'  <rect x="{rx:.1f}" y="{ty - 10.5:.1f}" width="{pw:.1f}" height="14" rx="3" fill="#ffffff" stroke="{col}" stroke-opacity="0.35" stroke-width="0.7"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anc}" font-size="9.0" font-weight="700" fill="{col}">{escape(l1)} ({escape(l2)})</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append('  <line x1="252" y1="150" x2="276" y2="150" stroke="#1d4ed8" stroke-width="2.4"/><text x="282" y="154" class="tick">W4 PSF (12.0" FWHM)</text>')
    lines.append('  <line x1="252" y1="168" x2="276" y2="168" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,3"/><text x="282" y="172" class="tick">W3 PSF (6.5" FWHM)</text>')
    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="448" text-anchor="middle" class="axis">Angular Separation from Star #3 (arcsec)</text>')
    lines.append(f'  <text x="44" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 44 {(py0 + py1)/2:.1f})">Point-Source Gaussian PSF Wing (%)</text>')

    # --- Panel B: Physical De Morgan schematic (unWISE W4 flux + two-galaxy bridge) ---
    lines.append('  <rect x="514" y="68" width="442" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="528" y="90" class="ptitle">B. Measured unWISE W4 Flux Profile &amp; Two-Galaxy Bridge</text>')
    lines.append('  <text x="528" y="106" class="note">Zero intrinsic W4 point source on Star #3 (4 center pixels strictly negative)</text>')

    bx0, bx1 = 584, 932
    by0, by1 = 368, 134
    f_min, f_max = -8000.0, 50000.0

    def syf(val: float) -> float:
        return by0 - ((val - f_min) / (f_max - f_min)) * (by0 - by1)

    y_zero = syf(0.0)
    for fv in (-5000, 0, 10000, 20000, 30000, 40000, 50000):
        ty = syf(fv)
        col = "#334155" if fv == 0 else "#cbd5e1"
        dash = "" if fv == 0 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="{bx1}" y2="{ty:.1f}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{fv//1000}k</text>')

    fbars = [
        ("Star #3 Center\n(4 px mean)", -3569.0, "#dc2626", "-3,569\n(no star W4)"),
        ("W4 Bridge Low\n(11.37\" 2MASXi)", 18690.0, "#0f766e", "+18,690"),
        ("W4 Bridge Peak\n(NE to 14.33\" NED)", 44569.0, "#1d4ed8", "+44,569"),
    ]
    cw = (bx1 - bx0) / len(fbars)
    for i, (lbl, val, col, vtxt) in enumerate(fbars):
        cx = bx0 + (i + 0.5) * cw
        yv = syf(val)
        top = min(yv, y_zero)
        bh = abs(yv - y_zero)
        lines.append(f'  <rect x="{cx - 32:.1f}" y="{top:.1f}" width="64" height="{bh:.1f}" rx="4" fill="{col}"/>')
        vparts = vtxt.split("\n")
        if val >= 0:
            lines.append(f'  <text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" class="val" fill="{col}">{escape(vparts[0])}</text>')
        else:
            lines.append(f'  <text x="{cx:.1f}" y="{top + bh + 13:.1f}" text-anchor="middle" class="val" fill="{col}">{escape(vparts[0])}</text>')
            if len(vparts) > 1:
                lines.append(f'  <text x="{cx:.1f}" y="{top + bh + 25:.1f}" text-anchor="middle" font-size="8.8" fill="{col}">{escape(vparts[1])}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{by0 + 26 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="534" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 534 {(by0 + by1)/2:.1f})">unWISE W4 Linear Flux (counts)</text>')
    lines.append('  <rect x="528" y="424" width="414" height="54" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
    lines.append('  <text x="538" y="441" font-size="9.5" font-weight="700" fill="#1e293b">De Morgan Summary (not(A and B and C)):</text>')
    lines.append('  <text x="538" y="456" class="note">FALSIFIED: "10\" IR galaxy" (primary NED G z=0.0646 is 14.33\" NE, 3.54x W4).</text>')
    lines.append('  <text x="538" y="470" class="note">CONFIRMED: Extragalactic W4 bleed (w4rchi2=1.59; 2MASXi 11.37\" companion).</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: NASA/IPAC NED &amp; IRSA AllWISE; unWISE W3/W4 FITS (2.75"/px); DESI LS-DR10 FITS; Cutri et al. (2013) WISE PSF FWHM.</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF08 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
