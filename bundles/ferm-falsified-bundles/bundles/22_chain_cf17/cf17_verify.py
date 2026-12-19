"""Deterministic verification and SVG chart generator for Bundle 22 (CF17).

CROSS-POST SEAM #2 (Post 1 C5 vs. Post 3 C09 direct self-contradiction):
Post 3 claimed combining Gaia v_g > 3% + isolated WISE 12-22 um excess + cutout
vetting was a newly invented filter whose 'sole survivor' across the entire
435-ly high-latitude sky was Gaia DR3 1227155036451758208. Full-sky ESA Gaia
DR3 x AllWISE scanning of all 100,734 stars (d <= 435 ly, |b| >= 20 deg,
v_g > 3%) yields 26 clean MS survivors (|b| >= 20 deg), 12 (|b| >= 30 deg),
4 strict AAAA/RUWE<=1.1/W1-W4>=3.0 (incl. K7V twin 4404112795931977984), and
2 even at |b| >= 60 deg — where the second survivor is Post 1's own JWST
M-dwarf Gaia DR3 4936999799344230400 (292.0 ly, b = -62.0 deg, v_BP=18.2% >
v_G=14.7% > v_RP=13.1%, W1-W4=3.56, RUWE=1.09, not in Gaia varcat).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "22_chain_cf17"
CLAIM_ID = "cf17_crosspost_sole_survivor_435ly_and_prior_filter_art"

VOLUME_CASCADE: dict[str, int] = {
    "gaia_435ly_b20_vg3pct_total": 100734,
    "raw_ab_w1w4_gt1_w1w3_gt0p3": 103,
    "clean_ms_b20_cc0_ext0_ruwe1p4": 26,
    "clean_ms_b30_cc0_ext0_ruwe1p4": 12,
    "clean_ms_b30_not_gaia_varcat": 10,
    "clean_ms_b30_bp_gt_g_gt_rp": 7,
    "clean_ms_b30_strict_aaaa_ruwe1p1_w1w4_ge3": 4,
    "clean_ms_b60_cc0_ext0_ruwe1p4": 2,
}

# Exact 12 clean main-sequence |b| >= 30 deg survivors (forensic_pop_simbad12.json)
CLEAN_B30_SURVIVORS: tuple[dict[str, Any], ...] = (
    {"source_id": "4404112795931977984", "dist_ly": 334.2, "b_deg": 38.8, "w1_w4": 6.15, "ph_qual": "AAAA", "ruwe": 1.06, "v_bp": 4.22, "v_g": 3.51, "v_rp": 3.32, "var": "NOT_AVAILABLE", "tag": "K7V twin (IRAS F15452-0120)"},
    {"source_id": "5084692935694431488", "dist_ly": 205.2, "b_deg": -54.2, "w1_w4": 4.93, "ph_qual": "AAAB", "ruwe": 1.00, "v_bp": 78.03, "v_g": 4.51, "v_rp": 5.95, "var": "NOT_AVAILABLE", "tag": "LM*"},
    {"source_id": "5105520847021315712", "dist_ly": 416.3, "b_deg": -52.8, "w1_w4": 4.84, "ph_qual": "AAAB", "ruwe": 1.07, "v_bp": 53.62, "v_g": 32.09, "v_rp": 24.09, "var": "VARIABLE", "tag": "Em*"},
    {"source_id": "5047057271152602240", "dist_ly": 328.1, "b_deg": -57.2, "w1_w4": 4.48, "ph_qual": "AAAB", "ruwe": 1.04, "v_bp": 37.58, "v_g": 7.62, "v_rp": 5.69, "var": "NOT_AVAILABLE", "tag": "M8"},
    {"source_id": "4873505133144700160", "dist_ly": 315.8, "b_deg": -36.7, "w1_w4": 4.37, "ph_qual": "AAAB", "ruwe": 1.09, "v_bp": 54.46, "v_g": 3.57, "v_rp": 2.62, "var": "NOT_AVAILABLE", "tag": "M6.0"},
    {"source_id": "5060663418310359424", "dist_ly": 366.8, "b_deg": -56.1, "w1_w4": 4.27, "ph_qual": "AAAA", "ruwe": 1.03, "v_bp": 13.15, "v_g": 6.23, "v_rp": 6.59, "var": "NOT_AVAILABLE", "tag": "Em*"},
    {"source_id": "4655994623337799808", "dist_ly": 268.4, "b_deg": -38.0, "w1_w4": 4.18, "ph_qual": "AAAB", "ruwe": 1.03, "v_bp": 53.35, "v_g": 5.57, "v_rp": 4.29, "var": "NOT_AVAILABLE", "tag": "pA?"},
    {"source_id": "21174364863552000", "dist_ly": 293.1, "b_deg": -42.8, "w1_w4": 3.94, "ph_qual": "AAAB", "ruwe": 1.10, "v_bp": 34.59, "v_g": 22.92, "v_rp": 23.88, "var": "NOT_AVAILABLE", "tag": "Em*"},
    {"source_id": "4936999799344230400", "dist_ly": 292.0, "b_deg": -62.0, "w1_w4": 3.56, "ph_qual": "AAAB", "ruwe": 1.09, "v_bp": 18.16, "v_g": 14.72, "v_rp": 13.05, "var": "NOT_AVAILABLE", "tag": "Post 1 JWST M-dwarf"},
    {"source_id": "4639274109494255232", "dist_ly": 388.8, "b_deg": -37.4, "w1_w4": 3.49, "ph_qual": "AAAB", "ruwe": 1.10, "v_bp": 45.40, "v_g": 23.72, "v_rp": 24.96, "var": "VARIABLE", "tag": "Em*"},
    {"source_id": "1227155036451758208", "dist_ly": 344.1, "b_deg": 66.2, "w1_w4": 3.46, "ph_qual": "AAAA", "ruwe": 0.99, "v_bp": 9.89, "v_g": 8.11, "v_rp": 7.45, "var": "NOT_AVAILABLE", "tag": "POST 3 TARGET"},
    {"source_id": "4860968432844716544", "dist_ly": 332.9, "b_deg": -55.5, "w1_w4": 3.39, "ph_qual": "AAAA", "ruwe": 1.06, "v_bp": 26.55, "v_g": 18.03, "v_rp": 18.53, "var": "NOT_AVAILABLE", "tag": "M6 Em*"},
)

PRIOR_ART_PAPERS: tuple[str, ...] = (
    "Suazo et al. (2024, MNRAS 531, 695; arXiv:2405.02927) — Gaia DR3 + 2MASS + WISE 12-22 um + CNN cutout vetter",
    "Contardo & Hogg (2024, AJ 168, 157; arXiv:2403.18941) — 5M Gaia DR3 + 2MASS + unWISE FGK mid-IR excess",
    "Silverberg et al. (2018, ApJ 868, 43) — Disk Detective multi-survey WISE cutout vetting",
    "Barber & Mann (2023, ApJ 953, 127) — Gaia photometric excess uncertainty v_g as variability/age proxy",
)


def _check_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number")
    out = float(val)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    return out


def count_survivors(
    stars: tuple[dict[str, Any], ...] | list[dict[str, Any]] = CLEAN_B30_SURVIVORS,
    min_abs_b_deg: float = 30.0,
    max_dist_ly: float = 435.0,
    min_v_g_pct: float = 3.0,
    require_not_gaia_var: bool = False,
    require_monotonic_blue: bool = False,
    require_strict_aaaa: bool = False,
) -> list[dict[str, Any]]:
    """Filter candidate catalog rows by Galactic latitude, volume, variability, and strict quality gates."""
    min_b = _check_finite(min_abs_b_deg, "min_abs_b_deg")
    if min_b < 0.0 or min_b > 90.0:
        raise ValueError("min_abs_b_deg must lie in [0, 90]")
    max_d = _check_finite(max_dist_ly, "max_dist_ly")
    if max_d <= 0.0:
        raise ValueError("max_dist_ly must be finite and > 0")
    min_vg = _check_finite(min_v_g_pct, "min_v_g_pct")
    if min_vg < 0.0:
        raise ValueError("min_v_g_pct must be finite and >= 0")
    out = []
    for idx, s in enumerate(stars):
        dist_ly = _check_finite(s["dist_ly"], f"stars[{idx}].dist_ly")
        if dist_ly <= 0.0:
            raise ValueError(f"stars[{idx}].dist_ly must be > 0")
        v_g = _check_finite(s["v_g"], f"stars[{idx}].v_g")
        if v_g < 0.0:
            raise ValueError(f"stars[{idx}].v_g must be >= 0")
        b_deg = _check_finite(s["b_deg"], f"stars[{idx}].b_deg")
        if abs(b_deg) > 90.0:
            raise ValueError(f"stars[{idx}].b_deg must lie in [-90, 90]")
        v_bp = _check_finite(s["v_bp"], f"stars[{idx}].v_bp")
        if v_bp < 0.0:
            raise ValueError(f"stars[{idx}].v_bp must be >= 0")
        v_rp = _check_finite(s["v_rp"], f"stars[{idx}].v_rp")
        if v_rp < 0.0:
            raise ValueError(f"stars[{idx}].v_rp must be >= 0")
        ruwe = _check_finite(s["ruwe"], f"stars[{idx}].ruwe")
        if ruwe <= 0.0:
            raise ValueError(f"stars[{idx}].ruwe must be > 0")
        w1_w4 = _check_finite(s["w1_w4"], f"stars[{idx}].w1_w4")

        if dist_ly > max_d:
            continue
        if v_g <= min_vg:
            continue
        if abs(b_deg) < min_b:
            continue
        if require_not_gaia_var and s["var"] != "NOT_AVAILABLE":
            continue
        if require_monotonic_blue and not (v_bp > v_g > v_rp):
            continue
        if require_strict_aaaa and not (
            s["ph_qual"] == "AAAA"
            and ruwe <= 1.1
            and w1_w4 >= 3.0
        ):
            continue
        out.append(s)
    return out


def evaluate_counterfactual(
    stars: tuple[dict[str, Any], ...] | list[dict[str, Any]] = CLEAN_B30_SURVIVORS,
    prior_art_count: int = len(PRIOR_ART_PAPERS),
) -> dict[str, Any]:
    """Evaluate H0 (newly invented filter & sole survivor across 435-ly high-lat sky) vs H1."""
    if not stars:
        raise ValueError("stars must be non-empty")
    if isinstance(prior_art_count, bool) or not isinstance(prior_art_count, int) or prior_art_count < 0:
        raise ValueError("prior_art_count must be a non-negative integer")

    b30 = count_survivors(stars, min_abs_b_deg=30.0)
    b30_notvar = count_survivors(stars, min_abs_b_deg=30.0, require_not_gaia_var=True)
    b30_mono = count_survivors(stars, min_abs_b_deg=30.0, require_monotonic_blue=True)
    b30_aaaa = count_survivors(stars, min_abs_b_deg=30.0, require_strict_aaaa=True)
    b60 = count_survivors(stars, min_abs_b_deg=60.0, require_not_gaia_var=True, require_monotonic_blue=True)

    b60_ids = {s["source_id"] for s in b60}
    post1_self_contradicts = "4936999799344230400" in b60_ids and "1227155036451758208" in b60_ids

    # Binary kill condition: H0 is falsified if > 1 clean high-latitude survivor exists inside 435 ly
    # (even under strict |b| >= 60 deg + not-in-Gaia-varcat + BP>G>RP cuts) OR prior art predates the filter.
    h0_falsified = (len(b30) > 1) or (len(b60) > 1) or (prior_art_count >= 1)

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
                "Context-failed 1x on both factors and by direct cross-post self-contradiction: "
                "(a) every filter component predates Post 3 (Suazo+2024 Hephaistos II, Contardo & "
                "Hogg 2024, Disk Detective, Barber & Mann 2023); (b) ESA Gaia DR3 x AllWISE yields "
                "26 clean MS survivors at |b|>=20 deg, 12 at |b|>=30 deg, 4 strict AAAA/RUWE<=1.1 "
                "(incl. K7V twin 4404112795931977984), and 2 even at |b|>=60 deg with BP>G>RP and "
                "not in Gaia varcat — the second being Post 1's own JWST M-dwarf 4936999799344230400 "
                "(292.0 ly, b=-62.0 deg). Note caveat: automated CV cutout vetting was not run on "
                "all 25 non-target survivors, but Post 1's 4936999799344230400 was already visually "
                "vetted in Post 1's own cutout figure. Maybe under an unpublished tighter cut only "
                "1 survives; under the published criteria >= 2-26 survive."
            ),
            "metrics": {
                "total_435ly_b20_vg3pct_scanned": VOLUME_CASCADE["gaia_435ly_b20_vg3pct_total"],
                "clean_b20_survivors": VOLUME_CASCADE["clean_ms_b20_cc0_ext0_ruwe1p4"],
                "clean_b30_survivors": len(b30),
                "clean_b30_not_in_gaia_varcat": len(b30_notvar),
                "clean_b30_monotonic_blue": len(b30_mono),
                "clean_b30_strict_aaaa": len(b30_aaaa),
                "clean_b60_monotonic_notvar_survivors": len(b60),
                "post1_target_4936999799344230400_refutes_post3": post1_self_contradicts,
                "k7v_twin_id": "4404112795931977984",
                "prior_art_papers_count": prior_art_count,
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
        "scope_limit": "Survived only within supplied synthetic single-survivor catalog.",
        "metrics": {
            "clean_b30_survivors": len(b30),
            "clean_b60_monotonic_notvar_survivors": len(b60),
            "prior_art_papers_count": prior_art_count,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel Cross-Post Seam #2 SVG for CF17."""
    W, H = 980, 540
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 14.8px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 10.8px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #475569; }",
        "    .val { font-size: 9.8px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.3px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF17 (Seam #2): Post 3 "Sole Survivor" Refuted by 26 Stars &amp; Post 1\'s Target</text>',
        '  <text x="26" y="52" class="sub">435-ly scan finds 26 clean stars (|b|&gt;=20 deg) &amp; 2 at |b|&gt;=60 deg: Post 3\'s star + Post 1\'s M-dwarf</text>',
        '  <rect x="822" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="889" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Survivor count cascade from 103 down to |b|>=60 (2) vs Post 3 claim (1) ---
    lines.append('  <rect x="24" y="68" width="444" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. 435-ly Full-Sky Survivor Cascade (100,734 Scanned)</text>')
    lines.append('  <text x="38" y="106" class="note">Even the tightest |b|&gt;=60 deg cut retains 2 stars, never 1</text>')

    rows_a = [
        ("Raw AB (|b|>=20)", 103, "#64748b", "103"),
        ("Clean MS (|b|>=20)", 26, "#1d4ed8", "26 (incl. TW Hya)"),
        ("Clean MS (|b|>=30)", 12, "#1d4ed8", "12"),
        ("Not Gaia var (|b|>=30)", 10, "#1d4ed8", "10"),
        ("BP > G > RP (|b|>=30)", 7, "#0f766e", "7"),
        ("AAAA, RUWE<=1.1\n& W1-W4>=3 (|b|>=30)", 4, "#0f766e", "4 (incl. K7V twin)"),
        ("Clean MS (|b|>=60)", 2, "#d97706", "2 (Post 3 + Post 1)"),
        ("Post 3 H0 Claim", 1, "#dc2626", "1 (claimed sole)"),
    ]
    x0, bw_max = 186, 166
    y0, rh = 128, 41
    max_v = 110.0
    for tv in (0, 25, 50, 75, 100):
        tx = x0 + (tv / max_v) * bw_max
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0 - 6}" x2="{tx:.1f}" y2="{y0 + len(rows_a)*rh - 10}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{y0 + len(rows_a)*rh + 6}" text-anchor="middle" class="tick">{tv}</text>')
    lines.append(f'  <line x1="{x0}" y1="{y0 - 6}" x2="{x0}" y2="{y0 + len(rows_a)*rh - 10}" stroke="#334155" stroke-width="1.2"/>')

    for i, (lbl, val, col, vtxt) in enumerate(rows_a):
        y = y0 + i * rh
        bw = max(4.0, (val / max_v) * bw_max)
        lparts = lbl.split("\n")
        if len(lparts) == 1:
            lines.append(f'  <text x="{x0 - 8}" y="{y + 15}" text-anchor="end" class="tick">{escape(lparts[0])}</text>')
        else:
            lines.append(f'  <text x="{x0 - 8}" y="{y + 10}" text-anchor="end" font-size="9.2" fill="#475569">{escape(lparts[0])}</text>')
            lines.append(f'  <text x="{x0 - 8}" y="{y + 22}" text-anchor="end" font-size="9.2" fill="#475569">{escape(lparts[1])}</text>')
        lines.append(f'  <rect x="{x0}" y="{y + 3}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="{x0 + bw + 6:.1f}" y="{y + 16}" class="val" fill="{col}">{escape(vtxt)}</text>')

    lines.append('  <text x="38" y="476" class="note">Prior art: Suazo+2024, Contardo &amp; Hogg (2024), Silverberg+2018, Barber+2023.</text>')

    # --- Panel B: Scatter of all 12 |b|>=30 clean survivors (|b| vs W1-W4) ---
    lines.append('  <rect x="484" y="68" width="472" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="498" y="90" class="ptitle">B. All 12 Clean |b| &gt;= 30 deg Survivors (435-ly Sky)</text>')
    lines.append('  <text x="498" y="106" class="note">Galactic latitude |b| vs. WISE W1-W4 excess (mag); Post 1 target sits at |b|=62 deg</text>')

    px0, px1 = 548, 932
    py0, py1 = 414, 134
    b_min, b_max = 30.0, 72.0
    c_min, c_max = 3.0, 6.6

    def sx_b(b_abs: float) -> float:
        return px0 + ((b_abs - b_min) / (b_max - b_min)) * (px1 - px0)

    def sy_c(w14: float) -> float:
        return py0 - ((w14 - c_min) / (c_max - c_min)) * (py0 - py1)

    # Shaded |b| >= 60 deg box emitted BEFORE gridlines so the |b|=60 line stays crisp
    x60 = sx_b(60.0)
    lines.append(f'  <rect x="{x60:.1f}" y="{py1}" width="{px1 - x60:.1f}" height="{py0 - py1}" fill="#fffbeb" opacity="0.7"/>')
    for bv in (30, 40, 50, 60, 70):
        tx = sx_b(bv)
        col = "#d97706" if bv == 60 else "#e2e8f0"
        dash = ' stroke-dasharray="5,4"' if bv == 60 else ""
        lines.append(f'  <line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py0}" stroke="{col}"{dash}/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 16}" text-anchor="middle" class="tick">{bv} deg</text>')
    for cv in (3.0, 4.0, 5.0, 6.0):
        ty = sy_c(cv)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{cv:.1f}</text>')

    lines.append(f'  <text x="{(x60 + px1)/2 + 2:.1f}" y="{py1 + 14}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#b45309">|b|&gt;=60 (2 stars)</text>')

    for s in CLEAN_B30_SURVIVORS:
        cx, cy = sx_b(abs(s["b_deg"])), sy_c(s["w1_w4"])
        sid = s["source_id"]
        if sid == "1227155036451758208":
            col, r = "#1d4ed8", 6.5
        elif sid == "4936999799344230400":
            col, r = "#dc2626", 6.5
        elif sid == "4404112795931977984":
            col, r = "#0f766e", 6.0
        else:
            col, r = "#64748b", 4.5
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}" stroke="#ffffff" stroke-width="1.2"/>')

    # Non-overlapping callouts with opaque white pills so the |b|=60 dashed line never crosses text
    tx1, ty1_c = sx_b(66.2), sy_c(3.46)
    lines.append(f'  <rect x="{tx1 - 134:.1f}" y="{ty1_c + 10:.1f}" width="136" height="26" rx="3" fill="#ffffff" stroke="#bfdbfe" stroke-width="0.7"/>')
    lines.append(f'  <text x="{tx1 - 2:.1f}" y="{ty1_c + 20:.1f}" text-anchor="end" font-size="9.2" font-weight="700" fill="#1d4ed8">Post 3 Target</text>')
    lines.append(f'  <text x="{tx1 - 2:.1f}" y="{ty1_c + 32:.1f}" text-anchor="end" font-size="8.6" fill="#1d4ed8">1227155... (b=+66.2 deg)</text>')

    tx2, ty2_c = sx_b(62.0), sy_c(3.56)
    lines.append(f'  <rect x="{tx2 - 168:.1f}" y="{ty2_c - 36:.1f}" width="164" height="26" rx="3" fill="#ffffff" stroke="#fecaca" stroke-width="0.7"/>')
    lines.append(f'  <text x="{tx2 - 8:.1f}" y="{ty2_c - 26:.1f}" text-anchor="end" font-size="9.2" font-weight="700" fill="#b91c1c">Post 1 JWST M-Dwarf</text>')
    lines.append(f'  <text x="{tx2 - 8:.1f}" y="{ty2_c - 14:.1f}" text-anchor="end" font-size="8.6" fill="#b91c1c">4936999... (292 ly, b=-62.0 deg)</text>')

    tx3, ty3_c = sx_b(38.8), sy_c(6.15)
    lines.append(f'  <rect x="{tx3 + 7:.1f}" y="{ty3_c - 6.5:.1f}" width="212" height="14" rx="3" fill="#ffffff" stroke="#ccfbf1" stroke-width="0.7"/>')
    lines.append(f'  <text x="{tx3 + 10:.1f}" y="{ty3_c + 4:.1f}" text-anchor="start" font-size="9.2" font-weight="700" fill="#0f766e">K7V Twin 4404112... (W1-W4=6.15)</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="448" text-anchor="middle" class="axis">Absolute Galactic Latitude |b| (degrees)</text>')
    lines.append(f'  <text x="506" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 506 {(py0 + py1)/2:.1f})">AllWISE Color Excess W1 - W4 (mag)</text>')
    lines.append('  <text x="498" y="476" class="note">Post 1\'s own star passes v_g&gt;3% (14.7%), BP&gt;G&gt;RP, RUWE=1.09, not Gaia var, |b|=62 deg.</text>')

    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3 x AllWISE full-sky TAP (100,734 stars); Suazo+2024 (MNRAS 531, 695); Contardo &amp; Hogg (2024, AJ 168, 157); Barber &amp; Mann (2023, ApJ 953, 127).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF17 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
