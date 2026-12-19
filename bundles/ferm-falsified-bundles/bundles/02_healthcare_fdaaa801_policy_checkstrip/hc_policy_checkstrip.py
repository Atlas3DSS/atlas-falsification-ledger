#!/usr/bin/env python3
"""Deterministic public-data policy verification check-strip library and CLI.

Implements strictly mathematical and statutory check-strip models for:
  1. ACA Medical Loss Ratio (MLR) vertical-integration transfer sensitivity
     (45 CFR Part 158: 80% individual/small-group and 85% large-group floors).
  2. Prior authorization administrative attrition vs. adverse-selection
     sensitivity corridor (homogeneous bound vs. Mirror-Twin selection range).
  3. FDAAA 801 statutory clinical-trial results reporting compliance
     (42 CFR Part 11: 365-day primary-completion reporting window).
  4. Non-expropriative capital solvency corridor classification
     (NAIC Risk-Based Capital surplus margin bounds).

All functions use Python standard library types only and perform exact Decimal
boundary checks so IEEE-754 rounding artifacts cannot flip statutory regimes.
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from typing import Any, Dict, Tuple


def _to_decimal(value: float | int | str | Decimal, name: str) -> Decimal:
    """Convert numeric input to exact Decimal, rejecting NaN, Inf, and bools."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}")
    d = value if isinstance(value, Decimal) else Decimal(str(value))
    if not d.is_finite():
        raise ValueError(f"{name} must be finite, got {value!r}")
    return d


def _round_float(value: Decimal, places: int = 8) -> float:
    """Convert a Decimal to a clean rounded float for deterministic JSON output."""
    return round(float(value), places)


def mlr_vertical_transfer_sensitivity(
    premium: float,
    external_claims: float,
    internal_transfer_claims: float,
    transfer_markup_pct: float,
    statutory_floor: float = 0.80,
) -> Dict[str, Any]:
    """Compute reported vs. consolidated-group MLR under affiliated transfer markup.

    Model identity (cost-plus transfer pricing):
      internal_transfer_claims = true_internal_cost * (1 + transfer_markup_pct / 100)
      true_internal_cost       = internal_transfer_claims / (1 + m)
      reported_mlr             = (external_claims + internal_transfer_claims) / premium
      consolidated_mlr         = (external_claims + true_internal_cost) / premium
      reported_rebate_rate     = max(0, statutory_floor - reported_mlr)
      retained_consolidated    = 1 - consolidated_mlr - reported_rebate_rate
      statutory_non_claims_cap = 1 - statutory_floor
      retained_above_cap       = max(0, retained_consolidated - statutory_non_claims_cap)

    Args:
        premium: Adjusted earned premium denominator (> 0).
        external_claims: Qualifying arm's-length medical claims and QIA (>= 0).
        internal_transfer_claims: Billed claims paid to affiliated entities (>= 0).
        transfer_markup_pct: Affiliated markup above underlying cost in percent (>= 0).
            For example, 25.0 indicates transfer billing at 1.25x delivery cost.
        statutory_floor: Statutory minimum MLR fraction in (0, 1). Defaults to 0.80
            (ACA individual/small-group floor; large-group floor is 0.85).

    Returns:
        Deterministic dictionary with reported MLR, true consolidated MLR,
        rebate avoidance, and implied retained margin above the statutory cap.
    """
    prem = _to_decimal(premium, "premium")
    ext = _to_decimal(external_claims, "external_claims")
    internal = _to_decimal(internal_transfer_claims, "internal_transfer_claims")
    markup_pct = _to_decimal(transfer_markup_pct, "transfer_markup_pct")
    floor = _to_decimal(statutory_floor, "statutory_floor")

    if prem <= 0:
        raise ValueError("premium must be strictly positive")
    if ext < 0:
        raise ValueError("external_claims must be non-negative")
    if internal < 0:
        raise ValueError("internal_transfer_claims must be non-negative")
    if markup_pct < 0:
        raise ValueError("transfer_markup_pct must be non-negative")
    if floor <= 0 or floor >= 1:
        raise ValueError("statutory_floor must lie strictly between 0 and 1")

    markup_rate = markup_pct / Decimal("100")
    true_internal_cost = internal / (Decimal("1") + markup_rate)
    affiliated_margin_dollars = internal - true_internal_cost

    reported_claims = ext + internal
    consolidated_claims = ext + true_internal_cost

    reported_mlr = reported_claims / prem
    consolidated_mlr = consolidated_claims / prem
    mlr_inflation_gap = reported_mlr - consolidated_mlr

    zero = Decimal("0")
    one = Decimal("1")
    statutory_non_claims_cap = one - floor

    reported_rebate_rate = max(zero, floor - reported_mlr)
    consolidated_rebate_rate = max(zero, floor - consolidated_mlr)
    rebate_avoidance_rate = consolidated_rebate_rate - reported_rebate_rate

    retained_consolidated_margin_rate = one - consolidated_mlr - reported_rebate_rate
    implied_retained_margin_above_cap = max(
        zero, retained_consolidated_margin_rate - statutory_non_claims_cap
    )

    internal_share_of_reported_claims = (
        internal / reported_claims if reported_claims > zero else zero
    )

    return {
        "model": "mlr_vertical_transfer_sensitivity",
        "basis": "analytical_model_only",
        "premium": _round_float(prem),
        "external_claims": _round_float(ext),
        "internal_transfer_claims": _round_float(internal),
        "transfer_markup_pct": _round_float(markup_pct),
        "statutory_floor": _round_float(floor),
        "statutory_non_claims_cap": _round_float(statutory_non_claims_cap),
        "true_internal_cost": _round_float(true_internal_cost),
        "affiliated_margin_dollars": _round_float(affiliated_margin_dollars),
        "internal_share_of_reported_claims": _round_float(
            internal_share_of_reported_claims
        ),
        "reported_mlr": _round_float(reported_mlr),
        "consolidated_mlr": _round_float(consolidated_mlr),
        "mlr_inflation_gap": _round_float(mlr_inflation_gap),
        "reported_rebate_rate": _round_float(reported_rebate_rate),
        "consolidated_rebate_rate": _round_float(consolidated_rebate_rate),
        "rebate_avoidance_rate": _round_float(rebate_avoidance_rate),
        "retained_consolidated_margin_rate": _round_float(
            retained_consolidated_margin_rate
        ),
        "implied_retained_margin_above_cap": _round_float(
            implied_retained_margin_above_cap
        ),
        "implied_retained_margin_above_cap_dollars": _round_float(
            implied_retained_margin_above_cap * prem
        ),
        "masks_statutory_shortfall": bool(
            reported_mlr >= floor and consolidated_mlr < floor
        ),
    }


SELECTION_CORRIDOR_MULTIPLIERS: Tuple[Tuple[str, Decimal], ...] = (
    ("0.25x", Decimal("0.25")),
    ("0.50x", Decimal("0.50")),
    ("0.75x", Decimal("0.75")),
    ("1.00x", Decimal("1.00")),
)


def prior_auth_attrition_tax(
    denial_rate: float,
    appeal_rate: float,
    overturn_rate: float,
) -> Dict[str, Any]:
    """Compute implied wrongful-denial abandonment rate and selection corridor.

    Under homogeneous selection (Polarity A upper bound, multiplier = 1.00x):
      abandonment_rate = denial_rate * (1 - appeal_rate) * overturn_rate

    Because providers may preferentially appeal stronger clinical cases (Polarity B
    Mirror Twin adverse-selection confound), the function evaluates an explicit
    selection-sensitivity corridor [0.25x .. 1.00x], where multiplier s represents
    P(merits_reversal | unappealed) / P(overturned | appealed).

    Args:
        denial_rate: Fraction of initial prior-authorization requests denied, in [0, 1].
        appeal_rate: Fraction of denials appealed/reconsidered, in [0, 1].
        overturn_rate: Fraction of appealed denials overturned, in [0, 1].

    Returns:
        Deterministic dictionary with homogeneous bound, [0.25x..1.00x] selection
        corridor, and per-100-denials decomposition.
    """
    d_rate = _to_decimal(denial_rate, "denial_rate")
    a_rate = _to_decimal(appeal_rate, "appeal_rate")
    o_rate = _to_decimal(overturn_rate, "overturn_rate")

    zero = Decimal("0")
    one = Decimal("1")
    for label, val in (
        ("denial_rate", d_rate),
        ("appeal_rate", a_rate),
        ("overturn_rate", o_rate),
    ):
        if val < zero or val > one:
            raise ValueError(f"{label} must lie in [0, 1], got {val}")

    unappealed_share = one - a_rate
    unappealed_denial_rate = d_rate * unappealed_share
    favorable_appeal_rate = d_rate * a_rate * o_rate
    homogeneous_abandonment = unappealed_denial_rate * o_rate

    corridor: Dict[str, float] = {}
    per_100_denials_corridor: Dict[str, float] = {}
    hundred = Decimal("100")
    for key, mult in SELECTION_CORRIDOR_MULTIPLIERS:
        corridor[key] = _round_float(homogeneous_abandonment * mult)
        per_100_denials_corridor[key] = _round_float(
            hundred * unappealed_share * o_rate * mult
        )

    return {
        "model": "prior_auth_attrition_tax",
        "basis": "analytical_sensitivity_corridor_only",
        "denial_rate": _round_float(d_rate),
        "appeal_rate": _round_float(a_rate),
        "overturn_rate": _round_float(o_rate),
        "unappealed_denial_rate": _round_float(unappealed_denial_rate),
        "favorable_appeal_rate": _round_float(favorable_appeal_rate),
        "homogeneous_wrongful_abandonment_rate": _round_float(
            homogeneous_abandonment
        ),
        "selection_corridor_low_025x": corridor["0.25x"],
        "selection_corridor_high_100x": corridor["1.00x"],
        "selection_corridor": corridor,
        "per_100_denials_favorable_appeals": _round_float(
            hundred * a_rate * o_rate
        ),
        "per_100_denials_unappealed": _round_float(hundred * unappealed_share),
        "per_100_denials_abandonment_corridor": per_100_denials_corridor,
        "mirror_twin_note": (
            "0.25x represents 4:1 strong-case appeal selection (Polarity B); "
            "1.00x represents homogeneous unappealed overturn propensity (Polarity A)."
        ),
    }


def fdaaa801_reporting_compliance(
    days_since_primary_completion: int | float,
    results_posted: bool,
    statutory_deadline_days: int = 365,
) -> Dict[str, Any]:
    """Classify trial results reporting status under the FDAAA 801 statutory window.

    Partition across (results_posted, days_since_primary_completion <= deadline):
      - results_posted=True,  days <= deadline -> COMPLIANT
      - results_posted=True,  days >  deadline -> LATE_REPORTED
      - results_posted=False, days <= deadline -> WITHIN_WINDOW
      - results_posted=False, days >  deadline -> OVERDUE_UNREPORTED

    Args:
        days_since_primary_completion: Elapsed days from primary completion date
            (to results submission date if posted, or to audit date if unposted).
            Must be >= 0.
        results_posted: Boolean indicating whether summary results are posted.
        statutory_deadline_days: Statutory deadline in days (default 365 under
            42 CFR Part 11 / FDAAA 801). Must be > 0.

    Returns:
        Deterministic dictionary with status label and statutory clock margins.
    """
    if not isinstance(results_posted, bool):
        raise TypeError(
            f"results_posted must be bool, got {type(results_posted).__name__}"
        )
    days = _to_decimal(days_since_primary_completion, "days_since_primary_completion")
    deadline = _to_decimal(statutory_deadline_days, "statutory_deadline_days")

    if days < 0:
        raise ValueError("days_since_primary_completion must be non-negative")
    if deadline <= 0:
        raise ValueError("statutory_deadline_days must be strictly positive")

    zero = Decimal("0")
    within_deadline = days <= deadline

    if results_posted:
        status = "COMPLIANT" if within_deadline else "LATE_REPORTED"
    else:
        status = "WITHIN_WINDOW" if within_deadline else "OVERDUE_UNREPORTED"

    days_overdue = zero if within_deadline else (days - deadline)
    days_remaining = (deadline - days) if within_deadline else zero

    return {
        "model": "fdaaa801_reporting_compliance",
        "authority": "FDAAA 801 / 42 CFR Part 11",
        "days_since_primary_completion": _round_float(days),
        "results_posted": results_posted,
        "statutory_deadline_days": _round_float(deadline),
        "status": status,
        "within_statutory_deadline": within_deadline,
        "days_overdue": _round_float(days_overdue),
        "days_remaining": _round_float(days_remaining),
    }


def capital_solvency_corridor_check(
    loss_ratio: float,
    admin_ratio: float,
    target_rbc_margin_min: float = 0.02,
    target_rbc_margin_max: float = 0.06,
) -> Dict[str, Any]:
    """Classify underwriting allocation against the non-expropriative capital corridor.

    Computes:
      combined_ratio              = loss_ratio + admin_ratio
      implied_underwriting_margin = 1 - combined_ratio

    Regime classification:
      - implied_underwriting_margin < target_rbc_margin_min -> SOLVENCY_RISK_EXPROPRIATIVE
      - target_rbc_margin_min <= margin <= target_rbc_margin_max -> EFFECTIVE_CAPITAL_CORRIDOR
      - implied_underwriting_margin > target_rbc_margin_max -> EXCESS_EXTRACTION_REVIEW

    Args:
        loss_ratio: Claims/benefit ratio as fraction of earned premium (>= 0).
        admin_ratio: Administrative/underwriting expense ratio as fraction (>= 0).
        target_rbc_margin_min: Lower bound for sustainable risk-adjusted RBC surplus
            margin (default 0.02 = 2%).
        target_rbc_margin_max: Upper bound before excess extraction review
            (default 0.06 = 6%).

    Returns:
        Deterministic dictionary with classification, combined ratio, implied margin,
        and signed distance outside the corridor.
    """
    loss = _to_decimal(loss_ratio, "loss_ratio")
    admin = _to_decimal(admin_ratio, "admin_ratio")
    m_min = _to_decimal(target_rbc_margin_min, "target_rbc_margin_min")
    m_max = _to_decimal(target_rbc_margin_max, "target_rbc_margin_max")

    zero = Decimal("0")
    one = Decimal("1")

    if loss < zero:
        raise ValueError("loss_ratio must be non-negative")
    if admin < zero:
        raise ValueError("admin_ratio must be non-negative")
    if m_min < zero or m_max < m_min or m_max >= one:
        raise ValueError(
            "target_rbc_margin bounds must satisfy 0 <= min <= max < 1"
        )

    combined_ratio = loss + admin
    margin = one - combined_ratio

    if margin < m_min:
        status = "SOLVENCY_RISK_EXPROPRIATIVE"
        distance = margin - m_min  # negative shortfall
    elif margin <= m_max:
        status = "EFFECTIVE_CAPITAL_CORRIDOR"
        distance = zero
    else:
        status = "EXCESS_EXTRACTION_REVIEW"
        distance = margin - m_max  # positive excess

    return {
        "model": "capital_solvency_corridor_check",
        "basis": "analytical_solvency_corridor_only",
        "loss_ratio": _round_float(loss),
        "admin_ratio": _round_float(admin),
        "combined_ratio": _round_float(combined_ratio),
        "implied_underwriting_margin": _round_float(margin),
        "target_rbc_margin_min": _round_float(m_min),
        "target_rbc_margin_max": _round_float(m_max),
        "distance_outside_corridor": _round_float(distance),
        "status": status,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Public-data healthcare & insurance policy check-strip CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_mlr = sub.add_parser("mlr", help="ACA MLR vertical transfer sensitivity")
    p_mlr.add_argument("--premium", type=float, required=True)
    p_mlr.add_argument("--external-claims", type=float, required=True)
    p_mlr.add_argument("--internal-transfer-claims", type=float, required=True)
    p_mlr.add_argument("--transfer-markup-pct", type=float, required=True)
    p_mlr.add_argument("--statutory-floor", type=float, default=0.80)

    p_pa = sub.add_parser("prior-auth", help="Prior authorization attrition corridor")
    p_pa.add_argument("--denial-rate", type=float, required=True)
    p_pa.add_argument("--appeal-rate", type=float, required=True)
    p_pa.add_argument("--overturn-rate", type=float, required=True)

    p_fd = sub.add_parser("fdaaa801", help="FDAAA 801 statutory reporting check")
    p_fd.add_argument("--days", type=float, required=True)
    g_post = p_fd.add_mutually_exclusive_group(required=True)
    g_post.add_argument("--results-posted", action="store_true")
    g_post.add_argument("--unposted", action="store_true")
    p_fd.add_argument("--deadline-days", type=int, default=365)

    p_sol = sub.add_parser("solvency", help="Non-expropriative capital corridor check")
    p_sol.add_argument("--loss-ratio", type=float, required=True)
    p_sol.add_argument("--admin-ratio", type=float, required=True)
    p_sol.add_argument("--min-margin", type=float, default=0.02)
    p_sol.add_argument("--max-margin", type=float, default=0.06)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "mlr":
        result = mlr_vertical_transfer_sensitivity(
            premium=args.premium,
            external_claims=args.external_claims,
            internal_transfer_claims=args.internal_transfer_claims,
            transfer_markup_pct=args.transfer_markup_pct,
            statutory_floor=args.statutory_floor,
        )
    elif args.command == "prior-auth":
        result = prior_auth_attrition_tax(
            denial_rate=args.denial_rate,
            appeal_rate=args.appeal_rate,
            overturn_rate=args.overturn_rate,
        )
    elif args.command == "fdaaa801":
        result = fdaaa801_reporting_compliance(
            days_since_primary_completion=args.days,
            results_posted=bool(args.results_posted),
            statutory_deadline_days=args.deadline_days,
        )
    elif args.command == "solvency":
        result = capital_solvency_corridor_check(
            loss_ratio=args.loss_ratio,
            admin_ratio=args.admin_ratio,
            target_rbc_margin_min=args.min_margin,
            target_rbc_margin_max=args.max_margin,
        )
    else:
        parser.error(f"Unknown command: {args.command}")
        return 2

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
