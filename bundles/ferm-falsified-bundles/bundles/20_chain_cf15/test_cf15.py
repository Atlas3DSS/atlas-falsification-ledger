"""Zero-dependency unit tests for Bundle 20 (CF15)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf15_verify as mod
else:
    import cf15_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF15CrossPostAchromaticContradiction(unittest.TestCase):
    def test_expid_154841694_and_four_observatories_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertAlmostEqual(m["std_zr_with_expid154841694"], 0.11119, places=4)
        self.assertAlmostEqual(m["std_zr_inflated_analytic"], 0.11119, delta=0.001)
        self.assertAlmostEqual(m["std_zr_clean"], 0.08911, places=4)
        self.assertEqual(m["same_ccd_controls_dropped_on_expid154841694"], 2)
        self.assertGreater(m["deming_dg_dr_30d_ci_lo"], 1.20)
        self.assertAlmostEqual(m["atlas_rms_c_over_o"], 1.582, places=2)
        self.assertAlmostEqual(m["gaia_v_bp_over_rp_post3"], 1.328, places=2)
        self.assertAlmostEqual(m["neowise_w1_flux_drop_pct"], 1.96, places=2)
        self.assertAlmostEqual(m["neowise_w2_flux_drop_pct"], 0.73, places=2)
        self.assertAlmostEqual(m["neowise_w1_over_r_ratio"], 0.1377, places=3)
        self.assertAlmostEqual(m["neowise_w2_over_r_ratio"], 0.0512, places=3)
        self.assertEqual(m["neowise_arm4_lockstep_drops_of_86"], 0)

    def test_analytic_one_outlier_variance_inflation_reproduces_target_and_controls(self) -> None:
        for row in mod.EXPID_154841694_AUDIT:
            pred = mod.outlier_inflated_std(row["std_zr_excl"], row["delta_mag"], row["n_zr"])
            self.assertAlmostEqual(pred, row["std_zr_with"], delta=0.001)

    def test_counterfactual_true_achromatic_opaque_screen_survives_and_perturbations_flip(self) -> None:
        clean_controls = [
            {"role": "Ctrl 1", "is_control": True, "delta_mag": 0.01},
            {"role": "Ctrl 4", "is_control": True, "delta_mag": -0.02},
        ]
        rec = mod.evaluate_counterfactual(
            deming_dg_dr=1.01,
            deming_ci_lo=0.96,
            bowl_delta_zr_mag=0.16,
            bowl_delta_w1_mag=0.155,  # W1/r = 0.969 >= 0.50 (IR lockstep)
            bowl_delta_w2_mag=0.150,
            expid_audit_rows=clean_controls,
            std_zg_clean=0.110,
            std_zr_clean=0.109,
            std_zi_clean=0.111,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

        # Perturbing ONLY bowl_delta_w1_mag down to 0.02 mag breaks IR lockstep and flips verdict
        rec_ir_fail = mod.evaluate_counterfactual(
            deming_dg_dr=1.01,
            deming_ci_lo=0.96,
            bowl_delta_zr_mag=0.16,
            bowl_delta_w1_mag=0.02,
            bowl_delta_w2_mag=0.01,
            expid_audit_rows=clean_controls,
        )
        self.assertEqual(rec_ir_fail["verdict"], "FALSIFIED")

    def test_domain_guards(self) -> None:
        for bad in (0.0, -1.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(deming_dg_dr=bad)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.outlier_inflated_std(0.02, 1.8, 2)
        with self.assertRaises(ValueError):
            mod.compute_five_band_ratios(delta_zr_mag=0.0)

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
