# Bundle 01 — Literal-Zero, NaN, and Compiler Boundary Seams

**Status:** `PARTIAL_WITH_IRL_TEST` (unit-verified code patches shipped; manual literal-zero sentinel checklist rejected `11/12` in blind audit)

## Summary of Findings

Twelve blind boundary-seam audits (`#1329`, 4 seam classes × 3 stances) plus two independent meta-auditors (`M12_TRUE_TWIN`, `M12_FALSE_TWIN`) and prior hostile audits (`#1320`, `#1322`, `#1326`) exposed concrete zero, `NaN`, signed `-0.0`, `bool == int`, NUL-byte, and filesystem/Unicode failure shapes in deterministic verification scripts. Both opposing meta-auditors converged on the same action:

1. **Patch the concrete API/CLI boundary bugs.**
2. **Reject standing manual literal-zero sentinel checklists (`11/12` rejected `ADD_L0_ZERO_CANARY`).** Replace manual ceremony with a `< 1 s` automated Python `unittest` regression suite (`test_literal_zero_boundary_seams.py`).

## Exact Failure Shapes & Patched Mechanisms

| Module | Observed Failure Before Patch | Mechanism | Fix Verified in This Bundle |
|---|---|---|---|
| `falsicluster_sieve.py` | `benjamini_hochberg_fdr([("hi", 0.90), ("nan", nan), ("ok", 0.001)], alpha=0.05)` returned `rejected_count=3`, certifying `p=0.90` as FDR-rejected. | Inverted De Morgan guard (`pv < 0 or pv > 1`) passed `NaN`; `NaN` broke Timsort ordering. | Explicit `math.isfinite` check before sorting (`_check_finite_real`); rejects `NaN`/`Inf`/`bool` and `alpha <= 0`. |
| `falsicluster_sieve.py` | `sequential_evalue_guard([2.0], alpha=0.0)` raised `ZeroDivisionError`; `[nan, 1e6]` silently returned `crossed_null_reject=False`; `m=0` omitted `rejected_count`; `budget=0` admitted 1 tail slot; `RampPoint(..., marginal_trials=0)` won knee selection. | Missing `alpha > 0`, finite e-value, `max_routine_budget > 0`, and `marginal_trials > 0` preconditions. | Fail-closed validation across all statistical helpers; empty BH returns `rejected_count=0`; `budget=0` admits `0` slots. |
| `falsicluster_sieve.py` | Tail reserve scored by `severity * -log2(p_prior)` assigned `39.86` to `p_prior=0.0` and `29.90` to `p_prior=1e-9` vs. `6.31` for a real `p_prior=0.01` failure (`#1322` Probable, Verifiable, Falsifiable (PVF) card `PVF-PHILLIPS-1`), evicting `100%` of genuine `1%` collapses. | Surprisal diverges as `p -> 0`. | Replaced with expected catastrophic risk `p_prior * severity` and rejected `p_prior == 0.0` (`ZERO_PRIOR_UNREACHABLE_TAIL`). |
| `foveated_spike_card.py` | `FoveatedSpikeCard(seam="x == 0").seam_fingerprint()` and `seam="x != 0"` both hashed to `25df7d148802e07e`; `U+2800`/`U+3164`/`U+034F` bypassed validation; `-0.0` passed `_validate_finite_nonneg` and split `json.dumps` SHA-256 digests (`"-0.0"` vs. `"0.0"`). | `[^\W_]+` stripped comparison operators; invisible Unicode fillers were unblocked; `-0.0 >= 0.0` is `True` in IEEE-754. | `SEAM_TOKEN_RE` preserves `==`, `!=`, `<=`, `>=`, `<`, `>`, `&&`, `\|\|`; `FORBIDDEN_INVISIBLE_CHARS` blocked; `+ 0.0` canonicalizes `-0.0` to `+0.0`. |
| `pvf_gate.py` | `evaluate_cadence_world` entered an infinite loop on `total_cost_budget=NaN`, `machine_cost=1e-320`, and skipped world validation when `budget < machine_cost`; `content_sha256()` collided across field delimiters and omitted `validity_margin`/`cadence_regime`. | `spent + step <= budget` stays `False` under `NaN` or subnormal absorption; raw string concatenation allowed delimiter smuggling. | Finite positive cost checks, `MAX_CADENCE_STEPS` bound, explicit `VALID_WORLDS` check, and canonical length-framed JSON hashing over all 7 fields. |
| `claim_response_compiler.py` | `strict_json_loads` accepted `NaN`/`Infinity` (`CRC-15`); Cyrillic `\u0430/\u0435/\u043e` dropped anti-rubber-stamp Jaccard from `1.0000` to `0.0455` (`CRC-14`); hardlinks (`st_nlink > 1`) read sealed files; `allowed_roots=()` failed open; `BLIND_VAULT_LEDGER.json="[]"` crashed with `AttributeError`; `--seal` left output directories `0o755`; identical proof and glass SHA-256 passed circular resolution (`CRC-13`). | Missing `parse_constant`, script-mixing check, `st_nlink` check, non-empty `allowed_roots` guard, `0o555` directory seal, and proof-vs-glass SHA inequality. | Hardened in `v3`: rejects non-standard JSON constants, mixed Latin + Cyrillic/Greek text, hardlinks, non-object ledgers, empty `allowed_roots`, and circular glass hashes; seals directories `0o555`. |

## Unfixed Architectural Boundary (Remaining Failure Mode)

`PVFRegistryGate` in `pvf_gate.py` checks only `isinstance(stmt, PVFStatement)`, key membership for `verify_id`, and strict `bool` return from a zero-argument callable. It does **not** semantically bind the claim prose `P` or kill predicate `F` to the verifier body (`#1320 PVF-1`: `8/8` adversarial fabricated-claim exploits passed when given an arbitrary `lambda: True` or hijacked `verify_id`, while `7/20` valid `CLASS_0` hypotheses tripped the `494 B` net render cap, `numpy.bool`, or parameterized-callable limits). Do not use `PVFRegistryGate` alone as an anti-fabrication filter; semantic binding requires parameterized, payload-bound verifiers tied to raw data artifacts.

## Out-of-Bundle Literal-Zero Findings (`#1329` Context)

Three additional repository-specific literal-zero classes were confirmed in `#1329` outside these four standalone modules and are recorded for practitioners auditing similar pipelines:
- **Zero-byte / directory / `'0'*64` non-validating manifest checks:** checksum verifiers that check file mode `0o444` without checking `S_ISREG`, non-empty lines, and non-zero digests exit `0` on empty files, directories named `SHA256SUMS.txt`, or `'0'*64` placeholders.
- **Zero-token generation tautologies:** LLM evaluation validators that accept `--max-tokens 0`, empty token lists `[]`, and `False == 0` boolean coercion pass all gates on zero generated output.
- **NUL truncation across Python/SQLite boundaries:** strings containing `\x00` pass naive Python length checks while truncating silently at C-string boundaries in SQLite `LENGTH()`.

## Reproduction

Run all 29 unit tests in this bundle (Python 3 standard library only, zero external dependencies):

```sh
python3 -B -m unittest discover -s bundles/01_literal_zero_boundary_seams -p 'test_*.py' -v
```

## Open In-Real-Life (IRL) Test

Wire `test_literal_zero_boundary_seams.py` into a live CI harness on an independent codebase that runs statistical gating (Benjamini-Hochberg False Discovery Rate (BH-FDR) / e-values) or JSON/artifact validation, and inject a fuzz corpus of `{NaN, -0.0, 0, False, "", [], "\x00", U+2800, mixed-script homoglyphs, hardlinks}`. Measure real defects caught per engineering hour versus a manual pre-merge checklist. Kill the automated-fixture rule if manual checklists catch statistically significant defects missed by `< 1 s` boundary tests at lower human attention cost.
