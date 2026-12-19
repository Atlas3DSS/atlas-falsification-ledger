"""Deterministic verification and SVG chart generator for Bundle 23 (CF18).

Counterfactual pair (Posts 3 C08 & Post 4 C2 on Gaia DR3 1227155036451758208):
Claim that Gaia DR3 1227155036451758208 is 'uncataloged' with '0 prior papers' /
'still 0 prior papers on it' versus coordinate-matched peer-reviewed survey catalog
papers (Marton+2016, Heinze+2018, Chen+2020) and the public ELG-4 anomaly release
58.56 hours before Post 3.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "23_chain_cf18"
CLAIM_ID = "cf18_1227155036451758208_prior_literature_and_elg4"

POST3_UTC = "2026-12-12T22:14:20Z"
POST4_UTC = "2026-12-12T22:20:53Z"

# Verified preceding records specifically for Gaia DR3 1227155036451758208 (<= 1" coordinate match)
PRIOR_RECORDS_1227: tuple[dict[str, Any], ...] = (
    {
        "id": "marton2016",
        "kind": "peer_reviewed_survey_catalog",
        "date_utc": "2016-05-01T00:00:00Z",
        "ref_post_utc": POST3_UTC,
        "sep_arcsec": 0.28,
        "citation": "Marton et al. (2016, MNRAS 458, 3479, J/MNRAS/458/3479/clasiii)",
        "alias_or_detail": "J141635.61+135935.0 (sep 0.28\"): AllWISE Class III / evolved YSO candidate",
    },
    {
        "id": "heinze2018",
        "kind": "peer_reviewed_survey_catalog",
        "date_utc": "2018-12-01T00:00:00Z",
        "ref_post_utc": POST3_UTC,
        "sep_arcsec": 0.05,
        "citation": "Heinze et al. (2018, AJ 156, 241, J/AJ/156/241/table4)",
        "alias_or_detail": "ATO J214.1484+13.9930 (sep 0.05\", 175 epochs, 1.58x chromatic scatter)",
    },
    {
        "id": "chen2020",
        "kind": "peer_reviewed_survey_catalog",
        "date_utc": "2020-07-01T00:00:00Z",
        "ref_post_utc": POST3_UTC,
        "sep_arcsec": 0.05,
        "citation": "Chen et al. (2020, ApJS 249, 18, J/ApJS/249/18 table3)",
        "alias_or_detail": "ZTFJ141635.63+135934.8 (sep 0.05\", gAmp=0.164, rAmp=0.162)",
    },
    {
        "id": "elg4_github",
        "kind": "public_code_release",
        "date_utc": "2026-12-10T11:40:55Z",
        "ref_post_utc": POST3_UTC,
        "sep_arcsec": 0.00,
        "citation": "pharaouk/elg-discoveries commit 765cde4c6355b2308a438eca97aee9263aabab2c",
        "alias_or_detail": "ELG-4 mid-IR + optical anomaly released 58.56 hours before Post 3",
    },
)


def parse_utc(iso_str: str) -> datetime:
    if not isinstance(iso_str, str) or not iso_str.endswith("Z"):
        raise ValueError(f"Expected UTC ISO-8601 string ending in Z, got {iso_str!r}")
    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).astimezone(timezone.utc)


def lead_time_hours(prior_utc: str, post_utc: str) -> float:
    t0 = parse_utc(prior_utc)
    t1 = parse_utc(post_utc)
    return (t1 - t0).total_seconds() / 3600.0


def evaluate_counterfactual(
    records: tuple[dict[str, Any], ...] | list[dict[str, Any]] = PRIOR_RECORDS_1227,
) -> dict[str, Any]:
    """Evaluate H0 (Gaia DR3 1227155036451758208 has 0 prior papers/public anomaly releases) vs H1."""
    if not isinstance(records, (list, tuple)):
        raise ValueError("records must be a sequence")

    peer_reviewed = []
    public_releases = []
    for rec in records:
        hrs = lead_time_hours(rec["date_utc"], rec["ref_post_utc"])
        if hrs <= 0.0:
            continue
        if rec["kind"] == "peer_reviewed_survey_catalog":
            peer_reviewed.append({"id": rec["id"], "lead_years": round(hrs / 8766.0, 2)})
        else:
            public_releases.append({"id": rec["id"], "lead_hours": round(hrs, 2)})

    # Binary kill condition (1 counterfactual pair for 1227155036451758208 only):
    # Kill H0 if >= 1 coordinate-matched peer-reviewed catalog publication OR prior public
    # anomaly release precedes Post 3 (2026-12-12T22:14:20Z).
    h0_falsified = (len(peer_reviewed) >= 1) or (len(public_releases) >= 1)

    if h0_falsified:
        elg4_hrs = next((x["lead_hours"] for x in public_releases if x["id"] == "elg4_github"), None)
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
                "Context-failed 1x for Posts 3-4 'uncataloged / 0 prior papers' on Gaia DR3 "
                "1227155036451758208: <=1\" coordinate cross-matching finds 3 peer-reviewed "
                "survey catalog papers (Marton+2016 MNRAS 458, 3479 Class III YSO; Heinze+2018 "
                "AJ 156, 241 ATLAS 1.58x chromatic variable; Chen+2020 ApJS 249, 18 ZTF variable) "
                "plus public GitHub anomaly release ELG-4 (pharaouk/elg-discoveries) 58.56 hours "
                "before Post 3. Narrow surviving subset: 0 SIMBAD entries, 0 arXiv alias hits "
                "(across 7 IDs), 0 Gaia vari_summary / AAVSO VSX rows, and 0 dedicated single-object "
                "papers. Maybe under the narrower scope '0 dedicated single-object papers' it holds; "
                "the unqualified 'uncataloged / 0 prior papers' claim fails."
            ),
            "metrics": {
                "peer_reviewed_survey_catalog_count": len(peer_reviewed),
                "public_prior_release_count": len(public_releases),
                "elg4_prior_lead_hours": elg4_hrs,
                "oldest_record_lead_years": max((x["lead_years"] for x in peer_reviewed), default=0.0),
                "simbad_entries": 0,
                "arxiv_alias_hits": 0,
                "gaia_vari_summary_rows": 0,
                "dedicated_single_object_papers": 0,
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
        "scope_limit": "Survived only within supplied synthetic zero-prior-record inputs.",
        "metrics": {
            "peer_reviewed_survey_catalog_count": len(peer_reviewed),
            "public_prior_release_count": len(public_releases),
        },
    }


def generate_svg() -> str:
    """Generate deterministic prior-literature timeline SVG for Gaia DR3 1227155036451758208 (CF18)."""
    W, H = 960, 440
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "  <style>",
        "    text { font-family: 'Liberation Sans', 'DejaVu Sans', Helvetica, Arial, sans-serif; }",
        "    .title { font-size: 14.8px; font-weight: 700; fill: #0f172a; }",
        "    .sub { font-size: 10.8px; fill: #475569; }",
        "    .ptitle { font-size: 12px; font-weight: 700; fill: #1e293b; }",
        "    .tick { font-size: 10px; fill: #334155; }",
        "    .val { font-size: 9.6px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.2px; fill: #475569; }",
        "    .foot { font-size: 9.1px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="944" height="424" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF18: Gaia DR3 1227155036451758208 "0 Prior Papers" vs. Survey Catalogs &amp; ELG-4</text>',
        '  <text x="26" y="52" class="sub">Coordinate matching (&lt;=0.3&quot;) finds 3 peer-reviewed survey catalog papers (2016-2020) plus public ELG-4 release (-58.56 hr)</text>',
        '  <rect x="802" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="869" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    lines.append('  <rect x="24" y="68" width="912" height="252" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="88" class="ptitle">Verified Preceding Records for Gaia DR3 1227155036451758208 Before Post 3 (2026-12-12 22:14Z)</text>')

    x_bar0, x_bar_w = 642, 200
    max_log_h = math.log10(120000.0)
    for hrs_t, tlbl in [(24, "1 d"), (720, "1 mo"), (8766, "1 yr"), (87660, "10 yr")]:
        tx = x_bar0 + (math.log10(hrs_t) / max_log_h) * x_bar_w
        lines.append(f'  <line x1="{tx:.1f}" y1="116" x2="{tx:.1f}" y2="294" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="310" text-anchor="middle" class="tick">{tlbl}</text>')
    lines.append(f'  <line x1="{x_bar0}" y1="116" x2="{x_bar0}" y2="294" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{x_bar0 + x_bar_w/2:.1f}" y="110" text-anchor="middle" font-size="9.5" font-weight="700" fill="#334155">Lead Time Before Post 3 (log10 hr)</text>')

    kind_style = {
        "peer_reviewed_survey_catalog": ("#1d4ed8", "PEER-REV CATALOG"),
        "public_code_release": ("#dc2626", "PUBLIC GITHUB"),
    }
    for i, rec in enumerate(PRIOR_RECORDS_1227):
        y = 122 + i * 42
        hrs = lead_time_hours(rec["date_utc"], rec["ref_post_utc"])
        col, badge = kind_style[rec["kind"]]
        lead_lbl = f"-{hrs/8766.0:.1f} yr" if hrs >= 8766 else f"-{hrs:.2f} hr"
        lines.append(f'  <rect x="36" y="{y}" width="594" height="34" rx="4" fill="#ffffff" stroke="#e2e8f0"/>')
        lines.append(f'  <rect x="42" y="{y + 7}" width="108" height="20" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="96" y="{y + 20}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#ffffff">{badge}</text>')
        lines.append(f'  <text x="158" y="{y + 15}" font-size="9.6" font-weight="700" fill="#0f172a">{escape(rec["citation"])}</text>')
        lines.append(f'  <text x="158" y="{y + 28}" class="note">{escape(rec["alias_or_detail"])}</text>')

        bw = max(6.0, (math.log10(hrs) / max_log_h) * x_bar_w)
        lines.append(f'  <rect x="{x_bar0}" y="{y + 8}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="{x_bar0 + bw + 6:.1f}" y="{y + 21}" class="val" fill="{col}">{lead_lbl}</text>')

    # De Morgan surviving narrow subset box
    lines.append('  <rect x="24" y="330" width="912" height="64" rx="5" fill="#f0fdfa" stroke="#0f766e" stroke-width="0.9"/>')
    lines.append('  <text x="38" y="349" font-size="10" font-weight="700" fill="#0f766e">De Morgan Narrow Surviving Subset (Gaia DR3 1227155036451758208):</text>')
    lines.append('  <text x="38" y="366" class="note">0 SIMBAD entries, 0 arXiv alias hits across 7 identifiers, 0 Gaia vari_summary / AAVSO VSX rows, and 0 dedicated single-object papers.</text>')
    lines.append('  <text x="38" y="382" class="note">String-searching only the Gaia integer ID misses coordinate-matched AllWISE / ATLAS / ZTF survey-catalog aliases.</text>')

    lines.append(
        '  <text x="26" y="416" class="foot">Sources: VizieR J/MNRAS/458/3479 (Marton+2016), J/AJ/156/241 (Heinze+2018), J/ApJS/249/18 (Chen+2020); pharaouk/elg-discoveries (765cde4c63).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF18 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
