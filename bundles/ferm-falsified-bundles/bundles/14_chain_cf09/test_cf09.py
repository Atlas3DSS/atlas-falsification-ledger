"""Zero-dependency unit tests for Bundle 14 (CF09)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf09_verify as mod
else:
    import cf09_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF09Star2OmissionAudit(unittest.TestCase):
    def test_star2_fails_factor_a2_and_ls_dr10_check(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["catalog_neighbors_le_15as_corrected"], 0)
        self.assertAlmostEqual(m["w3_peak_sep_arcsec"], 1.94, places=2)
        self.assertAlmostEqual(m["w3_center_contrast_iqr"], 5.68, places=2)
        self.assertAlmostEqual(m["w3_peak_contrast_iqr"], 8.68, places=2)
        self.assertAlmostEqual(m["w4_peak_sep_arcsec"], 5.83, places=2)
        self.assertAlmostEqual(m["w4_center_contrast_iqr_pixel"], 1.89, places=2)
        self.assertAlmostEqual(m["w4_center_contrast_iqr_bilinear"], 1.88, places=2)
        self.assertAlmostEqual(m["w4_peak_contrast_iqr"], 3.37, places=2)
        self.assertEqual(m["uncatalogued_ls_dr10_sources_in_12as"], 3)
        for v in rec["failed_predicates"].values():
            self.assertFalse(v)

    def test_exact_ls_dr10_separations_recomputed_from_fits_coords(self) -> None:
        seps = [
            round(mod.angular_separation_arcsec(s["de"], s["dn"]), 2)
            for s in mod.STAR2_AUDIT["uncatalogued_ls_dr10_sources_in_12as"]
        ]
        self.assertEqual(seps, [6.40, 8.12, 8.15])
        # Moving one source outside the 12" beam drops the recomputed count from 3 to 2
        perturbed = [
            dict(s) for s in mod.STAR2_AUDIT["uncatalogued_ls_dr10_sources_in_12as"]
        ]
        perturbed[2]["de"] = -10.0
        perturbed[2]["dn"] = -10.0
        self.assertEqual(mod.count_sources_within_radius(perturbed, 12.0), 2)

    def test_counterfactual_centered_clean_w4_survives_and_perturbations_flip(self) -> None:
        # Perturb underlying raw unWISE scalars to represent a centered high-contrast W4 source
        rec = mod.evaluate_counterfactual(
            w4_peak_de_arcsec=0.6,
            w4_peak_dn_arcsec=-0.5,
            w4_center_val_bilinear=29500.0,  # (29500 - 255.9) / 4510.7 = 6.48 IQR >= 3.0
            w4_snr=12.0,
            ls_dr10_sources=[],
        )
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertAlmostEqual(rec["metrics"]["w4_peak_sep_arcsec"], 0.78, places=2)
        self.assertGreater(rec["metrics"]["w4_center_contrast_iqr_bilinear"], 6.0)

        # Single-predicate perturbation: pushing peak offset past 3.5" kills H0 even with high contrast
        rec_off = mod.evaluate_counterfactual(
            w4_peak_de_arcsec=3.0,
            w4_peak_dn_arcsec=2.0,  # hypot = 3.61" > 3.5"
            w4_center_val_bilinear=29500.0,
            w4_snr=12.0,
            ls_dr10_sources=[],
        )
        self.assertEqual(rec_off["verdict"], "FALSIFIED")
        self.assertFalse(rec_off["failed_predicates"]["w4_centered_le_3p5as"])
        self.assertTrue(rec_off["failed_predicates"]["w4_contrast_ge_3_iqr"])

    def test_domain_guards(self) -> None:
        for bad in (math.nan, math.inf, True):
            with self.assertRaises(ValueError):
                mod.angular_separation_arcsec(bad, 1.0)  # type: ignore[arg-type]
        for bad_iqr in (0.0, -10.0, math.nan, False):
            with self.assertRaises(ValueError):
                mod.contrast_iqr(1000.0, 0.0, bad_iqr)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(w4_snr=-1.0)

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
