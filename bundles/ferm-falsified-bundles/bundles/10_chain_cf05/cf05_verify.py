"""Deterministic verification and SVG chart generator for Bundle 10 (CF05).

Counterfactual pair: Two-band mid-IR (WISE W3/W4) Planck blackbody identifiability
and 12-arcsec beam localization for waste-heat anomalies (Post 1 C8 + Arm 3) versus
0-dof inverse-pyrometry degeneracy (recomputed consistently across beta in {0, 1, 2}
using verified Wright et al. 2010 Table 1 constants), 100x PSF area mismatch,
Hot DOG Poisson PPV collapse (Ren et al. 2024), and natural southern AGB/YSO/AGN
pure-BB false positives.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "10_chain_cf05"
CLAIM_ID = "cf05_two_band_wasteheat_identifiability_and_beam_ppv"

HOTDOG_DENSITY_ARCSEC2 = 9.0e-6  # Ren, Garrett & Siemion (2024, arXiv:2405.14921)
N_STARS_SCREENED = 5_000_000
LS_DR10_FWHM_ARCSEC = 1.2
WISE_W4_FWHM_ARCSEC = 12.0

# Physical constants & verified Wright et al. (2010, AJ 140, 1868, Table 1) constants
H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23
SIGMA_SB = 5.670374419e-8
JY_TO_WM2HZ = 1e-26
RIEMANN_ZETA = {4: math.pi ** 4 / 90.0, 5: 1.03692775514337, 6: math.pi ** 6 / 945.0}

WISE_NU_M2_ZP = {
    "W1": (3.3526, 306.681),
    "W2": (4.6028, 170.663),
    "W3": (11.5608, 29.0448),
    "W4": (22.0883, 8.2839),
}
TMASS_ZP = {"J": (1.2350, 1594.0), "H": (1.6620, 1024.0), "Ks": (2.1590, 666.7)}
WRIGHT_T = (100.0, 141.0, 200.0, 283.0, 400.0, 566.0, 800.0, 1131.0)
WRIGHT_FC_W3 = (2.6588, 1.4002, 1.0006, 0.8791, 0.8622, 0.8833, 0.9125, 0.9386)
WRIGHT_FC_W4 = (1.0032, 0.9852, 0.9833, 0.9865, 0.9903, 0.9935, 0.9958, 0.9974)

# Candidate F (Gaia DR3 2956570141274256512) raw photometry from Post 1 raw_results.json
CAND_F_PHOTOMETRY: dict[str, float] = {
    "teff_gspphot": 3674.2615,
    "j_m": 13.801,
    "j_err": 0.027,
    "h_m": 13.172,
    "h_err": 0.033,
    "ks_m": 12.979,
    "ks_err": 0.032,
    "w1_m": 12.752,
    "w1_err": 0.025,
    "w3_m": 11.728,
    "w4_m": 8.498,
}

# Exact Arm 3 (n = 300 real AllWISE clean mid-IR excess point sources, southern polar cap)
ARM3_OBSERVED: dict[str, Any] = {
    "n": 300,
    "beta0_pass_count": 137,
    "beta0_pass_rate": 137 / 300.0,
    "beta1_pass_count": 85,
    "beta1_pass_rate": 85 / 300.0,
    "pos_flips": 58,
    "neg_flips": 6,
    "exact_mcnemar_p": 9.03e-12,
    "gaia_matched_parallax_lt_0p2mas_frac": 173 / 292.0,
    "southern_complexes_count": 118,  # 53 Chamaeleon + 44 SMC + 21 LMC
    "agn_yso_w1w2_ge_0p8_count": 69,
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


def _planck_bnu_jy(lam_um: float, temp_k: float) -> float:
    lm = lam_um * 1e-6
    x = (H_PLANCK * C_LIGHT) / (lm * K_BOLTZ * temp_k)
    return ((2.0 * H_PLANCK * C_LIGHT / (lm ** 3)) / math.expm1(x)) / JY_TO_WM2HZ


def _wright_fc(band: str, temp_k: float) -> float:
    t = max(WRIGHT_T[0], min(WRIGHT_T[-1], temp_k))
    arr = WRIGHT_FC_W3 if band == "W3" else WRIGHT_FC_W4
    lt = math.log(t)
    for i in range(len(WRIGHT_T) - 1):
        if WRIGHT_T[i] <= t <= WRIGHT_T[i + 1]:
            frac = (lt - math.log(WRIGHT_T[i])) / (math.log(WRIGHT_T[i + 1]) - math.log(WRIGHT_T[i]))
            return arr[i] + frac * (arr[i + 1] - arr[i])
    return arr[-1]


def solve_cand_f_two_band_degeneracy() -> list[dict[str, float]]:
    """Compute consistent Wright (2010) Table 1 0-dof solutions on Cand F for beta in {0, 1, 2}."""
    cat = CAND_F_PHOTOMETRY
    t_star = cat["teff_gspphot"]
    # Weighted stellar solid angle fit on J, H, Ks, W1 (identical to post_audit_verification.py)
    num = den = 0.0
    for band, m_key, e_key in (("J", "j_m", "j_err"), ("H", "h_m", "h_err"), ("Ks", "ks_m", "ks_err"), ("W1", "w1_m", "w1_err")):
        lam, f0 = TMASS_ZP[band] if band in TMASS_ZP else WISE_NU_M2_ZP[band]
        f_obs = f0 * (10.0 ** (-0.4 * cat[m_key]))
        f_err = f_obs * math.hypot((math.log(10.0) / 2.5) * cat[e_key], 0.05)
        bn = _planck_bnu_jy(lam, t_star)
        w = 1.0 / (f_err ** 2)
        num += w * f_obs * bn
        den += w * bn * bn
    omega_s = num / den

    lam3, f0_3 = WISE_NU_M2_ZP["W3"]
    lam4, f0_4 = WISE_NU_M2_ZP["W4"]
    f_ex_w3 = f0_3 * (10.0 ** (-0.4 * cat["w3_m"])) - omega_s * _planck_bnu_jy(lam3, t_star)
    f_ex_w4 = f0_4 * (10.0 ** (-0.4 * cat["w4_m"])) - omega_s * _planck_bnu_jy(lam4, t_star)
    target_ratio = f_ex_w3 / f_ex_w4

    nu0 = C_LIGHT / (lam4 * 1e-6)
    f_bol_s = omega_s * (SIGMA_SB / math.pi) * (t_star ** 4)
    results: list[dict[str, float]] = []
    for beta in (0, 1, 2):
        e3 = (lam4 / lam3) ** beta

        def ratio_fn(t_k: float) -> float:
            b3 = e3 * _planck_bnu_jy(lam3, t_k) * _wright_fc("W3", t_k)
            b4 = _planck_bnu_jy(lam4, t_k) * _wright_fc("W4", t_k)
            return b3 / b4

        lo, hi = 40.0, 1131.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if ratio_fn(mid) < target_ratio:
                lo = mid
            else:
                hi = mid
        t_ex = 0.5 * (lo + hi)
        om_ex = (f_ex_w4 / _wright_fc("W4", t_ex)) / _planck_bnu_jy(lam4, t_ex)
        f_bol_ex = (
            om_ex
            * (2.0 * H_PLANCK / (C_LIGHT ** 2))
            * (nu0 ** (-beta))
            * ((K_BOLTZ * t_ex / H_PLANCK) ** (4 + beta))
            * math.gamma(4 + beta)
            * RIEMANN_ZETA[4 + beta]
        )
        gamma_bol_pct = 100.0 * f_bol_ex / (f_bol_s + f_bol_ex)
        pred_w3 = om_ex * e3 * _planck_bnu_jy(lam3, t_ex) * _wright_fc("W3", t_ex)
        pred_w4 = om_ex * _planck_bnu_jy(lam4, t_ex) * _wright_fc("W4", t_ex)
        residual_sq = (pred_w3 - f_ex_w3) ** 2 + (pred_w4 - f_ex_w4) ** 2
        results.append(
            {
                "beta": float(beta),
                "t_ex_k": round(t_ex, 1),
                "gamma_bol_pct": round(gamma_bol_pct, 2),
                "l_ir_lstar_pct": round(100.0 * f_bol_ex / f_bol_s, 2),
                "residual_sq_jy2": residual_sq,
            }
        )
    return results


def psf_area_ratio(coarse_fwhm_arcsec: float, fine_fwhm_arcsec: float) -> float:
    c = _check_positive_finite(coarse_fwhm_arcsec, "coarse_fwhm_arcsec")
    f = _check_positive_finite(fine_fwhm_arcsec, "fine_fwhm_arcsec")
    return (c / f) ** 2


def two_band_dof(n_excess_bands: int, n_free_params: int) -> int:
    if isinstance(n_excess_bands, bool) or not isinstance(n_excess_bands, int) or n_excess_bands < 0:
        raise ValueError("n_excess_bands must be a non-negative integer")
    if isinstance(n_free_params, bool) or not isinstance(n_free_params, int) or n_free_params < 0:
        raise ValueError("n_free_params must be a non-negative integer")
    return n_excess_bands - n_free_params


def hotdog_poisson_ppv(
    radius_arcsec: float,
    n_stars: int = N_STARS_SCREENED,
    sigma_arcsec2: float = HOTDOG_DENSITY_ARCSEC2,
    specificity: float = 0.99,
    n_true_signals: float = 1.0,
) -> dict[str, float]:
    """Expected raw Hot DOG alignments, surviving FPs at specificity, and PPV."""
    r = _check_positive_finite(radius_arcsec, "radius_arcsec")
    if isinstance(n_stars, bool) or not isinstance(n_stars, int) or n_stars <= 0:
        raise ValueError("n_stars must be a positive integer")
    sig = _check_positive_finite(sigma_arcsec2, "sigma_arcsec2")
    spec = _check_prob(specificity, "specificity")
    ntrue = _check_positive_finite(n_true_signals, "n_true_signals")

    raw_expected = n_stars * math.pi * (r ** 2) * sig
    after_filter = raw_expected * (1.0 - spec)
    ppv = ntrue / (ntrue + after_filter)
    return {
        "radius_arcsec": r,
        "raw_alignments": round(raw_expected, 2),
        "after_spec_filter": round(after_filter, 2),
        "ppv": round(ppv, 4),
    }


def evaluate_counterfactual(
    n_excess_bands: int = 2,
    n_free_params: int = 2,
    confusion_radius_arcsec: float = 2.0,
    specificity: float = 0.99,
    natural_interloper_beta0_fpr: float = ARM3_OBSERVED["beta0_pass_rate"],
) -> dict[str, Any]:
    """Evaluate H0 (2-band W3/W4 BB + cutout uniquely identifies waste heat) vs H1."""
    dof = two_band_dof(n_excess_bands, n_free_params)
    ppv_info = hotdog_poisson_ppv(confusion_radius_arcsec, specificity=specificity)
    fpr = _check_prob(natural_interloper_beta0_fpr, "natural_interloper_beta0_fpr")
    area_ratio = psf_area_ratio(WISE_W4_FWHM_ARCSEC, LS_DR10_FWHM_ARCSEC)
    cand_f_deg = solve_cand_f_two_band_degeneracy()

    h0_falsified = (dof <= 0) or (ppv_info["ppv"] < 0.50) or (fpr > 0.10)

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
                "Context-failed 1x in this tested context (broadband WISE W3/W4 2-point excess "
                "fits, 12\" W4 PSF beam confusion, and n = 300 southern AllWISE natural excess "
                "interlopers); note Post 1's own closing caveat ('probably just dust and background "
                "galaxies'). Multi-band mid-IR spectroscopy (e.g. JWST/MIRI LRS/MRS) breaks the "
                "0-dof degeneracy; maybe in that spectroscopic context identification works — we "
                "cannot know from broadband WISE photometry alone."
            ),
            "metrics": {
                "two_band_dof": dof,
                "w4_to_optical_psf_area_ratio": round(area_ratio, 2),
                "cand_f_wright2010_consistent_beta_solutions": [
                    {
                        "beta": int(row["beta"]),
                        "t_ex_k": row["t_ex_k"],
                        "gamma_bol_pct": row["gamma_bol_pct"],
                        "l_ir_lstar_pct": row["l_ir_lstar_pct"],
                    }
                    for row in cand_f_deg
                ],
                "hotdog_r1": hotdog_poisson_ppv(1.0, specificity=specificity),
                "hotdog_r2": ppv_info,
                "hotdog_r3": hotdog_poisson_ppv(3.0, specificity=specificity),
                "hotdog_r6": hotdog_poisson_ppv(6.0, specificity=specificity),
                "arm3_zero_discretion_verdict": "PASS_SCREEN_CONFOUNDED_NATURAL_FPR",
                "arm3_natural_beta0_pass_rate": round(fpr, 4),
                "arm3_natural_beta1_pass_rate": round(ARM3_OBSERVED["beta1_pass_rate"], 4),
                "arm3_parallax_lt_0p2mas_frac": round(ARM3_OBSERVED["gaia_matched_parallax_lt_0p2mas_frac"], 4),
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
        "scope_limit": "Survived only within supplied synthetic multi-band low-FPR inputs.",
        "metrics": {
            "two_band_dof": dof,
            "hotdog_ppv": ppv_info["ppv"],
            "natural_beta0_fpr": round(fpr, 4),
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SVG for CF05 with consistent Wright 2010 table."""
    W, H = 980, 540
    deg_rows_calc = solve_cand_f_two_band_degeneracy()
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.4px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 9.8px; fill: #475569; }",
        "    .val { font-size: 9.5px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.1px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF05: Broadband W3/W4 Waste-Heat Identifiability &amp; Hot DOG Beam-Confusion PPV</text>',
        '  <text x="26" y="52" class="sub">0-dof W3/W4 degeneracy + 100x optical-to-W4 PSF mismatch collapses PPV to 15.0% at 2&quot; and passes 45.7% of natural interlopers</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Hot DOG PPV collapse & raw alignments across radius r = 1..6 arcsec ---
    lines.append('  <rect x="24" y="68" width="460" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Hot DOG Beam-Confusion PPV (N = 5M Stars, 99% Spec)</text>')
    lines.append('  <text x="38" y="106" class="note">WISE W4 (12&quot; FWHM, 113.1 arcsec^2) = 100x optical PSF area (1.2&quot; FWHM)</text>')

    px0, px1 = 84, 460
    py0, py1 = 414, 134

    def sx(r: float) -> float:
        return px0 + ((r - 0.5) / 6.0) * (px1 - px0)

    def sy(ppv_pct: float) -> float:
        return py0 - (ppv_pct / 60.0) * (py0 - py1)

    for p in (0, 10, 20, 30, 40, 50, 60):
        ty = sy(p)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{p}%</text>')
    for r in (1, 2, 3, 4, 5, 6):
        tx = sx(r)
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 16}" text-anchor="middle" class="tick">{r}"</text>')

    y50 = sy(50.0)
    lines.append(f'  <line x1="{px0}" y1="{y50:.1f}" x2="{px1}" y2="{y50:.1f}" stroke="#0f766e" stroke-dasharray="5,4" stroke-width="1.2"/>')
    lines.append(f'  <text x="{px1 - 4}" y="{y50 - 5:.1f}" text-anchor="end" font-size="9.3" font-weight="700" fill="#0f766e">50% majority-true PPV floor</text>')

    curve_pts = []
    for k in range(55):
        r_v = 0.8 + k * 0.1
        ppv_v = hotdog_poisson_ppv(r_v)["ppv"] * 100.0
        curve_pts.append(f"{sx(r_v):.1f},{sy(min(60.0, ppv_v)):.1f}")
    lines.append(f'  <polyline points="{" ".join(curve_pts)}" fill="none" stroke="#dc2626" stroke-width="2.4"/>')

    for r_k, dx, dy, anchor in [(1.0, 10, -8, "start"), (2.0, 10, -8, "start"), (3.0, 10, -10, "start"), (6.0, -8, -12, "end")]:
        info = hotdog_poisson_ppv(r_k)
        cx, cy = sx(r_k), sy(info["ppv"] * 100.0)
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#dc2626" stroke="#ffffff" stroke-width="1.2"/>')
        lines.append(
            f'  <text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" font-size="9.3" font-weight="700" fill="#b91c1c">{info["ppv"]*100:.1f}% ({info["raw_alignments"]:.0f} raw)</text>'
        )

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="448" text-anchor="middle" class="axis">Confusion Radius r (arcsec; W4 FWHM = 12&quot;)</text>')
    lines.append(f'  <text x="44" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 44 {(py0 + py1)/2:.1f})">Positive Predictive Value (1 true / 5M stars)</text>')
    lines.append('  <text x="38" y="476" class="note">JWST/MIRI resolved Hephaistos D &amp; E at ~1&quot; offset (Zackrisson+2026).</text>')

    # --- Panel B: Consistent Wright 2010 0-dof beta degeneracy & Arm 3 natural interloper FPR ---
    lines.append('  <rect x="500" y="68" width="456" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="514" y="90" class="ptitle">B. 0-dof Dust Degeneracy &amp; Arm 3 Natural Interloper FPR</text>')
    lines.append('  <text x="514" y="106" class="note">n = 300 AllWISE southern excess sources (59.2% parallax &lt; 0.2 mas)</text>')

    # Top table box: Consistent Wright (2010) Table 1 recomputation for all 3 beta values (strictly inside x <= 942)
    lines.append('  <rect x="514" y="118" width="428" height="108" rx="5" fill="#ffffff" stroke="#cbd5e1"/>')
    lines.append('  <text x="524" y="136" font-size="10.2" font-weight="700" fill="#1e293b">Exact 0-dof Cand F Fits (Wright 2010 Table 1, W3 &amp; W4):</text>')
    lbls = ("Pure BB (beta=0)", "Thin Dust (beta=1)", "Small Grain (beta=2)")
    for i, (mlbl, row) in enumerate(zip(lbls, deg_rows_calc)):
        y = 156 + i * 21
        lines.append(f'  <text x="524" y="{y}" class="tick">{escape(mlbl)}</text>')
        lines.append(f'  <text x="676" y="{y}" class="val">T={row["t_ex_k"]:.1f} K</text>')
        lines.append(f'  <text x="756" y="{y}" class="val">g={row["gamma_bol_pct"]:.2f}%</text>')
        lines.append(f'  <text x="934" y="{y}" text-anchor="end" font-size="9.2" font-weight="700" fill="#b91c1c">chi2=0 (0 dof)</text>')

    bx0, bx1 = 562, 932
    by0, by1 = 410, 248
    for pct in (0, 20, 40, 60):
        ty = by0 - (pct / 60.0) * (by0 - by1)
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="{bx1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')
    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="{bx1}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')

    y10 = by0 - (10.0 / 60.0) * (by0 - by1)

    bdata = [
        ("Pure BB (beta=0)\nNatural AGB/YSO/AGN", 45.67, "#dc2626", "45.7% (137/300)"),
        ("Single-T Dust (beta=1)\nSame 300 Sources", 28.33, "#1d4ed8", "28.3% (85/300)"),
        ("Extragalactic / Giant\n(plx < 0.2 mas)", 59.25, "#d97706", "59.2% (173/292)"),
    ]
    cw = (bx1 - bx0) / len(bdata)
    for i, (lbl, val, col, vtxt) in enumerate(bdata):
        cx = bx0 + (i + 0.5) * cw
        bh = (val / 60.0) * (by0 - by1)
        top = by0 - bh
        lines.append(f'  <rect x="{cx - 34:.1f}" y="{top:.1f}" width="68" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" class="val" fill="{col}">{escape(vtxt)}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{by0 + 16 + li*12}" text-anchor="middle" class="tick">{escape(part)}</text>')

    # Emit 10% FPR ceiling line & opaque pill AFTER bars (zero z-order occlusion)
    lines.append(f'  <line x1="{bx0}" y1="{y10:.1f}" x2="{bx1}" y2="{y10:.1f}" stroke="#0f766e" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <rect x="{bx1 - 128:.1f}" y="{y10 - 17:.1f}" width="124" height="14" rx="3" fill="#ffffff" stroke="#99f6e4" stroke-width="0.8"/>')
    lines.append(f'  <text x="{bx1 - 8:.1f}" y="{y10 - 6.5:.1f}" text-anchor="end" font-size="9.0" font-weight="700" fill="#0f766e">10% max FPR ceiling</text>')

    # Wrapped concise note strictly inside Panel B (x <= 944)
    lines.append('  <text x="514" y="464" class="note">Arm 3 PASS_SCREEN reflects optically thick AGB/YSO/AGN FP rate,</text>')
    lines.append('  <text x="514" y="478" class="note">not Dyson-swarm specificity (consistent Wright 2010 Table 1 fits).</text>')
    lines.append(f'  <text x="524" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 524 {(by0 + by1)/2:.1f})">Arm 3 Share (%)</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: Ren, Garrett &amp; Siemion (2024, arXiv:2405.14921, Hot DOG Sigma=9e-6/arcsec^2); Zackrisson+2026 (arXiv:2607.09460); Wright+2010 (AJ 140, 1868); Gaia DR3 x AllWISE Arm 3.</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF05 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
