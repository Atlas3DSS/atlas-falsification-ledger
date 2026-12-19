"""Zero-dependency unit tests for Bundle 21 (CF16)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf16_verify as mod
else:
    import cf16_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF16BoyajianBowlDRW(unittest.TestCase):
    def test_drw_null_and_autocorrelation_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertAlmostEqual(rec["metrics"]["obs_yearly_span_zr_mag"], 0.2151, places=4)
        self.assertAlmostEqual(rec["metrics"]["drw_p_bowl_ge_observed"], 0.398, places=3)
        self.assertAlmostEqual(rec["metrics"]["block_30d_mcnemar_p"], 0.015625, places=6)
        # Verify Panel A 2023-2025 recovery baseline matches README bowl-depth numbers (-18.8%, -13.4%, -10.0%, -2.0%)
        self.assertAlmostEqual(100.0 - rec["metrics"]["zg_bowl_flux_pct_vs_2023_2025_rec"], 18.81, places=1)
        self.assertAlmostEqual(100.0 - rec["metrics"]["zr_bowl_flux_pct_vs_2023_2025_rec"], 13.39, places=1)
        self.assertAlmostEqual(100.0 - rec["metrics"]["zi_bowl_flux_pct_vs_2023_2025_rec"], 9.98, places=1)
        self.assertAlmostEqual(100.0 - rec["metrics"]["w1_bowl_flux_pct_vs_2023_2025_rec"], 1.96, places=1)

    def test_counterfactual_extreme_non_drw_bowl_survives(self) -> None:
        rec = mod.evaluate_counterfactual(
            drw_p_bowl=0.001,
            block_30d_mcnemar_p=0.00005,
            competing_class_iii_eliminated=True,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        for bad in (-0.1, 1.5, math.nan, True):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(drw_p_bowl=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.mag_to_rel_flux_pct(math.inf, 14.0)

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
