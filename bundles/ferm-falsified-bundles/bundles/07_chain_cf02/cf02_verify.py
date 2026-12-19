"""Deterministic verification and SVG chart generator for Bundle 07 (CF02).

Counterfactual pair: Near-IR-only monochromatic Planck blackbody photosphere
fidelity on cool M-dwarfs (Post 1 Candidate I Gaia DR3 3854090071297359616 and
n = 500 live Gaia DR3 x 2MASS x AllWISE M-dwarf benchmark) versus Gaia Teff,
Wright et al. (2010) bandpass color corrections, and Korn et al. (2026)
Hephaistos III calibrated M-dwarf atmospheres.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "07_chain_cf02"
CLAIM_ID = "cf02_mdwarf_nir_planck_photosphere_bias"

# Consistent metric across all 5 models: L_IR / L* = f = gamma / (1 - gamma)
CAND_I: dict[str, Any] = {
    "gaia_source_id": "3854090071297359616",
    "distance_ly_claimed": 553.0,
    "distance_ly_gaia": 553.38,
    "bp_rp": 2.82,
    "wise_ph_qual": "AACB",
    "w3_snr": 2.42,
    "w4_snr": 3.33,
    "pm_offset_arcsec": 0.074,
    "gaia_neighbor_11p55as_id": "3854090071297428864",
    "gaia_neighbor_11p55as_g": 20.17,
    "models": {
        "post1_claimed": {"t_star_k": 3900.0, "w4_ratio": 65.0, "t_ds_k": 125.0, "gamma_pct": 6.30, "l_ir_lstar_pct": 6.72},
        "naive_bb_nir_w1w2": {"t_star_k": 3865.0, "w4_ratio": 64.93, "t_ds_k": 125.1, "gamma_pct": 6.49, "l_ir_lstar_pct": 6.94},
        "gaia_teff_mono_bb": {"t_star_k": 3327.1, "w4_ratio": 53.88, "t_ds_k": 120.6, "gamma_pct": 8.52, "l_ir_lstar_pct": 9.31},
        "true_wright2010_gaia_teff": {"t_star_k": 3327.1, "w4_ratio": 53.59, "t_ds_k": 97.5, "gamma_pct": 12.464, "l_ir_lstar_pct": 14.239},
        "hephaistos_iii_korn2026": {"t_star_k": 3254.0, "t_star_err_k": 44.0, "t_ds_k": 99.0, "t_ds_err_k": 20.0, "l_ir_lstar_pct": 14.70, "l_ir_lstar_err_pct": 4.6},
    },
}

ARM2_MDWARF_BENCHMARK: dict[str, Any] = {
    "n_mdwarfs": 500,
    "single_bb_hit_rate_0p15mag": 0.232,
    "single_bb_hit_rate_3100_3300k": 0.145,
    "single_bb_iqr_mag": 0.520,
    "single_bb_median_flux_bias": -0.0182,
    "empirical_ks_minus_0p42_hit_rate": 0.844,
    "empirical_ks_minus_0p42_iqr_mag": 0.147,
    "actual_median_ks_minus_w3_mag": 0.4195,
    "frozen_miscalibrated_ks_0p20_hit_rate": 0.278,
    "frozen_miscalibrated_ks_0p20_bias": -0.183,
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def _check_unit_prob(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f < 0.0 or f > 1.0:
        raise ValueError(f"{name} must lie in [0, 1], got {val!r}")
    return f + 0.0


def gamma_pct_to_l_ir_lstar_pct(gamma_pct: float) -> float:
    """Convert covering fraction gamma = L_IR/(L* + L_IR) (%) to L_IR/L* (%)."""
    g = _check_positive_finite(gamma_pct, "gamma_pct")
    if g >= 100.0:
        raise ValueError("gamma_pct must be strictly < 100")
    frac = g / 100.0
    return 100.0 * frac / (1.0 - frac)


def bolometric_luminosity_bias_factor(t_claimed_k: float, t_true_k: float) -> float:
    """Exact Stefan-Boltzmann (T_claimed / T_true)^4 deflation factor on L_IR/L*."""
    tc = _check_positive_finite(t_claimed_k, "t_claimed_k")
    tt = _check_positive_finite(t_true_k, "t_true_k")
    return (tc / tt) ** 4


def relative_error_fraction(claimed: float, reference: float) -> float:
    c = _check_positive_finite(claimed, "claimed")
    r = _check_positive_finite(reference, "reference")
    return abs(c - r) / r


def evaluate_counterfactual(
    t_claimed_k: float = CAND_I["models"]["post1_claimed"]["t_star_k"],
    t_gaia_k: float = CAND_I["models"]["gaia_teff_mono_bb"]["t_star_k"],
    gamma_claimed_pct: float = CAND_I["models"]["post1_claimed"]["gamma_pct"],
    gamma_wright_pct: float = CAND_I["models"]["true_wright2010_gaia_teff"]["gamma_pct"],
    w3_snr: float = CAND_I["w3_snr"],
    single_bb_hit_rate: float = ARM2_MDWARF_BENCHMARK["single_bb_hit_rate_0p15mag"],
    empirical_hit_rate: float = ARM2_MDWARF_BENCHMARK["empirical_ks_minus_0p42_hit_rate"],
) -> dict[str, Any]:
    """Evaluate H0 (NIR-only Planck BB accurately recovers M-dwarf T* and gamma) vs H1."""
    tc = _check_positive_finite(t_claimed_k, "t_claimed_k")
    tg = _check_positive_finite(t_gaia_k, "t_gaia_k")
    gc = _check_positive_finite(gamma_claimed_pct, "gamma_claimed_pct")
    gw = _check_positive_finite(gamma_wright_pct, "gamma_wright_pct")
    if gc >= 100.0 or gw >= 100.0:
        raise ValueError("gamma percentages must be strictly < 100")
    snr3 = _check_positive_finite(w3_snr, "w3_snr")
    bb_hr = _check_unit_prob(single_bb_hit_rate, "single_bb_hit_rate")
    emp_hr = _check_unit_prob(empirical_hit_rate, "empirical_hit_rate")

    t_err_k = tc - tg
    gamma_rel_err = relative_error_fraction(gc, gw)
    sb_bias = bolometric_luminosity_bias_factor(tc, tg)

    t_fail = abs(t_err_k) > 150.0
    gamma_fail = gamma_rel_err > 0.35
    w3_fail = snr3 < 3.0
    pop_fail = (bb_hr < 0.50) and (bb_hr < emp_hr)
    h0_falsified = t_fail or gamma_fail or w3_fail or pop_fail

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
                "Context-failed 1x in this tested context (cool M-dwarf photospheres "
                "affected by the 1.6 um H- opacity minimum, Candidate I Gaia DR3 "
                "3854090071297359616, and n = 500 Gaia DR3 x AllWISE M-dwarfs); "
                "near-IR blackbody fits remain closer on hotter FGK stars with weak molecular "
                "absorption. Maybe in another context it works; we cannot know from here."
            ),
            "metrics": {
                "cand_i_t_claimed_k": tc,
                "cand_i_t_gaia_k": tg,
                "cand_i_t_error_k": round(t_err_k, 1),
                "cand_i_t_error_vs_korn2026_k": round(tc - 3254.0, 1),
                "stefan_boltzmann_t4_factor": round(sb_bias, 3),
                "cand_i_gamma_claimed_pct": gc,
                "cand_i_gamma_true_wright2010_pct": gw,
                "cand_i_l_ir_lstar_claimed_pct": round(gamma_pct_to_l_ir_lstar_pct(gc), 2),
                "cand_i_l_ir_lstar_true_wright2010_pct": round(gamma_pct_to_l_ir_lstar_pct(gw), 2),
                "cand_i_gamma_rel_error": round(gamma_rel_err, 4),
                "cand_i_w3_snr": snr3,
                "arm2_single_bb_hit_rate": bb_hr,
                "arm2_empirical_ks_0p42_hit_rate": emp_hr,
                "arm2_single_bb_iqr_mag": ARM2_MDWARF_BENCHMARK["single_bb_iqr_mag"],
                "arm2_empirical_iqr_mag": ARM2_MDWARF_BENCHMARK["empirical_ks_minus_0p42_iqr_mag"],
            },
            "failed_predicates": {
                "teff_within_150k": not t_fail,
                "gamma_within_35pct": not gamma_fail,
                "w3_snr_ge_3": not w3_fail,
                "mdwarf_pop_hit_rate_ge_50pct": not pop_fail,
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
        "scope_limit": "Survived only within the supplied synthetic parameters.",
        "metrics": {
            "cand_i_t_error_k": round(t_err_k, 1),
            "cand_i_gamma_rel_error": round(gamma_rel_err, 4),
            "arm2_single_bb_hit_rate": bb_hr,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SVG for CF02 using uniform L_IR / L* metric."""
    W, H = 980, 540
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.2px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 9.8px; fill: #475569; }",
        "    .val { font-size: 9.5px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.1px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF02: NIR-Only Blackbody Photosphere Bias on Cool M-Dwarfs (Candidate I &amp; n = 500)</text>',
        '  <text x="26" y="52" class="sub">1.6 um H- opacity minimum inflates T* by +573 to +646 K, cutting inferred L_IR/L* in half and failing 76.8% of M-dwarfs</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Candidate I T* and uniform L_IR / L* across all 5 models ---
    lines.append('  <rect x="24" y="68" width="466" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Candidate I (3854090071297359616): T* &amp; L_IR/L*</text>')
    lines.append('  <text x="38" y="106" class="note">Uniform ratio f = L_IR / L* = gamma / (1 - gamma) across all 5 rows</text>')

    models_a = [
        ("Post 1 Claim", 3900.0, gamma_pct_to_l_ir_lstar_pct(6.30), "#dc2626", "3900 K", "6.72%"),
        ("NIR-BB Repro", 3865.0, gamma_pct_to_l_ir_lstar_pct(6.49), "#d97706", "3865 K", "6.94%"),
        ("Gaia Mono BB", 3327.1, gamma_pct_to_l_ir_lstar_pct(8.52), "#1d4ed8", "3327 K", "9.31%"),
        ("True Wright+10", 3327.1, gamma_pct_to_l_ir_lstar_pct(12.464), "#0f766e", "3327 K", f"{gamma_pct_to_l_ir_lstar_pct(12.464):.2f}%"),
        ("Hephaistos III", 3254.0, 14.70, "#0f766e", "3254+/-44 K", "14.7+/-4.6%"),
    ]
    x_bar0, x_bar_w = 132, 236
    t_min, t_max = 2800.0, 4100.0
    lines.append('  <text x="132" y="124" class="axis">Stellar Effective Temperature T* (K)</text>')
    for tv in (3000, 3250, 3500, 3750, 4000):
        tx = x_bar0 + ((tv - t_min) / (t_max - t_min)) * x_bar_w
        lines.append(f'  <line x1="{tx:.1f}" y1="130" x2="{tx:.1f}" y2="268" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="282" text-anchor="middle" class="tick">{tv}</text>')
    x_lo = x_bar0 + ((3327.1 - 150.0 - t_min) / (t_max - t_min)) * x_bar_w
    x_hi = x_bar0 + ((3327.1 + 150.0 - t_min) / (t_max - t_min)) * x_bar_w
    lines.append(f'  <rect x="{x_lo:.1f}" y="130" width="{x_hi - x_lo:.1f}" height="138" fill="#0f766e" opacity="0.12"/>')
    for idx, (lbl, tval, _, col, ttxt, _) in enumerate(models_a):
        y = 136 + idx * 26
        bw = ((tval - t_min) / (t_max - t_min)) * x_bar_w
        lines.append(f'  <text x="{x_bar0 - 8}" y="{y + 13}" text-anchor="end" class="tick">{escape(lbl)}</text>')
        lines.append(f'  <rect x="{x_bar0}" y="{y + 2}" width="{bw:.1f}" height="15" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="{x_bar0 + bw + 5:.1f}" y="{y + 13}" class="val">{escape(ttxt)}</text>')

    lines.append('  <text x="132" y="310" class="axis">Uniform Fractional Luminosity L_IR / L* (%)</text>')
    g_max = 22.0
    for gv in (0, 5, 10, 15, 20):
        gx = x_bar0 + (gv / g_max) * x_bar_w
        lines.append(f'  <line x1="{gx:.1f}" y1="316" x2="{gx:.1f}" y2="454" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{gx:.1f}" y="468" text-anchor="middle" class="tick">{gv}%</text>')
    for idx, (lbl, _, fval, col, _, ftxt) in enumerate(models_a):
        y = 322 + idx * 26
        bw = (fval / g_max) * x_bar_w
        lines.append(f'  <text x="{x_bar0 - 8}" y="{y + 13}" text-anchor="end" class="tick">{escape(lbl)}</text>')
        lines.append(f'  <rect x="{x_bar0}" y="{y + 2}" width="{bw:.1f}" height="15" rx="3" fill="{col}"/>')
        if lbl == "Hephaistos III":
            ex1 = x_bar0 + ((14.7 - 4.6) / g_max) * x_bar_w
            ex2 = x_bar0 + ((14.7 + 4.6) / g_max) * x_bar_w
            lines.append(f'  <line x1="{ex1:.1f}" y1="{y + 9.5:.1f}" x2="{ex2:.1f}" y2="{y + 9.5:.1f}" stroke="#0f172a" stroke-width="1.5"/>')
            lines.append(f'  <line x1="{ex1:.1f}" y1="{y + 5}" x2="{ex1:.1f}" y2="{y + 14}" stroke="#0f172a" stroke-width="1.5"/>')
            lines.append(f'  <line x1="{ex2:.1f}" y1="{y + 5}" x2="{ex2:.1f}" y2="{y + 14}" stroke="#0f172a" stroke-width="1.5"/>')
            lines.append(f'  <text x="{ex2 + 5:.1f}" y="{y + 13}" class="val">{escape(ftxt)}</text>')
        else:
            lines.append(f'  <text x="{x_bar0 + bw + 5:.1f}" y="{y + 13}" class="val">{escape(ftxt)}</text>')

    # --- Panel B: Arm 2 n = 500 M-dwarf benchmark ---
    lines.append('  <rect x="506" y="68" width="450" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="520" y="90" class="ptitle">B. Live M-Dwarf Benchmark (n = 500 Clean Gaia x AllWISE)</text>')
    lines.append('  <text x="520" y="106" class="note">W3 (12 um) prediction accuracy within +/-0.15 mag &amp; residual IQR</text>')

    bx0, bx1 = 562, 932
    by0, by1 = 394, 134
    for pct in (0, 20, 40, 60, 80, 100):
        ty = by0 - (pct / 100.0) * (by0 - by1)
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="{bx1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')
    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="{bx1}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')

    y50 = by0 - 0.50 * (by0 - by1)

    arm_bars = [
        ("Single-BB\n(3100-3300 K)", 14.5, "#dc2626", "14.5%"),
        ("Single-BB\n(all 500 M)", 23.2, "#dc2626", "23.2%\nIQR 0.52m"),
        ("Uncalibrated\nKs-0.20*", 27.8, "#d97706", "27.8%\n(audit note)"),
        ("Calibrated\nKs-0.42", 84.4, "#0f766e", "84.4%\nIQR 0.15m"),
    ]
    col_w = (bx1 - bx0) / len(arm_bars)
    for idx, (lbl, pct, col, vtxt) in enumerate(arm_bars):
        cx = bx0 + (idx + 0.5) * col_w
        bw = 54
        bh = (pct / 100.0) * (by0 - by1)
        top = by0 - bh
        lines.append(f'  <rect x="{cx - bw/2:.1f}" y="{top:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="{col}"/>')
        vparts = vtxt.split("\n")
        for vi, vp in enumerate(vparts):
            lines.append(
                f'  <text x="{cx:.1f}" y="{top - 6 - (len(vparts) - 1 - vi)*12:.1f}" text-anchor="middle" class="val" fill="{col}">{escape(vp)}</text>'
            )
        lparts = lbl.split("\n")
        for li, lp in enumerate(lparts):
            lines.append(f'  <text x="{cx:.1f}" y="{by0 + 16 + li*12}" text-anchor="middle" class="tick">{escape(lp)}</text>')

    # Emit 50% threshold line & pill label AFTER bars in empty space above bars 1-3 (zero occlusion)
    lines.append(f'  <line x1="{bx0}" y1="{y50:.1f}" x2="{bx1}" y2="{y50:.1f}" stroke="#dc2626" stroke-dasharray="5,4" stroke-width="1.2"/>')
    lines.append(f'  <rect x="{bx0 + 6:.1f}" y="{y50 - 17:.1f}" width="184" height="14" rx="3" fill="#ffffff" stroke="#fecaca" stroke-width="0.7"/>')
    lines.append(f'  <text x="{bx0 + 11:.1f}" y="{y50 - 6.5:.1f}" text-anchor="start" font-size="9.1" font-weight="700" fill="#b91c1c">50% minimum reliability floor</text>')

    # Wrapped concise footnotes strictly inside Panel B (x <= 944)
    lines.append('  <text x="520" y="452" class="note">*Audit: frozen Ks-0.20 control had -18.3% bias (true median Ks-W3=0.42m).</text>')
    lines.append('  <text x="520" y="468" class="note">Cand I also fails W3 SNR (2.42, AACB) &amp; has a G=20.17 neighbor at 11.55&quot;.</text>')
    lines.append(f'  <text x="524" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 524 {(by0 + by1)/2:.1f})">Hit Rate Within +/-0.15 mag (%)</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3, 2MASS, AllWISE; Wright et al. (2010, AJ 140, 1868, arXiv:1008.0031 Table 1); Korn et al. (2026, arXiv:2607.25701 Hephaistos III).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF02 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
