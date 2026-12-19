"""Deterministic verification and SVG chart generator for Bundle 17 (CF12).

Counterfactual pair: Post 3 inference that Gaia DR3 RUWE = 0.993 (<= 1.05) and
main-sequence placement certify a 'mature single K-dwarf' (C03 + arm4) versus
the proven astrometric RUWE ~ 1.0 blind spot for short-period (P <= 5-10 d) and
equal-mass (q >= 0.95) binaries at 105.5 pc (Belokurov et al. 2020) and Gaia
photometric-scatter youth/activity scaling (Barber & Mann 2023).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "17_chain_cf12"
CLAIM_ID = "cf12_ruwe_singleness_close_binary_blindspot"

# Verified Post 3 arm4 raw paired-trial counts at d = 105.512 pc (n = 500: 250 single + 250 binary)
ARM4_RAW_COUNTS: dict[str, Any] = {
    "n_singles": 250,
    "single_pass_count": 209,  # pos_flips vs 50% constant-prior dummy
    "n_binaries": 250,
    "binary_false_single_count": 54,  # neg_flips (binaries passing RUWE <= 1.05)
    "close_binary_p_le_10d_false_single_rate": 0.597,
    "close_binary_p_le_5d_false_single_rate": 0.694,
    "equal_mass_q_ge_0p95_false_single_rate": 0.293,
}

# Exact Post 3 raw_results.json galactic_uvw and target archival diagnostics
TARGET_ARCHIVAL_CONSTRAINTS: dict[str, Any] = {
    "distance_pc": 105.512,
    "ruwe": 0.9925,
    "non_single_star": 0,
    "rv_dr3_km_s": -0.009,
    "rv_dr3_err_km_s": 1.566,
    "rv_dr2_km_s": 2.20,
    "rv_dr2_err_km_s": 2.64,
    "vbroad_km_s": 12.38,
    "v_g_pct": 8.106,
    "halpha_ew_nm": -0.051,
    "rosat_2rxs_count": 0,
    "galex_count": 0,
    "optical_spectra_li6708_available": False,
    "uvw_helio_km_s": (20.779, 1.079, -9.189),
    "uvw_lsr_km_s": (31.879, 13.319, -1.939),
    "z_height_pc": 96.5,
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


def _check_prob(val: Any, name: str) -> float:
    f = _check_finite(val, name)
    if f < 0.0 or f > 1.0:
        raise ValueError(f"{name} must lie in [0, 1], got {val!r}")
    return f


def _check_nonneg_int(val: Any, name: str) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < 0:
        raise ValueError(f"{name} must be a non-negative integer, got {val!r}")
    return val


def space_velocity_km_s(u: float, v: float, w: float) -> float:
    """Euclidean Galactic space speed sqrt(U^2 + V^2 + W^2) in km/s."""
    return math.sqrt(
        _check_finite(u, "u") ** 2
        + _check_finite(v, "v") ** 2
        + _check_finite(w, "w") ** 2
    )


def exact_mcnemar_two_sided_p(pos_flips: int, neg_flips: int) -> float:
    """Exact two-sided binomial McNemar p-value for discordant counts (pos_flips, neg_flips)."""
    p = _check_nonneg_int(pos_flips, "pos_flips")
    n = _check_nonneg_int(neg_flips, "neg_flips")
    total = p + n
    if total == 0:
        return 1.0
    k = min(p, n)
    tail = sum(math.comb(total, i) for i in range(k + 1)) * (0.5 ** total)
    return min(1.0, 2.0 * tail)


def recompute_arm4_metrics(
    n_singles: int = ARM4_RAW_COUNTS["n_singles"],
    single_pass_count: int = ARM4_RAW_COUNTS["single_pass_count"],
    n_binaries: int = ARM4_RAW_COUNTS["n_binaries"],
    binary_false_single_count: int = ARM4_RAW_COUNTS["binary_false_single_count"],
) -> dict[str, Any]:
    """Recompute arm4 accuracy, leakage, net delta, and exact McNemar p directly from counts."""
    ns = _check_nonneg_int(n_singles, "n_singles")
    sp = _check_nonneg_int(single_pass_count, "single_pass_count")
    nb = _check_nonneg_int(n_binaries, "n_binaries")
    bf = _check_nonneg_int(binary_false_single_count, "binary_false_single_count")
    if ns == 0 or nb == 0 or sp > ns or bf > nb:
        raise ValueError("Invalid arm4 counts: require positive totals and counts <= totals")
    n_tot = ns + nb
    bc = nb - bf
    return {
        "n_total": n_tot,
        "single_pass_rate": sp / ns,
        "overall_binary_false_single_rate": bf / nb,
        "treatment_accuracy": (sp + bc) / n_tot,
        "net_delta_vs_dummy": (sp - bf) / n_tot,
        "exact_mcnemar_p": exact_mcnemar_two_sided_p(sp, bf),
    }


def keplerian_photocenter_wobble_mas(
    period_days: float,
    mass_ratio_q: float,
    primary_mass_msun: float = 0.60,
    distance_pc: float = TARGET_ARCHIVAL_CONSTRAINTS["distance_pc"],
    luminosity_exponent: float = 3.5,
) -> float:
    """Analytic circular Keplerian photocenter semi-major axis alpha_phot (mas).

    a_au = ((M1 * (1 + q)) * (P_yr)^2)^(1/3)
    alpha_phot_mas = (1000 / d_pc) * a_au * |q/(1+q) - l/(1+l)|, where l = q^luminosity_exponent.
    Demonstrates quantitatively why both short-period (small a_au) and equal-mass
    (q -> 1, photocenter -> barycenter) binaries produce sub-mas wobble invisible to RUWE.
    """
    p_d = _check_positive_finite(period_days, "period_days")
    q = _check_positive_finite(mass_ratio_q, "mass_ratio_q")
    if q > 1.0:
        raise ValueError(f"mass_ratio_q must lie in (0, 1], got {q!r}")
    m1 = _check_positive_finite(primary_mass_msun, "primary_mass_msun")
    d_pc = _check_positive_finite(distance_pc, "distance_pc")
    exp_l = _check_positive_finite(luminosity_exponent, "luminosity_exponent")

    p_yr = p_d / 365.25
    a_au = (m1 * (1.0 + q) * (p_yr ** 2)) ** (1.0 / 3.0)
    l_ratio = q ** exp_l
    phot_factor = abs((q / (1.0 + q)) - (l_ratio / (1.0 + l_ratio)))
    return (1000.0 / d_pc) * a_au * phot_factor


def evaluate_counterfactual(
    n_singles: int = ARM4_RAW_COUNTS["n_singles"],
    single_pass_count: int = ARM4_RAW_COUNTS["single_pass_count"],
    n_binaries: int = ARM4_RAW_COUNTS["n_binaries"],
    binary_false_single_count: int = ARM4_RAW_COUNTS["binary_false_single_count"],
    close_binary_p_le_10d_fnr: float = ARM4_RAW_COUNTS["close_binary_p_le_10d_false_single_rate"],
    close_binary_p_le_5d_fnr: float = ARM4_RAW_COUNTS["close_binary_p_le_5d_false_single_rate"],
    equal_mass_q95_fnr: float = ARM4_RAW_COUNTS["equal_mass_q_ge_0p95_false_single_rate"],
    max_allowed_false_single_rate: float = 0.10,
    ruwe_wobble_detection_floor_mas: float = 0.25,
) -> dict[str, Any]:
    """Evaluate H0 (RUWE <= 1.05 certifies physical singleness with <=10% close-binary leakage) vs H1."""
    arm4 = recompute_arm4_metrics(n_singles, single_pass_count, n_binaries, binary_false_single_count)
    fnr10 = _check_prob(close_binary_p_le_10d_fnr, "close_binary_p_le_10d_fnr")
    fnr5 = _check_prob(close_binary_p_le_5d_fnr, "close_binary_p_le_5d_fnr")
    fnrq = _check_prob(equal_mass_q95_fnr, "equal_mass_q95_fnr")
    cap = _check_prob(max_allowed_false_single_rate, "max_allowed_false_single_rate")
    floor_mas = _check_positive_finite(ruwe_wobble_detection_floor_mas, "ruwe_wobble_detection_floor_mas")

    # Analytic Keplerian photocenter wobbles at target distance (105.512 pc, M1 = 0.60 M_sun)
    wobble_5d_q05 = keplerian_photocenter_wobble_mas(5.0, 0.50)
    wobble_10d_q05 = keplerian_photocenter_wobble_mas(10.0, 0.50)
    wobble_100d_q098 = keplerian_photocenter_wobble_mas(100.0, 0.98)
    wobble_365d_q05 = keplerian_photocenter_wobble_mas(365.25, 0.50)

    v_helio = space_velocity_km_s(*TARGET_ARCHIVAL_CONSTRAINTS["uvw_helio_km_s"])
    v_lsr = space_velocity_km_s(*TARGET_ARCHIVAL_CONSTRAINTS["uvw_lsr_km_s"])

    # Binary kill condition: H0 ("RUWE <= 1.05 certifies physical singleness") is falsified iff
    # short-period (P <= 10 d or P <= 5 d), equal-mass (q >= 0.95), or overall binary leakage
    # exceeds max_allowed_false_single_rate (10%). The analytic Keplerian photocenter wobble check
    # (keplerian_blindspot) is reported as a supporting physical mechanism diagnostic.
    leakage_exceeds_cap = (fnr10 > cap) or (fnr5 > cap) or (fnrq > cap) or (arm4["overall_binary_false_single_rate"] > cap)
    keplerian_blindspot = (wobble_5d_q05 < floor_mas) and (wobble_100d_q098 < floor_mas)
    h0_falsified = leakage_exceeds_cap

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
                "Context-failed 1x for certifying physical singleness from RUWE <= 1.05 alone at "
                "105.5 pc. Transparent source-routing disclosure: Post 3's raw report routed "
                "C03_mature_single_star_inference to survived/ (with explicit close-binary & zero-spectra "
                "caveats) because arm4 cleared its general-orbit binary screen (81.0% vs 50%, p=1.07e-22) "
                "and target archival flags are quiet (NSS=0, ROSAT=0, GALEX=0, H-alpha EW=-0.05 nm, "
                f"heliocentric |V|={v_helio:.1f} km/s / V_LSR={v_lsr:.1f} km/s). Isolating the stronger "
                f"certification claim fails: 59.7% of P<=10 d, 69.4% of P<=5 d, and 29.3% of q>=0.95 "
                f"binaries pass RUWE<=1.05 (analytic Keplerian photocenter wobble {wobble_5d_q05:.2f} mas "
                f"at P=5 d, {wobble_10d_q05:.2f} mas at P=10 d, {wobble_100d_q098:.2f} mas at q=0.98 vs "
                f"{wobble_365d_q05:.2f} mas at P=365 d), and vbroad=12.38 km/s + v_g=8.11% leave "
                "youth/activity open without Li 6708 A spectra."
            ),
            "metrics": {
                "arm4_overall_accuracy": round(arm4["treatment_accuracy"], 4),
                "arm4_single_pass_rate": round(arm4["single_pass_rate"], 4),
                "arm4_overall_binary_false_single_rate": round(arm4["overall_binary_false_single_rate"], 4),
                "arm4_exact_mcnemar_p": arm4["exact_mcnemar_p"],
                "close_binary_p_le_10d_false_single_rate": fnr10,
                "close_binary_p_le_5d_false_single_rate": fnr5,
                "equal_mass_q_ge_0p95_false_single_rate": fnrq,
                "keplerian_wobble_p5d_q05_mas": round(wobble_5d_q05, 4),
                "keplerian_wobble_p10d_q05_mas": round(wobble_10d_q05, 4),
                "keplerian_wobble_p100d_q098_mas": round(wobble_100d_q098, 4),
                "keplerian_wobble_p365d_q05_mas": round(wobble_365d_q05, 4),
                "keplerian_sub_floor_blindspot_confirmed": keplerian_blindspot,
                "target_ruwe": TARGET_ARCHIVAL_CONSTRAINTS["ruwe"],
                "target_vbroad_km_s": TARGET_ARCHIVAL_CONSTRAINTS["vbroad_km_s"],
                "target_v_g_pct": TARGET_ARCHIVAL_CONSTRAINTS["v_g_pct"],
                "target_v_helio_km_s": round(v_helio, 3),
                "target_v_lsr_km_s": round(v_lsr, 3),
            },
            "de_morgan_split": {
                "post3_raw_c03_routed_survived_on_general_screen": True,
                "intermediate_orbit_binary_screen_beats_50pct": arm4["treatment_accuracy"] > 0.50,
                "ruwe_certifies_no_close_or_equal_mass_binary": False,
                "archival_activity_flags_quiet_except_vbroad_and_vg": True,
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
        "scope_limit": "Survived only within supplied synthetic low-leakage inputs.",
        "metrics": {
            "arm4_overall_binary_false_single_rate": round(arm4["overall_binary_false_single_rate"], 4),
            "close_binary_p_le_10d_false_single_rate": fnr10,
            "close_binary_p_le_5d_false_single_rate": fnr5,
            "equal_mass_q_ge_0p95_false_single_rate": fnrq,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel RUWE blind-spot stratification SVG for CF12."""
    W, H = 980, 540
    arm4 = recompute_arm4_metrics()
    v_helio = space_velocity_km_s(*TARGET_ARCHIVAL_CONSTRAINTS["uvw_helio_km_s"])
    v_lsr = space_velocity_km_s(*TARGET_ARCHIVAL_CONSTRAINTS["uvw_lsr_km_s"])
    w5 = keplerian_photocenter_wobble_mas(5.0, 0.50)
    wq = keplerian_photocenter_wobble_mas(100.0, 0.98)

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
        '  <text x="26" y="34" class="title">CF12: Gaia RUWE = 0.993 Close-Binary Astrometric Blind Spot at 105.5 pc</text>',
        '  <text x="26" y="52" class="sub">RUWE &lt;= 1.05 beats a 50% dummy overall (81%), yet leaks 59.7% of P &lt;= 10 d, 69.4% of P &lt;= 5 d, &amp; 29.3% of q &gt;= 0.95 binaries</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Binary false-single leakage stratified by period / mass ratio ---
    lines.append('  <rect x="24" y="68" width="490" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Binary False-Single Leakage at RUWE &lt;= 1.05 (d = 105.5 pc)</text>')
    lines.append(f'  <text x="38" y="106" class="note">arm4 (n=500) + Keplerian wobble: P=5 d ({w5:.2f} mas), q=0.98 ({wq:.2f} mas)</text>')

    px0, px1 = 90, 492
    py0, py1 = 414, 134

    def sy(pct: float) -> float:
        return py0 - (pct / 80.0) * (py0 - py1)

    for pct in (0, 20, 40, 60, 80):
        ty = sy(pct)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')

    y10 = sy(10.0)

    strata = [
        ("All Binaries\n(arm4 pool)", arm4["overall_binary_false_single_rate"] * 100.0, "#d97706", "21.6%"),
        ("Equal-Mass\n(q >= 0.95)", 29.3, "#d97706", "29.3%"),
        ("Close Orbit\n(P <= 10 d)", 59.7, "#dc2626", "59.7%"),
        ("Tight Orbit\n(P <= 5 d)", 69.4, "#dc2626", "69.4%"),
    ]
    cw = (px1 - px0) / len(strata)
    for i, (lbl, pct, col, vtxt) in enumerate(strata):
        cx = px0 + (i + 0.5) * cw
        top = sy(pct)
        bh = py0 - top
        lines.append(f'  <rect x="{cx - 28:.1f}" y="{top:.1f}" width="56" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 6:.1f}" text-anchor="middle" class="val" fill="{col}">{vtxt}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{py0 + 16 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    # Emit 10% certification ceiling line & opaque pill AFTER bars (zero z-order occlusion)
    lines.append(f'  <line x1="{px0}" y1="{y10:.1f}" x2="{px1}" y2="{y10:.1f}" stroke="#0f766e" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <rect x="{px1 - 156:.1f}" y="{y10 - 17:.1f}" width="152" height="14" rx="3" fill="#ffffff" stroke="#99f6e4" stroke-width="0.8"/>')
    lines.append(f'  <text x="{px1 - 8:.1f}" y="{y10 - 6.5:.1f}" text-anchor="end" font-size="9.1" font-weight="700" fill="#0f766e">10% certification ceiling</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="48" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 48 {(py0 + py1)/2:.1f})">True Binaries Passing RUWE &lt;= 1.05 (%)</text>')
    lines.append('  <text x="38" y="476" class="note">Raw Post 3 C03 routed survived/ on general arm4 (81%, p=1.1e-22); certification fails.</text>')

    # --- Panel B: Target archival balance sheet (quiet flags vs open youth/binary tension) ---
    lines.append('  <rect x="530" y="68" width="426" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="544" y="90" class="ptitle">B. Target Archival Checklist (Gaia 1227155036451758208)</text>')
    lines.append('  <text x="544" y="106" class="note">Quiet archival diagnostics vs. unresolved youth/close-binary tensions</text>')

    checks = [
        ("RUWE = 0.9925, NSS = 0", "PASSES ASTROMETRIC CUT", "#0f766e", "Rules out intermediate orbits; blind to P<=10d / q~1"),
        ("Gaia DR2/DR3 RV (-0.01 vs +2.2)", "NO LARGE RV JUMP", "#0f766e", "Consistent within 1 sigma (only 2 sparse epochs)"),
        ("ROSAT 2RXS = 0, GALEX = 0", "NO STRONG X-RAY / UV", "#0f766e", "Argues against extreme young T Tauri accretion"),
        ("H-alpha EW = -0.05 +/- 0.09 nm", "QUIET CHROMOSPHERE", "#0f766e", "Consistent with zero strong H-alpha emission"),
        ("Gaia v_g = 8.11% (Barber+2023)", "YOUTH / ACTIVITY PROXY", "#d97706", "High Gaia scatter scales inversely with age (~t^-0.4)"),
        ("Gaia vbroad = 12.38 km/s", "FAST ROTATION TENSION", "#dc2626", "Fast rotator for a mature K9V/M0V; favors ~20-100 Myr"),
        ("Optical spectra (Li 6708 A)", "MISSING (0 SPECTRA)", "#dc2626", "Required for age & multi-epoch RV binary elimination"),
    ]
    for i, (item, badge, col, detail) in enumerate(checks):
        y = 120 + i * 47
        lines.append(f'  <rect x="544" y="{y}" width="398" height="40" rx="4" fill="#ffffff" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="554" y="{y + 15}" font-size="10" font-weight="700" fill="#0f172a">{escape(item)}</text>')
        lines.append(f'  <text x="932" y="{y + 15}" text-anchor="end" font-size="8.8" font-weight="700" fill="{col}">{escape(badge)}</text>')
        lines.append(f'  <text x="554" y="{y + 31}" class="note">{escape(detail)}</text>')

    lines.append(f'  <text x="544" y="464" class="note">Thin-disk UVW: |V_helio|={v_helio:.1f} km/s, V_LSR={v_lsr:.1f} km/s, z=+96.5 pc</text>')
    lines.append('  <text x="544" y="478" class="note">(compatible with both mature field stars and young ~20-100 Myr dwarfs).</text>')
    lines.append(
        '  <text x="26" y="516" class="foot">Sources: Belokurov et al. (2020, MNRAS 496, 1922, DOI: 10.1093/mnras/staa1522); Barber &amp; Mann (2023, ApJ 953, 127, DOI: 10.3847/1538-4357/ace044); ESA Gaia DR3.</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF12 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
