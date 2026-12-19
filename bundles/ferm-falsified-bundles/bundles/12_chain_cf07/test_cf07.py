"""Zero-dependency unit tests for Bundle 12 (CF07)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf07_verify as mod
else:
    import cf07_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF07DustPhotobombers(unittest.TestCase):
    def test_operational_thesis_survives_live_forensics(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertIsNone(rec["stamp"])
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertEqual(rec["metrics"]["catalog_clean_stars"], 4)
        self.assertEqual(rec["metrics"]["confirmed_dust_photobomber_ranks"], [1, 4])
        # Verify exact raw unWISE contrast parity (pixel-rounded vs bilinear explicitly labeled)
        by_rank = {s["rank"]: s for s in mod.STAR_FORENSICS}
        self.assertAlmostEqual(by_rank[2]["unwise_w4_contrast_iqr"], 1.89, places=2)
        self.assertAlmostEqual(by_rank[2]["unwise_w4_contrast_iqr_bilinear"], 1.88, places=2)
        self.assertAlmostEqual(by_rank[3]["unwise_w4_contrast_iqr"], -0.34, places=2)
        self.assertAlmostEqual(by_rank[3]["unwise_w4_contrast_iqr_bilinear"], -0.72, places=2)

    def test_counterfactual_if_catalog_screens_caught_targets_fails(self) -> None:
        rec = mod.evaluate_counterfactual(catalog_screens_reject_targets=True)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")

    def test_domain_guards(self) -> None:
        bad = dict(mod.STAR_FORENSICS[0])
        bad["ebv_sfd"] = math.nan
        with self.assertRaises(ValueError):
            mod.is_confirmed_dust_photobomber(bad)
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(stars=[])
        bad_ext = dict(mod.STAR_FORENSICS[0])
        bad_ext["ext_flg"] = False
        with self.assertRaises(ValueError):
            mod.passes_standard_catalog_hygiene(bad_ext)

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
