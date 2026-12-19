"""Zero-dependency unit tests for Bundle 08 (CF03)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf03_verify as mod
else:
    import cf03_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF03CatalogReplication(unittest.TestCase):
    def test_real_catalog_data_survives_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertIsNone(rec["stamp"])
        self.assertIs(rec["certifies_zero_unknowns"], False)
        self.assertTrue(rec["metrics"]["jwst_go8301_target_17_confirmed"])
        self.assertLess(rec["metrics"]["cand_f"]["dist_rel_err"], 0.001)
        self.assertLess(rec["metrics"]["jwst_mdwarf"]["dist_rel_err"], 0.001)

    def test_counterfactual_unconfirmed_jwst_or_bad_fit_fails_h0(self) -> None:
        rec_no_jwst = mod.evaluate_counterfactual(jwst_go8301_confirmed=False)
        self.assertEqual(rec_no_jwst["verdict"], "FALSIFIED")
        self.assertEqual(rec_no_jwst["bucket"], "context_failed_1x")
        self.assertEqual(rec_no_jwst["stamp"], "[x] 1x")

        bad_f = dict(mod.TARGETS["cand_f"]["replicated_gaia_mono"])
        bad_f["t_star_k"] = 3300.0
        rec_bad_t = mod.evaluate_counterfactual(cand_f_obs=bad_f)
        self.assertEqual(rec_bad_t["verdict"], "FALSIFIED")

    def test_domain_guards(self) -> None:
        bad_obs = dict(mod.TARGETS["cand_f"]["replicated_gaia_mono"])
        bad_obs["dist_ly"] = math.nan
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(cand_f_obs=bad_obs)
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(jwst_go8301_confirmed=1)  # type: ignore[arg-type]

    def test_routed_artifact_and_svg_parity(self) -> None:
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
