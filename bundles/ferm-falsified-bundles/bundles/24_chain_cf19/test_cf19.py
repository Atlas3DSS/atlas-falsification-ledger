"""Zero-dependency unit tests for Bundle 24 (CF19)."""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf19_verify as mod
else:
    import cf19_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF19Post1Provenance(unittest.TestCase):
    def test_prior_public_records_without_logs_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["named_targets_public_prior"], 3)
        self.assertEqual(m["prior_public_records_count"], 4)
        self.assertAlmostEqual(m["ren2026_lead_months"], 5.4, places=1)
        self.assertAlmostEqual(m["min_lead_months"], 4.5, places=1)
        self.assertAlmostEqual(m["max_lead_months"], 31.2, places=1)
        self.assertFalse(m["signed_tool_call_logs_supplied"])
        self.assertFalse(m["airgapped_knowledge_cutoff_verified"])

    def test_counterfactual_verified_airgapped_logs_survive(self) -> None:
        rec = mod.evaluate_counterfactual(
            signed_tool_call_logs_supplied=True,
            airgapped_knowledge_cutoff_verified=True,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_partial_log_only_still_falsified(self) -> None:
        rec = mod.evaluate_counterfactual(
            signed_tool_call_logs_supplied=True,
            airgapped_knowledge_cutoff_verified=False,
        )
        self.assertEqual(rec["verdict"], "FALSIFIED")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.parse_utc("2026-07-03")
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(signed_tool_call_logs_supplied="yes")  # type: ignore[arg-type]

    def test_routed_json_and_svg_parity(self) -> None:
        path = BUNDLE_DIR / "context_failed_1x" / f"{mod.CLAIM_ID}.json"
        self.assertTrue(path.exists())
        self.assertFalse((BUNDLE_DIR / "survived").exists())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), mod.evaluate_counterfactual())

        svg = (BUNDLE_DIR / "figure.svg").read_text(encoding="utf-8")
        self.assertEqual(svg, mod.generate_svg())
        ET.fromstring(svg)
        for forbidden in ("/home/", "/Users/", "/mnt/", "127.0.0.1", "localhost"):
            self.assertNotIn(forbidden, svg)


if __name__ == "__main__":
    unittest.main()
