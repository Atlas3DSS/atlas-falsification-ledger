"""Zero-dependency unit tests for Bundle 17 (CF12)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf12_verify as mod
else:
    import cf12_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF12RUWEBinaryBlindSpot(unittest.TestCase):
    def test_close_binary_blindspot_and_recomputed_arm4_falsify_certification(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertAlmostEqual(m["arm4_overall_accuracy"], 0.810, places=4)
        self.assertAlmostEqual(m["arm4_single_pass_rate"], 0.836, places=4)
        self.assertAlmostEqual(m["arm4_overall_binary_false_single_rate"], 0.216, places=4)
        self.assertLess(m["arm4_exact_mcnemar_p"], 2e-22)
        self.assertAlmostEqual(m["close_binary_p_le_10d_false_single_rate"], 0.597, places=3)
        self.assertAlmostEqual(m["close_binary_p_le_5d_false_single_rate"], 0.694, places=3)
        self.assertAlmostEqual(m["equal_mass_q_ge_0p95_false_single_rate"], 0.293, places=3)
        # Recomputed heliocentric (22.746 -> 22.7) and LSR (34.604 -> 34.6) speeds
        self.assertAlmostEqual(m["target_v_helio_km_s"], 22.746, places=2)
        self.assertAlmostEqual(m["target_v_lsr_km_s"], 34.604, places=2)
        # Analytic Keplerian blind spot: exact 0.1320, 0.2096, 0.0534, 2.3071 mas
        self.assertAlmostEqual(m["keplerian_wobble_p5d_q05_mas"], 0.1320, places=4)
        self.assertAlmostEqual(m["keplerian_wobble_p10d_q05_mas"], 0.2096, places=4)
        self.assertAlmostEqual(m["keplerian_wobble_p100d_q098_mas"], 0.0534, places=4)
        self.assertAlmostEqual(m["keplerian_wobble_p365d_q05_mas"], 2.3071, places=4)
        self.assertTrue(m["keplerian_sub_floor_blindspot_confirmed"])
        self.assertTrue(rec["de_morgan_split"]["post3_raw_c03_routed_survived_on_general_screen"])

    def test_counterfactual_low_leakage_survives_and_count_perturbation_flips(self) -> None:
        rec = mod.evaluate_counterfactual(
            binary_false_single_count=15,  # 15/250 = 6.0% <= 10%
            close_binary_p_le_10d_fnr=0.05,
            close_binary_p_le_5d_fnr=0.08,
            equal_mass_q95_fnr=0.04,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

        # Raising raw binary_false_single_count alone past 10% (30/250 = 12%) falsifies H0
        rec_fail = mod.evaluate_counterfactual(
            binary_false_single_count=30,
            close_binary_p_le_10d_fnr=0.05,
            close_binary_p_le_5d_fnr=0.08,
            equal_mass_q95_fnr=0.04,
        )
        self.assertEqual(rec_fail["verdict"], "FALSIFIED")
        self.assertAlmostEqual(rec_fail["metrics"]["arm4_overall_binary_false_single_rate"], 0.12, places=4)

    def test_keplerian_equal_mass_exact_zero_at_q_equals_1(self) -> None:
        self.assertAlmostEqual(mod.keplerian_photocenter_wobble_mas(365.25, 1.0), 0.0, places=12)

    def test_domain_guards(self) -> None:
        for bad in (-0.1, 1.2, math.nan, True):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(close_binary_p_le_10d_fnr=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.keplerian_photocenter_wobble_mas(10.0, 1.2)
        with self.assertRaises(ValueError):
            mod.recompute_arm4_metrics(n_singles=100, single_pass_count=120)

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
