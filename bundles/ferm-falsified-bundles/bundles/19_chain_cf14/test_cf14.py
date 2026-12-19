"""Zero-dependency unit tests for Bundle 19 (CF14)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf14_verify as mod
else:
    import cf14_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF14CutoutVetterHotDOG(unittest.TestCase):
    def test_w3_w4_conflation_and_subbeam_hotdog_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertAlmostEqual(rec["metrics"]["w4_overstatement_factor"], 3.12, places=2)
        self.assertEqual(rec["metrics"]["arm2_subbeam_hotdog_fpr"], 1.0)

    def test_counterfactual_accurate_contrast_and_low_fpr_survives(self) -> None:
        rec = mod.evaluate_counterfactual(
            claimed_w4_contrast=21.0,
            measured_w4_contrast=20.42,
            subbeam_hotdog_fpr=0.03,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        for bad in (0.0, -5.0, math.nan, True):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(measured_w4_contrast=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(subbeam_hotdog_fpr=1.5)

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
