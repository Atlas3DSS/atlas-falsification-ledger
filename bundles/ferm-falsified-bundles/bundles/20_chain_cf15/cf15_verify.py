"""Deterministic verification and SVG chart generator for Bundle 20 (CF15).

CROSS-POST SEAM #1 (Post 3 vs. Post 4 direct self-contradiction on Gaia DR3
1227155036451758208, plus Post 4 C1, C4, arm3, arm4):
Post 4 claimed 'almost perfectly achromatic (std_g = 0.111, std_r = 0.111 mag)
... optically thick opaque material, not thin dust' just 6.5 minutes after Post 3
highlighted blue-stronger Gaia chromaticity (9.9% > 8.1% > 7.5%). Live ZTF DR23
same-CCD forensics proves std_r = 0.1112 was created by ONE corrupted frame
(expid 154841694, MJD 59302.4169, chi = 10.94, sharp = +0.877) that dropped two
nearby quiet control stars by +2.40 and +1.70 mag simultaneously. Removing that
single frame restores monotonic chromaticity across 4 observatories (ZTF, ATLAS,
Gaia DR3, and flat NEOWISE W1/W2), matching micron-scale dust (R_V ~ 4-5).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "20_chain_cf15"
CLAIM_ID = "cf15_crosspost_achromatic_contradiction_and_expid154841694"

# Same-CCD bad-frame forensic audit: ZTF DR23 Field 529, CCD 0xf, expid 154841694 (MJD 59302.4169444)
EXPID_154841694_AUDIT: tuple[dict[str, Any], ...] = (
    {
        "role": "Target (1227155036451758208)",
        "is_control": False,
        "qid": "0x3",
        "sep_arcmin": 0.00,
        "delta_mag": 1.8347,
        "chi": 10.935,
        "sharp": 0.877,
        "std_zr_with": 0.11119,
        "std_zr_excl": 0.08911,
        "n_zr": 759,
    },
    {
        "role": "Control 1 (1227155139530973568)",
        "is_control": True,
        "qid": "0x3",
        "sep_arcmin": 0.73,
        "delta_mag": 2.3963,
        "chi": 11.422,
        "sharp": 1.435,
        "std_zr_with": 0.09114,
        "std_zr_excl": 0.01612,
        "n_zr": 713,
    },
    {
        "role": "Control 4 (1228644153152791296)",
        "is_control": True,
        "qid": "0x4",
        "sep_arcmin": 9.31,
        "delta_mag": 1.7010,
        "chi": 7.888,
        "sharp": 0.887,
        "std_zr_with": 0.06643,
        "std_zr_excl": 0.01851,
        "n_zr": 710,
    },
)

# Exact raw multi-observatory inputs from Post 4 raw_results.json & supplementary_diagnostics.json
MULTI_OBSERVATORY_RAW: dict[str, Any] = {
    "ztf_std_zg": 0.11084,
    "ztf_std_zr_with_bad_frame": 0.11119,
    "ztf_std_zr_clean": 0.08911,
    "ztf_std_zi": 0.07007,
    "ztf_deming_dg_dr": 1.2669,
    "ztf_deming_dg_dr_30d_block_ci95": (1.220, 1.329),
    "ztf_deming_di_dr": 0.8074,
    "ztf_bland_altman_corr_gr": 0.6711,
    "ztf_matched_pair_bowl_dg_dr": 1.391,
    "ztf_matched_pair_bowl_di_dr": 0.782,
    "bowl_delta_zg_mag": 0.2262135,
    "bowl_delta_zr_mag": 0.15612225,
    "bowl_delta_zi_mag": 0.11414235,
    "bowl_delta_w1_mag": 0.0215,
    "bowl_delta_w2_mag": 0.0080,
    "atlas_rms_c_mag": 0.0606,
    "atlas_rms_o_mag": 0.0383,
    "gaia_v_bp_pct": 9.887,
    "gaia_v_rp_pct": 7.447,
    "neowise_arm4_lockstep_drops_of_86": 0,
}

# Reference extinction / spot ratios normalized to ZTF r-band (= 1.00)
MODEL_FIVE_BAND_RATIOS: dict[str, tuple[float, float, float, float, float]] = {
    # Band order: zg (475 nm), zr (636 nm), zi (796 nm), W1 (3350 nm), W2 (4600 nm)
    "post4_opaque_achromatic": (1.000, 1.000, 1.000, 1.000, 1.000),
    "ism_thin_dust_wang_chen_2019": (1.431, 1.000, 0.739, 0.046, 0.031),
    "cool_starspot_3900k_dt500k": (1.208, 1.000, 0.853, 0.341, 0.302),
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


def outlier_inflated_std(std_excl: float, delta_mag: float, n_total: int) -> float:
    """Exact sample standard deviation after appending one outlier offset by delta_mag.

    For N - 1 clean observations with sample std s_0 and one point displaced by delta_mag
    from their mean, the exact combined sample variance (ddof = 1) is:
        s_N^2 = ((N - 2) * s_0^2 + ((N - 1) / N) * delta_mag^2) / (N - 1).
    """
    s0 = _check_nonneg_finite(std_excl, "std_excl")
    dm = _check_finite(delta_mag, "delta_mag")
    if isinstance(n_total, bool) or not isinstance(n_total, int) or n_total < 3:
        raise ValueError(f"n_total must be an integer >= 3, got {n_total!r}")
    var_n = ((n_total - 2) * (s0 ** 2) + ((n_total - 1) / float(n_total)) * (dm ** 2)) / float(
        n_total - 1
    )
    return math.sqrt(var_n)


def mag_delta_to_flux_drop_pct(delta_mag: float) -> float:
    """Exact fractional flux drop (%) corresponding to fading by +delta_mag."""
    dm = _check_finite(delta_mag, "delta_mag")
    return (1.0 - (10.0 ** (-0.4 * dm))) * 100.0


def compute_five_band_ratios(
    delta_zg_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_zg_mag"],
    delta_zr_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_zr_mag"],
    delta_zi_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_zi_mag"],
    delta_w1_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_w1_mag"],
    delta_w2_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_w2_mag"],
) -> dict[str, float]:
    """Recompute exact bowl dimming ratios normalized to ZTF r-band."""
    dg = _check_nonneg_finite(delta_zg_mag, "delta_zg_mag")
    dr = _check_positive_finite(delta_zr_mag, "delta_zr_mag")
    di = _check_nonneg_finite(delta_zi_mag, "delta_zi_mag")
    dw1 = _check_nonneg_finite(delta_w1_mag, "delta_w1_mag")
    dw2 = _check_nonneg_finite(delta_w2_mag, "delta_w2_mag")
    return {
        "g_over_r": dg / dr,
        "r_over_r": 1.0,
        "i_over_r": di / dr,
        "w1_over_r": dw1 / dr,
        "w2_over_r": dw2 / dr,
    }


def count_same_ccd_controls_dropped(
    audit_rows: tuple[dict[str, Any], ...] | list[dict[str, Any]] = EXPID_154841694_AUDIT,
    min_delta_mag: float = 1.0,
) -> int:
    """Count same-CCD control stars fading by >= min_delta_mag on the suspect exposure."""
    thresh = _check_positive_finite(min_delta_mag, "min_delta_mag")
    return sum(
        1
        for row in audit_rows
        if bool(row.get("is_control")) and _check_finite(row["delta_mag"], "delta_mag") >= thresh
    )


def evaluate_counterfactual(
    deming_dg_dr: float = MULTI_OBSERVATORY_RAW["ztf_deming_dg_dr"],
    deming_ci_lo: float = MULTI_OBSERVATORY_RAW["ztf_deming_dg_dr_30d_block_ci95"][0],
    bowl_delta_zr_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_zr_mag"],
    bowl_delta_w1_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_w1_mag"],
    bowl_delta_w2_mag: float = MULTI_OBSERVATORY_RAW["bowl_delta_w2_mag"],
    expid_audit_rows: tuple[dict[str, Any], ...] | list[dict[str, Any]] = EXPID_154841694_AUDIT,
    std_zg_clean: float = MULTI_OBSERVATORY_RAW["ztf_std_zg"],
    std_zr_clean: float = MULTI_OBSERVATORY_RAW["ztf_std_zr_clean"],
    std_zi_clean: float = MULTI_OBSERVATORY_RAW["ztf_std_zi"],
) -> dict[str, Any]:
    """Evaluate H0 (achromatic opaque dimming std_g=std_r=0.111 across optical+IR) vs H1."""
    slope = _check_positive_finite(deming_dg_dr, "deming_dg_dr")
    ci_lo = _check_positive_finite(deming_ci_lo, "deming_ci_lo")
    sg = _check_positive_finite(std_zg_clean, "std_zg_clean")
    sr = _check_positive_finite(std_zr_clean, "std_zr_clean")
    si = _check_positive_finite(std_zi_clean, "std_zi_clean")

    ratios = compute_five_band_ratios(
        delta_zr_mag=bowl_delta_zr_mag,
        delta_w1_mag=bowl_delta_w1_mag,
        delta_w2_mag=bowl_delta_w2_mag,
    )
    w1_r = ratios["w1_over_r"]
    w2_r = ratios["w2_over_r"]
    controls_dropped = count_same_ccd_controls_dropped(expid_audit_rows, min_delta_mag=1.0)
    target_row = EXPID_154841694_AUDIT[0]
    std_zr_inflated_analytic = outlier_inflated_std(
        sr, target_row["delta_mag"], target_row["n_zr"]
    )
    atlas_ratio = MULTI_OBSERVATORY_RAW["atlas_rms_c_mag"] / MULTI_OBSERVATORY_RAW["atlas_rms_o_mag"]
    gaia_ratio = MULTI_OBSERVATORY_RAW["gaia_v_bp_pct"] / MULTI_OBSERVATORY_RAW["gaia_v_rp_pct"]

    # Binary kill condition: H0 (achromatic opaque screen 1:1:1:1:1) is falsified if:
    # (1) matched-epoch Deming 30d-block 95% CI lower bound exceeds 1.05 (significantly chromatic), OR
    # (2) contemporaneous IR W1/r dimming ratio falls below 0.50 (fails opaque IR lockstep), OR
    # (3) expid 154841694 is proven a field-wide bad-PSF frame dropping >= 1 same-CCD control star.
    optical_chromatic = ci_lo > 1.05
    ir_non_lockstep = w1_r < 0.50
    bad_frame_proven = controls_dropped >= 1
    h0_falsified = optical_chromatic or ir_non_lockstep or bad_frame_proven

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
                "Context-failed 1x across four independent observatories (ZTF DR23, "
                "ATLAS, Gaia DR3, NEOWISE-R) and cross-post internal consistency: Post 4's "
                "std_g = std_r = 0.111 equality was an artifact of ONE unflagged bad-PSF frame "
                f"(expid 154841694, dropping two same-CCD control stars by +2.40 and +1.70 mag; "
                f"exact 1-outlier variance formula inflates target std_zr from 0.0891 to {std_zr_inflated_analytic:.4f}); "
                "true clean ZTF stds are 0.1108 / 0.0891 / 0.0701, Deming dg/dr = 1.267 "
                "(30d-block 95% CI [1.220, 1.329], >6 sigma above 1.0), ATLAS rms_c/rms_o = 1.58, "
                "Gaia DR3 BP/RP = 1.328 (Post 3's own metric), and NEOWISE W1/W2 is nearly flat "
                "(-1.96% / -0.73%, 0/86 lockstep drops). Opaque achromatic screens are ruled out in "
                "favor of micron-scale dust (R_V ~ 4-5). Maybe in another star opaque occulters exist; "
                "this star is strongly chromatic."
            ),
            "metrics": {
                "std_zg_clean": round(sg, 5),
                "std_zr_with_expid154841694": MULTI_OBSERVATORY_RAW["ztf_std_zr_with_bad_frame"],
                "std_zr_inflated_analytic": round(std_zr_inflated_analytic, 5),
                "std_zr_clean": round(sr, 5),
                "std_zi_clean": round(si, 5),
                "same_ccd_controls_dropped_on_expid154841694": controls_dropped,
                "deming_dg_dr": round(slope, 4),
                "deming_dg_dr_30d_ci_lo": round(ci_lo, 3),
                "atlas_rms_c_over_o": round(atlas_ratio, 3),
                "gaia_v_bp_over_rp_post3": round(gaia_ratio, 3),
                "neowise_w1_flux_drop_pct": round(mag_delta_to_flux_drop_pct(bowl_delta_w1_mag), 2),
                "neowise_w2_flux_drop_pct": round(mag_delta_to_flux_drop_pct(bowl_delta_w2_mag), 2),
                "neowise_w1_over_r_ratio": round(w1_r, 4),
                "neowise_w2_over_r_ratio": round(w2_r, 4),
                "neowise_arm4_lockstep_drops_of_86": 0,
            },
            "cross_post_contradiction": {
                "post3_utc": "2026-12-12T22:14:20Z",
                "post3_claim": "stronger in blue (9.9% BP > 8.1% G > 7.5% RP)",
                "post4_utc": "2026-12-12T22:20:53Z",
                "post4_claim": "almost perfectly achromatic (std_g = 0.111, std_r = 0.111) -> opaque material",
                "resolution": "Post 3's chromaticity was real; Post 4's achromaticity was induced by 1 corrupted ZTF frame (expid 154841694).",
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
        "scope_limit": "Survived only within supplied synthetic achromatic inputs.",
        "metrics": {
            "deming_dg_dr": round(slope, 4),
            "neowise_w1_over_r_ratio": round(w1_r, 4),
            "same_ccd_controls_dropped_on_expid154841694": controls_dropped,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel forensic SVG for Cross-Post Seam #1 (CF15)."""
    W, H = 980, 540
    ratios = compute_five_band_ratios()
    obs_curve = (
        MULTI_OBSERVATORY_RAW["ztf_deming_dg_dr"],
        1.000,
        MULTI_OBSERVATORY_RAW["ztf_deming_di_dr"],
        ratios["w1_over_r"],
        ratios["w2_over_r"],
    )

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 14.8px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 10.8px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #475569; }",
        "    .val { font-size: 9.6px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.3px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF15 (Seam #1): Post 3 Chromaticity vs. Post 4 Artifact Achromaticity (expid 154841694)</text>',
        '  <text x="26" y="52" class="sub">1 unflagged bad-PSF frame inflated std_zr from 0.089 to 0.111; clean ZTF + ATLAS + Gaia + NEOWISE rule out opaque blocks</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Same-CCD bad-frame audit on Target + 2 controls ---
    lines.append('  <rect x="24" y="68" width="452" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Same-CCD Bad-Frame Audit: ZTF expid 154841694</text>')
    lines.append('  <text x="38" y="106" class="note">MJD 59302.42 (CCD 0xf, catflags=0, chi=7.9-11.4): drops target &amp; 2 controls</text>')

    px0, px1 = 86, 456
    py0, py1 = 406, 134
    s_max = 0.13

    def sy(val: float) -> float:
        return py0 - (val / s_max) * (py0 - py1)

    for tv in (0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12):
        ty = sy(tv)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{tv:.2f}</text>')

    y_zg = sy(MULTI_OBSERVATORY_RAW["ztf_std_zg"])
    lines.append(f'  <line x1="{px0}" y1="{y_zg:.1f}" x2="{px1}" y2="{y_zg:.1f}" stroke="#0f766e" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <text x="{px1 - 4}" y="{y_zg - 5:.1f}" text-anchor="end" font-size="9.2" font-weight="700" fill="#0f766e">Target std_zg = 0.1108 mag</text>')

    groups = [
        ("Target zr\n(+1.83m bad)", 0.11119, 0.08911),
        ("Target zi\n(clean)", 0.07007, 0.07007),
        ("Ctrl 1 (0.7')\n(+2.40m bad)", 0.09114, 0.01612),
        ("Ctrl 4 (9.3')\n(+1.70m bad)", 0.06643, 0.01851),
    ]
    gw = (px1 - px0) / len(groups)
    for i, (lbl, s_with, s_excl) in enumerate(groups):
        gx = px0 + (i + 0.5) * gw
        y1 = sy(s_with)
        y2 = sy(s_excl)
        lines.append(f'  <rect x="{gx - 25:.1f}" y="{y1:.1f}" width="22" height="{py0 - y1:.1f}" rx="3" fill="#dc2626"/>')
        lines.append(f'  <rect x="{gx + 3:.1f}" y="{y2:.1f}" width="22" height="{py0 - y2:.1f}" rx="3" fill="#1d4ed8"/>')
        lines.append(f'  <text x="{gx - 14:.1f}" y="{y1 - 5:.1f}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#b91c1c">{s_with:.3f}</text>')
        lines.append(f'  <text x="{gx + 14:.1f}" y="{y2 - 5:.1f}" text-anchor="middle" font-size="8.6" font-weight="700" fill="#1d4ed8">{s_excl:.3f}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{gx:.1f}" y="{py0 + 16 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append('  <rect x="38" y="452" width="12" height="10" rx="2" fill="#dc2626"/><text x="55" y="461" class="tick">With expid 154841694</text>')
    lines.append('  <rect x="206" y="452" width="12" height="10" rx="2" fill="#1d4ed8"/><text x="223" y="461" class="tick">Clean (excl. 1 bad frame)</text>')
    lines.append('  <text x="38" y="479" class="note">Preceding zg frame 1.46 hr earlier was flagged catflags=32768.</text>')
    lines.append(f'  <text x="44" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 44 {(py0 + py1)/2:.1f})">ZTF Photometric Std Dev (mag)</text>')

    # --- Panel B: 5-band dimming law (zg, zr, zi, W1, W2) ---
    lines.append('  <rect x="492" y="68" width="464" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="506" y="90" class="ptitle">B. Five-Band Dimming Law vs. Opaque Screen &amp; Dust Models</text>')
    lines.append('  <text x="506" y="106" class="note">Normalized to ZTF r (636 nm); Deming dg/dr = 1.267 [1.220, 1.329], NEOWISE flat</text>')

    bx0, bx1 = 556, 936
    by0, by1 = 406, 134
    lam_pts = [0.475, 0.636, 0.796, 3.353, 4.603]
    band_lbls = [("zg", "0.48"), ("zr", "0.64"), ("zi", "0.80"), ("W1", "3.35"), ("W2", "4.60")]
    lx_min, lx_max = math.log10(0.40), math.log10(5.6)

    def sx_b(lam: float) -> float:
        return bx0 + ((math.log10(lam) - lx_min) / (lx_max - lx_min)) * (bx1 - bx0)

    def sy_b(rat: float) -> float:
        return by0 - (rat / 1.60) * (by0 - by1)

    for rv in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6):
        ty = sy_b(rv)
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="{bx1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{rv:.1f}</text>')
    for lam, (b_name, b_um) in zip(lam_pts, band_lbls):
        tx = sx_b(lam)
        lines.append(f'  <line x1="{tx:.1f}" y1="{by1}" x2="{tx:.1f}" y2="{by0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{by0 + 14}" text-anchor="middle" font-size="9.5" fill="#334155">{b_name}</text>')
        lines.append(f'  <text x="{tx:.1f}" y="{by0 + 26}" text-anchor="middle" font-size="8.6" fill="#64748b">{b_um}</text>')
    lines.append(f'  <text x="{(bx0 + bx1)/2:.1f}" y="{by0 + 38}" text-anchor="middle" font-size="8.8" fill="#64748b">Band / Effective Wavelength (um, log scale)</text>')

    series = [
        (MODEL_FIVE_BAND_RATIOS["post4_opaque_achromatic"], "#dc2626", ' stroke-dasharray="6,4"', 2.2),
        (MODEL_FIVE_BAND_RATIOS["ism_thin_dust_wang_chen_2019"], "#0f766e", ' stroke-dasharray="4,3"', 2.0),
        (MODEL_FIVE_BAND_RATIOS["cool_starspot_3900k_dt500k"], "#d97706", ' stroke-dasharray="2,3"', 1.9),
        (obs_curve, "#1d4ed8", "", 2.8),
    ]
    for vals, col, dash, sw in series:
        pts = " ".join(f"{sx_b(l):.1f},{sy_b(v):.1f}" for l, v in zip(lam_pts, vals))
        lines.append(f'  <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw}"{dash}/>')

    for i, (l, v) in enumerate(zip(lam_pts, obs_curve)):
        cx, cy = sx_b(l), sy_b(v)
        if i == 0:
            y_lo, y_hi = sy_b(1.220), sy_b(1.329)
            lines.append(f'  <line x1="{cx:.1f}" y1="{y_lo:.1f}" x2="{cx:.1f}" y2="{y_hi:.1f}" stroke="#1d4ed8" stroke-width="2"/>')
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#1d4ed8" stroke="#ffffff" stroke-width="1.2"/>')

    lines.append(f'  <text x="{bx1 - 6:.1f}" y="{sy_b(1.0) - 8:.1f}" text-anchor="end" font-size="9.5" font-weight="700" fill="#b91c1c">Post 4 Opaque Prediction (1:1:1:1:1)</text>')
    w1_cx, w1_cy = sx_b(3.353), sy_b(ratios["w1_over_r"])
    w2_cx, w2_cy = sx_b(4.603), sy_b(ratios["w2_over_r"])
    lines.append(f'  <line x1="{w1_cx:.1f}" y1="{w1_cy:.1f}" x2="{w1_cx - 18:.1f}" y2="{w1_cy - 18:.1f}" stroke="#1d4ed8" stroke-width="0.9"/>')
    lines.append(f'  <line x1="{w2_cx:.1f}" y1="{w2_cy:.1f}" x2="{w2_cx:.1f}" y2="{w2_cy - 54:.1f}" stroke="#1d4ed8" stroke-width="0.9"/>')
    # Opaque white pill backgrounds so no model polyline crosses through callout text
    lines.append(f'  <rect x="{w1_cx - 178:.1f}" y="{w1_cy - 26.5:.1f}" width="162" height="14" rx="3" fill="#ffffff" stroke="#bfdbfe" stroke-width="0.7"/>')
    lines.append(f'  <text x="{w1_cx - 20:.1f}" y="{w1_cy - 16:.1f}" text-anchor="end" font-size="9.0" font-weight="700" fill="#1d4ed8">NEOWISE W1: {ratios["w1_over_r"]:.2f} (-2.0%)</text>')
    lines.append(f'  <rect x="{bx1 - 110:.1f}" y="{w2_cy - 68.5:.1f}" width="108" height="14" rx="3" fill="#ffffff" stroke="#bfdbfe" stroke-width="0.7"/>')
    lines.append(f'  <text x="{bx1 - 6:.1f}" y="{w2_cy - 58:.1f}" text-anchor="end" font-size="9.0" font-weight="700" fill="#1d4ed8">W2: {ratios["w2_over_r"]:.2f} (-0.7%)</text>')

    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="{bx1}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append('  <line x1="508" y1="454" x2="528" y2="454" stroke="#1d4ed8" stroke-width="2.6"/><text x="534" y="458" class="tick">Observed (Deming + NEOWISE)</text>')
    lines.append('  <line x1="704" y1="454" x2="724" y2="454" stroke="#0f766e" stroke-width="2" stroke-dasharray="4,3"/><text x="730" y="458" class="tick">ISM dust (Wang &amp; Chen 2019)</text>')
    lines.append('  <line x1="508" y1="472" x2="528" y2="472" stroke="#dc2626" stroke-width="2" stroke-dasharray="6,4"/><text x="534" y="476" class="tick">Post 4 opaque (1:1:1:1:1)</text>')
    lines.append('  <line x1="704" y1="472" x2="724" y2="472" stroke="#d97706" stroke-width="2" stroke-dasharray="2,3"/><text x="730" y="476" class="tick">Cool starspot (dT=500 K)</text>')
    lines.append(f'  <text x="514" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 514 {(by0 + by1)/2:.1f})">Dimming Amplitude / Delta r</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: IRSA ZTF DR23 &amp; NEOWISE-R; ATLAS Heinze+2018 (1.58x); Gaia DR3 (1.33x); Bland &amp; Altman (1986, Lancet 327, 307); Wang &amp; Chen (2019, ApJ 877, 116).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF15 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
