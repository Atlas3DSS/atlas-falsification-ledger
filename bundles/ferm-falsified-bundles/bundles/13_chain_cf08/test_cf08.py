"""Zero-dependency unit tests for Bundle 13 (CF08)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf08_verify as mod
else:
    import cf08_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF08Star3GalaxyBleed(unittest.TestCase):
    def test_star3_geometry_falsifies_10as_while_confirming_bleed(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertAlmostEqual(m["w4_overlap_at_claimed_10as"], 0.1458, places=3)
        self.assertAlmostEqual(m["w4_overlap_primary_14p33as"], 0.0192, places=3)
        self.assertAlmostEqual(m["w4_overlap_companion_11p37as"], 0.0830, places=3)
        self.assertAlmostEqual(m["primary_to_star_w4_flux_ratio"], 3.54, places=2)
        self.assertTrue(rec["de_morgan_split"]["physical_extragalactic_bleed_confirmed"])
        self.assertFalse(rec["de_morgan_split"]["single_galaxy_10arcsec_geometry_confirmed"])

    def test_counterfactual_10as_galaxy_survives(self) -> None:
        rec = mod.evaluate_counterfactual(primary_galaxy_sep_arcsec=10.2)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        for bad in (-1.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.gaussian_psf_overlap(bad, 12.0)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.gaussian_psf_overlap(10.0, 0.0)
        # Valid <= 0 magnitudes (e.g., bright stars Vega=0, Sirius=-1.46) must be accepted
        self.assertAlmostEqual(mod.flux_ratio_from_mag(-2.5, 0.0), 10.0, places=6)
        self.assertAlmostEqual(mod.flux_ratio_from_mag(0.0, 0.0), 1.0, places=6)
        for bad_m in (math.nan, math.inf, -math.inf, True):
            with self.assertRaises(ValueError):
                mod.flux_ratio_from_mag(bad_m, 1.0)  # type: ignore[arg-type]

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
