"""Zero-dependency unit tests for Bundle 09 (CF04)."""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf04_verify as mod
else:
    import cf04_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF04HephaistosCohortAccounting(unittest.TestCase):
    def test_actual_10star_cohort_falsifies_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["total_cohort"], 10)
        self.assertEqual(m["definitively_resolved_count"], 3)
        self.assertEqual(m["lacking_definitive_resolution_count"], 7)
        self.assertEqual(m["significant_archival_count"], 2)
        self.assertEqual(m["suggestive_or_marginal_archival_count"], 3)
        self.assertEqual(m["zero_archival_flags_count"], 2)

    def test_counterfactual_cohort_with_8_definitively_resolved_survives(self) -> None:
        synthetic = [
            {"id": c, "tier": "definitively_resolved", "definitively_resolved": True, "zero_archival_flags": False}
            for c in "ABCDEGHJ"
        ] + [
            {"id": c, "tier": "zero_archival_flags", "definitively_resolved": False, "zero_archival_flags": True}
            for c in "FI"
        ]
        rec = mod.evaluate_counterfactual(cohort=synthetic, claimed_unresolved_count=2)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(cohort=[])
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(claimed_unresolved_count=-1)
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(claimed_unresolved_count=True)  # type: ignore[arg-type]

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
