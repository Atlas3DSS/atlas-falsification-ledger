"""Deterministic verification and SVG chart generator for Bundle 15 (CF10).

Counterfactual pair: Post 2 figure epoch-marker legend claim ('RED circle = 2010
WISE position | CYAN circle = 2020 star position') across 16 panels (C08) versus
pixel-level independent audit showing 0/8 WISE panels plot a RED 2010 circle and
8/8 WISE panels plot ONLY a CYAN circle placed at the 2010 center (dx ~ 0, dy ~ 0).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "15_chain_cf10"
CLAIM_ID = "cf10_30yr_figure_wise_epoch_marker_violation"

# Verified pixel-level audit of Post 2's 4x4 figure (post_media_1_orig.jpg, 944x1222 px)
PANEL_AUDIT_4X4: tuple[dict[str, Any], ...] = (
    # Column 1: 1990s DSS2 (RED only, optical star shifted matching Gaia DR3 PM)
    {"star": 1, "col": "1990s DSS2", "red": True, "cyan": False, "expected_red": True, "expected_cyan": False, "note": "PM NW match"},
    {"star": 2, "col": "1990s DSS2", "red": True, "cyan": False, "expected_red": True, "expected_cyan": False, "note": "PM N-NW match"},
    {"star": 3, "col": "1990s DSS2", "red": True, "cyan": False, "expected_red": True, "expected_cyan": False, "note": "PM N match"},
    {"star": 4, "col": "1990s DSS2", "red": True, "cyan": False, "expected_red": True, "expected_cyan": False, "note": "Small PM match"},
    # Column 2: 2020s LS-DR10 (Both RED and CYAN; Star #1 cyan offset -7.8,+4.5 px = 10yr PM)
    {"star": 1, "col": "2020s LS-DR10", "red": True, "cyan": True, "expected_red": True, "expected_cyan": True, "note": "Cyan (-7.8,+4.5 px)"},
    {"star": 2, "col": "2020s LS-DR10", "red": True, "cyan": True, "expected_red": True, "expected_cyan": True, "note": "Both circles"},
    {"star": 3, "col": "2020s LS-DR10", "red": True, "cyan": True, "expected_red": True, "expected_cyan": True, "note": "Both (i=0% drop)"},
    {"star": 4, "col": "2020s LS-DR10", "red": True, "cyan": True, "expected_red": True, "expected_cyan": True, "note": "Both (z=0% drop)"},
    # Column 3: 2010 WISE W3 (0/4 RED, 4/4 CYAN at 2010 center)
    {"star": 1, "col": "2010 WISE W3", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "206 px cyan @ (0,0)"},
    {"star": 2, "col": "2010 WISE W3", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
    {"star": 3, "col": "2010 WISE W3", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
    {"star": 4, "col": "2010 WISE W3", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
    # Column 4: 2010 WISE W4 (0/4 RED, 4/4 CYAN at 2010 center)
    {"star": 1, "col": "2010 WISE W4", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "187 px cyan @ (0,0)"},
    {"star": 2, "col": "2010 WISE W4", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
    {"star": 3, "col": "2010 WISE W4", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
    {"star": 4, "col": "2010 WISE W4", "red": False, "cyan": True, "expected_red": True, "expected_cyan": False, "note": "Cyan only @ (0,0)"},
)


def summarize_wise_legend_compliance(panels: tuple[dict[str, Any], ...] | list[dict[str, Any]] = PANEL_AUDIT_4X4) -> dict[str, int]:
    if not panels:
        raise ValueError("panels must be non-empty")
    wise_panels = [p for p in panels if "WISE" in str(p.get("col", ""))]
    if not wise_panels:
        raise ValueError("panels must contain WISE entries")
    wise_with_red = 0
    wise_cyan_only = 0
    for p in wise_panels:
        if not isinstance(p.get("red"), bool) or not isinstance(p.get("cyan"), bool):
            raise ValueError("red and cyan must be booleans")
        if p["red"]:
            wise_with_red += 1
        if p["cyan"] and not p["red"]:
            wise_cyan_only += 1
    optical_ok = sum(
        1
        for p in panels
        if "WISE" not in str(p.get("col", ""))
        and p["red"] == p["expected_red"]
        and p["cyan"] == p["expected_cyan"]
    )
    return {
        "total_panels": len(panels),
        "optical_panels_compliant": optical_ok,
        "wise_panels_total": len(wise_panels),
        "wise_panels_with_red_2010": wise_with_red,
        "wise_panels_cyan_only_at_2010_center": wise_cyan_only,
    }


def evaluate_counterfactual(
    panels: tuple[dict[str, Any], ...] | list[dict[str, Any]] = PANEL_AUDIT_4X4,
) -> dict[str, Any]:
    """Evaluate H0 (all 8 WISE panels obey the RED=2010 / CYAN=2020 legend) vs H1."""
    stats = summarize_wise_legend_compliance(panels)

    # Binary kill condition: H0 is falsified if any 2010 WISE panel omits the RED 2010 circle
    # or plots a CYAN-only 2020-colored circle at the 2010 center.
    h0_falsified = (
        stats["wise_panels_with_red_2010"] < stats["wise_panels_total"]
        or stats["wise_panels_cyan_only_at_2010_center"] > 0
    )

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
                "Context-failed 1x via explicit Author \u2260 Auditor downgrade of C08: all 8/8 optical "
                "panels (DSS2 + LS-DR10) use genuine archival cutouts with accurate Gaia DR3 PM "
                "vectors, but 0/8 WISE W3/W4 panels plot the legend's RED 2010 circle and 8/8 plot "
                "ONLY a CYAN circle at the 2010 center (dx ~ 0, dy ~ 0). Maybe in another version of "
                "the plotting script the epoch markers match the legend; we cannot know from this figure."
            ),
            "metrics": {
                **stats,
                "star1_ls_dr10_cyan_offset_px": [-7.8, 4.5],
                "star1_wise_w3_cyan_px_count": 206,
                "star1_wise_w4_cyan_px_count": 187,
                "frozen_script_bug_disclosure": (
                    "Frozen strict cyan mask (R<90 & G>180 & B>200) clipped Star #1's yellow-bg "
                    "W3/W4 rings to 9 & 5 px (<15), inverting wise_panels_with_cyan==8 to False."
                ),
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
        "scope_limit": "Survived only within supplied synthetic compliant panel table.",
        "metrics": stats,
    }


def generate_svg() -> str:
    """Generate deterministic 4x4 panel audit matrix SVG for CF10."""
    W, H = 960, 520
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #334155; }",
        "    .note { font-size: 9.2px; fill: #475569; }",
        "    .foot { font-size: 9.2px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="944" height="504" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF10: Post 2 Proper-Motion Figure — Epoch-Marker Audit (4x4 Matrix)</text>',
        '  <text x="26" y="52" class="sub">Legend: RED=2010 WISE, CYAN=2020 star; audit finds 0/8 WISE draw RED and 8/8 draw CYAN at (0,0)</text>',
        '  <rect x="774" y="18" width="162" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="855" y="35" text-anchor="middle" font-size="10.5" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x (AUDIT)</text>',
    ]

    # 4x4 grid showing actual rendered markers vs legend expectation
    cols = ["1990s DSS2", "2020s LS-DR10", "2010 WISE W3", "2010 WISE W4"]
    col_sub = ["Expected: RED (2010)", "Expected: RED + CYAN", "Expected: RED (2010)", "Expected: RED (2010)"]
    x_starts = [142, 336, 530, 724]
    cw, rh = 182, 82

    for ci, (cname, csub) in enumerate(zip(cols, col_sub)):
        x = x_starts[ci]
        hdr_bg = "#f0fdfa" if ci < 2 else "#fef2f2"
        hdr_fg = "#0f766e" if ci < 2 else "#b91c1c"
        lines.append(f'  <rect x="{x}" y="70" width="{cw}" height="40" rx="5" fill="{hdr_bg}" stroke="{hdr_fg}" stroke-width="1"/>')
        lines.append(f'  <text x="{x + cw/2:.1f}" y="87" text-anchor="middle" font-size="11" font-weight="700" fill="{hdr_fg}">{escape(cname)}</text>')
        lines.append(f'  <text x="{x + cw/2:.1f}" y="102" text-anchor="middle" font-size="9.2" fill="{hdr_fg}">{escape(csub)}</text>')

    star_meta = [
        (1, "Star #1", "PM 157.4 mas/yr", "4.72\" / 30 yr"),
        (2, "Star #2", "PM 84.6 mas/yr", "2.54\" / 30 yr"),
        (3, "Star #3", "PM 79.5 mas/yr", "2.39\" / 30 yr"),
        (4, "Star #4", "PM 32.7 mas/yr", "0.98\" / 30 yr"),
    ]
    by_key = {(p["star"], p["col"]): p for p in PANEL_AUDIT_4X4}

    for ri, (snum, slbl, spm, s30) in enumerate(star_meta):
        y = 120 + ri * (rh + 8)
        lines.append(f'  <rect x="24" y="{y}" width="108" height="{rh}" rx="5" fill="#f8fafc" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="78" y="{y + 28}" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">{slbl}</text>')
        lines.append(f'  <text x="78" y="{y + 46}" text-anchor="middle" class="note">{spm}</text>')
        lines.append(f'  <text x="78" y="{y + 62}" text-anchor="middle" class="note">{s30}</text>')

        for ci, cname in enumerate(cols):
            x = x_starts[ci]
            p = by_key[(snum, cname)]
            compliant = (p["red"] == p["expected_red"]) and (p["cyan"] == p["expected_cyan"])
            bg = "#f8fafc" if compliant else "#fef2f2"
            bd = "#cbd5e1" if compliant else "#dc2626"
            lines.append(f'  <rect x="{x}" y="{y}" width="{cw}" height="{rh}" rx="5" fill="{bg}" stroke="{bd}" stroke-width="{"1" if compliant else "1.4"}"/>')

            # Mini-reticle schematic on left of cell
            mx, my = x + 36, y + 40
            lines.append(f'  <rect x="{mx - 22}" y="{my - 22}" width="44" height="44" rx="4" fill="#1e293b"/>')
            lines.append(f'  <line x1="{mx - 18}" y1="{my}" x2="{mx + 18}" y2="{my}" stroke="#475569" stroke-width="0.6"/>')
            lines.append(f'  <line x1="{mx}" y1="{my - 18}" x2="{mx}" y2="{my + 18}" stroke="#475569" stroke-width="0.6"/>')
            if p["red"]:
                lines.append(f'  <circle cx="{mx}" cy="{my}" r="10" fill="none" stroke="#ef4444" stroke-width="2"/>')
            if p["cyan"]:
                dx = -7 if (ci == 1 and snum == 1) else (-4 if ci == 1 else 0)
                dy = 4 if (ci == 1 and snum == 1) else (3 if ci == 1 else 0)
                lines.append(f'  <circle cx="{mx + dx}" cy="{my + dy}" r="10" fill="none" stroke="#06b6d4" stroke-width="2"/>')

            status_txt = "COMPLIANT" if compliant else "LEGEND VIOLATION"
            s_col = "#0f766e" if compliant else "#b91c1c"
            obs_txt = (
                "RED + CYAN" if (p["red"] and p["cyan"])
                else ("RED only" if p["red"] else "CYAN only (0 RED)")
            )
            lines.append(f'  <text x="{x + 68}" y="{y + 26}" font-size="9.2" font-weight="700" fill="{s_col}">{status_txt}</text>')
            lines.append(f'  <text x="{x + 68}" y="{y + 44}" font-size="9.5" font-weight="700" fill="#1e293b">{obs_txt}</text>')
            lines.append(f'  <text x="{x + 68}" y="{y + 62}" class="note">{escape(p["note"])}</text>')

    # Bottom audit summary banner
    lines.append('  <rect x="24" y="476" width="912" height="24" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append(
        '  <text x="36" y="492" class="foot">Summary: 8/8 optical panels compliant (DSS2/LS-DR10 + Gaia PM); 0/8 WISE show RED 2010, 8/8 show CYAN at (0,0). Audited downgrade from buggy frozen mask.</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF10 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
