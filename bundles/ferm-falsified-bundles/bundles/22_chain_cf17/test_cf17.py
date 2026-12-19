"""Zero-dependency unit tests for Bundle 22 (CF17)."""

from __future__ import annotations

import json
import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from . import cf17_verify as mod
else:
    import cf17_verify as mod

BUNDLE_DIR = Path(__file__).resolve().parent


class TestCF17CrossPostSoleSurvivor(unittest.TestCase):
    def test_full_sky_scan_and_post1_target_falsify_post3_sole_survivor(self) -> None:
        rec = mod.evaluate_counterfactual()
        self.assertEqual(rec["counterfactual_pairs_tested"], 1)
        self.assertEqual(rec["verdict"], "FALSIFIED")
        self.assertEqual(rec["bucket"], "context_failed_1x")
        self.assertEqual(rec["stamp"], "[x] 1x")
        self.assertIs(rec["certifies_zero_unknowns"], False)
        m = rec["metrics"]
        self.assertEqual(m["clean_b20_survivors"], 26)
        self.assertEqual(m["clean_b30_survivors"], 12)
        self.assertEqual(m["clean_b30_not_in_gaia_varcat"], 10)
        self.assertEqual(m["clean_b30_monotonic_blue"], 7)
        self.assertEqual(m["clean_b30_strict_aaaa"], 4)
        self.assertEqual(m["clean_b60_monotonic_notvar_survivors"], 2)
        self.assertTrue(m["post1_target_4936999799344230400_refutes_post3"])

    def test_strict_aaaa_filter_enforces_all_three_stated_criteria_plus_volume(self) -> None:
        base = [dict(s) for s in mod.CLEAN_B30_SURVIVORS]
        self.assertEqual(len(mod.count_survivors(base, min_abs_b_deg=30.0, require_strict_aaaa=True)), 4)
        # Failing RUWE <= 1.1 on an AAAA star must remove it from strict survivors
        p_ruwe = [dict(s) for s in base]
        p_ruwe[0]["ruwe"] = 1.15
        self.assertEqual(len(mod.count_survivors(p_ruwe, min_abs_b_deg=30.0, require_strict_aaaa=True)), 3)
        # Failing W1 - W4 >= 3.0 on an AAAA star must remove it from strict survivors
        p_col = [dict(s) for s in base]
        p_col[0]["w1_w4"] = 2.90
        self.assertEqual(len(mod.count_survivors(p_col, min_abs_b_deg=30.0, require_strict_aaaa=True)), 3)
        # Failing dist_ly <= 435.0 or v_g > 3.0 must exclude the star
        p_dist = [dict(s) for s in base]
        p_dist[0]["dist_ly"] = 450.0
        self.assertEqual(len(mod.count_survivors(p_dist, min_abs_b_deg=30.0, require_strict_aaaa=True)), 3)
        p_vg = [dict(s) for s in base]
        p_vg[0]["v_g"] = 2.5
        self.assertEqual(len(mod.count_survivors(p_vg, min_abs_b_deg=30.0, require_strict_aaaa=True)), 3)

    def test_counterfactual_single_unique_star_no_prior_art_survives(self) -> None:
        only_one = [s for s in mod.CLEAN_B30_SURVIVORS if s["source_id"] == "1227155036451758208"]
        rec = mod.evaluate_counterfactual(stars=only_one, prior_art_count=0)
        self.assertEqual(rec["verdict"], "SURVIVED")
        self.assertEqual(rec["bucket"], "survived")

    def test_domain_guards(self) -> None:
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(stars=[])
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(prior_art_count=-1)
        with self.assertRaises(ValueError):
            mod.evaluate_counterfactual(prior_art_count=True)
        with self.assertRaises(ValueError):
            mod.count_survivors(min_abs_b_deg=95.0)
        with self.assertRaises(ValueError):
            mod.count_survivors(max_dist_ly=math.nan)
        with self.assertRaises(ValueError):
            mod.count_survivors(min_v_g_pct=True)

        # Row-level fail-closed NaN / Inf / bool guards across every numeric field
        for field in ("dist_ly", "v_g", "b_deg", "v_bp", "v_rp", "ruwe", "w1_w4"):
            for bad_val in (math.nan, math.inf, -math.inf, True, False):
                corrupted = [dict(mod.CLEAN_B30_SURVIVORS[0])]
                corrupted[0][field] = bad_val
                with self.assertRaises(ValueError, msg=f"{field}={bad_val!r} must raise"):
                    mod.count_survivors(corrupted, require_monotonic_blue=True, require_strict_aaaa=True)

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
