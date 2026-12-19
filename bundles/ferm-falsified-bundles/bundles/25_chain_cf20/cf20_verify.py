"""Deterministic verification and SVG chart generator for Bundle 25 (CF20).

Counterfactual pair (Post 1 C2): Claim that a fourth unnamed object in Post 1's
autonomous discovery run was identified as a 'background galaxy' versus Gate 0
object-level non-identifiability (zero Gaia DR3 source_id, zero RA/Dec
coordinates, zero catalog designation, and zero Hephaistos candidate letter
supplied in Post 1 text or media).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "25_chain_cf20"
CLAIM_ID = "cf20_post1_c2_unnamed_background_galaxy_identifiability"

# Exact object-level identifier audit across all 4 objects referenced in Post 1 (2131870046297190460),
# using verbatim AllWISE wise_designation fields from Post 1 raw_results.json catalog_row.
POST1_OBJECT_IDENTIFIERS: tuple[dict[str, Any], ...] = (
    {
        "label": "Candidate F (C3)",
        "gaia_source_id": "2956570141274256512",
        "ra_dec_or_catalog_id": "AllWISE J051346.50-251111.4",
        "cohort_or_program_label": "Hephaistos Cand F",
        "numeric_sed_params_given": True,
    },
    {
        "label": "Candidate I (C4)",
        "gaia_source_id": "3854090071297359616",
        "ra_dec_or_catalog_id": "AllWISE J093954.31+070027.9",
        "cohort_or_program_label": "Hephaistos Cand I",
        "numeric_sed_params_given": True,
    },
    {
        "label": "JWST M-dwarf (C5)",
        "gaia_source_id": "4936999799344230400",
        "ra_dec_or_catalog_id": "AllWISE J021423.69-501137.6",
        "cohort_or_program_label": "JWST Cycle 4 GO 8301 #17",
        "numeric_sed_params_given": True,
    },
    {
        "label": "Unnamed BG Galaxy (C2)",
        "gaia_source_id": None,
        "ra_dec_or_catalog_id": None,
        "cohort_or_program_label": None,
        "numeric_sed_params_given": False,
    },
)


def identifier_completeness_score(obj: dict[str, Any]) -> int:
    """Count populated archival identifier fields (0..4) for a referenced astronomical object."""
    if not isinstance(obj, dict):
        raise ValueError("obj must be a dict")
    score = 0
    if isinstance(obj.get("gaia_source_id"), str) and obj["gaia_source_id"].strip():
        score += 1
    if isinstance(obj.get("ra_dec_or_catalog_id"), str) and obj["ra_dec_or_catalog_id"].strip():
        score += 1
    if isinstance(obj.get("cohort_or_program_label"), str) and obj["cohort_or_program_label"].strip():
        score += 1
    if obj.get("numeric_sed_params_given") is True:
        score += 1
    return score


def is_archivally_resolvable(obj: dict[str, Any]) -> bool:
    """An object is archivally resolvable iff a unique Gaia/catalog ID or coordinates are supplied."""
    has_gaia = isinstance(obj.get("gaia_source_id"), str) and bool(obj["gaia_source_id"].strip())
    has_coord_or_cat = isinstance(obj.get("ra_dec_or_catalog_id"), str) and bool(
        obj["ra_dec_or_catalog_id"].strip()
    )
    return has_gaia or has_coord_or_cat


def evaluate_counterfactual(
    c2_object: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate H0 (Post 1 C2 background-galaxy object is archivally resolvable for verification) vs H1."""
    target = POST1_OBJECT_IDENTIFIERS[3] if c2_object is None else c2_object
    score = identifier_completeness_score(target)
    resolvable = is_archivally_resolvable(target)

    # Binary kill condition (1 counterfactual pair — Post 1 C2 only):
    # H0 ("C2 background-galaxy finding is empirically resolvable") fails Gate 0 if
    # neither a Gaia source_id nor RA/Dec / catalog designation is supplied.
    h0_falsified = not resolvable

    if h0_falsified:
        named_scores = [identifier_completeness_score(o) for o in POST1_OBJECT_IDENTIFIERS[:3]]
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
                "Context-failed 1x at Gate 0 (object non-identifiability) for Post 1 C2: "
                "unlike the three named Post 1 targets (4/4 identifier fields each), the claimed "
                "background galaxy carries 0/4 identifier fields (no Gaia DR3 source_id, no RA/Dec, "
                "no AllWISE/NED designation, no Hephaistos candidate letter D/E/G). Live archival "
                "replication or falsification of the object's physical nature is impossible until "
                "coordinates or a catalog ID are disclosed."
            ),
            "metrics": {
                "c2_identifier_fields_present": score,
                "c2_identifier_fields_possible": 4,
                "c2_archivally_resolvable": resolvable,
                "named_post1_targets_count": len(named_scores),
                "named_post1_targets_min_fields": min(named_scores),
                "hephaistos_resolved_bg_galaxies_in_lit": 3,  # G (VLBI), D & E (JWST/MIRI)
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
        "scope_limit": "Survived Gate 0 resolvability only within supplied synthetic identifier inputs.",
        "metrics": {
            "c2_identifier_fields_present": score,
            "c2_archivally_resolvable": resolvable,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel Gate 0 object-identifiability SVG for CF20."""
    W, H = 960, 440
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 14.8px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 10.8px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .axis { font-size: 10.5px; font-weight: 700; fill: #334155; }",
        "    .tick { font-size: 10px; fill: #334155; }",
        "    .val { font-size: 9.6px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.2px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="944" height="424" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF20: Post 1 C2 Unnamed Background Galaxy — Gate 0 Object Identifiability</text>',
        '  <text x="26" y="52" class="sub">3 named Post 1 targets carry 4/4 archival lookup fields; C2 supplies 0/4 (no Gaia ID, no RA/Dec, no designation, no letter)</text>',
        '  <rect x="802" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="869" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    # --- Panel A: Identifier completeness bar chart (4 objects in Post 1) ---
    lines.append('  <rect x="24" y="68" width="460" height="328" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Archival Identifier Completeness (Post 1 Objects)</text>')
    lines.append('  <text x="38" y="106" class="note">Fields: Gaia ID, AllWISE/RA-Dec, cohort label, numeric SED parameters</text>')

    px0, bw_max = 178, 224
    py0, rh = 136, 56
    for tv in (0, 1, 2, 3, 4):
        tx = px0 + (tv / 4.0) * bw_max
        lines.append(f'  <line x1="{tx:.1f}" y1="{py0 - 8}" x2="{tx:.1f}" y2="{py0 + 4*rh - 14}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{py0 + 4*rh + 2}" text-anchor="middle" class="tick">{tv}/4</text>')
    lines.append(f'  <line x1="{px0}" y1="{py0 - 8}" x2="{px0}" y2="{py0 + 4*rh - 14}" stroke="#334155" stroke-width="1.2"/>')

    for i, obj in enumerate(POST1_OBJECT_IDENTIFIERS):
        y = py0 + i * rh
        sc = identifier_completeness_score(obj)
        col = "#0f766e" if sc > 0 else "#dc2626"
        lines.append(f'  <text x="{px0 - 8}" y="{y + 18}" text-anchor="end" class="tick">{escape(obj["label"])}</text>')
        if sc > 0:
            bw = (sc / 4.0) * bw_max
            lines.append(f'  <rect x="{px0}" y="{y + 4}" width="{bw:.1f}" height="22" rx="3" fill="{col}"/>')
            lines.append(f'  <text x="{px0 + bw - 6:.1f}" y="{y + 19}" text-anchor="end" font-size="9.5" font-weight="700" fill="#ffffff">{sc}/4 resolvable</text>')
        else:
            lines.append(f'  <rect x="{px0}" y="{y + 4}" width="6" height="22" rx="2" fill="{col}"/>')
            lines.append(f'  <text x="{px0 + 14}" y="{y + 19}" class="val" fill="{col}">0/4 (unresolvable at Gate 0)</text>')

    lines.append('  <text x="38" y="382" class="note">Gate 0 requires &gt;=1 resolvable sky identifier (Gaia ID or RA/Dec) before testing.</text>')

    # --- Panel B: Identifier Matrix & Literature Ambiguity ---
    lines.append('  <rect x="500" y="68" width="436" height="328" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="514" y="90" class="ptitle">B. Field-Level Audit &amp; Literature Mapping Ambiguity</text>')
    lines.append('  <text x="514" y="106" class="note">Post 1 omits which candidate (D, E, G, or another) is referenced by C2</text>')

    rows_b = [
        ("Gaia DR3 source_id", "MISSING (None)", "#dc2626", "Cannot execute live Gaia DR3 TAP lookup"),
        ("RA / Dec or AllWISE ID", "MISSING (None)", "#dc2626", "Cannot query NED, SIMBAD, LS-DR10, or unWISE"),
        ("Hephaistos letter (D/E/G)", "MISSING (None)", "#dc2626", "3 prior candidates (G VLBI; D, E JWST) are BG galaxies"),
        ("Numeric SED / distance", "MISSING (None)", "#dc2626", "Cannot even match by distance or W4 flux ratio"),
    ]
    for i, (field, status, col, note) in enumerate(rows_b):
        y = 122 + i * 56
        lines.append(f'  <rect x="514" y="{y}" width="408" height="46" rx="4" fill="#ffffff" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="524" y="{y + 17}" font-size="10" font-weight="700" fill="#0f172a">{escape(field)}</text>')
        lines.append(f'  <text x="912" y="{y + 17}" text-anchor="end" font-size="9" font-weight="700" fill="{col}">{escape(status)}</text>')
        lines.append(f'  <text x="524" y="{y + 34}" class="note">{escape(note)}</text>')

    lines.append('  <text x="514" y="368" class="note">Open resolution: disclose Gaia DR3 source_id or J2000 coordinates to allow</text>')
    lines.append('  <text x="514" y="382" class="note">independent archival NED/SDSS/LS-DR10/JWST background-galaxy verification.</text>')

    lines.append(
        '  <text x="26" y="416" class="foot">Sources: Post 1 intake artifact (2131870046297190460); Ren et al. (2025, arXiv:2501.05152, G); Zackrisson et al. (2026, arXiv:2607.09460, D &amp; E).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF20 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
