"""Deterministic verification and SVG chart generator for Bundle 09 (CF04).

Counterfactual pair: Post 1 claim that Candidates F and I are 'the 2 still-unresolved'
Project Hephaistos stars versus the published 10-star cohort (A-J) resolution record
across arXiv:2405.02927, 2405.14921, 2501.05152, 2607.03619, 2607.09460, and 2607.25701.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "09_chain_cf04"
CLAIM_ID = "cf04_hephaistos_10star_resolution_accounting"

COHORT_AJ: tuple[dict[str, Any], ...] = (
    {"id": "A", "tier": "suggestive_archival", "definitively_resolved": False, "zero_archival_flags": False, "evidence": "Radio 4.9\" offset, alpha=0.40+/-0.35 (no VLBI/JWST)"},
    {"id": "B", "tier": "significant_archival", "definitively_resolved": False, "zero_archival_flags": False, "evidence": "Radio 0.4\" offset, alpha=0.63+/-0.11 (no JWST)"},
    {"id": "C", "tier": "significant_archival", "definitively_resolved": False, "zero_archival_flags": False, "evidence": "Near-IR companion at 3.50\" offset (no JWST)"},
    {"id": "D", "tier": "definitively_resolved", "definitively_resolved": True, "zero_archival_flags": False, "evidence": "JWST/MIRI z~0.9 Hot DOG within ~1\" (arXiv:2607.09460)"},
    {"id": "E", "tier": "definitively_resolved", "definitively_resolved": True, "zero_archival_flags": False, "evidence": "JWST/MIRI z~0.4 starburst within ~1\" (arXiv:2607.09460)"},
    {"id": "F", "tier": "zero_archival_flags", "definitively_resolved": False, "zero_archival_flags": True, "evidence": "Gaia 2956570141274256512: zero archival flags"},
    {"id": "G", "tier": "definitively_resolved", "definitively_resolved": True, "zero_archival_flags": False, "evidence": "VLBI resolved T_b>10^8 K AGN (arXiv:2501.05152)"},
    {"id": "H", "tier": "suggestive_archival", "definitively_resolved": False, "zero_archival_flags": False, "evidence": "Marginal astrometric/centroid flag (arXiv:2607.03619)"},
    {"id": "I", "tier": "zero_archival_flags", "definitively_resolved": False, "zero_archival_flags": True, "evidence": "Gaia 3854090071297359616: zero archival flags"},
    {"id": "J", "tier": "suggestive_archival", "definitively_resolved": False, "zero_archival_flags": False, "evidence": "Marginal W3/W4 centroid offset flag (arXiv:2607.03619)"},
)

VALID_TIERS = frozenset(
    {"definitively_resolved", "significant_archival", "suggestive_archival", "zero_archival_flags"}
)


def summarize_cohort(cohort: tuple[dict[str, Any], ...] | list[dict[str, Any]] = COHORT_AJ) -> dict[str, int]:
    if not cohort:
        raise ValueError("cohort must be non-empty")
    counts = {k: 0 for k in VALID_TIERS}
    definitively_resolved = 0
    zero_flags = 0
    seen_ids: set[str] = set()
    for row in cohort:
        cid = row.get("id")
        tier = row.get("tier")
        res = row.get("definitively_resolved")
        zf = row.get("zero_archival_flags")
        if not isinstance(cid, str) or not cid or cid in seen_ids:
            raise ValueError(f"invalid or duplicate candidate id: {cid!r}")
        if tier not in VALID_TIERS:
            raise ValueError(f"invalid tier: {tier!r}")
        if not isinstance(res, bool) or not isinstance(zf, bool):
            raise ValueError("boolean flags required")
        seen_ids.add(cid)
        counts[tier] += 1
        if res:
            definitively_resolved += 1
        if zf:
            zero_flags += 1
    total = len(cohort)
    return {
        "total_cohort": total,
        "definitively_resolved_count": definitively_resolved,
        "lacking_definitive_resolution_count": total - definitively_resolved,
        "significant_archival_count": counts["significant_archival"],
        "suggestive_or_marginal_archival_count": counts["suggestive_archival"],
        "zero_archival_flags_count": zero_flags,
    }


def evaluate_counterfactual(
    cohort: tuple[dict[str, Any], ...] | list[dict[str, Any]] = COHORT_AJ,
    claimed_unresolved_count: int = 2,
) -> dict[str, Any]:
    """Evaluate H0 (exactly 2 Hephaistos stars remain unresolved: F and I) vs H1."""
    if isinstance(claimed_unresolved_count, bool) or not isinstance(claimed_unresolved_count, int) or claimed_unresolved_count < 0:
        raise ValueError("claimed_unresolved_count must be a non-negative integer")
    stats = summarize_cohort(cohort)
    # Binary kill condition: H0 is falsified if > claimed_unresolved_count candidates lack
    # definitive high-resolution confirmation (VLBI/JWST), or if suggestive/marginal archival
    # candidates remain unresolved.
    h0_falsified = stats["lacking_definitive_resolution_count"] > claimed_unresolved_count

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
                "Context-failed 1x in this tested context (Project Hephaistos 10-star A-J literature "
                "record through July 2026: arXiv:2501.05152, 2607.03619, 2607.09460, 2607.25701); "
                "F and I are strictly the 2 candidates with zero archival flags in Ren+2026, not the "
                "only 2 unresolved stars overall (7/10 lack definitive VLBI/JWST confirmation). "
                "Maybe in another context (if all archival flags are later confirmed) it works; "
                "we cannot know from here."
            ),
            "metrics": {
                **stats,
                "claimed_unresolved_count": claimed_unresolved_count,
            },
            "de_morgan_split": {
                "zero_archival_flags_is_two_F_and_I": "CONFIRMED (F, I)",
                "all_other_eight_definitively_resolved": "FALSIFIED (only 3/10 G, D, E definitively resolved; A, H, J marginal/suggestive; B, C archival only)",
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
        "scope_limit": "Survived only within supplied synthetic cohort record.",
        "metrics": {**stats, "claimed_unresolved_count": claimed_unresolved_count},
    }


def generate_svg() -> str:
    """Generate deterministic 10-star Hephaistos cohort resolution chart."""
    W, H = 960, 520
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 15.5px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 11px; fill: #475569; }",
        "    .ptitle { font-size: 12.2px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #334155; }",
        "    .val { font-size: 10px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.5px; fill: #475569; }",
        "    .foot { font-size: 9.2px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="944" height="504" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF04: Project Hephaistos 10-Star Cohort (A-J) — Resolution Accounting Audit</text>',
        '  <text x="26" y="52" class="sub">Post 1 claimed "the 2 still-unresolved" stars (F, I); archival audit shows 3/10 definitively resolved and 7/10 unconfirmed</text>',
        '  <rect x="802" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="869" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # Panel A: Stacked bar comparison (Post 1 claim vs Actual 2026-07 literature)
    lines.append('  <rect x="24" y="68" width="380" height="402" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Claimed vs. Published Resolution Counts</text>')
    lines.append('  <text x="38" y="106" class="note">Conflates "0 archival flags" (2) with "unresolved" (7)</text>')

    bx0, by0, by1 = 84, 396, 134
    bar_h = by0 - by1

    def sy(n: float) -> float:
        return by0 - (n / 10.0) * bar_h

    for tick in (0, 2, 4, 6, 8, 10):
        ty = sy(tick)
        lines.append(f'  <line x1="{bx0}" y1="{ty:.1f}" x2="386" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{bx0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{tick}</text>')
    lines.append(f'  <line x1="{bx0}" y1="{by0}" x2="386" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{bx0}" y1="{by1}" x2="{bx0}" y2="{by0}" stroke="#334155" stroke-width="1.2"/>')

    # Bar 1: Post 1 implied split (8 resolved, 2 unresolved)
    x1 = 132
    bw = 74
    h_res_c = (8 / 10.0) * bar_h
    h_unr_c = (2 / 10.0) * bar_h
    lines.append(f'  <rect x="{x1}" y="{by0 - h_res_c:.1f}" width="{bw}" height="{h_res_c:.1f}" fill="#94a3b8"/>')
    lines.append(f'  <text x="{x1 + bw/2:.1f}" y="{by0 - h_res_c/2 + 4:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">8 implied</text>')
    lines.append(f'  <rect x="{x1}" y="{by1:.1f}" width="{bw}" height="{h_unr_c:.1f}" fill="#dc2626"/>')
    lines.append(f'  <text x="{x1 + bw/2:.1f}" y="{by1 + h_unr_c/2 + 4:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">2 (F, I)</text>')
    lines.append(f'  <text x="{x1 + bw/2:.1f}" y="{by0 + 18}" text-anchor="middle" class="axis">Post 1 Claim</text>')

    # Bar 2: Actual 2026-07 4-tier split (3 definitive, 2 significant archival, 3 suggestive/marginal, 2 zero flags)
    x2 = 264
    tiers = [
        (3, "#0f766e", "3 VLBI/JWST"),
        (2, "#1d4ed8", "2 sig arch"),
        (3, "#d97706", "3 marg/sug"),
        (2, "#dc2626", "2 zero flag"),
    ]
    cur_y = by0
    for cnt, col, lbl in tiers:
        seg_h = (cnt / 10.0) * bar_h
        cur_y -= seg_h
        lines.append(f'  <rect x="{x2}" y="{cur_y:.1f}" width="{bw}" height="{seg_h:.1f}" fill="{col}"/>')
        lines.append(f'  <text x="{x2 + bw/2:.1f}" y="{cur_y + seg_h/2 + 4:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#ffffff">{lbl}</text>')
    lines.append(f'  <text x="{x2 + bw/2:.1f}" y="{by0 + 18}" text-anchor="middle" class="axis">2026-07 Record</text>')

    # Bracket showing 7/10 lacking definitive resolution
    y_top7 = by1
    y_bot7 = sy(3.0)
    bx_br = x2 + bw + 8
    lines.append(f'  <path d="M {bx_br} {y_top7:.1f} L {bx_br + 6} {y_top7:.1f} L {bx_br + 6} {y_bot7:.1f} L {bx_br} {y_bot7:.1f}" fill="none" stroke="#b91c1c" stroke-width="1.5"/>')
    lines.append(f'  <text x="{bx_br + 10}" y="{(y_top7 + y_bot7)/2 - 4:.1f}" font-size="9.5" font-weight="700" fill="#b91c1c">7/10</text>')
    lines.append(f'  <text x="{bx_br + 10}" y="{(y_top7 + y_bot7)/2 + 9:.1f}" font-size="9" fill="#b91c1c">no VLBI/</text>')
    lines.append(f'  <text x="{bx_br + 10}" y="{(y_top7 + y_bot7)/2 + 20:.1f}" font-size="9" fill="#b91c1c">JWST</text>')

    lines.append(f'  <text x="46" y="{(by0 + by1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 46 {(by0 + by1)/2:.1f})">Number of Candidates (of 10)</text>')

    # Panel B: Complete 10-star A-J status ledger
    lines.append('  <rect x="420" y="68" width="516" height="402" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="434" y="90" class="ptitle">B. Candidate-by-Candidate Status Ledger (A through J)</text>')
    lines.append('  <text x="434" y="106" class="note">Exact status across Ren+2024/2025/2026, Zackrisson+2026 (JWST), Korn+2026</text>')

    tier_style = {
        "definitively_resolved": ("#f0fdfa", "#0f766e", "RESOLVED (VLBI/JWST)"),
        "significant_archival": ("#eff6ff", "#1d4ed8", "SIGNIFICANT ARCHIVAL"),
        "suggestive_archival": ("#fffbeb", "#b45309", "SUGGESTIVE / MARGINAL"),
        "zero_archival_flags": ("#fef2f2", "#b91c1c", "ZERO ARCHIVAL FLAGS"),
    }
    y0_tbl = 122
    for idx, row in enumerate(COHORT_AJ):
        y = y0_tbl + idx * 33
        bg, fg, tag = tier_style[row["tier"]]
        lines.append(f'  <rect x="434" y="{y}" width="488" height="27" rx="4" fill="#ffffff" stroke="#e2e8f0"/>')
        lines.append(f'  <rect x="440" y="{y + 4}" width="24" height="19" rx="3" fill="{fg}"/>')
        lines.append(f'  <text x="452" y="{y + 17}" text-anchor="middle" font-size="11" font-weight="700" fill="#ffffff">{escape(row["id"])}</text>')
        lines.append(f'  <rect x="470" y="{y + 4}" width="134" height="19" rx="3" fill="{bg}" stroke="{fg}" stroke-width="0.8"/>')
        lines.append(f'  <text x="537" y="{y + 17}" text-anchor="middle" font-size="8.8" font-weight="700" fill="{fg}">{escape(tag)}</text>')
        lines.append(f'  <text x="612" y="{y + 17}" font-size="9.2" fill="#334155">{escape(row["evidence"])}</text>')

    lines.append(
        '  <text x="26" y="496" class="foot">Sources: Suazo+2024 (MNRAS 531, 695); Ren+2024/2025/2026 (2405.14921, 2501.05152, 2607.03619); Zackrisson+2026 (2607.09460); Korn+2026 (2607.25701).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF04 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
