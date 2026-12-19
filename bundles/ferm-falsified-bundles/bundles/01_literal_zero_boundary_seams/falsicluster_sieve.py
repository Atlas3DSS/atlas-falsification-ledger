#!/usr/bin/env python3
"""Guided Falsicluster Sieve & Zero-Assumption Knee-Finder (CLASS_0 Core).

Deterministic falsification cluster admission sieve and knee-finder. Implements:
  1. Exact binary Shannon entropy H_b(p) and Wilson confidence bounds.
  2. Hard circuit breaker at H_FLOOR_BITS = 0.25 bits (p in [0.04169, 0.95831]).
  3. Explicit catastrophic-tail reserve (5%-10% compute budget) ranked by
     severity-weighted surprisal so rare <=1% thesis-killers (H_b < 0.25,
     surprisal >= 6.64 bits) are never blindly pruned.
  4. Birth Gate 1: Strict CLASS_0 executable kill-spec validation (rejects
     prose-only forks).
  5. Birth Gate 2: Deterministic predicate canonicalization & SHA-256
     test-equivalence deduplication (kills LLM rewording inflation).
  6. Multiple-testing guard: Benjamini-Hochberg FDR + sequential e-value
     budget check (Ville's inequality).
  7. Zero-assumption Kneedle max-curvature knee-finder intersected with the
     0.25-bit floor to lock preset_dials.json before fleet fan-out.

Zero external dependencies (Python 3 standard library only).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

H_FLOOR_BITS: float = 0.25


def _solve_binary_entropy_root(target_bits: float) -> float:
    lo, hi = 1e-15, 0.5
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        val = -(mid * math.log2(mid) + (1.0 - mid) * math.log2(1.0 - mid))
        if val < target_bits:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


P_FLOOR_LOW: float = _solve_binary_entropy_root(H_FLOOR_BITS)
P_FLOOR_HIGH: float = 1.0 - P_FLOOR_LOW
DEFAULT_TAIL_RESERVE_FRAC: float = 0.05
DEFAULT_MIN_SAMPLES_FOR_STOP: int = 32
DEFAULT_FDR_ALPHA: float = 0.05
DEFAULT_WILSON_Z: float = 1.959963984540054  # 95% two-sided

ALLOWED_EXEC_KINDS = frozenset({
    "sql",
    "python_expr",
    "sat_tuple",
    "csv_predicate",
    "conservation_eq",
    "cad_physics",
    "api_query",
})

ORTHOGONAL_JOINTS = (
    "quantifier_scope",
    "causal_confounder",
    "measurement_proxy",
    "conservation_incidence",
    "turn2_adversary",
    "scale_phase_boundary",
)


def _check_finite_real(name: str, val: float) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(val).__name__}")
    fv = float(val)
    if not math.isfinite(fv):
        raise ValueError(f"{name} must be finite, got {val!r}")
    return fv + 0.0


def binary_entropy(p: float) -> float:
    """Exact binary Shannon entropy H_b(p) in bits for finite p in [0, 1]."""
    pf = _check_finite_real("p", p)
    if pf < 0.0 or pf > 1.0:
        raise ValueError(f"Probability must be in [0, 1], got {p}")
    if pf == 0.0 or pf == 1.0:
        return 0.0
    return -(pf * math.log2(pf) + (1.0 - pf) * math.log2(1.0 - pf))


def surprisal_bits(p: float, eps: float = 1e-12) -> float:
    """Self-information -log2(p) in bits, floored at eps for numerical safety."""
    pf = _check_finite_real("p", p)
    ef = _check_finite_real("eps", eps)
    if pf < 0.0 or pf > 1.0 or ef <= 0.0:
        raise ValueError(f"Invalid surprisal inputs p={p!r}, eps={eps!r}")
    return -math.log2(max(min(pf, 1.0), ef))


def wilson_interval(
    successes: int,
    trials: int,
    z: float = DEFAULT_WILSON_Z,
) -> tuple[float, float]:
    """Wilson score interval (lo, hi) for binomial proportion."""
    zf = _check_finite_real("z", z)
    if zf < 0.0:
        raise ValueError(f"z must be >= 0, got {z!r}")
    if isinstance(trials, bool) or not isinstance(trials, int) or trials < 0:
        raise ValueError(f"trials must be a non-negative int, got {trials!r}")
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise ValueError(f"successes must be an int, got {successes!r}")
    if trials == 0:
        if successes != 0:
            raise ValueError(f"Invalid successes={successes} for trials=0")
        return (0.0, 1.0)
    if successes < 0 or successes > trials:
        raise ValueError(f"Invalid successes={successes} for trials={trials}")
    p_hat = successes / trials
    z2 = zf * zf
    denom = 1.0 + z2 / trials
    center = (p_hat + z2 / (2.0 * trials)) / denom
    half = (zf / denom) * math.sqrt((p_hat * (1.0 - p_hat) + z2 / (4.0 * trials)) / trials)
    return (max(0.0, center - half), min(1.0, center + half))


def entropy_interval_over_p_bounds(p_lo: float, p_hi: float) -> tuple[float, float]:
    """Exact [min H_b(p), max H_b(p)] over p in [p_lo, p_hi]."""
    if p_lo > p_hi:
        p_lo, p_hi = p_hi, p_lo
    h_lo_end = binary_entropy(p_lo)
    h_hi_end = binary_entropy(p_hi)
    h_min = min(h_lo_end, h_hi_end)
    h_max = 1.0 if (p_lo <= 0.5 <= p_hi) else max(h_lo_end, h_hi_end)
    return (h_min, h_max)


@dataclass(frozen=True)
class EntropyCircuitDecision:
    continue_splitting: bool
    reason: str
    trials: int
    novel_hits: int
    p_hat: float
    p_wilson_lo: float
    p_wilson_hi: float
    h_hat_bits: float
    h_upper_bits: float
    h_floor_bits: float


def evaluate_entropy_circuit_breaker(
    novel_hits: int,
    trials: int,
    h_floor_bits: float = H_FLOOR_BITS,
    min_samples: int = DEFAULT_MIN_SAMPLES_FOR_STOP,
    z: float = DEFAULT_WILSON_Z,
) -> EntropyCircuitDecision:
    """Rolling CLASS_0 circuit breaker enforcing H_marg >= 0.25 bits.

    Waits for `min_samples` trials before halting so small-sample jitter cannot
    prematurely kill a live cluster. Once `trials >= min_samples`, halts if
    BOTH the point estimate H_b(p_hat) < h_floor_bits AND the 95% Wilson upper
    entropy bound h_upper_bits < h_floor_bits (or if p_hat is strictly below
    the floor on large samples N >= 4 * min_samples).
    """
    hf = _check_finite_real("h_floor_bits", h_floor_bits)
    if hf < 0.0 or hf > 1.0:
        raise ValueError(f"h_floor_bits must be in [0, 1], got {h_floor_bits!r}")
    if isinstance(min_samples, bool) or not isinstance(min_samples, int) or min_samples < 1:
        raise ValueError(f"min_samples must be positive int, got {min_samples!r}")
    if isinstance(trials, bool) or not isinstance(trials, int) or trials < 0:
        raise ValueError(f"trials must be non-negative int, got {trials!r}")
    if isinstance(novel_hits, bool) or not isinstance(novel_hits, int) or novel_hits < 0 or novel_hits > trials:
        raise ValueError(f"Invalid novel_hits={novel_hits!r} for trials={trials!r}")
    if trials == 0:
        return EntropyCircuitDecision(
            continue_splitting=True,
            reason="WARMUP_ZERO_TRIALS",
            trials=0,
            novel_hits=0,
            p_hat=0.5,
            p_wilson_lo=0.0,
            p_wilson_hi=1.0,
            h_hat_bits=1.0,
            h_upper_bits=1.0,
            h_floor_bits=hf,
        )
    p_hat = novel_hits / trials
    p_lo, p_hi = wilson_interval(novel_hits, trials, z=z)
    h_hat = binary_entropy(p_hat)
    _, h_upper = entropy_interval_over_p_bounds(p_lo, p_hi)

    if trials < min_samples:
        return EntropyCircuitDecision(
            continue_splitting=True,
            reason=f"WARMUP_UNDER_MIN_SAMPLES({trials}<{min_samples})",
            trials=trials,
            novel_hits=novel_hits,
            p_hat=p_hat,
            p_wilson_lo=p_lo,
            p_wilson_hi=p_hi,
            h_hat_bits=h_hat,
            h_upper_bits=h_upper,
            h_floor_bits=h_floor_bits,
        )

    if h_upper < h_floor_bits:
        return EntropyCircuitDecision(
            continue_splitting=False,
            reason=f"HALT_WILSON_UPPER_BELOW_FLOOR({h_upper:.4f}<{h_floor_bits:.2f})",
            trials=trials,
            novel_hits=novel_hits,
            p_hat=p_hat,
            p_wilson_lo=p_lo,
            p_wilson_hi=p_hi,
            h_hat_bits=h_hat,
            h_upper_bits=h_upper,
            h_floor_bits=h_floor_bits,
        )

    if trials >= 4 * min_samples and h_hat < h_floor_bits:
        return EntropyCircuitDecision(
            continue_splitting=False,
            reason=f"HALT_LARGE_N_POINT_BELOW_FLOOR({h_hat:.4f}<{h_floor_bits:.2f})",
            trials=trials,
            novel_hits=novel_hits,
            p_hat=p_hat,
            p_wilson_lo=p_lo,
            p_wilson_hi=p_hi,
            h_hat_bits=h_hat,
            h_upper_bits=h_upper,
            h_floor_bits=h_floor_bits,
        )

    return EntropyCircuitDecision(
        continue_splitting=True,
        reason=f"OPEN_ABOVE_FLOOR(h_hat={h_hat:.4f},h_upper={h_upper:.4f})",
        trials=trials,
        novel_hits=novel_hits,
        p_hat=p_hat,
        p_wilson_lo=p_lo,
        p_wilson_hi=p_hi,
        h_hat_bits=h_hat,
        h_upper_bits=h_upper,
        h_floor_bits=h_floor_bits,
    )


@dataclass(frozen=True)
class CandidateFork:
    fork_id: str
    claim_id: str
    joint: str
    polarity: int  # +1 (minimal necessity) or -1 (hostile counterfactual)
    exec_kind: str
    target_dataset: str
    observable_var: str
    exec_spec: str
    kill_criterion: str
    p_prior: float = 0.5
    severity: float = 0.5  # [0, 1] impact if kill fires


def validate_birth_gate_1(fork: CandidateFork) -> tuple[bool, str]:
    """Birth Gate 1: Reject prose-only, NUL-contaminated, or non-finite forks."""
    if isinstance(fork.polarity, bool) or fork.polarity not in (-1, 1):
        return (False, "INVALID_POLARITY")
    for fname, fval in (
        ("fork_id", fork.fork_id),
        ("claim_id", fork.claim_id),
        ("joint", fork.joint),
        ("exec_kind", fork.exec_kind),
        ("target_dataset", fork.target_dataset),
        ("observable_var", fork.observable_var),
        ("exec_spec", fork.exec_spec),
        ("kill_criterion", fork.kill_criterion),
    ):
        if not isinstance(fval, str) or "\x00" in fval:
            return (False, f"NUL_OR_NON_STR:{fname}")
    if fork.joint not in ORTHOGONAL_JOINTS:
        return (False, f"UNKNOWN_JOINT:{fork.joint}")
    if fork.exec_kind not in ALLOWED_EXEC_KINDS:
        return (False, f"NON_EXECUTABLE_KIND:{fork.exec_kind}")
    if not fork.claim_id.strip():
        return (False, "MISSING_CLAIM_ID")
    if not fork.target_dataset.strip():
        return (False, "MISSING_TARGET_DATASET")
    if not fork.observable_var.strip():
        return (False, "MISSING_OBSERVABLE_VAR")
    if len(fork.exec_spec.strip()) < 6:
        return (False, "EMPTY_OR_TRIVIAL_EXEC_SPEC")
    if len(fork.kill_criterion.strip()) < 4:
        return (False, "MISSING_KILL_CRITERION")
    if (
        isinstance(fork.p_prior, bool)
        or not isinstance(fork.p_prior, (int, float))
        or not math.isfinite(float(fork.p_prior))
        or not (0.0 <= float(fork.p_prior) <= 1.0)
    ):
        return (False, "INVALID_PRIOR")
    if (
        isinstance(fork.severity, bool)
        or not isinstance(fork.severity, (int, float))
        or not math.isfinite(float(fork.severity))
        or not (0.0 <= float(fork.severity) <= 1.0)
    ):
        return (False, "INVALID_SEVERITY")
    return (True, "PASS")


def canonical_predicate_fingerprint(fork: CandidateFork) -> str:
    """Birth Gate 2: Normalize observable predicate into a SHA-256 fingerprint.

    Two LLM rewordings that query the same target, variable, normalized
    expression, and kill criterion collapse to the exact same fingerprint.
    """
    norm_spec = re.sub(r"\s+", " ", fork.exec_spec.strip().lower())
    norm_crit = re.sub(r"\s+", " ", fork.kill_criterion.strip().lower())
    payload = "|".join([
        fork.exec_kind.strip().lower(),
        fork.target_dataset.strip().lower(),
        fork.observable_var.strip().lower(),
        norm_spec,
        norm_crit,
    ])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def admit_cluster_forks(
    candidates: Sequence[CandidateFork],
    max_routine_budget: int,
    tail_reserve_frac: float = DEFAULT_TAIL_RESERVE_FRAC,
    h_floor_bits: float = H_FLOOR_BITS,
) -> dict:
    """Apply Birth Gate 1 (executable CLASS_0), Birth Gate 2 (dedup), 0.25-bit
    routine floor, and explicit catastrophic-tail reserve.
    """
    if isinstance(max_routine_budget, bool) or not isinstance(max_routine_budget, int) or max_routine_budget < 0:
        raise ValueError(f"max_routine_budget must be non-negative int, got {max_routine_budget!r}")
    trf = _check_finite_real("tail_reserve_frac", tail_reserve_frac)
    if not (0.0 <= trf <= 0.25):
        raise ValueError("tail_reserve_frac must be in [0.0, 0.25]")
    hf = _check_finite_real("h_floor_bits", h_floor_bits)
    if not (0.0 <= hf <= 1.0):
        raise ValueError("h_floor_bits must be in [0.0, 1.0]")

    rejected_gate1: list[tuple[str, str]] = []
    deduped: list[tuple[str, str]] = []
    seen_fp: dict[str, str] = {}
    routine_pool: list[tuple[float, CandidateFork, str]] = []
    tail_pool: list[tuple[float, CandidateFork, str]] = []

    for cand in candidates:
        ok, reason = validate_birth_gate_1(cand)
        if not ok:
            rejected_gate1.append((cand.fork_id, reason))
            continue
        fp = canonical_predicate_fingerprint(cand)
        if fp in seen_fp:
            deduped.append((cand.fork_id, seen_fp[fp]))
            continue
        seen_fp[fp] = cand.fork_id

        h_bits = binary_entropy(cand.p_prior)
        if h_bits >= hf:
            routine_pool.append((h_bits, cand, fp))
        else:
            # Expected catastrophic risk p_prior * severity (fixes PVF-PHILLIPS-1 p->0 blowup
            # where -log2(p_prior) let impossible p=0 strawmen evict real 1% collapses).
            if cand.p_prior > 0.0:
                score = float(cand.p_prior) * float(cand.severity)
                tail_pool.append((score, cand, fp))
            else:
                rejected_gate1.append((cand.fork_id, "ZERO_PRIOR_UNREACHABLE_TAIL"))

    routine_pool.sort(key=lambda x: x[0], reverse=True)
    tail_pool.sort(key=lambda x: x[0], reverse=True)

    tail_slots = (
        min(max_routine_budget, max(1, int(math.ceil(max_routine_budget * trf))))
        if (max_routine_budget > 0 and trf > 0.0 and tail_pool)
        else 0
    )
    routine_slots = max(0, max_routine_budget - tail_slots)

    admitted_routine = routine_pool[:routine_slots]
    admitted_tail = tail_pool[:tail_slots]
    pruned_low_entropy = tail_pool[tail_slots:]

    return {
        "admitted_routine": [
            {"fork_id": c.fork_id, "fp": fp, "h_bits": round(h, 4), "lane": "routine"}
            for h, c, fp in admitted_routine
        ],
        "admitted_tail_reserve": [
            {
                "fork_id": c.fork_id,
                "fp": fp,
                "h_bits": round(binary_entropy(c.p_prior), 4),
                "tail_score": round(sc, 4),
                "lane": "catastrophic_tail_reserve",
            }
            for sc, c, fp in admitted_tail
        ],
        "rejected_gate1": rejected_gate1,
        "deduped_gate2": deduped,
        "pruned_below_entropy_floor": [c.fork_id for _, c, _ in pruned_low_entropy],
    }


def benjamini_hochberg_fdr(
    p_values: Sequence[tuple[str, float]],
    alpha: float = DEFAULT_FDR_ALPHA,
) -> dict:
    """Standard Benjamini-Hochberg step-up FDR control across M tested forks."""
    af = _check_finite_real("alpha", alpha)
    if af <= 0.0 or af > 1.0:
        raise ValueError(f"alpha must be finite in (0, 1], got {alpha!r}")
    m = len(p_values)
    if m == 0:
        return {"m": 0, "alpha": af, "rejected_ids": [], "rejected_count": 0, "threshold_p": 0.0}
    validated: list[tuple[str, float]] = []
    for fid, pv in p_values:
        pvf = _check_finite_real(f"p_value[{fid!r}]", pv)
        if pvf < 0.0 or pvf > 1.0:
            raise ValueError(f"Invalid p-value {pv!r}")
        validated.append((fid, pvf))
    ordered = sorted(validated, key=lambda x: x[1])
    k_star = 0
    thresh = 0.0
    for idx, (_, pv) in enumerate(ordered, start=1):
        crit = (idx / m) * af
        if pv <= crit:
            k_star = idx
            thresh = crit
    return {
        "m": m,
        "alpha": af,
        "rejected_ids": [fid for fid, _ in ordered[:k_star]],
        "rejected_count": k_star,
        "threshold_p": thresh,
    }


def sequential_evalue_guard(
    e_values: Iterable[float],
    alpha: float = DEFAULT_FDR_ALPHA,
) -> dict:
    """Optional-stopping-safe martingale wealth check via Ville's inequality.

    For nonnegative e-values with E_H0[E_t | F_{t-1}] <= 1, P_H0(sup_t prod E_t >= 1/alpha) <= alpha.
    """
    af = _check_finite_real("alpha", alpha)
    if af <= 0.0 or af > 1.0:
        raise ValueError(f"alpha must be finite in (0, 1], got {alpha!r}")
    log_wealth = 0.0
    max_log_wealth = 0.0
    steps = 0
    threshold = 1.0 / af
    log_thresh = math.log(threshold)
    crossed_step = None
    for idx, ev in enumerate(e_values, start=1):
        evf = _check_finite_real(f"e_value[{idx}]", ev)
        if evf < 0.0:
            raise ValueError(f"e-value must be >= 0, got {ev!r}")
        steps = idx
        if evf == 0.0:
            log_wealth = float("-inf")
            break
        log_wealth += math.log(evf)
        if log_wealth > max_log_wealth:
            max_log_wealth = log_wealth
        if crossed_step is None and log_wealth >= log_thresh:
            crossed_step = idx
    return {
        "steps": steps,
        "alpha": af,
        "threshold_wealth": threshold,
        "max_wealth": math.exp(min(max_log_wealth, 700.0)),
        "crossed_null_reject": crossed_step is not None,
        "crossed_step": crossed_step,
    }


@dataclass(frozen=True)
class RampPoint:
    width: int
    depth: int
    compute_cost: float
    total_forks: int
    unique_residuals: int
    novel_hits: int
    marginal_trials: int


def find_knee_and_lock_dials(
    ramp: Sequence[RampPoint],
    h_floor_bits: float = H_FLOOR_BITS,
    min_samples: int = DEFAULT_MIN_SAMPLES_FOR_STOP,
    fdr_alpha: float = DEFAULT_FDR_ALPHA,
    tail_reserve_frac: float = DEFAULT_TAIL_RESERVE_FRAC,
) -> dict:
    """Zero-assumption Kneedle max-curvature detector intersected with 0.25-bit floor.

    1. Filters ramp points to those passing the rolling 0.25-bit entropy floor.
    2. Sorts feasible points by compute_cost and computes normalized Kneedle
       distance above the chord connecting min-cost to max-cost feasible points
       on (compute_cost, unique_residuals).
    3. Locks preset_dials.json with certifies_zero_unknowns = False.
    """
    if not ramp:
        raise ValueError("Empty calibration ramp")
    _check_finite_real("fdr_alpha", fdr_alpha)
    if fdr_alpha <= 0.0 or fdr_alpha > 1.0:
        raise ValueError(f"fdr_alpha must be in (0, 1], got {fdr_alpha!r}")

    evaluated = []
    feasible = []
    for pt in ramp:
        cost_f = _check_finite_real("compute_cost", pt.compute_cost)
        if cost_f < 0.0:
            raise ValueError(f"compute_cost must be >= 0, got {pt.compute_cost!r}")
        dec = evaluate_entropy_circuit_breaker(
            novel_hits=pt.novel_hits,
            trials=pt.marginal_trials,
            h_floor_bits=h_floor_bits,
            min_samples=min_samples,
        )
        # Never allow 0-trial untested ramp points to pass knee selection!
        passes = dec.continue_splitting and pt.marginal_trials > 0
        rec = {
            **asdict(pt),
            "h_marg_bits": round(dec.h_hat_bits, 5),
            "h_upper_bits": round(dec.h_upper_bits, 5),
            "p_novel": round(dec.p_hat, 5),
            "passes_floor": passes,
            "circuit_reason": dec.reason,
            "residuals_per_cost": round(pt.unique_residuals / max(cost_f, 1e-9), 5),
        }
        evaluated.append(rec)
        if passes:
            feasible.append(rec)

    if not feasible:
        raise RuntimeError("No ramp point cleared the 0.25-bit entropy floor")

    feasible.sort(key=lambda r: (r["compute_cost"], r["width"], r["depth"]))

    # Kneedle normalized chord distance on (x=compute_cost, y=unique_residuals)
    if len(feasible) <= 2:
        chosen = max(feasible, key=lambda r: (r["unique_residuals"], -r["compute_cost"]))
        for r in feasible:
            r["kneedle_score"] = 1.0 if r is chosen else 0.0
    else:
        xs = [r["compute_cost"] for r in feasible]
        ys = [float(r["unique_residuals"]) for r in feasible]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        dx = max(x_max - x_min, 1e-12)
        dy = max(y_max - y_min, 1e-12)
        best_score = -1e9
        chosen = feasible[0]
        for r in feasible:
            xn = (r["compute_cost"] - x_min) / dx
            yn = (float(r["unique_residuals"]) - y_min) / dy
            score = yn - xn
            r["kneedle_score"] = round(score, 6)
            if score > best_score:
                best_score = score
                chosen = r

    return {
        "schema": "falsicluster_preset_dials_v1",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "certifies_zero_unknowns": False,
        "invariants": {
            "h_floor_bits": h_floor_bits,
            "p_floor_low": round(P_FLOOR_LOW, 6),
            "p_floor_high": round(P_FLOOR_HIGH, 6),
            "min_samples_for_stop": min_samples,
            "tail_reserve_frac": tail_reserve_frac,
            "fdr_alpha": fdr_alpha,
            "require_class0_exec_spec": True,
            "require_predicate_dedup": True,
        },
        "locked_preset_dials": {
            "width_W_star": chosen["width"],
            "depth_D_star": chosen["depth"],
            "expected_h_marg_bits": chosen["h_marg_bits"],
            "expected_p_novel": chosen["p_novel"],
            "kneedle_score": chosen["kneedle_score"],
            "unique_residuals_at_knee": chosen["unique_residuals"],
            "compute_cost_at_knee": chosen["compute_cost"],
        },
        "ramp_evaluation": evaluated,
    }


def run_synthetic_calibration_sim(seed: int = 20261211) -> dict:
    """Deterministic synthetic ramp proving the knee-finder + 0.25-bit floor
    locks before the exponential redundancy cliff without peeking at real data.
    """
    rng = random.Random(seed)
    ramp: list[RampPoint] = []
    # True underlying distinct failure modes in synthetic world = 42.
    # Deeper/wider sampling decays novelty rate exponentially past D=2, W=16.
    true_modes = 42
    for depth in (1, 2, 3):
        for width in (2, 4, 8, 16, 32):
            trials = max(36, width * (2 ** (depth - 1)) * 4)
            # Novelty probability drops sharply with depth and excess width
            p_true = 0.42 * (0.48 ** (depth - 1)) * math.exp(-max(0, width - 8) / 14.0)
            if depth == 3 and width >= 16:
                p_true = min(p_true, 0.015)  # Deliberate redundancy cliff (<4.17%)
            hits = sum(1 for _ in range(trials) if rng.random() < p_true)
            # Saturating unique-residual curve (diminishing returns)
            raw_yield = true_modes * (1.0 - math.exp(-0.025 * (width * (1.6 ** (depth - 1)))))
            unique_res = min(true_modes, max(1, int(round(raw_yield))))
            cost = float(width * (2.4 ** (depth - 1)))
            ramp.append(
                RampPoint(
                    width=width,
                    depth=depth,
                    compute_cost=round(cost, 3),
                    total_forks=trials,
                    unique_residuals=unique_res,
                    novel_hits=hits,
                    marginal_trials=trials,
                )
            )
    result = find_knee_and_lock_dials(ramp)
    result["calibration_source"] = f"synthetic_monte_carlo_seed_{seed}"
    return result


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Guided Falsicluster Sieve & Knee-Finder")
    ap.add_argument("--calibrate-sim", action="store_true", help="Run synthetic knee calibration")
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    if args.calibrate_sim:
        res = run_synthetic_calibration_sim(seed=args.seed)
        payload = json.dumps(res, indent=2) + "\n"
        if args.out is not None:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(payload, encoding="utf-8")
        else:
            print(payload, end="")
        return 0

    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
