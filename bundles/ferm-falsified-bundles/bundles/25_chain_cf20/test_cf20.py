"""Zero-dependency unit tests for Bundle 25 (CF20)."""

from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf20_verify as mod
else:
    import cf20_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF20Post1UnnamedGalaxy(unittest.TestCase):
    def test_unnamed_c2_fails_gate0_identifiability(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["c2_identifier_fields_present"], 0)
        self.assertFalse(m["c2_archivally_resolvable"])
        self.assertEqual(m["named_post1_targets_count"], 3)
        self.assertEqual(m["named_post1_targets_min_fields"], 4)
        # Verify exact verbatim AllWISE designations matching Post 1 raw_results.json
        desigs = [o["ra_dec_or_catalog_id"] for o in mod.POST1_OBJECT_IDENTIFIERS[:3]]
        self.assertEqual(
            desigs,
            [
                "AllWISE J051346.50-251111.4",
                "AllWISE J093954.31+070027.9",
                "AllWISE J021423.69-501137.6",
            ],
        )

    def test_counterfactual_named_object_survives_gate0(self) -> None:
        named = {
            "label": "Disclosed BG Galaxy",
            "gaia_source_id": "1234567890123456789",
            "ra_dec_or_catalog_id": None,
            "cohort_or_program_label": "Candidate D",
            "numeric_sed_params_given": True,
        }
        rec = mod.evaluate_counterfactual(c2_object=named)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")
        self.assertTrue(rec["metrics"]["c2_archivally_resolvable"])

    def test_cohort_label_without_sky_id_remains_unresolvable(self) -> None:
        vague = {
            "label": "Vague BG Galaxy",
            "gaia_source_id": "   ",
            "ra_dec_or_catalog_id": "",
            "cohort_or_program_label": "some galaxy",
            "numeric_sed_params_given": False,
        }
        rec = mod.evaluate_counterfactual(c2_object=vague)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["metrics"]["c2_identifier_fields_present"], 1)

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.identifier_completeness_score("not-a-dict")  # type: ignore[arg-type]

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
