"""Zero-dependency unit tests for Bundle 15 (CF10)."""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf10_verify as mod
else:
    import cf10_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF10EpochMarkerLegend(unittest.TestCase):
    def test_wise_panels_violate_legend_and_fail_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["optical_panels_compliant"], 8)
        self.assertEqual(m["wise_panels_total"], 8)
        self.assertEqual(m["wise_panels_with_red_2010"], 0)
        self.assertEqual(m["wise_panels_cyan_only_at_2010_center"], 8)

    def test_counterfactual_compliant_wise_panels_survive(self) -> None:
        fixed = [
            {**p, "red": p["expected_red"], "cyan": p["expected_cyan"]}
            for p in mod.PANEL_AUDIT_4X4
        ]
        rec = mod.evaluate_counterfactual(panels=fixed)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(panels=[])
        with self.assertRaises(ValueError):
            mod.summarize_wise_legend_compliance([{"star": 1, "col": "1990s DSS2", "red": True, "cyan": False}])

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
