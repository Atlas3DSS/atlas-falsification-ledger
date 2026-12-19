"""Deterministic verification and SVG chart generator for Bundle 18 (CF13).

Counterfactual pair: Post 3 causal claim 'stronger in blue = occulting material'
(9.9% BP > 8.1% G > 7.5% RP proves optical dimming by occulting material; C05 +
arm1 + arm3 + TESS Sector 50) versus cool-starspot Planck chromaticity (100% FP
on arm1), ZTF 7.4-yr brightening wave (Cody M < +0.25), and flat TESS S50
photometry (2,141 cadences, 0.30% RMS, 0 dips > 5 sigma).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "18_chain_cf13"
CLAIM_ID = "cf13_blue_dominant_scatter_occultation_rule"

# Physical constants for exact Planck passband check (BP=505 nm, G=622 nm, RP=773 nm)
H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23

ARM1_CHROMATICITY: dict[str, Any] = {
    "n_total": 500,
    "pos_flips": 250,
    "neg_flips": 250,
    "exact_mcnemar_p": 1.0,
    "dust_trigger_rate": 1.0,
    "starspot_false_positive_rate": 1.0,
    "observed_bp_over_rp": 9.887 / 7.447,  # 1.3276
    "spot_3500k_on_3910k_bp_over_rp": 1.31,
    "spot_3500k_on_4171k_bp_over_rp": 1.247,
    "ccm89_dust_median_bp_over_rp": 1.606,
}

# Verified TESS Sector 50 SPOC PDCSAP_FLUX daily medians (2,141 good cadences, 10-min cadence)
TESS_S50_DAILY: tuple[tuple[int, float, float, float], ...] = (
    (0, 1.00162, 0.99718, 1.01124),
    (4, 1.00151, 0.99548, 1.00600),
    (5, 0.99913, 0.99348, 1.00614),
    (6, 0.99996, 0.99450, 1.01230),
    (7, 0.99999, 0.99335, 1.00550),
    (8, 1.00030, 0.99522, 1.00588),
    (9, 0.99947, 0.99336, 1.00387),
    (10, 1.00046, 0.99516, 1.00575),
    (11, 1.00323, 0.99788, 1.00805),
    (12, 1.00222, 0.99643, 1.00810),
    (13, 0.99948, 0.99653, 1.00387),
    (20, 0.99960, 0.99347, 1.00626),
    (21, 1.00044, 0.99350, 1.00611),
    (22, 0.99925, 0.99492, 1.00564),
    (23, 0.99735, 0.99060, 1.00209),
    (24, 0.99601, 0.98742, 1.00363),
    (25, 1.00035, 0.99464, 1.00674),
    (26, 1.00674, 1.00122, 1.01461),
)

TESS_SUMMARY: dict[str, Any] = {
    "n_good_cadences": 2141,
    "time_span_days": 26.223,
    "flux_rms_pct": 0.299,
    "dips_gt_5sig": 0,
    "cody_m_asymmetry": -0.0804,
}

# Exact per-band ZTF DR23 Cody M asymmetry from Post 3 raw_results.json (ztf_lightcurve.bands).
# Note: zr (+0.2333) includes corrupted bad-PSF frame expid 154841694 and still lies below the +0.25 dipper cutoff.
ZTF_CODY_M_BY_BAND: dict[str, float] = {
    "zg": -0.3160,
    "zr": 0.2333,
    "zi": -0.6235,
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def planck_b_lambda(lambda_nm: float, temp_k: float) -> float:
    lam = _check_positive_finite(lambda_nm, "lambda_nm") * 1e-9
    t = _check_positive_finite(temp_k, "temp_k")
    x = (H_PLANCK * C_LIGHT) / (lam * K_BOLTZ * t)
    return (2.0 * H_PLANCK * C_LIGHT ** 2) / ((lam ** 5) * math.expm1(x))


def starspot_bp_over_rp_ratio(t_phot_k: float, t_spot_k: float) -> float:
    """Exact linear-regime BP/RP fractional amplitude ratio for a cool starspot."""
    tp = _check_positive_finite(t_phot_k, "t_phot_k")
    ts = _check_positive_finite(t_spot_k, "t_spot_k")
    if ts >= tp:
        raise ValueError("t_spot_k must be strictly cooler than t_phot_k")
    c_bp = 1.0 - planck_b_lambda(505.0, ts) / planck_b_lambda(505.0, tp)
    c_rp = 1.0 - planck_b_lambda(773.0, ts) / planck_b_lambda(773.0, tp)
    return c_bp / c_rp


def evaluate_counterfactual(
    starspot_fpr: float = ARM1_CHROMATICITY["starspot_false_positive_rate"],
    tess_dips_gt_5sig: int = TESS_SUMMARY["dips_gt_5sig"],
    ztf_cody_m_by_band: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Evaluate H0 ('stronger in blue = occulting material' proves optical dimming) vs H1."""
    if isinstance(starspot_fpr, bool) or not isinstance(starspot_fpr, (int, float)) or not math.isfinite(starspot_fpr) or not (0.0 <= starspot_fpr <= 1.0):
        raise ValueError("starspot_fpr must lie in [0, 1]")
    if isinstance(tess_dips_gt_5sig, bool) or not isinstance(tess_dips_gt_5sig, int) or tess_dips_gt_5sig < 0:
        raise ValueError("tess_dips_gt_5sig must be a non-negative integer")
    band_m = dict(ZTF_CODY_M_BY_BAND if ztf_cody_m_by_band is None else ztf_cody_m_by_band)
    if not band_m:
        raise ValueError("ztf_cody_m_by_band must be non-empty")
    validated_m: dict[str, float] = {}
    for b, val in band_m.items():
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError(f"Cody M for band {b!r} must be finite")
        validated_m[str(b)] = float(val) + 0.0
    ztf_max_cody_m = max(validated_m.values())

    spot_ratio_3910 = starspot_bp_over_rp_ratio(3910.0, 3500.0)
    spot_ratio_4171 = starspot_bp_over_rp_ratio(4171.0, 3500.0)

    # Binary kill condition: H0 is falsified if cool starspots trigger BP > G > RP at FPR > 0.10
    # OR real light curves show non-dipper morphology (Cody M < +0.25 across ZTF & 0 TESS >5 sigma dips).
    rule_non_identifiable = starspot_fpr > 0.10
    no_dipper_morphology = (ztf_max_cody_m < 0.25) and (tess_dips_gt_5sig == 0)
    h0_falsified = rule_non_identifiable or no_dipper_morphology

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
                "Context-failed 1x in this tested context (K-dwarf cool-starspot Planck physics "
                "arm1 n=500, ZTF 7.4-yr light curves, and TESS Sector 50 2,141 cadences): cool "
                "starspots produce BP > G > RP 100% of the time (250/250, p=1.0), Gaia v_g is "
                "unsigned RMS scatter, ZTF shows a smooth 2021-2025 brightening wave (-0.272 mag; "
                "exact Cody M zg=-0.3160, zr=+0.2333 [including bad-PSF outlier expid 154841694], "
                "zi=-0.6235, all < +0.25), and TESS S50 is flat to 0.30% RMS with 0 dips >5 sigma. "
                "Note audit disclosure: frozen arm3 paired sorted order statistics (p=3.44e-13 invalid "
                "as i.i.d. McNemar); falsification stands independently on arm1, Cody M, and TESS S50. "
                "Maybe in another star with asymmetric dipper skewness blue-dominant dimming identifies "
                "dust occultation; it fails as a standalone rule here."
            ),
            "metrics": {
                "arm1_starspot_fpr": starspot_fpr,
                "observed_bp_over_rp": round(ARM1_CHROMATICITY["observed_bp_over_rp"], 3),
                "planck_spot_3500k_on_3910k_bp_over_rp": round(spot_ratio_3910, 3),
                "planck_spot_3500k_on_4171k_bp_over_rp": round(spot_ratio_4171, 3),
                "ccm89_dust_median_bp_over_rp": ARM1_CHROMATICITY["ccm89_dust_median_bp_over_rp"],
                "ztf_2021_to_2025_zg_brightening_mag": -0.272,
                "ztf_cody_m_by_band": validated_m,
                "ztf_max_cody_m": round(ztf_max_cody_m, 4),
                "tess_s50_n_cadences": TESS_SUMMARY["n_good_cadences"],
                "tess_s50_rms_pct": TESS_SUMMARY["flux_rms_pct"],
                "tess_s50_dips_gt_5sig": tess_dips_gt_5sig,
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
        "scope_limit": "Survived only within supplied synthetic low-FPR dipper inputs.",
        "metrics": {
            "arm1_starspot_fpr": starspot_fpr,
            "tess_s50_dips_gt_5sig": tess_dips_gt_5sig,
            "ztf_cody_m_by_band": validated_m,
            "ztf_max_cody_m": round(ztf_max_cody_m, 4),
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel starspot degeneracy + TESS S50 SVG for CF13."""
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
        '  <text x="26" y="34" class="title">CF13: "Stronger in Blue = Occulting Material" — Starspot Degeneracy &amp; TESS Sector 50</text>',
        '  <text x="26" y="52" class="sub">Cool starspots trigger BP &gt; G &gt; RP 100% of the time (250/250); TESS Sector 50 is flat to 0.30% RMS with 0 dips &gt; 5 sigma</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: BP/RP chromatic ratio comparison (Target vs Starspot vs Dust) ---
    lines.append('  <rect x="24" y="68" width="460" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Gaia BP/RP Amplitude Ratio: Starspots Match Target</text>')
    lines.append('  <text x="38" y="106" class="note">Every model with ratio &gt; 1.0 triggers Post 3\'s rule (arm1 FPR = 100%, p = 1.0)</text>')

    px0, px1 = 92, 464
    py0, py1 = 414, 134
    r_min, r_max = 0.9, 1.8

    def sy(r: float) -> float:
        return py0 - ((r - r_min) / (r_max - r_min)) * (py0 - py1)

    for rv in (1.0, 1.2, 1.4, 1.6, 1.8):
        ty = sy(rv)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{rv:.1f}</text>')

    spot_3910 = starspot_bp_over_rp_ratio(3910.0, 3500.0)
    spot_4171 = starspot_bp_over_rp_ratio(4171.0, 3500.0)
    bars = [
        ("Observed\nGaia DR3", 1.328, "#1d4ed8", "1.328"),
        ("Starspot 3500K\non 3910 K", spot_3910, "#d97706", f"{spot_3910:.3f}"),
        ("Starspot 3500K\non 4171 K", spot_4171, "#d97706", f"{spot_4171:.3f}"),
        ("CCM89 ISM\nDust Median", 1.606, "#0f766e", "1.606"),
    ]
    cw = (px1 - px0) / len(bars)
    for i, (lbl, val, col, vtxt) in enumerate(bars):
        cx = px0 + (i + 0.5) * cw
        top = sy(val)
        bh = py0 - top
        lines.append(f'  <rect x="{cx - 26:.1f}" y="{top:.1f}" width="52" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" class="val" fill="{col}">{vtxt}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{py0 + 16 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    # Emit BP/RP > 1.0 rule threshold line & wide opaque pill AFTER bars (zero occlusion; >=10 px inner margin)
    y10 = sy(1.0)
    lines.append(f'  <line x1="{px0}" y1="{y10:.1f}" x2="{px1}" y2="{y10:.1f}" stroke="#dc2626" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <rect x="170.0" y="{y10 - 17:.1f}" width="292.0" height="14" rx="3" fill="#ffffff" stroke="#fecaca" stroke-width="0.8"/>')
    lines.append(f'  <text x="{px1 - 8:.1f}" y="{y10 - 6.5:.1f}" text-anchor="end" font-size="8.9" font-weight="700" fill="#b91c1c">Rule trigger: BP/RP &gt; 1.0 (all models exceed 1.0)</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="48" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 48 {(py0 + py1)/2:.1f})">Variability Amplitude Ratio (v_BP / v_RP)</text>')
    lines.append('  <text x="38" y="476" class="note">ZTF color slope d(g-r)/dg = +0.225 also matches 3500 K starspot (+0.217).</text>')

    # --- Panel B: TESS Sector 50 SPOC PDCSAP_FLUX 26.2-day light curve ---
    lines.append('  <rect x="500" y="68" width="456" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="514" y="90" class="ptitle">B. TESS Sector 50 Space Photometry (2,141 Cadences, 26.2 d)</text>')
    lines.append('  <text x="514" y="106" class="note">Flat to 0.30% RMS (0 dips &gt; 5 sigma, Cody M = -0.080) vs. 8-10% dimming claim</text>')

    tx0, tx1 = 566, 934
    ty0, ty1 = 414, 134
    f_min, f_max = 0.90, 1.03

    def sx_t(day: float) -> float:
        return tx0 + (day / 27.0) * (tx1 - tx0)

    def sy_t(flux: float) -> float:
        return ty0 - ((flux - f_min) / (f_max - f_min)) * (ty0 - ty1)

    for fv in (0.90, 0.92, 0.94, 0.96, 0.98, 1.00, 1.02):
        ty = sy_t(fv)
        col = "#334155" if abs(fv - 1.0) < 1e-6 else "#cbd5e1"
        dash = "" if abs(fv - 1.0) < 1e-6 else ' stroke-dasharray="3,3"'
        lines.append(f'  <line x1="{tx0}" y1="{ty:.1f}" x2="{tx1}" y2="{ty:.1f}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{tx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{fv:.2f}</text>')
    for dv in (0, 5, 10, 15, 20, 25):
        tx = sx_t(dv)
        lines.append(f'  <line x1="{tx:.1f}" y1="{ty1}" x2="{tx:.1f}" y2="{ty0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{ty0 + 16}" text-anchor="middle" class="tick">Day {dv}</text>')

    # Shaded -8% to -10% claimed optical dimming band & TESS orbit downlink gap (all overlays BEFORE text!)
    y_92 = sy_t(0.92)
    y_90 = sy_t(0.90)
    lines.append(f'  <rect x="{tx0}" y="{y_92:.1f}" width="{tx1 - tx0}" height="{y_90 - y_92:.1f}" fill="#fef2f2" opacity="0.8"/>')
    gx1, gx2 = sx_t(13.5), sx_t(19.5)
    lines.append(f'  <rect x="{gx1:.1f}" y="{ty1}" width="{gx2 - gx1:.1f}" height="{ty0 - ty1}" fill="#e2e8f0" opacity="0.45"/>')
    lines.append(f'  <line x1="{tx0}" y1="{y_92:.1f}" x2="{tx1}" y2="{y_92:.1f}" stroke="#dc2626" stroke-dasharray="5,4" stroke-width="1.2"/>')
    lines.append(f'  <text x="{tx1 - 6}" y="{y_92 + 15:.1f}" text-anchor="end" font-size="9.3" font-weight="700" fill="#b91c1c">Claimed 8-10% optical dimming depth (0 TESS dips)</text>')
    lines.append(f'  <text x="{(gx1 + gx2)/2:.1f}" y="276" text-anchor="middle" font-size="8.8" fill="#64748b">Downlink gap</text>')

    # Plot daily min-max range bars + median markers
    seg1 = [row for row in TESS_S50_DAILY if row[0] <= 13]
    seg2 = [row for row in TESS_S50_DAILY if row[0] >= 20]
    for seg in (seg1, seg2):
        pts = " ".join(f"{sx_t(d):.1f},{sy_t(med):.1f}" for d, med, _, _ in seg)
        lines.append(f'  <polyline points="{pts}" fill="none" stroke="#1d4ed8" stroke-width="2.2"/>')
        for d, med, fmin_d, fmax_d in seg:
            cx = sx_t(d)
            lines.append(f'  <line x1="{cx:.1f}" y1="{sy_t(fmax_d):.1f}" x2="{cx:.1f}" y2="{sy_t(fmin_d):.1f}" stroke="#60a5fa" stroke-width="2.2"/>')
            lines.append(f'  <circle cx="{cx:.1f}" cy="{sy_t(med):.1f}" r="3.4" fill="#1d4ed8"/>')

    lines.append(f'  <line x1="{tx0}" y1="{ty0}" x2="{tx1}" y2="{ty0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{tx0}" y1="{ty1}" x2="{tx0}" y2="{ty0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{(tx0 + tx1)/2:.1f}" y="448" text-anchor="middle" class="axis">TESS Sector 50 Elapsed Time (Days, TIC 310417927)</text>')
    lines.append(f'  <text x="522" y="{(ty0 + ty1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 522 {(ty0 + ty1)/2:.1f})">Normalized PDCSAP Flux</text>')
    lines.append('  <text x="514" y="476" class="note">ZTF DR23 Cody M: zg=-0.316, zr=+0.233 (incl. 1 bad frame), zi=-0.624 (&lt;0.25).</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: MAST TESS-SPOC Sector 50 (TIC 310417927); IRSA ZTF DR23 (551 zg, 759 zr, 160 zi); ESA Gaia DR3; Barber &amp; Mann (2023, ApJ 953, 127).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF13 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
