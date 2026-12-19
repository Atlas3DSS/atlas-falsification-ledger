"""Zero-dependency unit tests for Bundle 16 (CF11)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf11_verify as mod
else:
    import cf11_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF11PhysicalConsensus(unittest.TestCase):
    def test_cross_post_consensus_survives_and_analytical_planck_matches_post3(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertIsNone(rec["stamp"])
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertAlmostEqual(m["distance_ly"], 344.13, places=2)
        self.assertAlmostEqual(m["w2_phot_planck_w1_mjy"], 18.612, places=2)
        self.assertAlmostEqual(m["w3_phot_planck_w1_mjy"], 3.770, places=2)
        self.assertAlmostEqual(m["w4_phot_planck_w1_mjy"], 1.112, places=2)
        self.assertAlmostEqual(m["w3_excess_ratio_planck_w1"], 2.446, places=2)
        self.assertAlmostEqual(m["w4_excess_ratio_planck_w1"], 17.586, places=2)
        self.assertLess(m["unwise_w4_offset_post3_post4_arcsec"][1], 1.0)

        # Verify analytical Planck model does NOT echo observed fluxes on optical/NIR bands
        table = {r["band"]: r for r in mod.compute_sed_model_table()}
        self.assertEqual(len(table), 8)
        self.assertAlmostEqual(table["G"]["obs_mjy"], 12.457, places=3)
        self.assertGreater(table["G"]["phot_mjy"], 30.0)
        self.assertAlmostEqual(table["W1"]["obs_over_phot"], 1.0, places=3)
        self.assertAlmostEqual(table["W2"]["phot_mjy"], 18.612, places=2)

    def test_counterfactual_radio_agn_or_large_offset_fails(self) -> None:
        self.assertEqual(mod.evaluate_counterfactual(radio_xray_detections=1)["verdict"], "FALSIFIED")
        self.assertEqual(mod.evaluate_counterfactual(unwise_w4_offset_arcsec=3.2)["verdict"], "FALSIFIED")
        self.assertEqual(mod.evaluate_counterfactual(w4_obs_mjy=5.0)["verdict"], "FALSIFIED")

    def test_domain_guards(self) -> None:
        for bad in (0.0, -5.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.parallax_to_distance_ly(bad)  # type: ignore[arg-type]
            with self.assertRaises(ValueError):
                mod.planck_photosphere_mjy(bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(radio_xray_detections=-1)

    def test_routed_json_and_svg_parity(self) -> None:
        path = BUNDLE_DIR / "survived" / f"{mod.CLAIM_ID}.json"
        self.assertTrue(path.exists())
        self.assertFalse((BUNDLE_DIR / "context_failed_1x").exists())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), mod.evaluate_counterfactual())

        svg = (BUNDLE_DIR / "figure.svg").read_text(encoding="utf-8")
        self.assertEqual(svg, mod.generate_svg())
        ET.fromstring(svg)
        for forbidden in ("/home/", "/Users/", "/mnt/", "127.0.0.1", "localhost"):
            self.assertNotIn(forbidden, svg)


if __name__ == "__main__":
    unittest.main()
