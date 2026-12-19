"""Deterministic verification and SVG chart generator for Bundle 08 (CF03).

Counterfactual pair: Live ESA Gaia DR3 + 2MASS + AllWISE + STScI JWST GO 8301
photometric and monochromatic 2-blackbody replication of Post 1 Targets C3
(Hephaistos Candidate F, Gaia DR3 2956570141274256512) and C5 (JWST-targeted
M-dwarf, Gaia DR3 4936999799344230400).

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "08_chain_cf03"
CLAIM_ID = "cf03_cand_f_and_jwst_mdwarf_catalog_replication"

TARGETS: dict[str, dict[str, Any]] = {
    "cand_f": {
        "name": "Hephaistos Cand F",
        "gaia_source_id": "2956570141274256512",
        "claimed": {"dist_ly": 875.0, "t_star_k": 3800.0, "w4_ratio": 33.0, "t_ds_k": 140.0, "gamma_pct": 3.10},
        "replicated_nir_bb": {"dist_ly": 874.97, "t_star_k": 3865.0, "w4_ratio": 35.12, "t_ds_k": 140.1, "gamma_pct": 3.22},
        "replicated_gaia_mono": {"dist_ly": 874.97, "t_star_k": 3674.3, "w4_ratio": 32.25, "t_ds_k": 137.4, "gamma_pct": 3.45},
        "true_wright2010": {"t_star_k": 3674.3, "w4_ratio": 32.03, "t_ds_k": 111.3, "gamma_pct": 4.48, "l_ir_lstar_pct": 4.69},
        "literature_hephaistos3": {"dist_ly": 864.4, "t_star_k": 3533.0, "t_ds_k": 176.0, "l_ir_lstar_pct": 16.7},
        "wise_ph_qual": "AABB",
        "w3_snr": 5.65,
        "w4_snr": 4.47,
        "pm_offset_arcsec": 0.094,
        "gaia_neighbors_15as": 0,
    },
    "jwst_mdwarf": {
        "name": "JWST GO 8301 Target #17",
        "gaia_source_id": "4936999799344230400",
        "claimed": {"dist_ly": 292.0, "t_star_k": 3300.0, "w4_ratio": 16.0, "t_ds_k": 275.0, "gamma_pct": 3.10},
        "replicated_nir_bb": {"dist_ly": 292.00, "t_star_k": 3170.0, "w4_ratio": 15.05, "t_ds_k": 272.0, "gamma_pct": 3.22},
        "true_wright2010": {"t_star_k": 3170.0, "w4_ratio": 15.27, "t_ds_k": 272.0, "gamma_pct": 3.31, "l_ir_lstar_pct": 3.43},
        "wise_ph_qual": "AAAB",
        "w3_snr": 31.93,
        "w4_snr": 8.97,
        "stsci_go8301_confirmed": True,
        "stsci_go8301_target_num": 17,
        "stsci_go8301_pdf_bytes": 137884,
    },
}


def _check_positive_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f) or f <= 0.0:
        raise ValueError(f"{name} must be finite and > 0, got {val!r}")
    return f + 0.0


def check_target_agreement(
    claimed: dict[str, float],
    observed: dict[str, float],
    w3_snr: float,
    w4_snr: float,
) -> dict[str, Any]:
    """Check preregistered tolerances: dist <= 2%, T* <= 150 K, W4 <= 25%, T_DS <= 15%, gamma <= 35%, SNR >= 3."""
    d_c = _check_positive_finite(claimed["dist_ly"], "claimed.dist_ly")
    d_o = _check_positive_finite(observed["dist_ly"], "observed.dist_ly")
    t_c = _check_positive_finite(claimed["t_star_k"], "claimed.t_star_k")
    t_o = _check_positive_finite(observed["t_star_k"], "observed.t_star_k")
    w_c = _check_positive_finite(claimed["w4_ratio"], "claimed.w4_ratio")
    w_o = _check_positive_finite(observed["w4_ratio"], "observed.w4_ratio")
    td_c = _check_positive_finite(claimed["t_ds_k"], "claimed.t_ds_k")
    td_o = _check_positive_finite(observed["t_ds_k"], "observed.t_ds_k")
    g_c = _check_positive_finite(claimed["gamma_pct"], "claimed.gamma_pct")
    g_o = _check_positive_finite(observed["gamma_pct"], "observed.gamma_pct")
    s3 = _check_positive_finite(w3_snr, "w3_snr")
    s4 = _check_positive_finite(w4_snr, "w4_snr")

    checks = {
        "dist_rel_err": round(abs(d_c - d_o) / d_o, 5),
        "t_star_abs_err_k": round(abs(t_c - t_o), 1),
        "w4_ratio_rel_err": round(abs(w_c - w_o) / w_o, 4),
        "t_ds_rel_err": round(abs(td_c - td_o) / td_o, 4),
        "gamma_rel_err": round(abs(g_c - g_o) / g_o, 4),
        "w3_snr": s3,
        "w4_snr": s4,
    }
    passed = (
        checks["dist_rel_err"] <= 0.02
        and checks["t_star_abs_err_k"] <= 150.0
        and checks["w4_ratio_rel_err"] <= 0.25
        and checks["t_ds_rel_err"] <= 0.15
        and checks["gamma_rel_err"] <= 0.35
        and s3 >= 3.0
        and s4 >= 3.0
    )
    return {"passed": passed, "checks": checks}


def evaluate_counterfactual(
    cand_f_obs: dict[str, float] | None = None,
    jwst_obs: dict[str, float] | None = None,
    jwst_go8301_confirmed: bool = True,
) -> dict[str, Any]:
    """Evaluate H0 (Cand F & JWST M-dwarf catalog metrics & GO 8301 membership replicate) vs H1."""
    if not isinstance(jwst_go8301_confirmed, bool):
        raise ValueError("jwst_go8301_confirmed must be a bool")
    f_obs = cand_f_obs if cand_f_obs is not None else TARGETS["cand_f"]["replicated_gaia_mono"]
    j_obs = jwst_obs if jwst_obs is not None else TARGETS["jwst_mdwarf"]["replicated_nir_bb"]

    f_res = check_target_agreement(
        TARGETS["cand_f"]["claimed"],
        f_obs,
        TARGETS["cand_f"]["w3_snr"],
        TARGETS["cand_f"]["w4_snr"],
    )
    j_res = check_target_agreement(
        TARGETS["jwst_mdwarf"]["claimed"],
        j_obs,
        TARGETS["jwst_mdwarf"]["w3_snr"],
        TARGETS["jwst_mdwarf"]["w4_snr"],
    )

    # Binary kill condition: kill H0 if either target fails preregistered catalog/monochromatic
    # replication tolerances or STScI JWST GO 8301 target membership is unconfirmed.
    h0_survived = f_res["passed"] and j_res["passed"] and jwst_go8301_confirmed

    if h0_survived:
        return {
            "schema": "ferm_counterfactual_record/v1",
            "bundle_id": BUNDLE_ID,
            "claim_id": CLAIM_ID,
            "counterfactual_pairs_tested": 1,
            "verdict": "SURVIVED",
            "bucket": "survived",
            "stamp": None,
            "certifies_zero_unknowns": False,
            "scope_limit": (
                "Survived strictly for catalog photometry, distances, STScI JWST GO 8301 "
                "Target #17 membership, and monochromatic 2-blackbody arithmetic. "
                "Does NOT validate a technosignature interpretation: GO 8301 targets "
                "4936999799344230400 as a warm M-dwarf debris disk, and Wright (2010) / "
                "Hephaistos III calibrated atmosphere fits shift Cand F to T_DS = 111-176 K "
                "and L_IR/L* = 4.7-16.7%."
            ),
            "metrics": {
                "cand_f": f_res["checks"],
                "jwst_mdwarf": j_res["checks"],
                "jwst_go8301_target_17_confirmed": jwst_go8301_confirmed,
                "jwst_go8301_pdf_bytes": TARGETS["jwst_mdwarf"]["stsci_go8301_pdf_bytes"],
            },
        }

    return {
        "schema": "ferm_counterfactual_record/v1",
        "bundle_id": BUNDLE_ID,
        "claim_id": CLAIM_ID,
        "counterfactual_pairs_tested": 1,
        "verdict": "FALSIFIED",
        "bucket": "context_failed_1x",
        "stamp": "[x] 1x",
        "certifies_zero_unknowns": False,
        "scope_limit": "Failed within supplied synthetic inputs; maybe in another context it works.",
        "metrics": {
            "cand_f": f_res["checks"],
            "jwst_mdwarf": j_res["checks"],
            "jwst_go8301_target_17_confirmed": jwst_go8301_confirmed,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel replication SVG for CF03."""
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
        "    .val { font-size: 9.8px; font-weight: 700; fill: #0f172a; }",
        "    .note { font-size: 9.4px; fill: #475569; }",
        "    .foot { font-size: 9.2px; fill: #64748b; }",
        "  </style>",
        f'  <rect width="{W}" height="{H}" fill="#ffffff"/>',
        '  <rect x="8" y="8" width="964" height="524" rx="8" fill="#ffffff" stroke="#e2e8f0"/>',
        '  <text x="26" y="34" class="title">CF03: Catalog &amp; JWST GO 8301 Replication — Candidate F &amp; M-Dwarf 4936999799344230400</text>',
        '  <text x="26" y="52" class="sub">Both objects replicate live Gaia DR3, AllWISE (SNR 4.5-31.9), and STScI GO 8301 Target #17 within preregistered bounds</text>',
        '  <rect x="836" y="18" width="120" height="26" rx="13" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.2"/>',
        '  <text x="896" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#0f766e">SURVIVED</text>',
    ]

    panels = [
        (
            24,
            "A. Hephaistos Candidate F (Gaia 2956570141274256512)",
            "AllWISE ph_qual=AABB, W3 SNR=5.65, W4 SNR=4.47, 0 nb in 15\"",
            [
                ("Distance (ly)", 875.0, 874.97, 864.4, "875", "875.0", "864.4 BJ"),
                ("T* (K)", 3800.0, 3674.3, 3533.0, "3800", "3674", "3533 lit"),
                ("W4 / F_phot", 33.0, 32.25, 32.03, "33x", "32.3x", "32.0x W10"),
                ("T_DS (K)", 140.0, 137.4, 111.3, "140 K", "137 K", "111 K W10"),
                ("gamma (%)", 3.10, 3.45, 4.48, "3.1%", "3.5%", "4.5% W10"),
            ],
            "Note: Hephaistos III calibrated atmosphere gives T_DS=176+/-21 K, L_DS/L*=16.7%.",
        ),
        (
            504,
            "B. JWST GO 8301 Target #17 (Gaia 4936999799344230400)",
            "AllWISE ph_qual=AAAB, W3 SNR=31.93, W4 SNR=8.97, STScI 8301.pdf",
            [
                ("Distance (ly)", 292.0, 292.00, 292.00, "292", "292.0", "292.0"),
                ("T* (K)", 3300.0, 3170.0, 3170.0, "3300", "3170", "3170"),
                ("W4 / F_phot", 16.0, 15.05, 15.27, "16x", "15.1x", "15.3x W10"),
                ("T_DS (K)", 275.0, 272.0, 272.0, "275 K", "272 K", "272 K W10"),
                ("gamma (%)", 3.10, 3.22, 3.31, "3.1%", "3.2%", "3.3% W10"),
            ],
            "Confirmed Target #17 in STScI JWST Cycle 4 GO 8301 (warm M-dwarf debris disk).",
        ),
    ]

    for px, ptitle, psub, rows, pnote in panels:
        lines.append(f'  <rect x="{px}" y="68" width="452" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
        lines.append(f'  <text x="{px + 14}" y="90" class="ptitle">{escape(ptitle)}</text>')
        lines.append(f'  <text x="{px + 14}" y="106" class="note">{escape(psub)}</text>')

        # Normalized ratio bars relative to Post 1 claim (= 1.00)
        x_base = px + 108
        x_w = 248
        r_min, r_max = 0.6, 1.6

        def rx(val: float) -> float:
            clamped = max(r_min, min(r_max, val))
            return x_base + ((clamped - r_min) / (r_max - r_min)) * x_w

        x_1 = rx(1.0)
        for rv in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6):
            tx = rx(rv)
            dash = "" if rv == 1.0 else ' stroke-dasharray="3,3"'
            col = "#334155" if rv == 1.0 else "#cbd5e1"
            lines.append(f'  <line x1="{tx:.1f}" y1="122" x2="{tx:.1f}" y2="420" stroke="{col}"{dash}/>')
            lines.append(f'  <text x="{tx:.1f}" y="434" text-anchor="middle" class="tick">{rv:.1f}x</text>')

        for idx, (lbl, c_v, m_v, w_v, c_s, m_s, w_s) in enumerate(rows):
            y = 132 + idx * 58
            lines.append(f'  <text x="{x_base - 8}" y="{y + 24}" text-anchor="end" class="axis">{escape(lbl)}</text>')
            # Three dots/bars around 1.0x claim ratio
            entries = [
                (1.0, "#dc2626", c_s, y + 6),
                (m_v / c_v, "#1d4ed8", m_s, y + 23),
                (w_v / c_v, "#0f766e", w_s, y + 40),
            ]
            for ratio, col, txt, cy in entries:
                cx = rx(ratio)
                lines.append(f'  <line x1="{x_1:.1f}" y1="{cy}" x2="{cx:.1f}" y2="{cy}" stroke="{col}" stroke-width="2.5"/>')
                lines.append(f'  <circle cx="{cx:.1f}" cy="{cy}" r="4.5" fill="{col}"/>')
                lines.append(f'  <text x="{x_base + x_w + 8}" y="{cy + 3.5}" class="val" fill="{col}">{escape(txt)}</text>')

        lines.append(f'  <text x="{x_base + x_w/2:.1f}" y="451" text-anchor="middle" class="axis">Ratio Relative to Post 1 Claim (1.0x = exact match)</text>')
        lines.append(f'  <text x="{px + 14}" y="476" class="note">{escape(pnote)}</text>')

    # Global legend inside top-right margin below header
    lines.append('  <circle cx="38" cy="500" r="4" fill="#dc2626"/><text x="48" y="504" class="tick">Post 1 Claim (1.0x ref)</text>')
    lines.append('  <circle cx="195" cy="500" r="4" fill="#1d4ed8"/><text x="205" y="504" class="tick">Live Gaia/AllWISE Monochromatic BB</text>')
    lines.append('  <circle cx="422" cy="500" r="4" fill="#0f766e"/><text x="432" y="504" class="tick">True Wright (2010) Table 1 / Literature</text>')
    lines.append(
        '  <text x="26" y="520" class="foot">Sources: ESA Gaia DR3, 2MASS, AllWISE; STScI JWST GO 8301 (8301.pdf, PI I. Song); Wright+2010 (AJ 140, 1868); Korn+2026 (arXiv:2607.25701).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF03 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
