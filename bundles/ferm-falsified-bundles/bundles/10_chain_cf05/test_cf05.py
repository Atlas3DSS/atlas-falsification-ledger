"""Zero-dependency unit tests for Bundle 10 (CF05)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf05_verify as mod
else:
    import cf05_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF05WasteHeatIdentifiability(unittest.TestCase):
    def test_broadband_w3w4_and_hotdog_ppv_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["two_band_dof"], 0)
        self.assertAlmostEqual(m["w4_to_optical_psf_area_ratio"], 100.0, places=2)
        self.assertAlmostEqual(m["hotdog_r2"]["raw_alignments"], 565.49, places=2)
        self.assertAlmostEqual(m["hotdog_r2"]["ppv"], 0.1503, places=3)
        self.assertAlmostEqual(m["arm3_natural_beta0_pass_rate"], 0.4567, places=3)
        # Consistent Wright 2010 Table 1 0-dof solutions for beta in {0, 1, 2}
        deg = mod.solve_cand_f_two_band_degeneracy()
        self.assertEqual([int(r["beta"]) for r in deg], [0, 1, 2])
        self.assertAlmostEqual(deg[0]["t_ex_k"], 111.3, places=1)
        self.assertAlmostEqual(deg[0]["gamma_bol_pct"], 4.48, places=2)
        self.assertAlmostEqual(deg[1]["t_ex_k"], 96.7, places=1)
        self.assertAlmostEqual(deg[1]["gamma_bol_pct"], 3.53, places=2)
        self.assertAlmostEqual(deg[2]["t_ex_k"], 87.5, places=1)
        self.assertAlmostEqual(deg[2]["gamma_bol_pct"], 2.89, places=2)
        for row in deg:
            self.assertLess(row["residual_sq_jy2"], 1e-24)

    def test_counterfactual_spectroscopic_high_ppv_low_fpr_survives(self) -> None:
        rec = mod.evaluate_counterfactual(
            n_excess_bands=12,
            n_free_params=2,
            confusion_radius_arcsec=0.3,
            specificity=0.999,
            natural_interloper_beta0_fpr=0.02,
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        for bad in (0.0, -1.0, math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.psf_area_ratio(bad, 1.2)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.hotdog_poisson_ppv(2.0, specificity=1.5)
        with self.assertRaises(ValueError):
            mod.two_band_dof(-1, 2)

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
