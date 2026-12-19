"""Calculators for a matched 50-ohm bench. Run with --help for input units."""

import argparse
import json
import math


def _finite(name, value):
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _positive(name, value):
    if _finite(name, value) <= 0:
        raise ValueError(f"{name} must be positive")
    return value


def attenuator_spur_check(spur_before_dbm, spur_after_dbm, atten_db, tol_db=1.5):
    """Screen one raw, above-floor marker step with receiver settings locked.

    REAL_DUT_SIGNAL means consistent with a signal entering the pad.
    INSTRUMENT_OVERLOAD_OR_IMD flags a failed step, without isolating its cause.
    """
    _finite("before level", spur_before_dbm)
    _finite("after level", spur_after_dbm)
    _positive("measured pad loss", atten_db)
    if not 0 <= _finite("tolerance", tol_db) < atten_db:
        raise ValueError("tolerance must be nonnegative and smaller than the step")
    drop_db = spur_before_dbm - spur_after_dbm
    if abs(drop_db - atten_db) <= tol_db:
        return "REAL_DUT_SIGNAL"
    return "INSTRUMENT_OVERLOAD_OR_IMD"


def friis_cascade(stages):
    """Return (noise figure dB, gain dB) for ordered (gain dB, NF dB) pairs.

    Use available power gain and noise figures referred to 290 K. An empty
    chain is an ideal through. Results assume matched stages in linear operation.
    """
    factor = 1.0
    gain_db = 0.0
    for stage_gain, noise_figure in stages:
        _finite("stage gain", stage_gain)
        if _finite("stage noise figure", noise_figure) < 0:
            raise ValueError("stage noise figure must be nonnegative")
        excess_noise = math.expm1(noise_figure * math.log(10) / 10)
        if excess_noise:
            factor += excess_noise * 10 ** (-gain_db / 10)
        gain_db += stage_gain
    return 10 * math.log10(factor), gain_db


def part97_harmonic_check(fundamental_dbm, harmonic_dbm, freq_mhz, power_w):
    """Return True at/below the modern US 97.307(d)/(e) single-spur limit.

    Use corrected mean powers at the transmitter output. Frequency is the
    fundamental; power_w is its mean watts (within 0.05 dB of fundamental_dbm
    for display rounding). Raises ValueError outside the numeric frequency scope.
    """
    _finite("fundamental dBm", fundamental_dbm)
    _finite("harmonic dBm", harmonic_dbm)
    _positive("frequency MHz", freq_mhz)
    _positive("mean watts", power_w)
    if freq_mhz > 225:
        raise ValueError("no numeric (d)/(e) screen above 225 MHz")
    if abs(fundamental_dbm - (30 + 10 * math.log10(power_w))) > 0.05:
        raise ValueError("fundamental dBm and mean watts must describe the same output")
    if freq_mhz < 30:
        limit_dbm = fundamental_dbm - 43
    elif power_w <= 25:
        cap_25_uw_dbm = 10 * math.log10(0.025)
        floor_10_uw_dbm = -20.0
        limit_dbm = max(floor_10_uw_dbm, min(cap_25_uw_dbm, fundamental_dbm - 40))
    else:
        limit_dbm = fundamental_dbm - 60
    # Equivalent watt and dBm expressions can round to adjacent floats.
    return harmonic_dbm <= limit_dbm or math.isclose(
        harmonic_dbm, limit_dbm, rel_tol=0, abs_tol=1e-12
    )


def choke_impedance_from_s21(s21_db, z0=50.0):
    """Return equivalent series resistance in ohms from a magnitude-only sweep.

    Equals |Z| for a resistive series impedance in a matched two-port fixture.
    For reactive ferrites use complex S21 to recover impedance.
    """
    _positive("port impedance", z0)
    if _finite("through-normalized S21", s21_db) > 0:
        raise ValueError("a passive series choke requires S21 <= 0 dB")
    return 2 * z0 * math.expm1(-s21_db * math.log(10) / 20)


def chu_harrington_q_min(radius_m, freq_hz):
    """Return the classical single-dipole-mode free-space Q bound, radius in m."""
    _positive("enclosing radius", radius_m)
    _positive("frequency Hz", freq_hz)
    inverse_ka = (299792458.0 / (2 * math.pi)) / freq_hz / radius_m
    return inverse_ka ** 3 + inverse_ka


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    spur = commands.add_parser("spur", help="classify one raw external pad step")
    spur.add_argument("before_dbm", type=float)
    spur.add_argument("after_dbm", type=float)
    spur.add_argument("atten_db", type=float)
    spur.add_argument("--tol-db", type=float, default=1.5)

    cascade = commands.add_parser("friis", help="estimate small-signal chain noise and gain")
    cascade.add_argument("--stage", action="append", nargs=2, type=float,
                         metavar=("GAIN_DB", "NF_DB"), required=True,
                         help="repeat in signal order, starting at the antenna")

    harmonic = commands.add_parser("harmonic", help="screen one corrected mean harmonic level")
    for name in ("fundamental_dbm", "harmonic_dbm", "freq_mhz", "power_w"):
        harmonic.add_argument(name, type=float)

    choke = commands.add_parser("choke", help="estimate resistive series impedance")
    choke.add_argument("s21_db", type=float)
    choke.add_argument("--z0", type=float, default=50.0)

    chu = commands.add_parser("chu", help="calculate the free-space dipole-mode Q bound")
    chu.add_argument("radius_m", type=float)
    chu.add_argument("freq_hz", type=float)
    args = parser.parse_args(argv)

    try:
        if args.command == "spur":
            result = {"step": attenuator_spur_check(args.before_dbm, args.after_dbm,
                                                   args.atten_db, args.tol_db)}
        elif args.command == "friis":
            nf, gain = friis_cascade(args.stage)
            result = {"noise_figure_db": nf, "gain_db": gain}
        elif args.command == "harmonic":
            passed = part97_harmonic_check(args.fundamental_dbm, args.harmonic_dbm,
                                           args.freq_mhz, args.power_w)
            result = {"single_harmonic": "PASS" if passed else "FAIL"}
        elif args.command == "choke":
            result = {"resistive_equivalent_ohms": choke_impedance_from_s21(args.s21_db, args.z0)}
        else:
            result = {"q_min": chu_harrington_q_min(args.radius_m, args.freq_hz)}
        print(json.dumps(result, allow_nan=False))
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
