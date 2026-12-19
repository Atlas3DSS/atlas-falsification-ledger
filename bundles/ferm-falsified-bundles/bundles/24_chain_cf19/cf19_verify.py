"""Deterministic verification and SVG chart generator for Bundle 24 (CF19).

Counterfactual pair (Post 1 C1): Claim that an autonomous agent rediscovered
three named mid-IR targets (Hephaistos Candidate F, Candidate I, and JWST GO
8301 Target #17) without prior literature lookup versus Gate 0 provenance
non-identifiability (all 3 targets were public 4.5-31.2 months before Post 1
and zero signed tool-call or knowledge-cutoff isolation logs were supplied).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "24_chain_cf19"
CLAIM_ID = "cf19_post1_c1_autonomous_discovery_provenance"

POST1_UTC = "2026-12-12T21:53:21Z"

# Verified public availability records for all 3 named Post 1 targets prior to 2026-12-12T21:53:21Z
POST1_PRIOR_PUBLIC_RECORDS: tuple[dict[str, Any], ...] = (
    {
        "id": "suazo2024",
        "target_id": "2956570141274256512",
        "target_label": "Cand F",
        "kind": "peer_reviewed_paper",
        "date_utc": "2024-05-06T00:00:00Z",
        "citation": "Suazo et al. (2024, MNRAS 531, 695; arXiv:2405.02927)",
        "detail": "Project Hephaistos II: Candidate F published 31.2 mo before Post 1",
    },
    {
        "id": "jwst_go8301",
        "target_id": "4936999799344230400",
        "target_label": "JWST #17",
        "kind": "public_observatory_program",
        "date_utc": "2025-06-01T00:00:00Z",
        "citation": "STScI JWST Cycle 4 GO 8301 (8301.pdf, PI Inseok Song)",
        "detail": "Target #17 Gaia-DR2-4936999799344230400 public 18.4 mo before Post 1",
    },
    {
        "id": "ren2026",
        "target_id": "3854090071297359616",
        "target_label": "Cand F & I",
        "kind": "preprint_cohort",
        "date_utc": "2026-07-03T00:00:00Z",
        "citation": "Ren et al. (2026-07-03, arXiv:2607.03619)",
        "detail": "Archival audit of expanded Hephaistos cohort (A-J) public 5.4 mo prior",
    },
    {
        "id": "korn2026",
        "target_id": "3854090071297359616",
        "target_label": "Cand F & I",
        "kind": "preprint_cohort",
        "date_utc": "2026-07-28T00:00:00Z",
        "citation": "Korn et al. (2026-07-28, arXiv:2607.25701)",
        "detail": "Project Hephaistos III cohort characterization public 4.5 mo prior",
    },
)


def parse_utc(iso_str: str) -> datetime:
    if not isinstance(iso_str, str) or not iso_str.endswith("Z"):
        raise ValueError(f"Expected UTC ISO-8601 string ending in Z, got {iso_str!r}")
    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).astimezone(timezone.utc)


def lead_time_months(prior_utc: str, post_utc: str = POST1_UTC) -> float:
    """Exact lead time in mean Gregorian months (30.4375 days = 730.5 hours)."""
    t0 = parse_utc(prior_utc)
    t1 = parse_utc(post_utc)
    return ((t1 - t0).total_seconds() / 3600.0) / 730.5


def evaluate_counterfactual(
    prior_records: tuple[dict[str, Any], ...] | list[dict[str, Any]] = POST1_PRIOR_PUBLIC_RECORDS,
    post_utc: str = POST1_UTC,
    signed_tool_call_logs_supplied: bool = False,
    airgapped_knowledge_cutoff_verified: bool = False,
) -> dict[str, Any]:
    """Evaluate H0 (Post 1 C1 lookup-free autonomous rediscovery is empirically verifiable) vs H1."""
    if not isinstance(prior_records, (list, tuple)):
        raise ValueError("prior_records must be a sequence")
    if not isinstance(signed_tool_call_logs_supplied, bool):
        raise ValueError("signed_tool_call_logs_supplied must be bool")
    if not isinstance(airgapped_knowledge_cutoff_verified, bool):
        raise ValueError("airgapped_knowledge_cutoff_verified must be bool")

    preceding: list[dict[str, Any]] = []
    targets_public_prior: set[str] = set()
    for rec in prior_records:
        mo = lead_time_months(rec["date_utc"], post_utc)
        if mo > 0.0:
            preceding.append({"id": rec["id"], "lead_months": round(mo, 1)})
            targets_public_prior.add(str(rec["target_id"]))

    # Binary kill condition (1 counterfactual pair — Post 1 C1 only):
    # H0 ("verifiably lookup-free autonomous discovery") fails Gate 0 identifiability if
    # any named target was already public prior to post_utc AND either signed tool-call
    # transcripts or verified knowledge-cutoff isolation are absent.
    provenance_verified = signed_tool_call_logs_supplied and airgapped_knowledge_cutoff_verified
    h0_falsified = (len(preceding) >= 1) and (not provenance_verified)

    if h0_falsified:
        lead_vals = [x["lead_months"] for x in preceding]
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
                "Context-failed 1x at Gate 0 (non-identifiable provenance) for Post 1 C1: "
                "all 3 named targets (2956570141274256512, 4936999799344230400, 3854090071297359616) "
                "were published 4.5-31.2 months prior to Post 1 (Suazo+2024: 31.2 mo; STScI GO 8301: "
                "18.4 mo; Ren+2026: 5.4 mo; Korn+2026: 4.5 mo), and 0 signed tool-call transcripts or "
                "air-gapped knowledge-cutoff logs were supplied. Prior public availability proves "
                "non-identifiability, not cheating: genuine independent rediscovery and recall/lookup "
                "are observationally indistinguishable without audited execution logs."
            ),
            "metrics": {
                "named_targets_public_prior": len(targets_public_prior),
                "prior_public_records_count": len(preceding),
                "min_lead_months": min(lead_vals),
                "ren2026_lead_months": next((x["lead_months"] for x in preceding if x["id"] == "ren2026"), None),
                "max_lead_months": max(lead_vals),
                "signed_tool_call_logs_supplied": signed_tool_call_logs_supplied,
                "airgapped_knowledge_cutoff_verified": airgapped_knowledge_cutoff_verified,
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
        "scope_limit": "Survived only within supplied synthetic verified-log or zero-prior-public inputs.",
        "metrics": {
            "named_targets_public_prior": len(targets_public_prior),
            "prior_public_records_count": len(preceding),
            "signed_tool_call_logs_supplied": signed_tool_call_logs_supplied,
            "airgapped_knowledge_cutoff_verified": airgapped_knowledge_cutoff_verified,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel provenance timeline & Gate 0 checklist SVG for CF19."""
    W, H = 960, 450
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
        '  <rect x="8" y="8" width="944" height="434" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF19: Post 1 C1 Lookup-Free Autonomous Rediscovery — Gate 0 Provenance Audit</text>',
        '  <text x="26" y="52" class="sub">All 3 named Post 1 targets were public 4.5-31.2 months before 2026-12-12T21:53Z with 0 signed execution or cutoff logs</text>',
        '  <rect x="802" y="18" width="134" height="26" rx="13" fill="#fef2f2" stroke="#dc2626" stroke-width="1.2"/>',
        '  <text x="869" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#b91c1c">FALSIFIED [x] 1x</text>',
    ]

    lines.append('  <rect x="24" y="68" width="912" height="252" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="88" class="ptitle">Prior Public Availability of All 3 Named Post 1 Targets Before 2026-12-12 21:53 UTC</text>')

    x_bar0, x_bar_w = 642, 210
    max_mo = 36.0
    for mo_t in (0, 6, 12, 18, 24, 30, 36):
        tx = x_bar0 + (mo_t / max_mo) * x_bar_w
        lines.append(f'  <line x1="{tx:.1f}" y1="116" x2="{tx:.1f}" y2="294" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="310" text-anchor="middle" class="tick">{mo_t} mo</text>')
    lines.append(f'  <line x1="{x_bar0}" y1="116" x2="{x_bar0}" y2="294" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="{x_bar0 + x_bar_w/2:.1f}" y="110" text-anchor="middle" font-size="9.5" font-weight="700" fill="#334155">Public Lead Time Before Post 1 (months)</text>')

    kind_style = {
        "peer_reviewed_paper": ("#1d4ed8", "PEER-REV PAPER"),
        "public_observatory_program": ("#0f766e", "STScI PROGRAM"),
        "preprint_cohort": ("#d97706", "ARXIV PREPRINT"),
    }
    for i, rec in enumerate(POST1_PRIOR_PUBLIC_RECORDS):
        y = 122 + i * 42
        mo = lead_time_months(rec["date_utc"], POST1_UTC)
        col, badge = kind_style[rec["kind"]]
        lines.append(f'  <rect x="36" y="{y}" width="594" height="34" rx="4" fill="#ffffff" stroke="#e2e8f0"/>')
        lines.append(f'  <rect x="42" y="{y + 7}" width="104" height="20" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="94" y="{y + 20}" text-anchor="middle" font-size="8.4" font-weight="700" fill="#ffffff">{badge}</text>')
        lines.append(f'  <text x="154" y="{y + 15}" font-size="9.6" font-weight="700" fill="#0f172a">{escape(rec["citation"])}</text>')
        lines.append(f'  <text x="154" y="{y + 28}" class="note">{escape(rec["detail"])}</text>')

        bw = max(6.0, (mo / max_mo) * x_bar_w)
        lines.append(f'  <rect x="{x_bar0}" y="{y + 8}" width="{bw:.1f}" height="18" rx="3" fill="{col}"/>')
        lines.append(f'  <text x="{x_bar0 + bw + 6:.1f}" y="{y + 21}" class="val" fill="{col}">-{mo:.1f} mo</text>')

    lines.append('  <rect x="24" y="330" width="912" height="72" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="0.9"/>')
    lines.append('  <text x="38" y="349" font-size="10" font-weight="700" fill="#b91c1c">Gate 0 Non-Identifiability Boundary (Not an Accusation of Misconduct):</text>')
    lines.append('  <text x="38" y="366" class="note">Signed tool-call logs supplied: FALSE (0). Verified air-gapped knowledge-cutoff isolation: FALSE (0).</text>')
    lines.append('  <text x="38" y="382" class="note">Because all 3 named targets were already public 4.5-31.2 mo prior, independent rediscovery vs. web/memory recall cannot be separated.</text>')

    lines.append(
        '  <text x="26" y="424" class="foot">Sources: Suazo+2024 (MNRAS 531, 695; arXiv:2405.02927); STScI JWST Cycle 4 GO 8301 (8301.pdf); Ren+2026 (arXiv:2607.03619); Korn+2026 (arXiv:2607.25701).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF19 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
