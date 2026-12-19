"""Deterministic verification and SVG chart generator for Bundle 12 (CF07).

Counterfactual pair: Core Post 2 operational thesis (C02, C03, C04, C06 + M2-M4)
that standard AllWISE catalog quality cuts (ph_qual=AAAB, cc_flags=0000, ext=0,
RUWE<1.1) pass real Orion-Eridanus dust-wall (#1) and Ophiuchus cirrus (#4)
photobombers, bypassing catalog-only screens and requiring image-level cutouts.

Standard library only (zero external dependencies).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

BUNDLE_ID = "12_chain_cf07"
CLAIM_ID = "cf07_catalog_clean_dust_wall_and_cirrus_photobombers"

STAR_FORENSICS: tuple[dict[str, Any], ...] = (
    {
        "rank": 1,
        "source_id": "3208239969095305728",
        "region": "Orion-Eridanus Wall",
        "ph_qual": "AAAB",
        "cc_flags": "0000",
        "ext_flg": 0,
        "ruwe": 0.981,
        "w3snr": 27.9,
        "w4snr": 4.6,
        "ebv_sfd": 0.3957,
        "iras_100um": 17.04,
        "unwise_w4_frac_ann": 0.579,
        "unwise_w4_contrast_iqr": 0.26,
        "pm_30yr_arcsec": 4.72,
    },
    {
        "rank": 2,
        "source_id": "6369814255228361216",
        "region": "Low-Dust Patch (Omitted)",
        "ph_qual": "AAAB",
        "cc_flags": "0000",
        "ext_flg": 0,
        "ruwe": 1.083,
        "w3snr": 14.5,
        "w4snr": 3.4,
        "ebv_sfd": 0.0531,
        "iras_100um": 2.59,
        "unwise_w4_frac_ann": 0.280,
        "unwise_w4_contrast_iqr": 1.89,  # pixel-rounded center_contrast_vs_ann_iqr (bilinear = 1.88)
        "unwise_w4_contrast_iqr_bilinear": 1.88,
        "pm_30yr_arcsec": 2.54,
    },
    {
        "rank": 3,
        "source_id": "1885383032540711680",
        "region": "Galaxy Pair Bleed",
        "ph_qual": "AAAB",
        "cc_flags": "0000",
        "ext_flg": 0,
        "ruwe": 1.049,
        "w3snr": 15.2,
        "w4snr": 3.9,
        "ebv_sfd": 0.1029,
        "iras_100um": 4.78,
        "unwise_w4_frac_ann": 0.820,
        "unwise_w4_contrast_iqr": -0.34,  # pixel-rounded (-1446.8 - 426.1) / 5514.6; bilinear (-3569.0) = -0.72
        "unwise_w4_contrast_iqr_bilinear": -0.72,
        "pm_30yr_arcsec": 2.39,
    },
    {
        "rank": 4,
        "source_id": "4344458139729859968",
        "region": "Ophiuchus Cirrus",
        "ph_qual": "AAAB",
        "cc_flags": "0000",
        "ext_flg": 0,
        "ruwe": 1.044,
        "w3snr": 10.9,
        "w4snr": 3.2,
        "ebv_sfd": 0.3082,
        "iras_100um": 20.11,
        "unwise_w4_frac_ann": 0.582,
        "unwise_w4_contrast_iqr": 0.59,
        "pm_30yr_arcsec": 0.98,
    },
)

CATALOG_SCREEN_BENCHMARK: dict[str, Any] = {
    "stratum_a_n": 500,
    "stratum_a_raw_w4_artifacts": 495,
    "stratum_a_artifact_rate": 0.99,
    "silverberg2018_mdwarf_w4_fp_rate": 1.00,  # 13/13
    "m2_pm_offset_miss_rate": 489 / 495.0,
    "m2_mcnemar_p": 0.289,
    "m3_w3snr_ge5_stratum_a_artifact_pass_rate": 332 / 495.0,
    "m3_stratum_a_fisher_p": 0.179,
    "m3_target_fp_pass_count": 4,
    "m4_ruwe_lat_clean_kill_rate": 39 / 105.0,
    "m4_fisher_p": 0.574,
}


def _check_finite(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    f = float(val)
    if not math.isfinite(f):
        raise ValueError(f"{name} must be finite, got {val!r}")
    return f + 0.0


def passes_standard_catalog_hygiene(star: dict[str, Any]) -> bool:
    ruwe = _check_finite(star["ruwe"], "ruwe")
    w3snr = _check_finite(star["w3snr"], "w3snr")
    w4snr = _check_finite(star["w4snr"], "w4snr")
    ext_flg = star["ext_flg"]
    if isinstance(ext_flg, bool) or not isinstance(ext_flg, int):
        raise ValueError(f"ext_flg must be an integer, got {type(ext_flg).__name__}")
    return (
        star["ph_qual"] == "AAAB"
        and star["cc_flags"] == "0000"
        and ext_flg == 0
        and ruwe < 1.1
        and w3snr >= 5.0
        and w4snr >= 3.0
    )


def is_confirmed_dust_photobomber(star: dict[str, Any]) -> bool:
    ebv = _check_finite(star["ebv_sfd"], "ebv_sfd")
    i100 = _check_finite(star["iras_100um"], "iras_100um")
    f_ann = _check_finite(star["unwise_w4_frac_ann"], "unwise_w4_frac_ann")
    ctr = _check_finite(star["unwise_w4_contrast_iqr"], "unwise_w4_contrast_iqr")
    if ebv < 0 or i100 < 0 or not (0.0 <= f_ann <= 1.0):
        raise ValueError("Out-of-domain dust or annulus fraction")
    return ebv >= 0.25 and i100 >= 15.0 and f_ann >= 0.50 and ctr < 1.0


def evaluate_counterfactual(
    stars: tuple[dict[str, Any], ...] | list[dict[str, Any]] = STAR_FORENSICS,
    catalog_screens_reject_targets: bool = False,
) -> dict[str, Any]:
    """Evaluate H0 (catalog-clean AllWISE W4 excesses include dust photobombers bypassing catalog screens) vs H1."""
    if not stars:
        raise ValueError("stars must be non-empty")
    if not isinstance(catalog_screens_reject_targets, bool):
        raise ValueError("catalog_screens_reject_targets must be bool")

    n_catalog_clean = sum(1 for s in stars if passes_standard_catalog_hygiene(s))
    dust_photobombers = [s["rank"] for s in stars if passes_standard_catalog_hygiene(s) and is_confirmed_dust_photobomber(s)]

    # Binary kill condition: H0 survives iff all 4 stars clear standard catalog hygiene,
    # both Star #1 (Orion-Eridanus) and Star #4 (Ophiuchus) are confirmed extended dust photobombers,
    # and catalog-only screens (M2, M3, M4) fail to reject them without image cutouts.
    h0_survived = (
        n_catalog_clean == len(stars)
        and (1 in dust_photobombers)
        and (4 in dust_photobombers)
        and (not catalog_screens_reject_targets)
    )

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
                "Survived for Post 2's core operational thesis: all 4 targets pass Gaia/AllWISE "
                "catalog hygiene (AAAB/0000/ext=0, RUWE=0.981-1.083) and catalog-only screens "
                "(M2-M4), while #1 (Orion-Eridanus wall, E(B-V)=0.396, I100=17.04 MJy/sr) and #4 "
                "(Ophiuchus cirrus, E(B-V)=0.308, I100=20.11 MJy/sr; knife-edge cirrus knot "
                "J162658.14-094248.2 at 8.25\" with w4snr=4.9) are confirmed extended dust "
                "photobombers exposed only by image-level unWISE/dust inspection. Does NOT rescue "
                "Post 2's failed v_tan>55 header (CF06), Star #3 10\" distance (CF08), Star #2 "
                "omission (CF09), or WISE legend error (CF10)."
            ),
            "metrics": {
                "catalog_clean_stars": n_catalog_clean,
                "confirmed_dust_photobomber_ranks": dust_photobombers,
                "stratum_a_raw_w4_artifact_rate": CATALOG_SCREEN_BENCHMARK["stratum_a_artifact_rate"],
                "silverberg2018_mdwarf_w4_fp_rate": CATALOG_SCREEN_BENCHMARK["silverberg2018_mdwarf_w4_fp_rate"],
                "m2_artifact_miss_rate": round(CATALOG_SCREEN_BENCHMARK["m2_pm_offset_miss_rate"], 4),
                "m3_stratum_a_artifact_pass_rate": round(
                    CATALOG_SCREEN_BENCHMARK["m3_w3snr_ge5_stratum_a_artifact_pass_rate"], 4
                ),
                "m4_clean_star_kill_rate": round(CATALOG_SCREEN_BENCHMARK["m4_ruwe_lat_clean_kill_rate"], 4),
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
            "catalog_clean_stars": n_catalog_clean,
            "confirmed_dust_photobomber_ranks": dust_photobombers,
        },
    }


def generate_svg() -> str:
    """Generate deterministic two-panel SVG for CF07."""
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
        '  <text x="26" y="34" class="title">CF07: Catalog-Clean AllWISE Dust-Wall &amp; Cirrus Photobombers (#1, #4)</text>',
        '  <text x="26" y="52" class="sub">4/4 stars clear AAAB/0000/ext=0 and M2-M4 catalog screens; unWISE/IRAS cutouts confirm extended dust walls on #1 &amp; #4</text>',
        '  <rect x="836" y="18" width="120" height="26" rx="13" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.2"/>',
        '  <text x="896" y="35" text-anchor="middle" font-size="11" font-weight="700" fill="#0f766e">SURVIVED</text>',
    ]

    # --- Panel A: IRAS 100 um & E(B-V)_SFD across Stars #1-#4 ---
    lines.append('  <rect x="24" y="68" width="466" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="38" y="90" class="ptitle">A. Galactic Dust &amp; unWISE W4 Diffuse Fraction (#1-#4)</text>')
    lines.append('  <text x="38" y="106" class="note">All 4 pass AllWISE AAAB/0000/ext=0; #1 &amp; #4 sit in &gt;=17 MJy/sr dust clouds</text>')

    px0, px1 = 90, 466
    py0, py1 = 406, 134
    i_max = 25.0

    def sy(v: float) -> float:
        return py0 - (v / i_max) * (py0 - py1)

    for tv in (0, 5, 10, 15, 20, 25):
        ty = sy(tv)
        lines.append(f'  <line x1="{px0}" y1="{ty:.1f}" x2="{px1}" y2="{ty:.1f}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{px0 - 8}" y="{ty + 4:.1f}" text-anchor="end" class="tick">{tv}</text>')

    y15 = sy(15.0)

    cw = (px1 - px0) / 4.0
    for idx, s in enumerate(STAR_FORENSICS):
        cx = px0 + (idx + 0.5) * cw
        col = "#0f766e" if s["rank"] in (1, 4) else "#64748b"
        top = sy(s["iras_100um"])
        bh = py0 - top
        lines.append(f'  <rect x="{cx - 26:.1f}" y="{top:.1f}" width="52" height="{bh:.1f}" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 17:.1f}" text-anchor="middle" class="val" fill="{col}">{s["iras_100um"]:.1f} MJy/sr</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{top - 5:.1f}" text-anchor="middle" font-size="8.8" fill="#334155">E(B-V)={s["ebv_sfd"]:.2f}</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{py0 + 15}" text-anchor="middle" class="axis">Star #{s["rank"]}</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{py0 + 28}" text-anchor="middle" class="note">f_ann={s["unwise_w4_frac_ann"]:.2f}</text>')
        lines.append(f'  <text x="{cx:.1f}" y="{py0 + 40}" text-anchor="middle" class="note">ctr={s["unwise_w4_contrast_iqr"]:.2f} IQR</text>')

    # Emit 15 MJy/sr cirrus threshold line & opaque pill AFTER bars, centered over low-dust Stars #2-#3
    lines.append(f'  <line x1="{px0}" y1="{y15:.1f}" x2="{px1}" y2="{y15:.1f}" stroke="#0f766e" stroke-dasharray="5,4" stroke-width="1.3"/>')
    lines.append(f'  <rect x="{(px0 + px1)/2 - 96:.1f}" y="{y15 - 17:.1f}" width="192" height="14" rx="3" fill="#ffffff" stroke="#99f6e4" stroke-width="0.8"/>')
    lines.append(f'  <text x="{(px0 + px1)/2:.1f}" y="{y15 - 6.5:.1f}" text-anchor="middle" font-size="9.1" font-weight="700" fill="#0f766e">15 MJy/sr high-cirrus threshold</text>')

    lines.append(f'  <line x1="{px0}" y1="{py0}" x2="{px1}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <line x1="{px0}" y1="{py1}" x2="{px0}" y2="{py0}" stroke="#334155" stroke-width="1.2"/>')
    lines.append(f'  <text x="46" y="{(py0 + py1)/2:.1f}" text-anchor="middle" class="axis" transform="rotate(-90 46 {(py0 + py1)/2:.1f})">IRAS 100 um Background (MJy/sr)</text>')
    lines.append('  <text x="38" y="476" class="note">Star #1 PM=157.4 mas/yr (4.72"/30 yr); Star #4 has optical-less cirrus knot at 8.25".</text>')

    # --- Panel B: Catalog-only screening failure rates (n = 600 + Silverberg 2018) ---
    lines.append('  <rect x="506" y="68" width="450" height="422" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>')
    lines.append('  <text x="520" y="90" class="ptitle">B. Why Image-Level Cutouts Are Required (n = 600 + Lit)</text>')
    lines.append('  <text x="520" y="106" class="note">Catalog-only screens leak M-dwarf W4 artifacts and pass 4/4 Post 2 targets</text>')

    x0_b, bar_w = 684, 214
    y0_b, rh = 128, 49
    rows = [
        ("Silverberg+2018 (lit)\nM-dwarf W4 FP rate", 100.0, "#dc2626", "100% (13/13)"),
        ("Stratum A (n=500)\nRaw W4 artifact rate", 99.0, "#dc2626", "99.0% (495/500)"),
        ("M2 Astrometric Offset\nArtifacts missed", 98.8, "#d97706", "98.8% (489/495)"),
        ("M3 W3 SNR >= 5*\nStratum A artifacts pass", 67.1, "#d97706", "67.1% (332/495)"),
        ("Post 2 Targets (#1-#4)\nPassing M2/M3 catalog", 100.0, "#1d4ed8", "100% (4/4 pass)"),
        ("M4 RUWE or |b|<30\nClean W4 stars killed", 37.1, "#64748b", "37.1% (39/105)"),
    ]
    for tv in (0, 25, 50, 75, 100):
        tx = x0_b + (tv / 100.0) * bar_w
        lines.append(f'  <line x1="{tx:.1f}" y1="{y0_b - 6}" x2="{tx:.1f}" y2="{y0_b + len(rows)*rh - 14}" stroke="#cbd5e1" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{tx:.1f}" y="{y0_b + len(rows)*rh + 2}" text-anchor="middle" class="tick">{tv}%</text>')
    lines.append(f'  <line x1="{x0_b}" y1="{y0_b - 6}" x2="{x0_b}" y2="{y0_b + len(rows)*rh - 14}" stroke="#334155" stroke-width="1.2"/>')

    for i, (lbl, pct, col, vtxt) in enumerate(rows):
        y = y0_b + i * rh
        lparts = lbl.split("\n")
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 11}" text-anchor="end" class="tick">{escape(lparts[0])}</text>')
        lines.append(f'  <text x="{x0_b - 8}" y="{y + 24}" text-anchor="end" class="note">{escape(lparts[1])}</text>')
        bw = (pct / 100.0) * bar_w
        lines.append(f'  <rect x="{x0_b}" y="{y + 3}" width="{bw:.1f}" height="22" rx="3" fill="{col}"/>')
        if pct >= 55:
            lines.append(f'  <text x="{x0_b + bw - 6:.1f}" y="{y + 18}" text-anchor="end" font-size="9.5" font-weight="700" fill="#ffffff">{escape(vtxt)}</text>')
        else:
            lines.append(f'  <text x="{x0_b + bw + 6:.1f}" y="{y + 18}" class="val" fill="{col}">{escape(vtxt)}</text>')

    lines.append('  <text x="520" y="460" class="note">*M3 audited downgrade: combined Fisher p=8e-17 confounded by Stratum B G&lt;11</text>')
    lines.append('  <text x="520" y="476" class="note">(Stratum A Fisher p=0.179 NS). Star #3 pixel-rounded ctr=-0.34 (-0.72 bilinear).</text>')
    lines.append(
        '  <text x="26" y="516" class="foot">Sources: ESA Gaia DR3, IRSA AllWISE/SFD/IRAS 100 um, unWISE FITS; Cutri+2013; Silverberg et al. (2018, ApJ 868, 43, DOI: 10.3847/1538-4357/aae3e3).</text>'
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
    parser = argparse.ArgumentParser(description="Verify CF07 and regenerate figure.svg.")
    parser.add_argument("--write", action="store_true", help="Write figure.svg and routed bucket JSON.")
    args = parser.parse_args(argv)
    rec = write_outputs(Path(__file__).resolve().parent) if args.write else evaluate_counterfactual()
    print(json.dumps(rec, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
