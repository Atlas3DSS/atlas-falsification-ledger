#!/usr/bin/env python3
"""Unit tests for hc_policy_checkstrip.py."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from hc_policy_checkstrip import (  # noqa: E402
    capital_solvency_corridor_check,
    fdaaa801_reporting_compliance,
    mlr_vertical_transfer_sensitivity,
    prior_auth_attrition_tax,
)


class TestMLRVerticalTransferSensitivity(unittest.TestCase):
    """Tests for ACA MLR vertical-integration transfer pricing sensitivity."""

    def test_zero_markup_preserves_reported_mlr(self) -> None:
        res = mlr_vertical_transfer_sensitivity(
            premium=1000.0,
            external_claims=500.0,
            internal_transfer_claims=300.0,
            transfer_markup_pct=0.0,
            statutory_floor=0.80,
        )
        self.assertAlmostEqual(res["reported_mlr"], 0.80, places=8)
        self.assertAlmostEqual(res["consolidated_mlr"], 0.80, places=8)
        self.assertAlmostEqual(res["mlr_inflation_gap"], 0.0, places=8)
        self.assertAlmostEqual(res["implied_retained_margin_above_cap"], 0.0, places=8)
        self.assertFalse(res["masks_statutory_shortfall"])

    def test_exact_80pct_floor_with_25pct_markup(self) -> None:
        # 300 billed at 25% markup -> 240 true cost, 60 affiliated margin (6% of 1000)
        res = mlr_vertical_transfer_sensitivity(
            premium=1000.0,
            external_claims=500.0,
            internal_transfer_claims=300.0,
            transfer_markup_pct=25.0,
            statutory_floor=0.80,
        )
        self.assertAlmostEqual(res["true_internal_cost"], 240.0, places=8)
        self.assertAlmostEqual(res["affiliated_margin_dollars"], 60.0, places=8)
        self.assertAlmostEqual(res["reported_mlr"], 0.80, places=8)
        self.assertAlmostEqual(res["consolidated_mlr"], 0.74, places=8)
        self.assertAlmostEqual(res["mlr_inflation_gap"], 0.06, places=8)
        self.assertAlmostEqual(res["reported_rebate_rate"], 0.0, places=8)
        self.assertAlmostEqual(res["consolidated_rebate_rate"], 0.06, places=8)
        self.assertAlmostEqual(res["rebate_avoidance_rate"], 0.06, places=8)
        self.assertAlmostEqual(res["retained_consolidated_margin_rate"], 0.26, places=8)
        self.assertAlmostEqual(res["implied_retained_margin_above_cap"], 0.06, places=8)
        self.assertAlmostEqual(
            res["implied_retained_margin_above_cap_dollars"], 60.0, places=8
        )
        self.assertTrue(res["masks_statutory_shortfall"])

    def test_large_group_85pct_floor_above_floor_slack(self) -> None:
        # Reported MLR = 0.88 (3 pts above 0.85 floor); 50% markup on 300 -> 200 true cost
        # Consolidated MLR = (580 + 200) / 1000 = 0.78 -> 7 pts below 0.85 floor
        res = mlr_vertical_transfer_sensitivity(
            premium=1000.0,
            external_claims=580.0,
            internal_transfer_claims=300.0,
            transfer_markup_pct=50.0,
            statutory_floor=0.85,
        )
        self.assertAlmostEqual(res["reported_mlr"], 0.88, places=8)
        self.assertAlmostEqual(res["consolidated_mlr"], 0.78, places=8)
        self.assertAlmostEqual(res["statutory_non_claims_cap"], 0.15, places=8)
        self.assertAlmostEqual(res["retained_consolidated_margin_rate"], 0.22, places=8)
        self.assertAlmostEqual(res["implied_retained_margin_above_cap"], 0.07, places=8)
        self.assertTrue(res["masks_statutory_shortfall"])

    def test_both_reported_and_consolidated_above_floor(self) -> None:
        # Markup exists, but consolidated MLR still exceeds 0.80 -> zero margin above 20% cap
        res = mlr_vertical_transfer_sensitivity(
            premium=1000.0,
            external_claims=750.0,
            internal_transfer_claims=120.0,
            transfer_markup_pct=20.0,
            statutory_floor=0.80,
        )
        self.assertAlmostEqual(res["reported_mlr"], 0.87, places=8)
        self.assertAlmostEqual(res["consolidated_mlr"], 0.85, places=8)
        self.assertAlmostEqual(res["implied_retained_margin_above_cap"], 0.0, places=8)
        self.assertAlmostEqual(res["rebate_avoidance_rate"], 0.0, places=8)
        self.assertFalse(res["masks_statutory_shortfall"])

    def test_reported_already_below_floor_still_avoids_rebate(self) -> None:
        res = mlr_vertical_transfer_sensitivity(
            premium=1000.0,
            external_claims=480.0,
            internal_transfer_claims=300.0,
            transfer_markup_pct=25.0,
            statutory_floor=0.80,
        )
        self.assertAlmostEqual(res["reported_mlr"], 0.78, places=8)
        self.assertAlmostEqual(res["reported_rebate_rate"], 0.02, places=8)
        self.assertAlmostEqual(res["consolidated_mlr"], 0.72, places=8)
        self.assertAlmostEqual(res["rebate_avoidance_rate"], 0.06, places=8)
        self.assertAlmostEqual(res["implied_retained_margin_above_cap"], 0.06, places=8)
        self.assertFalse(res["masks_statutory_shortfall"])

    def test_monotonicity_in_markup_and_invalid_inputs(self) -> None:
        r1 = mlr_vertical_transfer_sensitivity(1000.0, 500.0, 300.0, 10.0)
        r2 = mlr_vertical_transfer_sensitivity(1000.0, 500.0, 300.0, 40.0)
        self.assertGreater(r1["consolidated_mlr"], r2["consolidated_mlr"])
        self.assertLess(
            r1["implied_retained_margin_above_cap"],
            r2["implied_retained_margin_above_cap"],
        )

        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(0.0, 500.0, 300.0, 10.0)
        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(1000.0, -1.0, 300.0, 10.0)
        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(1000.0, 500.0, -1.0, 10.0)
        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(1000.0, 500.0, 300.0, -5.0)
        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(1000.0, 500.0, 300.0, 10.0, statutory_floor=1.0)
        with self.assertRaises(ValueError):
            mlr_vertical_transfer_sensitivity(1000.0, 500.0, 300.0, math.nan)


class TestPriorAuthAttritionTax(unittest.TestCase):
    """Tests for prior authorization abandonment rate and Mirror-Twin corridor."""

    def test_homogeneous_and_mirror_twin_corridor(self) -> None:
        res = prior_auth_attrition_tax(
            denial_rate=0.10,
            appeal_rate=0.10,
            overturn_rate=0.80,
        )
        # Homogeneous: 0.10 * 0.90 * 0.80 = 0.072
        self.assertAlmostEqual(res["homogeneous_wrongful_abandonment_rate"], 0.072, places=8)
        self.assertAlmostEqual(res["selection_corridor"]["1.00x"], 0.072, places=8)
        self.assertAlmostEqual(res["selection_corridor"]["0.75x"], 0.054, places=8)
        self.assertAlmostEqual(res["selection_corridor"]["0.50x"], 0.036, places=8)
        self.assertAlmostEqual(res["selection_corridor"]["0.25x"], 0.018, places=8)
        self.assertAlmostEqual(res["selection_corridor_low_025x"], 0.018, places=8)
        self.assertAlmostEqual(res["selection_corridor_high_100x"], 0.072, places=8)
        self.assertAlmostEqual(res["favorable_appeal_rate"], 0.008, places=8)
        self.assertAlmostEqual(res["per_100_denials_favorable_appeals"], 8.0, places=8)
        self.assertAlmostEqual(res["per_100_denials_unappealed"], 90.0, places=8)

    def test_boundary_rates_zero_and_one(self) -> None:
        # 100% appealed -> zero unappealed abandonment across entire corridor
        full_appeal = prior_auth_attrition_tax(0.15, 1.0, 0.80)
        self.assertEqual(full_appeal["homogeneous_wrongful_abandonment_rate"], 0.0)
        for v in full_appeal["selection_corridor"].values():
            self.assertEqual(v, 0.0)

        # 0% appealed -> full denial * overturn at 1.00x, quarter at 0.25x
        no_appeal = prior_auth_attrition_tax(0.20, 0.0, 0.50)
        self.assertAlmostEqual(no_appeal["homogeneous_wrongful_abandonment_rate"], 0.10, places=8)
        self.assertAlmostEqual(no_appeal["selection_corridor"]["0.25x"], 0.025, places=8)

        # 0% denials -> all zeros
        no_denial = prior_auth_attrition_tax(0.0, 0.10, 0.80)
        self.assertEqual(no_denial["homogeneous_wrongful_abandonment_rate"], 0.0)

    def test_corridor_ordering_and_validation(self) -> None:
        res = prior_auth_attrition_tax(0.12, 0.115, 0.807)
        c = res["selection_corridor"]
        self.assertLess(c["0.25x"], c["0.50x"])
        self.assertLess(c["0.50x"], c["0.75x"])
        self.assertLess(c["0.75x"], c["1.00x"])
        self.assertAlmostEqual(c["0.25x"] * 4.0, c["1.00x"], places=7)

        for bad in (-0.01, 1.01, math.inf):
            with self.assertRaises(ValueError):
                prior_auth_attrition_tax(bad, 0.1, 0.8)
            with self.assertRaises(ValueError):
                prior_auth_attrition_tax(0.1, bad, 0.8)
            with self.assertRaises(ValueError):
                prior_auth_attrition_tax(0.1, 0.1, bad)


class TestFDAAA801ReportingCompliance(unittest.TestCase):
    """Tests for FDAAA 801 statutory reporting window classifier."""

    def test_all_four_statutory_classifications_and_exact_day_365(self) -> None:
        r_comp_0 = fdaaa801_reporting_compliance(0, True)
        self.assertEqual(r_comp_0["status"], "COMPLIANT")
        self.assertEqual(r_comp_0["days_overdue"], 0.0)
        self.assertEqual(r_comp_0["days_remaining"], 365.0)

        r_comp_365 = fdaaa801_reporting_compliance(365, True)
        self.assertEqual(r_comp_365["status"], "COMPLIANT")
        self.assertTrue(r_comp_365["within_statutory_deadline"])
        self.assertEqual(r_comp_365["days_overdue"], 0.0)
        self.assertEqual(r_comp_365["days_remaining"], 0.0)

        r_late_366 = fdaaa801_reporting_compliance(366, True)
        self.assertEqual(r_late_366["status"], "LATE_REPORTED")
        self.assertFalse(r_late_366["within_statutory_deadline"])
        self.assertEqual(r_late_366["days_overdue"], 1.0)
        self.assertEqual(r_late_366["days_remaining"], 0.0)

        r_win_365 = fdaaa801_reporting_compliance(365, False)
        self.assertEqual(r_win_365["status"], "WITHIN_WINDOW")
        self.assertTrue(r_win_365["within_statutory_deadline"])
        self.assertEqual(r_win_365["days_overdue"], 0.0)
        self.assertEqual(r_win_365["days_remaining"], 0.0)

        r_over_366 = fdaaa801_reporting_compliance(366, False)
        self.assertEqual(r_over_366["status"], "OVERDUE_UNREPORTED")
        self.assertFalse(r_over_366["within_statutory_deadline"])
        self.assertEqual(r_over_366["days_overdue"], 1.0)
        self.assertEqual(r_over_366["days_remaining"], 0.0)

    def test_custom_deadline_and_validation(self) -> None:
        res = fdaaa801_reporting_compliance(180, False, statutory_deadline_days=180)
        self.assertEqual(res["status"], "WITHIN_WINDOW")

        with self.assertRaises(ValueError):
            fdaaa801_reporting_compliance(-1, True)
        with self.assertRaises(ValueError):
            fdaaa801_reporting_compliance(100, True, statutory_deadline_days=0)
        with self.assertRaises(TypeError):
            fdaaa801_reporting_compliance(100, "yes")  # type: ignore[arg-type]


class TestCapitalSolvencyCorridorCheck(unittest.TestCase):
    """Tests for non-expropriative capital solvency corridor classification."""

    def test_exact_boundary_precision_avoids_ieee754_drift(self) -> None:
        # 1.0 - (0.80 + 0.14) in float is 0.06000000000000005; Decimal keeps exact 0.06
        at_upper = capital_solvency_corridor_check(0.80, 0.14)
        self.assertEqual(at_upper["status"], "EFFECTIVE_CAPITAL_CORRIDOR")
        self.assertEqual(at_upper["implied_underwriting_margin"], 0.06)
        self.assertEqual(at_upper["distance_outside_corridor"], 0.0)

        # 1.0 - (0.85 + 0.13) = 0.02 exact lower boundary
        at_lower = capital_solvency_corridor_check(0.85, 0.13)
        self.assertEqual(at_lower["status"], "EFFECTIVE_CAPITAL_CORRIDOR")
        self.assertEqual(at_lower["implied_underwriting_margin"], 0.02)
        self.assertEqual(at_lower["distance_outside_corridor"], 0.0)

    def test_all_three_capital_zones(self) -> None:
        exprop = capital_solvency_corridor_check(0.88, 0.13)
        self.assertEqual(exprop["status"], "SOLVENCY_RISK_EXPROPRIATIVE")
        self.assertAlmostEqual(exprop["implied_underwriting_margin"], -0.01, places=8)
        self.assertAlmostEqual(exprop["distance_outside_corridor"], -0.03, places=8)

        just_below = capital_solvency_corridor_check(0.85, 0.131)
        self.assertEqual(just_below["status"], "SOLVENCY_RISK_EXPROPRIATIVE")
        self.assertAlmostEqual(just_below["distance_outside_corridor"], -0.001, places=8)

        corridor = capital_solvency_corridor_check(0.84, 0.12)
        self.assertEqual(corridor["status"], "EFFECTIVE_CAPITAL_CORRIDOR")
        self.assertAlmostEqual(corridor["implied_underwriting_margin"], 0.04, places=8)

        excess = capital_solvency_corridor_check(0.75, 0.15)
        self.assertEqual(excess["status"], "EXCESS_EXTRACTION_REVIEW")
        self.assertAlmostEqual(excess["implied_underwriting_margin"], 0.10, places=8)
        self.assertAlmostEqual(excess["distance_outside_corridor"], 0.04, places=8)

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            capital_solvency_corridor_check(-0.1, 0.1)
        with self.assertRaises(ValueError):
            capital_solvency_corridor_check(0.8, -0.05)
        with self.assertRaises(ValueError):
            capital_solvency_corridor_check(0.8, 0.1, 0.08, 0.05)
        with self.assertRaises(ValueError):
            capital_solvency_corridor_check(0.8, 0.1, 0.02, 1.0)


class TestCLISubprocess(unittest.TestCase):
    """End-to-end tests of the deterministic JSON CLI interface."""

    SCRIPT = str(MODULE_DIR / "hc_policy_checkstrip.py")

    def _run_cli(self, *args: str) -> dict:
        proc = subprocess.run(
            [sys.executable, "-B", self.SCRIPT, *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(proc.stdout)

    def test_cli_all_subcommands(self) -> None:
        r_mlr = self._run_cli(
            "mlr",
            "--premium", "1000",
            "--external-claims", "500",
            "--internal-transfer-claims", "300",
            "--transfer-markup-pct", "25",
            "--statutory-floor", "0.80",
        )
        self.assertAlmostEqual(r_mlr["consolidated_mlr"], 0.74, places=8)

        r_pa = self._run_cli(
            "prior-auth",
            "--denial-rate", "0.10",
            "--appeal-rate", "0.10",
            "--overturn-rate", "0.80",
        )
        self.assertAlmostEqual(r_pa["selection_corridor"]["0.25x"], 0.018, places=8)

        r_fd = self._run_cli("fdaaa801", "--days", "400", "--unposted")
        self.assertEqual(r_fd["status"], "OVERDUE_UNREPORTED")

        r_sol = self._run_cli("solvency", "--loss-ratio", "0.84", "--admin-ratio", "0.12")
        self.assertEqual(r_sol["status"], "EFFECTIVE_CAPITAL_CORRIDOR")


if __name__ == "__main__":
    unittest.main()
