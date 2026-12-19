#!/usr/bin/env python3
"""Unit tests for Guided Falsicluster Sieve & Zero-Assumption Knee-Finder."""
from __future__ import annotations

import random
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from falsicluster_sieve import (  # noqa: E402
    H_FLOOR_BITS,
    P_FLOOR_HIGH,
    P_FLOOR_LOW,
    CandidateFork,
    admit_cluster_forks,
    benjamini_hochberg_fdr,
    binary_entropy,
    canonical_predicate_fingerprint,
    evaluate_entropy_circuit_breaker,
    run_synthetic_calibration_sim,
    sequential_evalue_guard,
    validate_birth_gate_1,
)


class TestFalsiclusterSieve(unittest.TestCase):
    def test_exact_quarter_bit_entropy_roots(self) -> None:
        self.assertAlmostEqual(binary_entropy(P_FLOOR_LOW), H_FLOOR_BITS, places=6)
        self.assertAlmostEqual(binary_entropy(P_FLOOR_HIGH), H_FLOOR_BITS, places=6)
        self.assertAlmostEqual(binary_entropy(0.5), 1.0, places=9)
        self.assertEqual(binary_entropy(0.0), 0.0)
        self.assertEqual(binary_entropy(1.0), 0.0)

    def test_birth_gate_1_rejects_prose_only_and_accepts_class0(self) -> None:
        prose_only = CandidateFork(
            fork_id="f_prose",
            claim_id="C1",
            joint="causal_confounder",
            polarity=-1,
            exec_kind="prose_essay",
            target_dataset="cms_mlr",
            observable_var="mlr_ratio",
            exec_spec="argue that insurers hide costs",
            kill_criterion="sounds plausible",
        )
        ok, reason = validate_birth_gate_1(prose_only)
        self.assertFalse(ok)
        self.assertIn("NON_EXECUTABLE_KIND", reason)

        valid = CandidateFork(
            fork_id="f_sql",
            claim_id="C1",
            joint="conservation_incidence",
            polarity=-1,
            exec_kind="sql",
            target_dataset="cms_mlr_2024",
            observable_var="admin_cost_ratio",
            exec_spec="SELECT AVG(admin/premium) FROM mlr WHERE state='OR'",
            kill_criterion="ratio <= 0.15",
            p_prior=0.35,
            severity=0.8,
        )
        ok2, reason2 = validate_birth_gate_1(valid)
        self.assertTrue(ok2, reason2)

    def test_birth_gate_2_collapses_reworded_duplicate_predicates(self) -> None:
        a = CandidateFork(
            fork_id="f1",
            claim_id="C1",
            joint="measurement_proxy",
            polarity=-1,
            exec_kind="csv_predicate",
            target_dataset="CMS_MLR",
            observable_var="MLR_Pct",
            exec_spec="mlr_pct   <  0.80",
            kill_criterion="count > 0",
            p_prior=0.4,
            severity=0.6,
        )
        b = CandidateFork(
            fork_id="f2",
            claim_id="C1",
            joint="measurement_proxy",
            polarity=-1,
            exec_kind="csv_predicate",
            target_dataset="cms_mlr",
            observable_var="mlr_pct",
            exec_spec="MLR_PCT < 0.80",
            kill_criterion="COUNT > 0",
            p_prior=0.4,
            severity=0.6,
        )
        self.assertEqual(canonical_predicate_fingerprint(a), canonical_predicate_fingerprint(b))
        out = admit_cluster_forks([a, b], max_routine_budget=10)
        self.assertEqual(len(out["admitted_routine"]), 1)
        self.assertEqual(len(out["deduped_gate2"]), 1)

    def test_circuit_breaker_halts_dead_cluster_and_keeps_live_cluster(self) -> None:
        # Warmup: N < 32 should never prematurely halt even at 0 hits
        warm = evaluate_entropy_circuit_breaker(novel_hits=0, trials=10)
        self.assertTrue(warm.continue_splitting)

        # Dead / redundant cluster: 1/200 novel hits (p=0.005, Wilson upper H < 0.25)
        dead = evaluate_entropy_circuit_breaker(novel_hits=1, trials=200)
        self.assertFalse(dead.continue_splitting)
        self.assertLess(dead.h_upper_bits, H_FLOOR_BITS)

        # Live cluster: 30/100 novel hits (p=0.30, H ~ 0.88 bits)
        live = evaluate_entropy_circuit_breaker(novel_hits=30, trials=100)
        self.assertTrue(live.continue_splitting)
        self.assertGreater(live.h_hat_bits, 0.80)

    def test_catastrophic_tail_reserve_rescues_rare_high_severity_killer(self) -> None:
        cands = []
        # 10 routine candidates
        for i in range(10):
            cands.append(
                CandidateFork(
                    fork_id=f"r_{i}",
                    claim_id="C1",
                    joint="quantifier_scope",
                    polarity=-1,
                    exec_kind="python_expr",
                    target_dataset="ds",
                    observable_var=f"v_{i}",
                    exec_spec=f"x_{i} > 0",
                    kill_criterion=f"rate_{i} < 0.1",
                    p_prior=0.35,
                    severity=0.4,
                )
            )
        # 1 rare 1% catastrophic thesis-killer (H_b(0.01) = 0.081 < 0.25, severity=1.0)
        cands.append(
            CandidateFork(
                fork_id="black_swan_killer",
                claim_id="C1",
                joint="scale_phase_boundary",
                polarity=-1,
                exec_kind="sat_tuple",
                target_dataset="sat_sweep_1295",
                observable_var="beta_collapse",
                exec_spec="beta=0.18,rho=0.45",
                kill_criterion="hard_nogood_loss > 0.5",
                p_prior=0.01,
                severity=1.0,
            )
        )
        # 1 low-severity noise fork below 0.25 bits
        cands.append(
            CandidateFork(
                fork_id="trivial_dust",
                claim_id="C1",
                joint="quantifier_scope",
                polarity=-1,
                exec_kind="sat_tuple",
                target_dataset="sat_sweep_1295",
                observable_var="minor_var",
                exec_spec="x=1,y=2",
                kill_criterion="err > 0.01",
                p_prior=0.01,
                severity=0.05,
            )
        )
        out = admit_cluster_forks(cands, max_routine_budget=10, tail_reserve_frac=0.10)
        tail_ids = [x["fork_id"] for x in out["admitted_tail_reserve"]]
        self.assertEqual(tail_ids, ["black_swan_killer"])
        self.assertIn("trivial_dust", out["pruned_below_entropy_floor"])

    def test_bh_fdr_and_evalue_guard_control_false_discoveries(self) -> None:
        rng = random.Random(42)
        # 1000 pure-null uniform(0,1) p-values should yield ~0 BH rejections
        null_pvals = [(f"n_{i}", rng.random()) for i in range(1000)]
        res = benjamini_hochberg_fdr(null_pvals, alpha=0.05)
        self.assertEqual(res["rejected_count"], 0)

        # Add 5 genuine strong signals; BH recovers them cleanly
        mixed = null_pvals + [(f"sig_{i}", 1e-6) for i in range(5)]
        res2 = benjamini_hochberg_fdr(mixed, alpha=0.05)
        self.assertEqual(set(res2["rejected_ids"]), {f"sig_{i}" for i in range(5)})

        # Sequential e-values: strong evidence crosses 1/alpha=20; neutral stays below
        ev_null = sequential_evalue_guard([0.95] * 50, alpha=0.05)
        self.assertFalse(ev_null["crossed_null_reject"])
        ev_sig = sequential_evalue_guard([2.5] * 6, alpha=0.05)
        self.assertTrue(ev_sig["crossed_null_reject"])
        self.assertEqual(ev_sig["crossed_step"], 4)  # 2.5^4 = 39.06 >= 20

    def test_synthetic_knee_calibration_locks_before_redundancy_cliff(self) -> None:
        cal = run_synthetic_calibration_sim(seed=20261211)
        self.assertFalse(cal["certifies_zero_unknowns"])
        dials = cal["locked_preset_dials"]
        self.assertGreaterEqual(dials["expected_h_marg_bits"], H_FLOOR_BITS)
        # Depth 3 W=32 cliff must be rejected by the 0.25-bit circuit breaker
        cliff = [r for r in cal["ramp_evaluation"] if r["depth"] == 3 and r["width"] == 32][0]
        self.assertFalse(cliff["passes_floor"])
        self.assertLess(cliff["h_marg_bits"], H_FLOOR_BITS)
        # Locked knee must avoid the dead depth=3 W=32 cliff
        self.assertNotEqual((dials["width_W_star"], dials["depth_D_star"]), (32, 3))


if __name__ == "__main__":
    unittest.main()
