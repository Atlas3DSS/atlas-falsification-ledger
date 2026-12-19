"""Zero-dependency unit tests for Bundle 23 (CF18)."""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf18_verify as mod
else:
    import cf18_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF18PriorLiterature1227(unittest.TestCase):
    def test_prior_catalogs_and_elg4_falsify_h0(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["peer_reviewed_survey_catalog_count"], 3)
        self.assertEqual(m["public_prior_release_count"], 1)
        self.assertAlmostEqual(m["elg4_prior_lead_hours"], 58.56, places=2)
        self.assertEqual(m["simbad_entries"], 0)
        self.assertEqual(m["dedicated_single_object_papers"], 0)

    def test_counterfactual_zero_prior_records_survives(self) -> None:
        rec = mod.evaluate_counterfactual(records=[])
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_post_dated_record_does_not_falsify(self) -> None:
        future = [
            {
                "id": "after_post3",
                "kind": "peer_reviewed_survey_catalog",
                "date_utc": "2026-12-15T00:00:00Z",
                "ref_post_utc": mod.POST3_UTC,
            }
        ]
        self.assertEqual(mod.evaluate_counterfactual(records=future)["verdict"], "SURVIVED")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.parse_utc("2026-12-12 00:00:00")
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(records="invalid")  # type: ignore[arg-type]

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
