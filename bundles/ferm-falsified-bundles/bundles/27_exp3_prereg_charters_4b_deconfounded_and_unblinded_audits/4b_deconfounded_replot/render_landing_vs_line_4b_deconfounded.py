#!/usr/bin/env python3
"""De-confounded 4B Landing-vs-Line Replot (Strictly Fold 1/2 4B Data Only).

Public PII-scrubbed plotting script that renders
`LANDING_VS_LINE_4B_DECONFOUNDED.png` once the three Fold 1/2 confounds
documented in Bundle 26 are stripped:
  - ERR-03: In-distribution SFT depths (d <= d_train_max) separated from true OOD depth (d > d_train_max)
  - ERR-04: Trained plain standard-LoRA control (D1) separated from architectural interventions (D2)
  - ERR-05: Literal X_mcq eval-set replay leakage (D4, D5) marked disqualified

Scope guard:
  - Reads ONLY the 4 unmodified E2-T6 stock anchors and the 6 unblinded Fold 1/2 4B JSONs.
  - Blocks any path matching `--forbid-pattern` (or default sealed-holdout guard patterns).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any, Sequence

DEFAULT_SEALED_GUARD_PATTERNS: tuple[str, ...] = ("sealed_",)


def _guard(path: Path, forbidden_patterns: Sequence[str] = DEFAULT_SEALED_GUARD_PATTERNS) -> None:
    s = str(path.resolve())
    for bad in forbidden_patterns:
        if bad and bad in s:
            raise RuntimeError(f"Forbidden path blocked: {s}")


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    if n <= 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    lo = max(0.0, min(p, center - half))
    hi = min(1.0, max(p, center + half))
    return p, lo, hi


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher p-value for 2x2 table [[a, b], [c, d]] (pure stdlib)."""
    r1, r2 = a + b, c + d
    c1, n = a + c, a + b + c + d

    def hyper_p(x: int) -> float:
        return (math.comb(r1, x) * math.comb(r2, c1 - x)) / math.comb(n, c1)

    p_obs = hyper_p(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return min(1.0, sum(hyper_p(x) for x in range(lo, hi + 1) if hyper_p(x) <= p_obs + 1e-12))


def load_all_deconfounded(v2_dir: Path, forbidden_patterns: Sequence[str] = DEFAULT_SEALED_GUARD_PATTERNS) -> dict[str, Any]:
    sys.path.insert(0, str(v2_dir.resolve()))
    import render_landing_vs_line_v2 as v2  # type: ignore[import-not-found]

    # --- Panel 1 Stock Anchors (Suite A: mod 100 / [-9, 9]) ---
    stock_labels = {
        "nocot_floor_qwen35_0.8B.json": "0.8B\nstock",
        "nocot_floor_qwen35_4B.json": "4B Qwen\nstock",
        "nocot_floor_gemma4_E4B.json": "4B Gemma\nstock",
        "nocot_floor_arete_27B_qwen35.json": "27B\nstock",
    }
    stock_pts: list[dict[str, Any]] = []
    for p in v2.STOCK_FILES:
        _guard(p, forbidden_patterns)
        doc, sha = v2._load_json(p)
        fams = doc["y_nocot_acc_by_family_depth"]
        dkn = v2._extract_two_fam_counts(fams["register_machine"], fams["signed_accumulator"], n_per_fam=6)
        d50, lo, hi, se_log10 = v2.fit_log_logistic_mle_with_ci(dkn)
        d12 = next(row for row in dkn if row[0] == 12)
        d8 = next(row for row in dkn if row[0] == 8)
        p12, lo12, hi12 = wilson_ci(d12[1], d12[2])
        stock_pts.append({
            "file": p.name,
            "label": stock_labels[p.name],
            "params_b": float(doc["params_b"]),
            "x_pct": float(doc["x_capability_acc"]) * 100.0,
            "d50": d50,
            "d50_lo": lo,
            "d50_hi": hi,
            "se_log10": se_log10,
            "ood_d12_k": d12[1],
            "ood_d12_n": d12[2],
            "ood_d12_pct": p12 * 100.0,
            "ood_d12_lo": lo12 * 100.0,
            "ood_d12_hi": hi12 * 100.0,
            "d8_k": d8[1],
            "d8_n": d8[2],
            "sha256": sha,
        })
    stock_pts.sort(key=lambda r: (r["params_b"], r["x_pct"]))

    # --- Panel 1 Fold 1/2 Runs (Suite A: mod 100 / [-9, 9]) ---
    p1_raw = []
    for p in v2.PANEL1_FOLD12_FILES:
        _guard(p, forbidden_patterns)
        doc, sha = v2._load_json(p)
        ev = doc["eval_live_beta2"]
        fams = ev["families"]
        dkn = v2._extract_two_fam_counts(
            fams["register_machine"]["by_depth"], fams["signed_accumulator"]["by_depth"], n_per_fam=12
        )
        d50, lo, hi, se_log10 = v2.fit_log_logistic_mle_with_ci(dkn)
        d12 = next(row for row in dkn if row[0] == 12)
        d8 = next(row for row in dkn if row[0] == 8)
        p12, lo12, hi12 = wilson_ci(d12[1], d12[2])
        parity_d32 = float(ev["parity"]["by_depth"]["32"])
        mode = str(doc.get("param_mode"))
        role = "trained_plain_lora_control" if mode == "control_no_hh" else "trained_intervention_hh"
        p1_raw.append((
            sha,
            {
                "file": p.name,
                "param_mode": mode,
                "role": role,
                "x_pct": float(ev["x_mcq"]) * 100.0,
                "d50": d50,
                "d50_lo": lo,
                "d50_hi": hi,
                "se_log10": se_log10,
                "ood_d12_k": d12[1],
                "ood_d12_n": d12[2],
                "ood_d12_pct": p12 * 100.0,
                "ood_d12_lo": lo12 * 100.0,
                "ood_d12_hi": hi12 * 100.0,
                "d8_k": d8[1],
                "d8_n": d8[2],
                "parity_d32_pct": parity_d32 * 100.0,
                "dkn": dkn,
                "sha256": sha,
            },
        ))
    p1_raw.sort(key=lambda pair: pair[0])
    p1_pts = []
    for idx, (_, pt) in enumerate(p1_raw, start=1):
        pt["anon_id"] = f"D{idx}"
        p1_pts.append(pt)

    d1 = next(x for x in p1_pts if x["param_mode"] == "control_no_hh")
    d2 = next(x for x in p1_pts if x["param_mode"] == "fast_add")
    k1_tot = sum(r[1] for r in d1["dkn"])
    n1_tot = sum(r[2] for r in d1["dkn"])
    k2_tot = sum(r[1] for r in d2["dkn"])
    n2_tot = sum(r[2] for r in d2["dkn"])
    p1_fisher_pooled = fisher_exact_two_sided(k2_tot, n2_tot - k2_tot, k1_tot, n1_tot - k1_tot)
    p1_fisher_d12 = fisher_exact_two_sided(
        d2["ood_d12_k"], d2["ood_d12_n"] - d2["ood_d12_k"], d1["ood_d12_k"], d1["ood_d12_n"] - d1["ood_d12_k"]
    )

    # --- Panel 2 Fold 1/2 Runs & Same-Suite Frozen Baselines (Suite B: mod 10 / [-6, 6]) ---
    p2_raw = []
    p2_bases: list[dict[str, Any]] = []
    seen_base = set()
    for p, kind in v2.PANEL2_FOLD12_SPECS:
        _guard(p, forbidden_patterns)
        doc, sha = v2._load_json(p)
        if kind == "c5":
            b = doc["panel1_synthetic_d1_16_to_32"]["baseline_frozen"]
            ev = doc["panel1_synthetic_d1_16_to_32"]["trained_m0_nocot"]
            leaked = True
            short_name = "C5 Gemma-4" if "gemma4" in p.name else "C5 Qwen-4B"
            base_label = "4B Gemma frozen" if "gemma4" in p.name else "4B Qwen frozen"
        else:
            b = doc["result"]["eval_k1_s0_frozen_base"]
            ev = doc["result"]["eval_k3_s1_live"]
            leaked = False
            short_name = "Mode2 Arm A" if "mode2_a" in p.name else "Mode2 Arm B"
            base_label = "4B Qwen frozen"

        dkn_b = v2._extract_two_fam_counts(
            b["families"]["register_machine"]["by_depth"], b["families"]["signed_acc"]["by_depth"], n_per_fam=12
        )
        db, lob, hib, seb = v2.fit_log_logistic_mle_with_ci(dkn_b)
        xb = float(b["x_mcq"]) * 100.0
        b_d24 = next(row for row in dkn_b if row[0] == 24)
        pb24, lob24, hib24 = wilson_ci(b_d24[1], b_d24[2])
        bkey = (round(xb, 2), round(db, 4), b_d24[1])
        if bkey not in seen_base:
            seen_base.add(bkey)
            p2_bases.append({
                "label": base_label,
                "x_pct": xb,
                "d50": db,
                "d50_lo": lob,
                "d50_hi": hib,
                "ood_d24_k": b_d24[1],
                "ood_d24_n": b_d24[2],
                "ood_d24_pct": pb24 * 100.0,
                "ood_d24_lo": lob24 * 100.0,
                "ood_d24_hi": hib24 * 100.0,
            })

        dkn_p = v2._extract_two_fam_counts(
            ev["families"]["register_machine"]["by_depth"], ev["families"]["signed_acc"]["by_depth"], n_per_fam=12
        )
        dp, lop, hip, sep = v2.fit_log_logistic_mle_with_ci(dkn_p)
        p_d24 = next(row for row in dkn_p if row[0] == 24)
        pp24, lop24, hip24 = wilson_ci(p_d24[1], p_d24[2])
        p24_vs_base = fisher_exact_two_sided(
            p_d24[1], p_d24[2] - p_d24[1], b_d24[1], b_d24[2] - b_d24[1]
        )
        p2_raw.append((
            sha,
            {
                "file": p.name,
                "kind": kind,
                "short_name": short_name,
                "leaked_x_mcq": leaked,
                "base_x_pct": xb,
                "x_pct": float(ev["x_mcq"]) * 100.0,
                "d50": dp,
                "d50_lo": lop,
                "d50_hi": hip,
                "se_log10": sep,
                "ood_d24_k": p_d24[1],
                "ood_d24_n": p_d24[2],
                "ood_d24_pct": pp24 * 100.0,
                "ood_d24_lo": lop24 * 100.0,
                "ood_d24_hi": hip24 * 100.0,
                "fisher_d24_vs_base": p24_vs_base,
                "dkn": dkn_p,
                "sha256": sha,
            },
        ))
    p2_raw.sort(key=lambda pair: pair[0])
    p2_pts = []
    for idx, (_, pt) in enumerate(p2_raw, start=len(p1_pts) + 1):
        pt["anon_id"] = f"D{idx}"
        p2_pts.append(pt)

    return {
        "stock_pts": stock_pts,
        "p1_pts": p1_pts,
        "p1_fisher_pooled": p1_fisher_pooled,
        "p1_fisher_d12": p1_fisher_d12,
        "p2_bases": p2_bases,
        "p2_pts": p2_pts,
        "v2_module": v2,
    }


def render_chart(data: dict[str, Any], out_dir: Path) -> None:
    import matplotlib
    import numpy as np

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullLocator

    v2 = data["v2_module"]
    out_dir.mkdir(parents=True, exist_ok=True)
    out_png = out_dir / "LANDING_VS_LINE_4B_DECONFOUNDED.png"
    out_audit_json = out_dir / "LANDING_VS_LINE_4B_DECONFOUNDED_AUDIT.json"

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.9,
        "xtick.color": "#1e293b",
        "ytick.color": "#1e293b",
    })

    fig, axes = plt.subplots(2, 2, figsize=(16.5, 12.2), dpi=220)
    fig.patch.set_facecolor("#ffffff")

    fig.suptitle(
        "Fold 1/2 (2026-12-12/13) 4B No-CoT Graph — With Confounds Stripped (Fold 1/2 4B Data Only)",
        fontsize=14.6,
        fontweight="bold",
        color="#0f172a",
        y=0.977,
    )
    fig.text(
        0.5,
        0.948,
        "Top row: exact LANDING_VS_LINE_V2 axes (d50 across ID + OOD depths) with ERR-04 (plain LoRA control separated) & ERR-05 (X_mcq test-set leakage disqualified).   "
        "Bottom row: ERR-03 stripped — strict OOD depth (d > d_train_max) only.",
        ha="center",
        fontsize=9.4,
        color="#475569",
    )

    stock = data["stock_pts"]
    p1 = data["p1_pts"]
    p2_b = data["p2_bases"]
    p2 = data["p2_pts"]

    C_STOCK = "#334155"
    C_BAND = "#94a3b8"
    C_CTRL = "#d97706"
    C_HH = "#0284c7"
    C_M2 = "#0f766e"
    C_LEAK = "#dc2626"

    # =========================================================================
    # PANEL A (Top-Left): Suite A (mod 100) — d_50 with Controls Separated
    # =========================================================================
    ax = axes[0, 0]
    ax.set_facecolor("#fafafa")
    ax.set_yscale("log")
    ax.set_xlim(39, 93)
    ax.set_ylim(0.08, 17.5)
    ax.grid(True, which="major", color="#e2e8f0", linewidth=0.8)
    ax.yaxis.set_major_locator(FixedLocator([0.1, 0.2, 0.5, 1.0, 2.0, 4.0, 8.0]))
    ax.yaxis.set_major_formatter(FixedFormatter(["0.1", "0.2", "0.5", "1", "2", "4", "8"]))
    ax.yaxis.set_minor_locator(NullLocator())

    xs_s = np.array([r["x_pct"] / 100.0 for r in stock])
    ys_s = np.array([math.log10(r["d50"]) for r in stock])
    ses_s = np.array([r["se_log10"] for r in stock])
    x_grid = np.linspace(0.42, 0.88, 200)
    y_hat, y_lo, y_hi = v2.wls_propagated_trend_and_band(xs_s, ys_s, ses_s, x_grid)
    ax.fill_between(x_grid * 100.0, y_lo, y_hi, color=C_BAND, alpha=0.22, zorder=1)
    ax.plot(x_grid * 100.0, y_hat, color=C_STOCK, linestyle="--", linewidth=1.6, zorder=2)

    stock_offsets = {
        "nocot_floor_qwen35_0.8B.json": (-26, -4),
        "nocot_floor_qwen35_4B.json": (-36, -24),
        "nocot_floor_gemma4_E4B.json": (50, -24),
        "nocot_floor_arete_27B_qwen35.json": (26, -26),
    }
    for r in stock:
        yerr = [[r["d50"] - r["d50_lo"]], [r["d50_hi"] - r["d50"]]]
        ax.errorbar(r["x_pct"], r["d50"], yerr=yerr, fmt="o", color=C_STOCK,
                    markersize=6.5, capsize=3.5, elinewidth=1.3, zorder=4)
        dx, dy = stock_offsets[r["file"]]
        ax.annotate(r["label"], (r["x_pct"], r["d50"]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=8.0, color="#334155", ha="center", zorder=8)

    d1 = next(x for x in p1 if x["param_mode"] == "control_no_hh")
    d2 = next(x for x in p1 if x["param_mode"] == "fast_add")

    ax.axhspan(d1["d50_lo"], d1["d50_hi"], color=C_CTRL, alpha=0.12, zorder=1)
    ax.axhline(d1["d50"], color=C_CTRL, linestyle=":", linewidth=1.4, zorder=2)

    ax.errorbar(d1["x_pct"], d1["d50"],
                yerr=[[d1["d50"] - d1["d50_lo"]], [d1["d50_hi"] - d1["d50"]]],
                fmt="s", color=C_CTRL, markersize=8.5, markeredgecolor="#78350f",
                capsize=4, elinewidth=1.6, zorder=6)
    ax.annotate(
        f"D1: Plain LoRA CONTROL\n(10K ID SFT, d50={d1['d50']:.2f})\nX_mcq={d1['x_pct']:.1f}%",
        (d1["x_pct"], d1["d50_hi"]),
        xytext=(68, 28),
        textcoords="offset points",
        fontsize=8.2,
        fontweight="bold",
        color="#92400e",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.26", fc="#fffbeb", ec="#f59e0b", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.0, shrinkB=4),
    )

    ax.errorbar(d2["x_pct"], d2["d50"],
                yerr=[[d2["d50"] - d2["d50_lo"]], [d2["d50_hi"] - d2["d50"]]],
                fmt="o", color=C_HH, markersize=8.5, markeredgecolor="#0c4a6e",
                capsize=4, elinewidth=1.6, zorder=6)
    ax.annotate(
        f"D2: Householder (14K ID SFT)\nd50={d2['d50']:.2f} vs D1 {d1['d50']:.2f} (p={data['p1_fisher_pooled']:.2f})\nX_mcq={d2['x_pct']:.1f}% (-11.7 pp vs D1)",
        (d2["x_pct"], d2["d50_hi"]),
        xytext=(-22, 30),
        textcoords="offset points",
        fontsize=8.1,
        color="#0c4a6e",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.26", fc="#f0f9ff", ec="#0284c7", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0284c7", lw=1.0, shrinkB=4),
    )

    ax.annotate(
        "",
        xy=(d2["x_pct"] + 0.9, d2["d50"]),
        xytext=(d1["x_pct"] - 0.9, d1["d50"]),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.3, ls="--"),
        zorder=5,
    )

    ax.text(
        0.30, 0.03,
        "ERR-03 + ERR-04: Both D1 & D2 trained 10K-14K steps ID on d<=6..8.\n"
        "Zero-shot stock line is NOT their baseline; D1 (plain LoRA) is.\n"
        "D2 overlaps D1 CI while losing -11.7 pp on X_mcq.",
        transform=ax.transAxes,
        fontsize=7.8,
        color="#7c2d12",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.35", fc="#fff7ed", ec="#fb923c", lw=0.9),
    )
    ax.set_title("A. Suite A (mod 100): Control Separated (d50 across ID + OOD depths)", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("No-CoT 50% Depth Horizon d50 (steps, log)", fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Post-Run Zero-CoT General Knowledge X_mcq (%)", fontsize=9.2)

    # =========================================================================
    # PANEL B (Top-Right): Suite B (mod 10) — Leakage Disqualified & ID SFT Tagged
    # =========================================================================
    ax = axes[0, 1]
    ax.set_facecolor("#fafafa")
    ax.set_yscale("log")
    ax.set_xlim(52, 107)
    ax.set_ylim(0.32, 17.5)
    ax.grid(True, which="major", color="#e2e8f0", linewidth=0.8)
    ax.yaxis.set_major_locator(FixedLocator([0.5, 1.0, 2.0, 4.0, 8.0]))
    ax.yaxis.set_major_formatter(FixedFormatter(["0.5", "1", "2", "4", "8"]))
    ax.yaxis.set_minor_locator(NullLocator())

    for b in p2_b:
        yerr = [[b["d50"] - b["d50_lo"]], [b["d50_hi"] - b["d50"]]]
        ax.errorbar(b["x_pct"], b["d50"], yerr=yerr, fmt="D", color=C_STOCK,
                    markersize=6.8, capsize=3.5, elinewidth=1.3, zorder=4)
    b_gemma = next(b for b in p2_b if "Gemma" in b["label"])
    b_qwen = next(b for b in p2_b if abs(b["x_pct"] - 68.33) < 0.2)
    ax.annotate(
        f"4B Gemma frozen ({b_gemma['d50']:.2f})",
        (b_gemma["x_pct"], b_gemma["d50"]),
        xytext=(78, -6),
        textcoords="offset points",
        fontsize=7.9,
        color="#334155",
        ha="center",
        zorder=8,
        arrowprops=dict(arrowstyle="->", color="#64748b", lw=0.8),
    )
    ax.annotate(
        f"4B Qwen frozen ({b_qwen['d50']:.2f})",
        (b_qwen["x_pct"], b_qwen["d50"]),
        xytext=(84, -4),
        textcoords="offset points",
        fontsize=7.9,
        color="#334155",
        ha="center",
        zorder=8,
        arrowprops=dict(arrowstyle="->", color="#64748b", lw=0.8),
    )

    d3 = next(x for x in p2 if x["short_name"] == "Mode2 Arm A")
    d6 = next(x for x in p2 if x["short_name"] == "Mode2 Arm B")
    d4 = next(x for x in p2 if x["short_name"] == "C5 Gemma-4")
    d5 = next(x for x in p2 if x["short_name"] == "C5 Qwen-4B")

    for pt in p2:
        yerr = [[pt["d50"] - pt["d50_lo"]], [pt["d50_hi"] - pt["d50"]]]
        if pt["leaked_x_mcq"]:
            ax.errorbar(pt["x_pct"], pt["d50"], yerr=yerr, fmt="X", color=C_LEAK,
                        markersize=10.5, alpha=0.82, capsize=3.5, elinewidth=1.2, zorder=5)
            ax.annotate(
                "",
                xy=(pt["x_pct"] - 1.0, pt["d50"]),
                xytext=(pt["base_x_pct"] + 1.0, pt["d50"]),
                arrowprops=dict(arrowstyle="->", color=C_LEAK, lw=1.1, ls=":", alpha=0.75),
                zorder=3,
            )
        else:
            ax.errorbar(pt["x_pct"], pt["d50"], yerr=yerr, fmt="o", color=C_M2,
                        markersize=8.2, markeredgecolor="#134e4a", capsize=4, elinewidth=1.5, zorder=6)

    ax.annotate(
        f"D3: Mode2 Arm A (ID SFT d<=16)\nd50={d3['d50']:.2f} | X_mcq={d3['x_pct']:.1f}% (-6.7 pp)",
        (d3["x_pct"], d3["d50_hi"]),
        xytext=(14, 34),
        textcoords="offset points",
        fontsize=7.9,
        color="#115e59",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.24", fc="#f0fdfa", ec="#14b8a6", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0, shrinkB=4),
    )
    ax.annotate(
        f"D6: Mode2 Arm B (ID SFT d<=16)\nd50={d6['d50']:.2f} | X_mcq={d6['x_pct']:.1f}% (-1.7 pp)",
        (d6["x_pct"], d6["d50"]),
        xytext=(116, 4),
        textcoords="offset points",
        fontsize=7.9,
        color="#115e59",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.24", fc="#f0fdfa", ec="#14b8a6", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0, shrinkB=5),
    )
    ax.annotate(
        "D4 (C5 Gemma) & D5 (C5 Qwen)\nDISQUALIFIED (ERR-05)\nTrained on 60-item X_mcq eval set\n(X_mcq memorized to 100.0%)",
        (d5["x_pct"], d5["d50_hi"]),
        xytext=(-78, 14),
        textcoords="offset points",
        fontsize=8.0,
        fontweight="bold",
        color="#991b1b",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.3", fc="#fef2f2", ec="#dc2626", lw=1.0),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2, shrinkB=4),
    )

    ax.text(
        0.02, 0.03,
        "ERR-03 + ERR-04 + ERR-05: D4/D5 leaked X_mcq test set; D3/D6 trained\n"
        "6K steps ID on d<=16 with NO matched plain-LoRA control on Suite B\n"
        "and failed Fold-2 gate (K=3 lost -11.7 to -13.3 pp X_mcq vs K=1).",
        transform=ax.transAxes,
        fontsize=7.8,
        color="#7f1d1d",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.35", fc="#fef2f2", ec="#f87171", lw=0.9),
    )
    ax.set_title("B. Suite B (mod 10): Leakage Disqualified & ID-SFT Flagged", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("No-CoT 50% Depth Horizon d50 (steps, log)", fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Post-Run Zero-CoT General Knowledge X_mcq (%)", fontsize=9.2)

    # =========================================================================
    # PANEL C (Bottom-Left): Suite A — TRUE OOD DEPTH ONLY (d = 12 > d_train_max)
    # =========================================================================
    ax = axes[1, 0]
    ax.set_facecolor("#fafafa")
    ax.set_xlim(39, 93)
    ax.set_ylim(-8, 60)
    ax.grid(True, color="#e2e8f0", linewidth=0.8)
    ax.axhline(0.0, color="#94a3b8", linestyle="-", linewidth=0.8, zorder=1)
    ax.axhline(50.0, color="#cbd5e1", linestyle=":", linewidth=0.9, zorder=1)
    ax.text(40.2, 52.0, "50% horizon threshold", fontsize=7.6, color="#64748b")

    for r in stock:
        yerr = [[r["ood_d12_pct"] - r["ood_d12_lo"]], [r["ood_d12_hi"] - r["ood_d12_pct"]]]
        ax.errorbar(r["x_pct"], r["ood_d12_pct"], yerr=yerr, fmt="o", color=C_STOCK,
                    markersize=6.5, capsize=3.5, elinewidth=1.2, zorder=4)
        lbl = f"{r['label'].replace(chr(10), ' ')} ({r['ood_d12_k']}/{r['ood_d12_n']})"
        if r["file"] == "nocot_floor_qwen35_0.8B.json":
            ax.annotate(lbl, (r["x_pct"], r["ood_d12_pct"]), xytext=(12, -16),
                        textcoords="offset points", fontsize=7.4, color="#334155", ha="center", zorder=8)
        elif r["file"] == "nocot_floor_qwen35_4B.json":
            ax.annotate(lbl, (r["x_pct"], r["ood_d12_pct"]), xytext=(-26, -16),
                        textcoords="offset points", fontsize=7.4, color="#334155", ha="center", zorder=8)
        elif r["file"] == "nocot_floor_gemma4_E4B.json":
            ax.annotate(lbl, (r["x_pct"], r["ood_d12_pct"]), xytext=(54, -16),
                        textcoords="offset points", fontsize=7.4, color="#334155", ha="center", zorder=8,
                        arrowprops=dict(arrowstyle="->", color="#64748b", lw=0.75))
        else:
            # 27B stock (1/12): place label cleanly above its upper CI cap (35.4%)
            ax.annotate(lbl, (r["x_pct"], r["ood_d12_hi"]), xytext=(0, 8),
                        textcoords="offset points", fontsize=7.6, color="#334155", ha="center", zorder=8)

    d1_x = d1["x_pct"] - 1.2
    ax.errorbar(d1_x, d1["ood_d12_pct"],
                yerr=[[d1["ood_d12_pct"] - d1["ood_d12_lo"]], [d1["ood_d12_hi"] - d1["ood_d12_pct"]]],
                fmt="s", color=C_CTRL, markersize=8.5, markeredgecolor="#78350f",
                capsize=4, elinewidth=1.6, zorder=6)
    ax.annotate(
        f"D1 Plain LoRA: {d1['ood_d12_k']}/{d1['ood_d12_n']} (0.0%)",
        (d1_x, d1["ood_d12_hi"]),
        xytext=(24, 64),
        textcoords="offset points",
        fontsize=8.2,
        fontweight="bold",
        color="#92400e",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.22", fc="#fffbeb", ec="#f59e0b", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.0, shrinkB=4),
    )

    ax.errorbar(d2["x_pct"], d2["ood_d12_pct"],
                yerr=[[d2["ood_d12_pct"] - d2["ood_d12_lo"]], [d2["ood_d12_hi"] - d2["ood_d12_pct"]]],
                fmt="o", color=C_HH, markersize=8.5, markeredgecolor="#0c4a6e",
                capsize=4, elinewidth=1.6, zorder=6)
    ax.annotate(
        f"D2 Householder: {d2['ood_d12_k']}/{d2['ood_d12_n']} ({d2['ood_d12_pct']:.1f}%)\nFisher p={data['p1_fisher_d12']:.2f} vs D1 | -11.7 pp X_mcq",
        (d2["x_pct"], d2["ood_d12_hi"]),
        xytext=(-44, 38),
        textcoords="offset points",
        fontsize=8.1,
        fontweight="bold",
        color="#0c4a6e",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.24", fc="#f0f9ff", ec="#0284c7", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0284c7", lw=1.0, shrinkB=4),
    )

    ax.text(
        0.02, 0.74,
        "Additional Suite A OOD checks:\n"
        f"• d = 8 (reg OOD): D1 = {d1['d8_k']}/{d1['d8_n']} (8.3%) vs D2 = {d2['d8_k']}/{d2['d8_n']} (8.3%) — exact tie\n"
        f"• Parity d = 32 (2.7x OOD): D2 = 8/16 ({d2['parity_d32_pct']:.1f}%, coin flip) vs D1 = 9/16 ({d1['parity_d32_pct']:.1f}%)",
        transform=ax.transAxes,
        fontsize=8.0,
        color="#1e293b",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.35", fc="#f8fafc", ec="#94a3b8", lw=0.9),
    )
    ax.set_title("C. Suite A TRUE OOD ONLY (d = 12 > d_train_max): All Points Collapse to Floor", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("Strict OOD Accuracy at d = 12 (%, Wilson 95% CI)", fontsize=9.3, fontweight="bold")
    ax.set_xlabel("Post-Run Zero-CoT General Knowledge X_mcq (%)", fontsize=9.2)

    # =========================================================================
    # PANEL D (Bottom-Right): Suite B — TRUE OOD DEPTH ONLY (d = 24 > d_train_max=16)
    # =========================================================================
    ax = axes[1, 1]
    ax.set_facecolor("#fafafa")
    ax.set_xlim(52, 107)
    ax.set_ylim(-8, 60)
    ax.grid(True, color="#e2e8f0", linewidth=0.8)
    ax.axhline(50.0, color="#cbd5e1", linestyle=":", linewidth=0.9, zorder=1)
    ax.text(53.0, 52.0, "50% horizon threshold", fontsize=7.6, color="#64748b")
    ax.axhline(100.0 / 24.0, color=C_STOCK, linestyle="--", linewidth=1.3, zorder=2)

    for b in p2_b:
        yerr = [[b["ood_d24_pct"] - b["ood_d24_lo"]], [b["ood_d24_hi"] - b["ood_d24_pct"]]]
        ax.errorbar(b["x_pct"], b["ood_d24_pct"], yerr=yerr, fmt="D", color=C_STOCK,
                    markersize=6.8, capsize=3.5, elinewidth=1.2, zorder=4)

    ax.annotate(
        "Frozen 4B baselines\nQwen & Gemma: 1/24 (4.2%)",
        (70.0, 4.17),
        xytext=(92, 14),
        textcoords="offset points",
        fontsize=8.0,
        color="#334155",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.22", fc="#f1f5f9", ec="#94a3b8", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
    )

    ax.errorbar(d3["x_pct"], d3["ood_d24_pct"],
                yerr=[[d3["ood_d24_pct"] - d3["ood_d24_lo"]], [d3["ood_d24_hi"] - d3["ood_d24_pct"]]],
                fmt="o", color=C_M2, markersize=8.5, markeredgecolor="#134e4a", capsize=4, elinewidth=1.5, zorder=6)
    ax.annotate(
        f"D3 Mode2 A: {d3['ood_d24_k']}/{d3['ood_d24_n']} (0.0%)",
        (d3["x_pct"], d3["ood_d24_hi"]),
        xytext=(-34, 36),
        textcoords="offset points",
        fontsize=8.1,
        fontweight="bold",
        color="#115e59",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.22", fc="#f0fdfa", ec="#14b8a6", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0, shrinkB=4),
    )

    d6_x = d6["x_pct"] - 1.0
    ax.errorbar(d6_x, d6["ood_d24_pct"],
                yerr=[[d6["ood_d24_pct"] - d6["ood_d24_lo"]], [d6["ood_d24_hi"] - d6["ood_d24_pct"]]],
                fmt="o", color=C_M2, markersize=8.5, markeredgecolor="#134e4a", capsize=4, elinewidth=1.5, zorder=6)
    ax.annotate(
        f"D6 Mode2 B: {d6['ood_d24_k']}/{d6['ood_d24_n']} (4.2%)",
        (d6_x, d6["ood_d24_hi"]),
        xytext=(58, 42),
        textcoords="offset points",
        fontsize=8.1,
        fontweight="bold",
        color="#115e59",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.22", fc="#f0fdfa", ec="#14b8a6", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.0, shrinkB=4),
    )

    for pt, x_off in ((d4, -0.7), (d5, 0.7)):
        ax.errorbar(pt["x_pct"] + x_off, pt["ood_d24_pct"],
                    yerr=[[pt["ood_d24_pct"] - pt["ood_d24_lo"]], [pt["ood_d24_hi"] - pt["ood_d24_pct"]]],
                    fmt="X", color=C_LEAK, markersize=10.0, alpha=0.85, capsize=3.5, elinewidth=1.3, zorder=6)

    ax.annotate(
        f"D4 & D5 (C5, LEAKED X=100%)\nBoth only {d5['ood_d24_k']}/{d5['ood_d24_n']} (8.3%) at d=24\nFisher p={d5['fisher_d24_vs_base']:.2f} vs frozen base",
        (100.0, d5["ood_d24_hi"]),
        xytext=(-68, 22),
        textcoords="offset points",
        fontsize=8.1,
        fontweight="bold",
        color="#991b1b",
        ha="center",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.28", fc="#fef2f2", ec="#dc2626", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.1, shrinkB=4),
    )

    ax.text(
        0.02, 0.72,
        "De-confounded 4B No-CoT Verdict (Fold 1/2, 2026-12-12/13):\n"
        "• 0 / 6 runs beat frozen baselines at true OOD depth (all Fisher p = 1.0)\n"
        "• Every vertical lift on v2 came from in-distribution SFT (d <= 6..16)\n"
        "• Every X_mcq -> 100% jump came from eval-set replay leakage (C5)",
        transform=ax.transAxes,
        fontsize=8.0,
        fontweight="bold",
        color="#7f1d1d",
        zorder=9,
        bbox=dict(boxstyle="round,pad=0.35", fc="#fef2f2", ec="#dc2626", lw=1.0),
    )
    ax.set_title("D. Suite B TRUE OOD ONLY (d = 24 > d_train_max = 16): All Points Collapse to Floor", fontsize=10.5, fontweight="bold", color="#0f172a")
    ax.set_ylabel("Strict OOD Accuracy at d = 24 (%, Wilson 95% CI)", fontsize=9.3, fontweight="bold")
    ax.set_xlabel("Post-Run Zero-CoT General Knowledge X_mcq (%)", fontsize=9.2)

    legend_handles = [
        Line2D([0], [0], marker="o", color=C_STOCK, linestyle="--", markersize=6.5, label="Unmodified zero-shot stock anchor + WLS trend (Suite A)"),
        Line2D([0], [0], marker="D", color=C_STOCK, linestyle="None", markersize=6.5, label="Same-suite frozen 4B baseline (Suite B)"),
        Line2D([0], [0], marker="s", color=C_CTRL, markeredgecolor="#78350f", linestyle=":", markersize=8, label="Trained Plain-LoRA Control (D1)"),
        Line2D([0], [0], marker="o", color=C_HH, markeredgecolor="#0c4a6e", linestyle="None", markersize=8, label="Householder Intervention (D2)"),
        Line2D([0], [0], marker="o", color=C_M2, markeredgecolor="#134e4a", linestyle="None", markersize=8, label="Mode 2 Looping Collar (D3, D6)"),
        Line2D([0], [0], marker="X", color=C_LEAK, linestyle="None", markersize=9.5, label="Disqualified — X_mcq Eval-Set Leakage (D4, D5)"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=3,
        frameon=True,
        facecolor="#f8fafc",
        edgecolor="#cbd5e1",
        fontsize=8.5,
        bbox_to_anchor=(0.5, 0.008),
    )

    plt.tight_layout(rect=[0.0, 0.065, 1.0, 0.93])
    fig.savefig(out_png, dpi=220)
    plt.close(fig)

    audit = {
        "png_path": out_png.name,
        "png_sha256": hashlib.sha256(out_png.read_bytes()).hexdigest(),
        "scope": "STRICTLY_UNBLINDED_FOLD12_4B_AND_E2T6_STOCK_ONLY",
        "zero_blind_vault_access": True,
        "zero_sealed_holdout_access": True,
        "p1_fisher_pooled_d2_vs_d1": round(data["p1_fisher_pooled"], 6),
        "p1_fisher_ood_d12_d2_vs_d1": round(data["p1_fisher_d12"], 6),
        "suite_a_ood_d12": [
            {"id": x["anon_id"], "mode": x["param_mode"], "x_pct": round(x["x_pct"], 2), "d12": f"{x['ood_d12_k']}/{x['ood_d12_n']}", "d50": round(x["d50"], 3)}
            for x in p1
        ],
        "suite_b_ood_d24": [
            {"id": x["anon_id"], "name": x["short_name"], "leaked": x["leaked_x_mcq"], "x_pct": round(x["x_pct"], 2), "d24": f"{x['ood_d24_k']}/{x['ood_d24_n']}", "fisher_vs_base": round(x["fisher_d24_vs_base"], 4), "d50": round(x["d50"], 3)}
            for x in p2
        ],
    }
    out_audit_json.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render de-confounded Fold 1/2 4B Landing-vs-Line replot.")
    parser.add_argument("--v2-dir", type=Path, required=True, help="Directory containing render_landing_vs_line_v2.py and unblinded Fold 1/2 inputs.")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Output directory for PNG and audit JSON.")
    parser.add_argument("--forbid-pattern", action="append", default=[], help="Additional path substring to reject fail-closed.")
    args = parser.parse_args(argv)
    patterns = tuple(DEFAULT_SEALED_GUARD_PATTERNS) + tuple(args.forbid_pattern)
    render_chart(load_all_deconfounded(args.v2_dir, patterns), args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
