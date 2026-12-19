"""Zero-dependency unit tests for Bundle 11 (CF06)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf06_verify as mod
else:
    import cf06_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF06KinematicSelection(unittest.TestCase):
    def test_post2_stars_and_m1_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["stars_meeting_vtan_gt_55"], 0)
        self.assertEqual(m["stars_bensby_thick_or_halo"], 0)
        self.assertAlmostEqual(m["m1_combined_clean_kill_frac"], 86 / 105, places=4)
        # Verify exact tangential velocities against printed Gaia DR3 values (0.00 km/s parity)
        expected_vtan = [35.90, 35.44, 27.17, 11.87]
        for row, exp in zip(m["per_star"], expected_vtan):
            self.assertAlmostEqual(row["v_tan_computed_km_s"], exp, places=2)

    def test_counterfactual_true_thick_disk_sample_survives(self) -> None:
        thick = [
            {"rank": 1, "source_id": "1", "pm_mas_yr": 200.0, "dist_ly": 300.0, "td_over_d": 15.0},
            {"rank": 2, "source_id": "2", "pm_mas_yr": 180.0, "dist_ly": 320.0, "td_over_d": 12.0},
        ]
        rec = mod.evaluate_counterfactual(stars=thick, m1_clean_kill_frac=0.10)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        for bad in (0.0, -5.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.compute_vtan_km_s(bad, 150.0)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(stars=[])
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(m1_clean_kill_frac=1.2)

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
