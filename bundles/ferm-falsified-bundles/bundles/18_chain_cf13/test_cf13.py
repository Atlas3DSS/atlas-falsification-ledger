"""Zero-dependency unit tests for Bundle 18 (CF13)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf13_verify as mod
else:
    import cf13_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF13BlueScatterOccultationRule(unittest.TestCase):
    def test_starspot_degeneracy_and_tess_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertEqual(rec["metrics"]["arm1_starspot_fpr"], 1.0)
        self.assertEqual(rec["metrics"]["tess_s50_dips_gt_5sig"], 0)
        self.assertAlmostEqual(rec["metrics"]["ztf_cody_m_by_band"]["zg"], -0.3160, places=4)
        self.assertAlmostEqual(rec["metrics"]["ztf_cody_m_by_band"]["zr"], 0.2333, places=4)
        self.assertAlmostEqual(rec["metrics"]["ztf_cody_m_by_band"]["zi"], -0.6235, places=4)
        self.assertAlmostEqual(rec["metrics"]["ztf_max_cody_m"], 0.2333, places=4)
        # Planck cool-starspot strictly produces BP/RP > 1.0
        self.assertGreater(mod.starspot_bp_over_rp_ratio(3910.0, 3500.0), 1.25)
        self.assertGreater(mod.starspot_bp_over_rp_ratio(4171.0, 3500.0), 1.20)

    def test_counterfactual_low_fpr_dipper_survives(self) -> None:
        rec = mod.evaluate_counterfactual(
            starspot_fpr=0.02,
            tess_dips_gt_5sig=4,
            ztf_cody_m_by_band={"zg": 0.55, "zr": 0.48, "zi": 0.41},
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.starspot_bp_over_rp_ratio(3910.0, 4200.0)
        for bad in (-0.1, 1.5, math.nan, True):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(starspot_fpr=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(ztf_cody_m_by_band={})
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(ztf_cody_m_by_band={"zg": math.nan})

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
