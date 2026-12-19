#!/usr/bin/env python3
"""Deterministic stdlib-only verifier for Bundle 27."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest

BUNDLE_DIR = Path(__file__).resolve().parent
REPO_DIR = BUNDLE_DIR.parent.parent


def _load_replot_module():
    path = BUNDLE_DIR / "4b_deconfounded_replot" / "render_landing_vs_line_4b_deconfounded.py"
    spec = importlib.util.spec_from_file_location("bundle27_replot", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestBundle27Integrity(unittest.TestCase):
    def test_prereg_provenance_hashes_and_charter_gates(self) -> None:
        prov = json.loads((BUNDLE_DIR / "PREREG_PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertFalse(prov["certifies_zero_unknowns"])
        self.assertEqual(len(prov["charters"]), 4)
        self.assertEqual(len(prov["replot_artifacts"]), 3)

        for entry in prov["charters"] + prov["replot_artifacts"]:
            p = BUNDLE_DIR / entry["public_relpath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            data = p.read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["public_scrubbed_sha256"])
            self.assertEqual(len(data), entry["public_scrubbed_bytes"])
            self.assertRegex(entry["original_prescrub_sha256"], r"^[0-9a-f]{64}$")

        readme_text = (BUNDLE_DIR / "README.md").read_text(encoding="utf-8")
        for entry in prov["charters"]:
            doc = json.loads((BUNDLE_DIR / entry["public_relpath"]).read_text(encoding="utf-8"))
            self.assertEqual(doc["experiment_designation"], entry["experiment_designation"])
            self.assertEqual(doc["id"], entry["id"])
            # All four charters enforce two-sided Rule 0 recursive blind hostile lit review
            r0 = doc["rule_0_recursive_blind_hostile_lit_review"]
            self.assertTrue(r0["all_blind"])
            self.assertIn("Monkey Bound", r0["depth_and_fanout_limiter"])
            # README 16-hex prefixes must match provenance verbatim (strictly 16 hex chars)
            orig16 = entry["original_prescrub_sha256"][:16]
            pub16 = entry["public_scrubbed_sha256"][:16]
            self.assertIn(f"| `{orig16}` | `{pub16}` |", readme_text)

        # Charters 3.C and 3.D carry the pre-run proper-scoring calibration trap
        c3 = json.loads((BUNDLE_DIR / "prereg_charters" / "EXPERIMENT_3C_EMBARRASS_VIA_FLEX_CHARTER.json").read_text(encoding="utf-8"))
        c4 = json.loads((BUNDLE_DIR / "prereg_charters" / "EXPERIMENT_3D_UNMOORED_ORTHOGONAL_PROBES_CHARTER.json").read_text(encoding="utf-8"))
        self.assertTrue(any("proper-scoring" in step for step in c3["phase_3_hard_flex_public_package"]["evil_mirror_twin_symmetry_gate"]["protocol"]))
        self.assertIn("proper_scoring_calibration_trap", c4["statistical_and_gate_discipline"])

        # Top-level wrap-up falsifiable claim is byte-identical and links all 4 pre-scrub charter hashes
        top_entry = prov["toplevel_falsifiable_claim"]
        top_path = BUNDLE_DIR / top_entry["public_relpath"]
        top_bytes = top_path.read_bytes()
        top_sha = hashlib.sha256(top_bytes).hexdigest()
        self.assertTrue(top_entry["byte_identical"])
        self.assertEqual(top_sha, top_entry["original_prescrub_sha256"])
        self.assertEqual(top_sha, top_entry["public_scrubbed_sha256"])
        self.assertEqual(len(top_bytes), top_entry["public_scrubbed_bytes"])
        self.assertIn(f"| `{top_sha[:16]}` | `{top_sha[:16]}` |", readme_text)
        top_doc = json.loads(top_bytes.decode("utf-8"))
        self.assertIn("on_survival_handoff", top_doc["bold_claim"])
        by_desig = {e["experiment_designation"]: e["original_prescrub_sha256"] for e in prov["charters"]}
        self.assertEqual(top_doc["linked_charters"], by_desig)

    def test_sha256sums_manifest_matches_all_files(self) -> None:
        manifest_path = BUNDLE_DIR / "SHA256SUMS.txt"
        self.assertTrue(manifest_path.is_file())
        listed: dict[str, str] = {}
        for line in manifest_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, rel = line.split("  ", 1)
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
            listed[rel] = digest

        actual_files = {
            p.relative_to(BUNDLE_DIR).as_posix()
            for p in BUNDLE_DIR.rglob("*")
            if p.is_file() and p.name != "SHA256SUMS.txt" and "__pycache__" not in p.parts
        }
        self.assertIn("__init__.py", actual_files)
        self.assertEqual(set(listed.keys()), actual_files)
        for rel, expected in listed.items():
            actual = hashlib.sha256((BUNDLE_DIR / rel).read_bytes()).hexdigest()
            self.assertEqual(actual, expected, f"SHA-256 mismatch for {rel}")

    def test_4b_deconfounded_replot_exact_fisher_and_png_sha(self) -> None:
        mod = _load_replot_module()
        audit_path = BUNDLE_DIR / "4b_deconfounded_replot" / "LANDING_VS_LINE_4B_DECONFOUNDED_AUDIT.json"
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        png_path = BUNDLE_DIR / "4b_deconfounded_replot" / audit["png_path"]
        self.assertTrue(png_path.is_file())
        self.assertEqual(hashlib.sha256(png_path.read_bytes()).hexdigest(), audit["png_sha256"])
        self.assertTrue(audit["zero_blind_vault_access"])
        self.assertTrue(audit["zero_sealed_holdout_access"])

        # Suite A strict OOD d=12: D1 = 0/24 vs D2 = 1/24 -> Fisher p = 1.0
        d1 = next(r for r in audit["suite_a_ood_d12"] if r["id"] == "D1")
        d2 = next(r for r in audit["suite_a_ood_d12"] if r["id"] == "D2")
        k1, n1 = map(int, d1["d12"].split("/"))
        k2, n2 = map(int, d2["d12"].split("/"))
        p_d12 = mod.fisher_exact_two_sided(k2, n2 - k2, k1, n1 - k1)
        self.assertAlmostEqual(p_d12, 1.0, places=12)
        self.assertAlmostEqual(p_d12, audit["p1_fisher_ood_d12_d2_vs_d1"], places=6)

        # Suite B strict OOD d=24: frozen 4B baseline = 1/24 vs D3..D6
        for row in audit["suite_b_ood_d24"]:
            k, n = map(int, row["d24"].split("/"))
            p_val = mod.fisher_exact_two_sided(k, n - k, 1, 23)
            self.assertAlmostEqual(p_val, row["fisher_vs_base"], places=4)
            self.assertGreaterEqual(p_val, 0.9999)

        # Wilson CI sanity on 0/24, 1/24, 2/24
        for k in (0, 1, 2):
            p, lo, hi = mod.wilson_ci(k, 24)
            self.assertLessEqual(0.0, lo)
            self.assertLessEqual(lo, p)
            self.assertLessEqual(p, hi)
            self.assertLessEqual(hi, 1.0)

        # Fail-closed path guard sanity
        with self.assertRaises(RuntimeError):
            mod._guard(Path("/tmp/sealed_example/file.json"))

    def test_unblinded_external_audits_aggregate_consistency(self) -> None:
        doc = json.loads((BUNDLE_DIR / "UNBLINDED_EXTERNAL_AUDITS.json").read_text(encoding="utf-8"))
        self.assertFalse(doc["certifies_zero_unknowns"])
        audits = doc["audits"]
        self.assertEqual(len(audits), 6)

        x_audits = [a for a in audits if a["category"] == "astronomical_x_post"]
        other_audits = [a for a in audits if a["category"] != "astronomical_x_post"]
        self.assertEqual(len(x_audits), 4)
        self.assertEqual(len(other_audits), 2)

        for a in x_audits:
            self.assertRegex(a["target_created_utc"], r"^2026-12-12T2[12]:\d{2}:\d{2}Z$")
            self.assertEqual(len(a["survived_ids"]), a["counts"]["atomic_claims_survived"])
            self.assertEqual(len(a["context_failed_1x_ids"]), a["counts"]["atomic_claims_context_failed_1x"])

        agg_x = doc["aggregate_summary"]["astronomical_x_post_audits"]
        self.assertEqual(sum(a["counts"]["atomic_claims_total"] for a in x_audits), agg_x["atomic_claims_total"])
        self.assertEqual(sum(a["counts"]["atomic_claims_survived"] for a in x_audits), agg_x["atomic_claims_survived"])
        self.assertEqual(sum(a["counts"]["atomic_claims_context_failed_1x"] for a in x_audits), agg_x["atomic_claims_context_failed_1x"])
        self.assertEqual(agg_x["atomic_claims_survived"] + agg_x["atomic_claims_context_failed_1x"], agg_x["atomic_claims_total"])
        self.assertEqual(sum(a["counts"]["paired_arms_total"] for a in x_audits), agg_x["paired_ratchet_arms_total"])
        self.assertEqual(sum(a["counts"]["paired_arms_raw_pass_screen"] for a in x_audits), agg_x["paired_ratchet_arms_raw_pass_screen"])
        self.assertEqual(sum(a["counts"]["paired_arms_post_audit_survived"] for a in x_audits), agg_x["paired_ratchet_arms_post_audit_survived"])
        self.assertEqual(sum(a["counts"]["paired_arms_raw_failed"] for a in x_audits), agg_x["paired_ratchet_arms_raw_failed"])
        self.assertEqual(sum(a["counts"]["paired_arms_post_audit_failed"] for a in x_audits), agg_x["paired_ratchet_arms_post_audit_failed"])

        agg_m = doc["aggregate_summary"]["math_and_verification_audits"]
        poin = next(a for a in other_audits if a["audit_id"] == "poincare_em_pdf_20261212")
        abc = next(a for a in other_audits if a["audit_id"] == "mit_drew_abc_eval_20261212")
        self.assertEqual(
            poin["counts"]["stack_areas_total"] + abc["counts"]["stack_connections_total"],
            agg_m["stack_items_total"],
        )
        self.assertEqual(
            poin["counts"]["stack_areas_survived_for_glass_test"] + abc["counts"]["stack_connections_survived_for_glass_test"],
            agg_m["stack_items_survived_for_glass_test"],
        )
        self.assertEqual(
            poin["counts"]["stack_areas_context_failed_1x"] + abc["counts"]["stack_connections_context_failed_1x"],
            agg_m["stack_items_context_failed_1x"],
        )
        self.assertEqual(
            poin["counts"]["cpu_unit_tests_passed"] + abc["counts"]["cpu_unit_tests_passed"],
            agg_m["cpu_unit_tests_passed"],
        )

    def test_zero_pii_hosts_scheduler_or_internal_ops_tokens(self) -> None:
        text_exts = {".json", ".md", ".py", ".txt"}
        ip_re = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
        uuid_re = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)

        # Build banned-substring list dynamically so this verifier embeds zero literal tokens.
        banned_substrings = [
            "/".join(["", "home", ""]),
            "/".join(["", "mnt", ""]),
            "".join(["or", "wel"]),
            "".join(["wta", "tum84"]),
            "".join(["v", "100"]),
            "".join(["qui", "ncy"]),
            "".join(["dev", "box"]),
            "_".join(["s" + "b", "run"]),
            " ".join(["s" + "b", "run"]),
            "".join(["switch", "board"]),
            "".join(["ink", "ling"]),
            "".join(["sha", "guar"]),
            "".join(["dis", "cord"]),
            "_".join(["agents", "md", "rule"]),
            "_".join(["EVENT", "LOG"]),
            "_".join(["CODEX", "CROSS"]),
            "_".join(["CODEX", "R2"]),
        ]

        targets = [
            p for p in sorted(BUNDLE_DIR.rglob("*"))
            if p.is_file() and p.suffix in text_exts and p.name != "test_bundle27.py" and "__pycache__" not in p.parts
        ]
        for extra in (REPO_DIR / "README.md", REPO_DIR / "ACKNOWLEDGEMENTS.md"):
            if extra.is_file():
                targets.append(extra)

        for p in targets:
            content = p.read_text(encoding="utf-8")
            low = content.lower()
            for tok in banned_substrings:
                self.assertNotIn(tok.lower(), low, f"Disallowed token matched in {p.name}")
            self.assertIsNone(ip_re.search(content), f"IPv4 address found in {p.name}")
            self.assertIsNone(uuid_re.search(content), f"UUID found in {p.name}")


if __name__ == "__main__":
    unittest.main()
