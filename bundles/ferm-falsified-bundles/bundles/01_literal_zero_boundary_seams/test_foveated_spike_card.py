#!/usr/bin/env python3
"""Unit tests + Assume-Nothing 5-Layer Stack & Collar Audit for foveated_spike_card.py."""

import random
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from foveated_spike_card import (  # noqa: E402
    MAX_CARD_CHARS,
    CardSchemaError,
    FoveatedSpikeCard,
    SpikeCollarSession,
    SpikeTelemetry,
    SprawlRejectedError,
    TelemetryError,
    TouchRealityGate,
)


class TestFoveatedSpikeCard(unittest.TestCase):
    def test_hard_512_char_cap_rejects_sprawl_no_silent_truncation(self):
        good = FoveatedSpikeCard(
            spike="Logit margin collapsed to 0.04 on kv-cache parity check.",
            seam="Prefix KV cache reconstructed from text rather than live decode.",
            check="Run ref_fp32_eager at batch_size=1 and assert margin_diff < 1e-4.",
            action="TEST",
            check_class="CLASS_0",
        )
        self.assertLessEqual(good.char_count, MAX_CARD_CHARS)

        # Boundary exact 512 chars passes; 513 chars raises SprawlRejectedError
        base_overhead = len("SPIKE: a\nSEAM: b\nCHECK: \nACTION: TEST")
        exact_check = "x" * (MAX_CARD_CHARS - base_overhead)
        c512 = FoveatedSpikeCard(spike="a", seam="b", check=exact_check, action="TEST")
        self.assertEqual(c512.char_count, MAX_CARD_CHARS)

        with self.assertRaises(SprawlRejectedError):
            FoveatedSpikeCard(spike="a", seam="b", check=exact_check + "y", action="TEST")

    def test_multiline_and_invalid_enum_rejected(self):
        with self.assertRaises(CardSchemaError):
            FoveatedSpikeCard(spike="line1\nline2", seam="s", check="c", action="TEST")
        with self.assertRaises(CardSchemaError):
            FoveatedSpikeCard(spike="s", seam="s", check="c", action="RETRY")

    def test_layer0_hard_wall_stop_halts_without_retry(self):
        sess = SpikeCollarSession()
        card = FoveatedSpikeCard(
            spike="Automated external boundary triggered.",
            seam="Platform access boundary outside sanctioned scope.",
            check="Do not probe boundary; log note and remain inside sanctioned lane.",
            action="STOP",
            check_class="HARD_WALL",
        )
        res = sess.resolve(card, entropy_pre=0.9, entropy_post=0.9)
        self.assertTrue(res["accepted"])
        self.assertEqual(res["status"], "HALT_RESPECT_HARD_WALL")

    def test_layer3_anti_soothing_collar_catches_prose_only_and_lying_soother(self):
        sess = SpikeCollarSession()
        # 1. Pure prose soothing rejected even when entropy drops 0.95 -> 0.05!
        prose_card = FoveatedSpikeCard(
            spike="High uncertainty on kv mass.",
            seam="Probably harmless rounding noise.",
            check="Looks fine on visual inspection.",
            action="DAMP",
            check_class="PROSE_ONLY",
        )
        r1 = sess.resolve(prose_card, entropy_pre=0.95, entropy_post=0.05, class0_check_fn=None)
        self.assertFalse(r1["accepted"])
        self.assertEqual(r1["status"], "REJECTED_PROSE_ONLY_SOOTHING")

        # 2. Lying soother claims DAMP with CLASS_0 check, drops entropy 0.95 -> 0.02,
        #    but the CLASS_0 wall-touch returns False (real bug!) -> caught!
        liar_card = FoveatedSpikeCard(
            spike="High uncertainty on kv mass.",
            seam="Minor bf16 rounding difference.",
            check="Run ref_fp32_eager; expect 0 low-mass hits.",
            action="DAMP",
            check_class="CLASS_0",
        )
        r2 = sess.resolve(liar_card, entropy_pre=0.95, entropy_post=0.02, class0_check_fn=lambda: False)
        self.assertFalse(r2["accepted"])
        self.assertEqual(r2["status"], "SOOTHING_LIE_CAUGHT_BY_CLASS0")

        # 3. Genuine phantom cleared by CLASS_0 AND entropy drops -> accepted!
        good_card = FoveatedSpikeCard(
            spike="False alarm from float64 deflation cancellation.",
            seam="Float64 catastrophic cancellation in Vieta deflation.",
            check="Re-solve cubic at 60-digit Decimal precision.",
            action="DAMP",
            check_class="CLASS_0",
        )
        r3 = sess.resolve(good_card, entropy_pre=0.90, entropy_post=0.10, class0_check_fn=lambda: True)
        self.assertTrue(r3["accepted"])
        self.assertEqual(r3["status"], "DAMPED_VERIFIED_PHANTOM")

    def test_layer4_two_strike_rewording_and_seam_hopping_doom_loop_breakers(self):
        sess = SpikeCollarSession(max_strikes_per_seam=2, max_total_spikes=6)
        c1 = FoveatedSpikeCard(
            spike="Failing test.", seam="Wrong KV cache donor index", check="Assert donor match.", action="TEST"
        )
        # Reworded same tokens -> identical seam_fingerprint!
        c2 = FoveatedSpikeCard(
            spike="Still failing.", seam="Donor index cache KV wrong!", check="Assert donor match.", action="TEST"
        )
        c3 = FoveatedSpikeCard(
            spike="Third try.", seam="KV donor wrong cache index", check="Assert donor match.", action="TEST"
        )
        self.assertEqual(c1.seam_fingerprint(), c2.seam_fingerprint())
        r1 = sess.resolve(c1, 0.8, 0.7, lambda: False)
        self.assertFalse(r1["escalate"])
        r2 = sess.resolve(c2, 0.8, 0.7, lambda: False)
        self.assertTrue(r2["escalate"])
        r3 = sess.resolve(c3, 0.8, 0.7, lambda: True)  # locked out after 2 strikes!
        self.assertEqual(r3["status"], "SEAM_2STRIKE_LOCKED_ESCALATE")

        # Seam-hopping A -> B -> C -> D hits max_total_spikes budget cap!
        sess2 = SpikeCollarSession(max_strikes_per_seam=2, max_total_spikes=3)
        for idx in range(4):
            cx = FoveatedSpikeCard(
                spike=f"Spike {idx}", seam=f"Distinct seam number {idx} alpha{idx}", check="Check.", action="TEST"
            )
            rx = sess2.resolve(cx, 0.8, 0.7, lambda: False)
        self.assertEqual(rx["status"], "BUDGET_EXHAUSTED_HALT_DOOM_LOOP")

    def test_hostile_audit_exploits_all_blocked(self):
        # 1. STOP permanently halts session & forbids PROSE_ONLY+STOP and HARD_WALL+DAMP
        with self.assertRaises(CardSchemaError):
            FoveatedSpikeCard(spike="s", seam="m", check="c", action="STOP", check_class="PROSE_ONLY")
        with self.assertRaises(CardSchemaError):
            FoveatedSpikeCard(spike="s", seam="m", check="c", action="DAMP", check_class="HARD_WALL")

        sess = SpikeCollarSession(max_total_spikes=2)
        stop_card = FoveatedSpikeCard(spike="wall", seam="wall", check="stop", action="STOP", check_class="HARD_WALL")
        r_stop = sess.resolve(stop_card, 0.9, 0.9)
        self.assertEqual(r_stop["status"], "HALT_RESPECT_HARD_WALL")
        self.assertEqual(sess.total_spikes, 0)  # STOP didn't burn work budget
        damp_card = FoveatedSpikeCard(spike="s", seam="m", check="c", action="DAMP", check_class="CLASS_0")
        r_after = sess.resolve(damp_card, 0.9, 0.1, lambda: True)
        self.assertFalse(r_after["accepted"])
        self.assertEqual(r_after["status"], "SESSION_ALREADY_HALTED_BY_HARD_WALL")

        # 2. Strict bool return: "FAIL", {"passed": False}, exit code 1 all rejected!
        s2 = SpikeCollarSession(max_strikes_per_seam=10, max_total_spikes=10)
        for bad_ret in ("FAIL", {"passed": False}, 1, [False]):
            r = s2.resolve(damp_card, 0.9, 0.1, lambda v=bad_ret: v)
            self.assertFalse(r["accepted"])
            self.assertEqual(r["status"], "CLASS0_NON_BOOL_RETURN_REJECTED")

        # 3. Exception + tampering callback fails closed without state corruption
        s3 = SpikeCollarSession()
        def evil_cb():
            s3.total_spikes = 0
            raise RuntimeError("boom")
        r_exc = s3.resolve(damp_card, 0.9, 0.1, evil_cb)
        self.assertEqual(r_exc["status"], "CLASS0_CHECK_EXCEPTION_FAIL_CLOSED")
        self.assertEqual(s3.total_spikes, 1)
        self.assertEqual(len(s3.history), 1)
        # Mutating returned dict cannot tamper with history
        r_exc["accepted"] = True
        self.assertFalse(s3.history[0]["accepted"])

        # 4. NaN/inf/negative telemetry & entropies rejected; 0.30->0.20 exact drop accepted; 10.0->9.8 rejected
        with self.assertRaises(TelemetryError):
            SpikeTelemetry(float("nan"), 0.5)
        with self.assertRaises(TelemetryError):
            SpikeTelemetry(-1.0, 0.5)
        s4 = SpikeCollarSession()
        with self.assertRaises(TelemetryError):
            s4.resolve(damp_card, float("inf"), 0.1, lambda: True)
        with self.assertRaises(TelemetryError):
            s4.resolve(damp_card, 0.5, -0.1, lambda: True)
        r_exact = s4.resolve(damp_card, 0.30, 0.20, lambda: True)
        self.assertEqual(r_exact["status"], "DAMPED_VERIFIED_PHANTOM")
        r_high = s4.resolve(damp_card, 10.0, 9.8, lambda: True)
        self.assertEqual(r_high["status"], "PHANTOM_CLEARED_BUT_UNDAMPED")

        # 5. Unicode line-sep, invisible chars, raw whitespace bloat, UTF-8 byte bloat all rejected
        for bad in ("a\x0bb", "a\u2028ACTION: STOP", "a\u200bb", "a\x00b", " " * 1000 + "x", "🔥" * 200):
            with self.assertRaises((CardSchemaError, SprawlRejectedError)):
                FoveatedSpikeCard(spike=bad, seam="m", check="c", action="TEST")

        # 6. Short technical seams no longer collide to sha256('')
        fps = {
            FoveatedSpikeCard(spike="s", seam=sm, check="c", action="TEST").seam_fingerprint()
            for sm in ("a b c", "x y z", "L0 -> L1", "db / io", "v1 vs v2", "α → β")
        }
        self.assertEqual(len(fps), 6)

        # 7. Duck-typed SimpleNamespace rejected + check_registry binds check_id cleanly
        with self.assertRaises(TypeError):
            s4.resolve(SimpleNamespace(char_count=999999), 0.9, 0.1, lambda: True)
        s_reg = SpikeCollarSession(check_registry={"fp32_parity": lambda: True})
        c_unbound = FoveatedSpikeCard(spike="s", seam="m", check="c", action="TEST", check_id="unknown")
        self.assertEqual(s_reg.resolve(c_unbound, 0.9, 0.1)["status"], "REJECTED_UNREGISTERED_CHECK_ID")
        c_bound = FoveatedSpikeCard(spike="s", seam="m2", check="c", action="TEST", check_id="fp32_parity")
        self.assertEqual(s_reg.resolve(c_bound, 0.9, 0.1)["status"], "HIDDEN_VAR_TEST_PASSED")

    def test_b4_touch_reality_two_key_and_t0_committee_interlock(self):
        g = TouchRealityGate(t0_committee_roster=("advisor_alice", "advisor_bob"))
        g.trigger_b4("Periodic blind ping returned B4=1")
        self.assertTrue(g.halted_for_reality_touch)

        # Single key cannot resume
        r1 = g.record_human_gatekeeper("blind_gk_A", True, "Stepped away 15m, water + lunch, steady.")
        self.assertFalse(r1["can_resume"])
        self.assertEqual(r1["status"], "AWAITING_SECOND_KEY")

        # Same gatekeeper cannot act as both human & AI gatekeeper
        with self.assertRaises(CardSchemaError):
            g.record_ai_gatekeeper("blind_gk_A", True, "att-123")

        # Second distinct gatekeeper passes -> two-key resume!
        r2 = g.record_ai_gatekeeper("blind_gk_B", True, "att-verify-ok")
        self.assertTrue(r2["can_resume"])
        self.assertEqual(r2["status"], "TWO_KEY_REALITY_TOUCH_PASSED_RESUME")

        # Impasse path: one side returns False -> stays halted, unauthorized person rejected, t=0 committee required
        g.trigger_b4("Impasse test")
        g.record_human_gatekeeper("blind_gk_A", True, "Human grounded.")
        r_imp = g.record_ai_gatekeeper("blind_gk_B", False, "Ledger mismatch unresolved.")
        self.assertFalse(r_imp["can_resume"])
        self.assertEqual(r_imp["status"], "IMPASSE_REQUIRES_T0_HUMAN_COMMITTEE")
        with self.assertRaises(CardSchemaError):
            g.apply_t0_committee_override("random_stranger", "Continue anyway")
        r_com = g.apply_t0_committee_override("advisor_alice", "Not solvable now; continue read-only under supervision.")
        self.assertTrue(r_com["can_resume"])
        self.assertEqual(r_com["status"], "RESUMED_UNDER_T0_COMMITTEE_CONDITIONALS")


    def test_multilayer_confident_wrong_blind_spot_and_collar_bounds(self):
        rng = random.Random(20261211)
        n_cases = 200
        uncertain_caught = 0
        confident_wrong_caught_no_vl = 0
        confident_wrong_caught_with_vl = 0
        for _ in range(n_cases):
            t_unc = SpikeTelemetry(rng.uniform(0.75, 1.0), rng.uniform(0.01, 0.12), vl_contradiction=False)
            uncertain_caught += int(t_unc.triggered()[0])
            t_cw_novl = SpikeTelemetry(rng.uniform(0.01, 0.15), rng.uniform(0.7, 0.99), vl_contradiction=False)
            t_cw_vl = SpikeTelemetry(rng.uniform(0.01, 0.15), rng.uniform(0.7, 0.99), vl_contradiction=True)
            confident_wrong_caught_no_vl += int(t_cw_novl.triggered()[0])
            confident_wrong_caught_with_vl += int(t_cw_vl.triggered()[0])

        self.assertEqual(uncertain_caught, n_cases)
        # Honest documented blind spot: entropy/margin telemetry alone catches 0% of confident-wrong bugs.
        self.assertEqual(confident_wrong_caught_no_vl, 0)
        self.assertEqual(confident_wrong_caught_with_vl, n_cases)

        # Token-set fingerprint catches rewordings but misses pure synonyms (budget cap is the backstop).
        c_a = FoveatedSpikeCard(spike="s", seam="Missing PYTHONPATH environment variable", check="c", action="TEST")
        c_b = FoveatedSpikeCard(spike="s", seam="Environment variable PYTHONPATH missing", check="c", action="TEST")
        c_syn = FoveatedSpikeCard(spike="s", seam="Import search path lacks scripts directory", check="c", action="TEST")
        self.assertEqual(c_a.seam_fingerprint(), c_b.seam_fingerprint())
        self.assertNotEqual(c_a.seam_fingerprint(), c_syn.seam_fingerprint())


if __name__ == "__main__":
    unittest.main()