#!/usr/bin/env python3
"""Unit tests for PVFGate (Probable, Verifiable, Falsifiable) and Conditional Cadence."""

import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from pvf_gate import (  # noqa: E402
    MAX_PVF_CHARS,
    PVFRegistryGate,
    PVFSchemaError,
    PVFSprawlError,
    PVFStatement,
    evaluate_cadence_world,
)


class TestPVFGate(unittest.TestCase):
    def test_pvf_admission_and_fail_closed_execution(self):
        gate = PVFRegistryGate({
            "check_pass": lambda: True,
            "check_fail": lambda: False,
            "check_str": lambda: "FAIL",  # non-bool trap
            "check_boom": lambda: (_ for _ in ()).throw(RuntimeError("crash")),
        })
        s_ok = PVFStatement(
            statement_id="PVF-T1",
            claim="TTL-16 beats Hard CDCL on alpha=4.26 3-SAT at beta=0.20.",
            verify_spec="Run Glucose4 60-instance sweep.",
            verify_id="check_pass",
            kill_condition="TTL-16 solve_rate <= Hard CDCL solve_rate.",
        )
        self.assertLessEqual(s_ok.char_count, MAX_PVF_CHARS)
        self.assertEqual(gate.evaluate(s_ok)["route"], "SURVIVED_WITH_RECEIPT")

        s_fail = PVFStatement("PVF-T2", "Claim.", "Spec.", "check_fail", "Kill.")
        self.assertEqual(gate.evaluate(s_fail)["route"], "BRINE_STRIKE")

        s_unbound = PVFStatement("PVF-T3", "Prose claim.", "Visual vibes.", "missing_id", "None.")
        self.assertFalse(gate.evaluate(s_unbound)["admitted"])

        s_nonbool = PVFStatement("PVF-T4", "Claim.", "Spec.", "check_str", "Kill.")
        self.assertEqual(gate.evaluate(s_nonbool)["route"], "BRINE_STRIKE")

        s_boom = PVFStatement("PVF-T5", "Claim.", "Spec.", "check_boom", "Kill.")
        self.assertEqual(gate.evaluate(s_boom)["route"], "BRINE_STRIKE")

    def test_sprawl_and_control_chars_rejected(self):
        with self.assertRaises(PVFSprawlError):
            PVFStatement("ID", "x" * 500, "Spec", "vid", "Kill")
        with self.assertRaises(PVFSchemaError):
            PVFStatement("ID", "bad\u2028line", "Spec", "vid", "Kill")

    def test_conditional_cadence_non_universality_witness(self):
        cadences = [1, 2, 4, 8, 16, 64, None]
        best = {}
        for w in ("A_stationary_class0", "B_underspecified_stall", "C_nonstationary_drift"):
            scores = {r: evaluate_cadence_world(w, r)["solves"] for r in cadences}
            best[w] = max(scores, key=lambda k: scores[k])
        # All 3 worlds require DIFFERENT optimal cadences!
        self.assertEqual(best["A_stationary_class0"], None)   # pure machine (r = inf)
        self.assertEqual(best["B_underspecified_stall"], 1)   # frequent human seam (r = 1)
        self.assertEqual(best["C_nonstationary_drift"], 8)    # periodic drift refresh (r = 8)
        self.assertEqual(len(set(best.values())), 3)


if __name__ == "__main__":
    unittest.main()
