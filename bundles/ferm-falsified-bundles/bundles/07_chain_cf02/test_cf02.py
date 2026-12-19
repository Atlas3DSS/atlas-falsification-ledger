"""Zero-dependency unit tests for Bundle 07 (CF02)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf02_verify as mod
else:
    import cf02_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF02MDwarfBlackbodyBias(unittest.TestCase):
    def test_cand_i_and_arm2_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertAlmostEqual(rec["metrics"]["cand_i_t_error_k"], 572.9, places=1)
        self.assertAlmostEqual(rec["metrics"]["stefan_boltzmann_t4_factor"], 1.888, places=3)
        self.assertAlmostEqual(rec["metrics"]["cand_i_l_ir_lstar_true_wright2010_pct"], 14.24, places=2)
        self.assertGreater(rec["metrics"]["cand_i_gamma_rel_error"], 0.45)
        self.assertAlmostEqual(mod.gamma_pct_to_l_ir_lstar_pct(6.3), 6.7236, places=3)
        self.assertAlmostEqual(mod.gamma_pct_to_l_ir_lstar_pct(12.464), 14.2387, places=3)
        for key, passed in rec["failed_predicates"].items():
            self.assertFalse(passed, f"Expected predicate {key} to fail")

    def test_counterfactual_calibrated_model_survives(self) -> None:
        rec = mod.evaluate_counterfactual(
            t_claimed_k=3300.0,
            t_gaia_k=3327.1,
            gamma_claimed_pct=12.0,
            gamma_wright_pct=12.46,
            w3_snr=5.0,
            single_bb_hit_rate=0.80,
            empirical_hit_rate=0.844,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertIsNone(rec["stamp"])

    def test_domain_guards(self) -> None:
        for bad in (0.0, -100.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.bolometric_luminosity_bias_factor(bad, 3327.1)  # type: ignore[arg-type]
        for bad_p in (-0.1, 1.1, math.nan, False):
            with self.assertRaises(ValueError):
                mod.evaluate_counterfactual(single_bb_hit_rate=bad_p)  # type: ignore[arg-type]
        for bad_g in (-1.0, 100.0, 105.0, math.nan, True):
            with self.assertRaises(ValueError):
                mod.gamma_pct_to_l_ir_lstar_pct(bad_g)  # type: ignore[arg-type]
        # Verify evaluate_counterfactual enforces 0 < gamma < 100 on BOTH survived and falsified branches
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(
                t_claimed_k=3300.0, t_gaia_k=3327.1, gamma_claimed_pct=100.0, gamma_wright_pct=95.0,
                w3_snr=5.0, single_bb_hit_rate=0.80, empirical_hit_rate=0.844,
            )
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(
                t_claimed_k=3300.0, t_gaia_k=3327.1, gamma_claimed_pct=95.0, gamma_wright_pct=105.0,
                w3_snr=5.0, single_bb_hit_rate=0.80, empirical_hit_rate=0.844,
            )

    def test_routed_json_and_svg_determinism(self) -> None:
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
