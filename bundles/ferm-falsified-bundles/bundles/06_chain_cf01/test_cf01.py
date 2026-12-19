"""Zero-dependency unit tests for Bundle 06 (CF01)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf01_verify as mod
else:
    import cf01_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF01SunlikeCensus(unittest.TestCase):
    def test_real_census_falsifies_h0_and_routes_to_context_failed_1x(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertAlmostEqual(rec["metrics"]["w1_saturation_fraction"], 0.89, places=4)
        self.assertEqual(rec["metrics"]["clean_cc0000_warm_excess_count"], 82)
        self.assertEqual(rec["metrics"]["clean_w4_ge_2x_count"], 14)

    def test_counterfactual_zero_input_survives_h0(self) -> None:
        rec = mod.evaluate_counterfactual(
            clean_high_lat_excess_count=0,
            clean_cc0000_warm_count=0,
            clean_w4_ge_2x_count=0,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertIsNone(rec["stamp"])
        self.assertIs(rec["certifies_zero_unknowns"], False)

    def test_domain_guards_reject_bool_negative_and_invalid_totals(self) -> None:
        for bad in (True, False, -1, 1.5, math.nan):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(clean_high_lat_excess_count=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.w1_saturation_fraction(10, 0)
        with self.assertRaises(ValueError):
            mod.w1_saturation_fraction(100, 50)

    def test_counterexamples_match_raw_catalog_parity_and_null_honesty(self) -> None:
        by_label = {s["label"]: s for s in mod.VERIFIED_COUNTEREXAMPLES}
        # Exact raw JSON + ESA Gaia DR3 values (no invented placeholders)
        self.assertAlmostEqual(by_label["HD 377 (G2V)"]["teff_gspphot"], 5758.3716, places=4)
        self.assertAlmostEqual(by_label["HD 377 (G2V)"]["w4_snr"], 24.68, places=2)
        self.assertAlmostEqual(by_label["HD 377 (G2V)"]["gal_b_deg"], -54.686, places=3)
        self.assertAlmostEqual(by_label["HD 107146 (G2V)"]["teff_gspphot"], 5714.918, places=3)
        self.assertAlmostEqual(by_label["HD 107146 (G2V)"]["gal_b_deg"], 77.039, places=3)
        self.assertIsNone(by_label["HD 107146 (G2V)"]["w4_ratio_ks"])
        self.assertIsNone(by_label["HD 107146 (G2V)"]["w4_snr"])
        self.assertIsNone(by_label["HD 107146 (G2V)"]["cc_flags"])
        self.assertAlmostEqual(by_label["HD 69830 (G8V)"]["teff_gspphot"], 5361.131, places=3)
        self.assertAlmostEqual(by_label["HD 69830 (G8V)"]["gal_b_deg"], 12.822, places=3)
        self.assertTrue(by_label["HD 69830 (G8V)"]["high_lat"])
        self.assertIsNone(by_label["HD 69830 (G8V)"]["w4_ratio_ks"])
        self.assertIsNone(by_label["HD 69830 (G8V)"]["w4_snr"])
        # Only #3 and #5 had 15" neighbor counts verified in raw archive; others are None
        self.assertEqual(by_label["Gaia 5498909546046688256"]["gaia_neighbors_15as"], 0)
        self.assertEqual(by_label["Gaia 4867855155206070784"]["gaia_neighbors_15as"], 0)
        self.assertIsNone(by_label["Gaia 65017837699513216"]["gaia_neighbors_15as"])
        self.assertIsNone(by_label["HD 61005 (G8V)"]["gaia_neighbors_15as"])

        clean_measured_hl = [
            s for s in mod.VERIFIED_COUNTEREXAMPLES
            if s["high_lat"] and s["cc_flags"] == "0000" and s["w4_ratio_ks"] is not None
        ]
        self.assertEqual(len(clean_measured_hl), 5)
        for star in clean_measured_hl:
            self.assertLessEqual(star["distance_ly"], 326.16)
            self.assertGreaterEqual(abs(star["gal_b_deg"]), 10.0)
            self.assertGreater(star["w4_ratio_ks"], 1.3)
        self.assertLess(abs(mod.GALACTIC_PLANE_CONFOUND["gal_b_deg"]), 1.0)

    def test_routed_artifact_and_deterministic_svg_match_disk(self) -> None:
        failed_json = BUNDLE_DIR / "context_failed_1x" / f"{mod.CLAIM_ID}.json"
        self.assertTrue(failed_json.exists())
        self.assertFalse((BUNDLE_DIR / "survived").exists())
        loaded = json.loads(failed_json.read_text(encoding="utf-8"))
        self.assertEqual(loaded, mod.evaluate_counterfactual())

        svg_path = BUNDLE_DIR / "figure.svg"
        self.assertTrue(svg_path.exists())
        svg_disk = svg_path.read_text(encoding="utf-8")
        self.assertEqual(svg_disk, mod.generate_svg())
        ET.fromstring(svg_disk)
        for forbidden in ("/home/", "/Users/", "/mnt/", "127.0.0.1", "localhost"):
            self.assertNotIn(forbidden, svg_disk)


if __name__ == "__main__":
    unittest.main()
