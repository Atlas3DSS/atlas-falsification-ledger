"""Deterministic verification and SVG chart generator for Bundle 11 (CF06).

Counterfactual pair: Post 2 figure header/subtitle claim of 'ANCIENT HIGH-VELOCITY
STAR FORENSICS: v_tan > 55 km/s (old thick-disk/halo stars)' and kinematic filtering
(C01 + M1) versus live ESA Gaia DR3 kinematics, Bensby et al. (2014) thin/thick-disk
probabilities, and n = 600 live Gaia DR3 x AllWISE population attrition.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "11_chain_cf06"
CLAIM_ID = "cf06_ancient_high_velocity_vtan55_kinematics"

LY_PER_PC = 3.261563777
VTAN_CONST = 4.74047  # km/s per (arcsec/yr * pc)
CLAIMED_VTAN_THRESHOLD_KMS = 55.0

POST2_STARS: tuple[dict[str, Any], ...] = (
    {
        "rank": 1,
        "source_id": "3208239969095305728",
        "wise_id": "J050803.27-061714.9",
        "dist_ly": 156.8726,  # exact (1000 / 20.7911 mas) * 3.261563777
        "pm_mas_yr": 157.443,
        "v_tan_gaia": 35.90,
        "rv_km_s": 54.12,
        "td_over_d": 0.0368,
        "bensby_class": "thin_disk",
    },
    {
        "rank": 2,
        "source_id": "6369814255228361216",
        "wise_id": "J210357.04-745533.6",
        "dist_ly": 288.3456,  # exact (1000 / 11.3113 mas) * 3.261563777
        "pm_mas_yr": 84.553,
        "v_tan_gaia": 35.44,
        "rv_km_s": -9.73,
        "td_over_d": 0.0143,
        "bensby_class": "thin_disk",
    },
    {
        "rank": 3,
        "source_id": "1885383032540711680",
        "wise_id": "J231047.19+292718.8",
        "dist_ly": 234.9710,  # exact (1000 / 13.8807 mas) * 3.261563777
        "pm_mas_yr": 79.548,
        "v_tan_gaia": 27.17,
        "rv_km_s": None,
        "td_over_d": 0.0141,  # at RV=0; thin disk across RV in [-55, +30]
        "bensby_class": "thin_disk",
    },
    {
        "rank": 4,
        "source_id": "4344458139729859968",
        "wise_id": "J162658.70-094249.3",
        "dist_ly": 250.0375,  # exact (1000 / 13.0443 mas) * 3.261563777
        "pm_mas_yr": 32.666,
        "v_tan_gaia": 11.87,
        "rv_km_s": -18.33,
        "td_over_d": 0.0129,
        "bensby_class": "thin_disk",
    },
)

M1_POPULATION: dict[str, Any] = {
    "combined_n": 600,
    "combined_clean_total": 105,
    "combined_clean_killed": 86,
    "combined_drift": -86 / 105.0,
    "combined_odds_ratio": 0.71,
    "combined_fisher_p": 0.249,
    "stratum_a_n": 500,
    "stratum_a_clean_total": 5,
    "stratum_a_clean_killed": 5,
    "stratum_a_drift": -1.0,
    "stratum_a_odds_ratio": 0.0,
    "stratum_a_fisher_p": 0.596,
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def compute_vtan_km_s(pm_mas_yr: float, dist_ly: float) -> float:
    """Exact tangential velocity v_tan = 4.74047 * (pm_arcsec_yr) * d_pc."""
    pm = _check_positive_finite(pm_mas_yr, "pm_mas_yr")
    d_ly = _check_positive_finite(dist_ly, "dist_ly")
    d_pc = d_ly / LY_PER_PC
    return VTAN_CONST * (pm / 1000.0) * d_pc


def evaluate_counterfactual(
    stars: tuple[dict[str, Any], ...] | list[dict[str, Any]] = POST2_STARS,
    vtan_threshold_km_s: float = CLAIMED_VTAN_THRESHOLD_KMS,
    m1_clean_kill_frac: float = M1_POPULATION["combined_clean_killed"] / M1_POPULATION["combined_clean_total"],
) -> dict[str, Any]:
    """Evaluate H0 (all 4 stars satisfy v_tan > 55 km/s thick-disk/halo & cut works) vs H1."""
    if not stars:
        raise ValueError("stars must be non-empty")
    thresh = _check_positive_finite(vtan_threshold_km_s, "vtan_threshold_km_s")
    if isinstance(m1_clean_kill_frac, bool) or not isinstance(m1_clean_kill_frac, (int, float)):
        raise ValueError("m1_clean_kill_frac must be a real number")
    kill_frac = float(m1_clean_kill_frac)
    if not math.isfinite(kill_frac) or kill_frac < 0.0 or kill_frac > 1.0:
        raise ValueError("m1_clean_kill_frac must lie in [0, 1]")

    computed = []
    n_pass_vtan = 0
    n_thick_or_halo = 0
    for s in stars:
        vt = compute_vtan_km_s(s["pm_mas_yr"], s["dist_ly"])
        td_d = _check_positive_finite(s["td_over_d"], "td_over_d")
        if vt > thresh:
            n_pass_vtan += 1
        if td_d >= 1.0:
            n_thick_or_halo += 1
        computed.append(
            {
                "rank": s["rank"],
                "source_id": s["source_id"],
                "v_tan_computed_km_s": round(vt, 2),
                "td_over_d": td_d,
                "passes_threshold": vt > thresh,
            }
        )

    # Binary kill condition: H0 is falsified if < 100% of the 4 audited stars meet v_tan > 55 km/s,
    # OR none meet Bensby thick-disk/halo (TD/D >= 1), OR enforcing v_tan > 55 kills > 25% of clean W4 stars.
    h0_falsified = (n_pass_vtan < len(stars)) or (n_thick_or_halo == 0) or (kill_frac > 0.25)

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
                "Context-failed 1x in this tested context (4 audited Post 2 stars plus n = 600 live "
                "Gaia DR3 x AllWISE M-dwarf/bright-star benchmark); 0/4 satisfy the figure's own "
                "v_tan > 55 km/s header, all 4 are Bensby thin-disk (TD/D = 0.0129-0.0368 << 0.1), "
                "and enforcing v_tan > 55 destroys 81.9% of clean W4 stars (100% of clean M dwarfs). "
                "Maybe in a genuine halo-star kinematic catalog it separates older populations; we "
                "cannot know from this thin-disk sample."
            ),
            "metrics": {
                "stars_evaluated": len(stars),
                "stars_meeting_vtan_gt_55": n_pass_vtan,
                "stars_bensby_thick_or_halo": n_thick_or_halo,
                "max_vtan_km_s": max(c["v_tan_computed_km_s"] for c in computed),
                "max_td_over_d": max(c["td_over_d"] for c in computed),
                "m1_combined_clean_kill_frac": round(kill_frac, 4),
                "m1_stratum_a_clean_kill_frac": 1.0,
                "m1_combined_odds_ratio": M1_POPULATION["combined_odds_ratio"],
                "per_star": computed,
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
        "scope_limit": "Survived only within supplied synthetic high-velocity sample.",
        "metrics": {
            "stars_meeting_vtan_gt_55": n_pass_vtan,
            "stars_bensby_thick_or_halo": n_thick_or_halo,
            "m1_combined_clean_kill_frac": round(kill_frac, 4),
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SVG for CF06."""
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
        "    .val { font-size: 10px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.4px; fill: #475569; }",
        "    .foot { font-size: 9.2px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF06: Post 2 "v_tan &gt; 55 km/s (Thick-Disk/Halo)" Header vs. Gaia DR3 Kinematics</text>',
        '  <text x="26" y="52" class="sub">0/4 audited stars exceed 55 km/s (all thin disk, Bensby TD/D = 0.013-0.037), and M1 kills 81.9% (100% M-dwarf) clean W4 stars</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: 4 stars' v_tan vs 55 km/s header threshold + Bensby TD/D ---
    lines.append('  <rect x="24" y="68" width="468" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Audited Stars v_tan vs. Figure Subtitle Threshold</text>')
    lines.append('  <text x="38" y="106" class="note">Bensby+2014: thin disk TD/D &lt; 0.1; thick disk TD/D &gt; 10 (v_tan ~60-150 km/s)</text>')

    px0, px1 = 96, 464
    py0, py1 = 414, 134
    v_max = 75.0

    def sy(v: float) -> float:
        return py0 - (v / v_max) * (py0 - py1)

    # Shaded claimed thick-disk/halo zone (> 55 km/s)
    y55 = sy(55.0)
    lines.append(f'  <rect x="{px0}" y="{py1}" width="{px1 - px0}" height="{y55 - py1:.1f}" fill="#fef2f2" opacity="0.7"/>')
    for vt in (0, 15, 30, 45, 60, 75):
        ty = sy(vt)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{vt}</text>')
    lines.append(f'  <line x1="{px0}" y1="{y55:.1f}" x2="{px1}" y2="{y55:.1f}" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="6,4"/>')
    lines.append(f'  <text x="{px1 - 4}" y="{y55 - 6:.1f}" text-anchor="end" font-size="9.8" font-weight="700" fill="#b91c1c">Claimed subtitle cutoff: v_tan &gt; 55 km/s (0/4 pass)</text>')

    cw = (px1 - px0) / len(POST2_STARS)
    for i, s in enumerate(POST2_STARS):
        cx = px0 + (i + 0.5) * cw
        vt = compute_vtan_km_s(s["pm_mas_yr"], s["dist_ly"])
        top = sy(vt)
        bh = py0 - top
        lines.append(f'  <rect x="{cx - 26:.1f}" y="{top:.1f}" width="52" height="{bh:.1f}" rx="4" fill="#1d4ed8"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 16:.1f}" text-anchor="middle" class="val" fill="#1d4ed8">{vt:.1f} km/s</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 4:.1f}" text-anchor="middle" font-size="8.8" fill="#0f766e">TD/D={s["td_over_d"]:.3f}</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{py0 + 16}" text-anchor="middle" class="axis">Star #{s["rank"]}</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{py0 + 29}" text-anchor="middle" class="note">{s["pm_mas_yr"]:.0f} mas/yr</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="48" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 48 {(py0 + py1)/2:.1f})">Gaia DR3 Tangential Velocity v_tan (km/s)</text>')
    lines.append('  <text x="38" y="476" class="note">Star #3 lacks Gaia RV; remains thin disk (TD/D &lt; 0.1) across RV in [-55, +30] km/s.</text>')

    # --- Panel B: M1 live population attrition ---
    lines.append('  <rect x="508" y="68" width="448" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="522" y="90" class="ptitle">B. Enforcing v_tan &gt; 55 km/s on Live Gaia x AllWISE (M1)</text>')
    lines.append('  <text x="522" y="106" class="note">Clean W4 stars destroyed vs. artifact rejection (n = 600; OR = 0.71 / 0.00)</text>')

    bx0, bx1 = 568, 932
    by0, by1 = 414, 134

    def sy2(pct: float) -> float:
        return by0 - (pct / 100.0) * (by0 - by1)

    for pct in (0, 20, 40, 60, 80, 100):
        ty = sy2(pct)
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="{bx1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{pct}%</text>')
    y25 = sy2(25.0)

    mbars = [
        ("Clean W4 Killed\n(Combined, n=105)", 81.9, "#dc2626", "81.9%\n(86/105)"),
        ("Clean M-Dwarf Killed\n(Stratum A, n=5)", 100.0, "#dc2626", "100.0%\n(5/5)"),
        ("W4 Artifacts Cut\n(Stratum A, n=495)", 76.2, "#64748b", "76.2%\n(377/495)"),
    ]
    cw2 = (bx1 - bx0) / len(mbars)
    for i, (lbl, pct, col, vtxt) in enumerate(mbars):
        cx = bx0 + (i + 0.5) * cw2
        top = sy2(pct)
        bh = by0 - top
        lines.append(f'  <rect x="{cx - 32:.1f}" y="{top:.1f}" width="64" height="{bh:.1f}" rx="4" fill="{col}"/>')
        vparts = vtxt.split("\n")
        for vi, vp in enumerate(vparts):
            y_v = top - 6 - (len(vparts) - 1 - vi) * 12 if pct < 92 else top + 16 + vi * 12
            vfill = col if pct < 92 else "#ffffff"
            lines.append(f'  <text x="{cx:.1f}" y="{y_v:.1f}" text-anchor="middle" class="val" fill="{vfill}">{escape(vp)}</text>')
        for li, part in enumerate(lbl.split("\n")):
            lines.append(f'  <text x="{cx:.1f}" y="{by0 + 16 + li*13}" text-anchor="middle" class="tick">{escape(part)}</text>')

    # Emit 25% loss invariant line & opaque pill AFTER bars (zero z-order occlusion)
    lines.append(f'  <line x1="{bx0}" y1="{y25:.1f}" x2="{bx1}" y2="{y25:.1f}" stroke="#dc2626" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <rect x="{bx1 - 210:.1f}" y="{y25 - 17:.1f}" width="206" height="14" rx="3" fill="#ffffff" stroke="#fecaca" stroke-width="0.8"/>')
    lines.append(f'  <text x="{bx1 - 8:.1f}" y="{y25 - 6.5:.1f}" text-anchor="end" font-size="9.1" font-weight="700" fill="#b91c1c">25% max clean-star loss invariant</text>')

    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="{bx1}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="528" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 528 {(by0 + by1)/2:.1f})">Fraction Removed by v_tan &gt; 55 Cut (%)</text>')
    lines.append('  <text x="522" y="476" class="note">Combined Fisher p = 0.249 (OR = 0.71): removes clean stars faster than artifacts.</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3 TAP (4 Post 2 stars &amp; n = 600 M1 benchmark); Bensby, Feltzing &amp; Oey (2014, A&amp;A 562, A71).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF06 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
