"""Reference calculations, decision boundaries and command-line checks."""

import contextlib
import io
import json
import math
import unittest

if __package__:
    from . import rf_bench_checkstrip as bench
else:
    import rf_bench_checkstrip as bench


class PadStepTests(unittest.TestCase):
    def test_two_consecutive_incoming_marker_steps(self):
        for before, after in [(-55, -65), (-65, -75)]:
            self.assertEqual(bench.attenuator_spur_check(before, after, 10), "REAL_DUT_SIGNAL")

    def test_inclusive_tolerance_edges(self):
        for drop in (8.5, 11.5):
            self.assertEqual(bench.attenuator_spur_check(-40, -40 - drop, 10), "REAL_DUT_SIGNAL")

    def test_false_positive_traps(self):
        for drop in (8.499, 11.501, 20, 30, 0, -10, 4, 16):
            with self.subTest(drop=drop):
                self.assertEqual(bench.attenuator_spur_check(-40, -40 - drop, 10),
                                 "INSTRUMENT_OVERLOAD_OR_IMD")

    def test_measured_step_and_zero_tolerance(self):
        self.assertEqual(bench.attenuator_spur_check(-51, -57.25, 6.25, 0), "REAL_DUT_SIGNAL")

    def test_reject_unresolvable_or_invalid_steps(self):
        for args in [(-55, -65, 0), (-55, -65, -10), (-55, -65, 10, -1),
                     (-55, -65, 10, 10), (math.nan, -65, 10),
                     (-55, math.inf, 10), (-55, -65, math.inf), (-55, -65, 10, math.nan)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                bench.attenuator_spur_check(*args)


class FriisTests(unittest.TestCase):
    def test_empty_through_and_single_stage(self):
        self.assertEqual(bench.friis_cascade([]), (0, 0))
        nf, gain = bench.friis_cascade([(18, 3)])
        self.assertAlmostEqual(nf, 3)
        self.assertEqual(gain, 18)

    def test_cascaded_room_temperature_losses_add(self):
        nf, gain = bench.friis_cascade(iter([(-3, 3), (-2, 2), (-1, 1)]))
        self.assertAlmostEqual(nf, 6)
        self.assertEqual(gain, -6)

    def test_exact_linear_factor(self):
        # F1 = 2, G1 = 10, F2 = 11. Overall factor must be 3.
        nf, gain = bench.friis_cascade([(10, 10 * math.log10(2)), (5, 10 * math.log10(11))])
        self.assertAlmostEqual(nf, 10 * math.log10(3))
        self.assertEqual(gain, 15)

    def test_coax_filter_lna_receiver(self):
        cable, filt, amp, sdr = (-1, 1), (-2, 2), (30, 2), (0, 6)
        a, gain_a = bench.friis_cascade([cable, filt, amp, sdr])
        b, gain_b = bench.friis_cascade([cable, amp, filt, sdr])
        self.assertAlmostEqual(a, 5.01, delta=0.01)
        self.assertAlmostEqual(b, 3.01, delta=0.01)
        self.assertEqual((gain_a, gain_b), (27, 27))

    def test_invalid_stages(self):
        for stage in [(1, -0.01), (math.inf, 2), (1, math.nan), (1,), (1, 2, 3)]:
            with self.subTest(stage=stage), self.assertRaises(ValueError):
                bench.friis_cascade([stage])


class HarmonicTests(unittest.TestCase):
    def assert_limit(self, watts, mhz, limit_dbm):
        fundamental = 30 + 10 * math.log10(watts)
        for offset, expected in [(-0.001, True), (0, True), (0.001, False)]:
            with self.subTest(watts=watts, mhz=mhz, offset=offset):
                self.assertIs(bench.part97_harmonic_check(fundamental, limit_dbm + offset,
                                                        mhz, watts), expected)

    def test_hf_and_frequency_crossover(self):
        self.assert_limit(1, 7.05, -13)
        self.assert_limit(1, 29.999, -13)
        self.assert_limit(1, 30, 10 * math.log10(0.025))

    def test_25_microwatt_cap(self):
        self.assert_limit(5, 146, 10 * math.log10(0.025))
        self.assertFalse(bench.part97_harmonic_check(36.99, -10, 146, 5))  # 100 µW

    def test_40_db_suppression_and_10_microwatt_floor(self):
        self.assert_limit(0.2, 146, 10 * math.log10(0.020))
        self.assert_limit(0.1, 146, -20)
        self.assert_limit(0.05, 146, -20)

    def test_25_w_inclusive_and_general_limit_above(self):
        self.assert_limit(25, 145, 10 * math.log10(0.025))
        for watts in (25.001, 100):
            self.assert_limit(watts, 225, 30 + 10 * math.log10(watts) - 60)

    def test_unsupported_frequency_cannot_pass(self):
        for freq in (0, -1, 225.001, 435, math.nan, math.inf):
            with self.subTest(freq=freq), self.assertRaises(ValueError):
                bench.part97_harmonic_check(30, -100, freq, 1)

    def test_powers_must_be_finite_and_consistent(self):
        for args in [(30, -50, 7, 0), (30, -50, 7, -1), (30, -50, 7, 5),
                     (math.inf, -50, 7, 1), (30, -math.inf, 7, 1), (30, -50, 7, math.nan)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                bench.part97_harmonic_check(*args)


class ChokeTests(unittest.TestCase):
    def test_through_and_series_resistor(self):
        self.assertEqual(bench.choke_impedance_from_s21(0), 0)
        self.assertAlmostEqual(bench.choke_impedance_from_s21(20 * math.log10(0.5)), 100)
        self.assertAlmostEqual(bench.choke_impedance_from_s21(-20), 900)

    def test_other_port_impedance(self):
        self.assertAlmostEqual(bench.choke_impedance_from_s21(-20, 75), 1350)

    def test_passive_fixture_and_port_range(self):
        for args in [(0.01,), (math.nan,), (-math.inf,), (-3, 0), (-3, -50), (-3, math.inf)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                bench.choke_impedance_from_s21(*args)


class AntennaBoundTests(unittest.TestCase):
    def test_ka_point_two(self):
        radius = 0.2 * 299792458 / (2 * math.pi * 7e6)
        self.assertAlmostEqual(bench.chu_harrington_q_min(radius, 7e6), 130)

    def test_electrical_size_scaling(self):
        q = bench.chu_harrington_q_min(0.5, 7e6)
        self.assertEqual(q, bench.chu_harrington_q_min(1, 3.5e6))
        self.assertGreater(q, bench.chu_harrington_q_min(1, 7e6))

    def test_radius_and_frequency_domains(self):
        for args in [(0, 1), (-1, 1), (math.inf, 1), (1, 0), (1, -1), (1, math.nan)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                bench.chu_harrington_q_min(*args)


class CommandTests(unittest.TestCase):
    def test_all_calculators_return_json(self):
        cases = [
            ("spur -55 -65 10", {"step": "REAL_DUT_SIGNAL"}),
            ("spur -55 -75 10", {"step": "INSTRUMENT_OVERLOAD_OR_IMD"}),
            ("friis --stage 10 0 --stage -3 0", {"noise_figure_db": 0, "gain_db": 7}),
            ("harmonic 30 -16 7.05 1", {"single_harmonic": "PASS"}),
            ("harmonic 30 -10 7.05 1", {"single_harmonic": "FAIL"}),
            ("choke 0 --z0 75", {"resistive_equivalent_ohms": 0}),
            ("chu 0.5 7000000", {"q_min": bench.chu_harrington_q_min(0.5, 7e6)}),
        ]
        for command, expected in cases:
            with self.subTest(command=command), contextlib.redirect_stdout(io.StringIO()) as out:
                bench.main(command.split())
                self.assertEqual(json.loads(out.getvalue()), expected)

    def test_unsupported_screen_is_a_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as exc:
            bench.main("harmonic 30 -80 435 1".split())
        self.assertEqual(exc.exception.code, 2)
        self.assertIn("above 225", err.getvalue())


if __name__ == "__main__":
    unittest.main()
