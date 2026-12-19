#!/usr/bin/env python3
"""Automated <1s literal-zero, NaN, -0.0, bool, NUL, and compiler-v3 boundary-seam suite.

Replaces manual literal-zero sentinel checklists with deterministic CI regression guards covering
verified defects from the literal-zero (#1329), compiler-v2 (#1326 CRC-13..15), tail-reserve
(#1322 PVF-PHILLIPS-1), and gate/cadence (#1320) audits.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import claim_response_compiler as crc  # noqa: E402
import falsicluster_sieve as fs  # noqa: E402
import foveated_spike_card as fsc  # noqa: E402
import pvf_gate as pg  # noqa: E402


class TestLiteralZeroAndBoundarySeams(unittest.TestCase):
    def test_falsicluster_sieve_nan_alpha0_budget0_nul_and_phillips_tail(self) -> None:
        # NaN in p_values must raise ValueError BEFORE sorting (never certify p=0.90)
        with self.assertRaises(ValueError):
            fs.benjamini_hochberg_fdr([("hi", 0.90), ("nan", float("nan")), ("ok", 0.001)], alpha=0.05)
        with self.assertRaises(ValueError):
            fs.benjamini_hochberg_fdr([("ok", 0.01)], alpha=0.0)
        # Empty m=0 must include rejected_count=0
        empty_bh = fs.benjamini_hochberg_fdr([], alpha=0.05)
        self.assertEqual(empty_bh["rejected_count"], 0)

        # alpha=0.0 raises ValueError (not ZeroDivisionError); NaN e-value rejected
        with self.assertRaises(ValueError):
            fs.sequential_evalue_guard([2.0], alpha=0.0)
        with self.assertRaises(ValueError):
            fs.sequential_evalue_guard([float("nan"), 1e6], alpha=0.05)

        # PVF-PHILLIPS-1: p_prior=0.0 impossible strawman must not evict real 1% collapse
        real_1pct = fs.CandidateFork(
            fork_id="real_1pct",
            claim_id="C1",
            joint="scale_phase_boundary",
            polarity=-1,
            exec_kind="sat_tuple",
            target_dataset="ds",
            observable_var="v1",
            exec_spec="beta=0.20,rho=0.45",
            kill_criterion="loss > 0.5",
            p_prior=0.01,
            severity=1.0,
        )
        zero_strawman = fs.CandidateFork(
            fork_id="zero_straw",
            claim_id="C1",
            joint="scale_phase_boundary",
            polarity=-1,
            exec_kind="sat_tuple",
            target_dataset="ds",
            observable_var="v2",
            exec_spec="beta=0.99,rho=0.99",
            kill_criterion="loss > 0.9",
            p_prior=0.0,
            severity=1.0,
        )
        nul_fork = fs.CandidateFork(
            fork_id="nul_fork",
            claim_id="C1",
            joint="scale_phase_boundary",
            polarity=-1,
            exec_kind="sat_tuple",
            target_dataset="ds\x00evil",
            observable_var="v3",
            exec_spec="x = 123456",
            kill_criterion="x > 0",
            p_prior=0.5,
            severity=0.5,
        )
        out = fs.admit_cluster_forks(
            [real_1pct, zero_strawman, nul_fork],
            max_routine_budget=10,
            tail_reserve_frac=0.10,
        )
        self.assertEqual([x["fork_id"] for x in out["admitted_tail_reserve"]], ["real_1pct"])
        rejected_ids = dict(out["rejected_gate1"])
        self.assertIn("zero_straw", rejected_ids)
        self.assertIn("nul_fork", rejected_ids)

        # budget=0 must admit 0 routine and 0 tail slots
        out0 = fs.admit_cluster_forks([real_1pct], max_routine_budget=0, tail_reserve_frac=0.10)
        self.assertEqual(len(out0["admitted_routine"]), 0)
        self.assertEqual(len(out0["admitted_tail_reserve"]), 0)

        # 0-trial ramp point cannot win knee lock; impossible wilson(5, 0) raises
        with self.assertRaises(RuntimeError):
            fs.find_knee_and_lock_dials([fs.RampPoint(1, 1, 1.0, 0, 10, 0, 0)])
        with self.assertRaises(ValueError):
            fs.wilson_interval(5, 0)

    def test_foveated_spike_card_operator_fingerprint_invisibles_and_neg_zero(self) -> None:
        # Opposite comparison predicates must never share a seam fingerprint
        c_eq = fsc.FoveatedSpikeCard(spike="H=0.8", seam="x == 0", check="c", action="TEST", check_id="c1")
        c_ne = fsc.FoveatedSpikeCard(spike="H=0.8", seam="x != 0", check="c", action="TEST", check_id="c2")
        self.assertNotEqual(c_eq.seam_fingerprint(), c_ne.seam_fingerprint())

        # Invisible Unicode fillers rejected just like pvf_gate
        for ch in ("\u2800", "\u3164", "\u034f"):
            with self.assertRaises(fsc.CardSchemaError):
                fsc.FoveatedSpikeCard(spike=f"s{ch}", seam="a", check="c", action="TEST")

        # -0.0 normalized to +0.0 (avoiding json.dumps '-0.0' vs '0.0' hash split)
        self.assertEqual(str(fsc._validate_finite_nonneg("x", -0.0)), "0.0")
        # bool True == 1 rejected for integer strike caps
        with self.assertRaises(fsc.TelemetryError):
            fsc.SpikeCollarSession(max_strikes_per_seam=True)  # type: ignore[arg-type]

    def test_pvf_gate_cadence_nan_subnormal_world_and_canonical_hash(self) -> None:
        # NaN, subnormal step ratios, and unknown worlds with tiny budget must raise
        with self.assertRaises(ValueError):
            pg.evaluate_cadence_world("A_stationary_class0", 4, total_cost_budget=float("nan"))
        with self.assertRaises(ValueError):
            pg.evaluate_cadence_world("A_stationary_class0", 4, total_cost_budget=1.0, machine_cost=1e-320)
        with self.assertRaises(ValueError):
            pg.evaluate_cadence_world("", 4, total_cost_budget=0.5, machine_cost=1.0)
        with self.assertRaises(ValueError):
            pg.evaluate_cadence_world("A_stationary_class0", True)  # type: ignore[arg-type]

        # Delimiter collision and unhashed validity_margin / cadence_regime closed
        s1 = pg.PVFStatement("ID", "Claim.", "Spec.", "vid_a", "Kill.", validity_margin="margin_1")
        s2 = pg.PVFStatement("ID", "Claim.", "Spec.", "vid_a", "Kill.", validity_margin="margin_2")
        self.assertNotEqual(s1.content_sha256(), s2.content_sha256())

        s3 = pg.PVFStatement("ID", "Claim.", "Spec.", "vid_a", "Kill.", cadence_regime="PURE_MACHINE")
        s4 = pg.PVFStatement("ID", "Claim.", "Spec.", "vid_a", "Kill.", cadence_regime="PERIODIC_REFRESH")
        self.assertNotEqual(s3.content_sha256(), s4.content_sha256())

    def test_claim_response_compiler_v3_hardening(self) -> None:
        # CRC-15: strict_json_loads rejects NaN/Infinity
        with self.assertRaises(crc.CompilerError):
            crc.strict_json_loads('{"x": NaN}')
        with self.assertRaises(crc.CompilerError):
            crc.strict_json_loads('{"x": Infinity}')

        # Empty allowed_roots=() fails closed
        with self.assertRaises(crc.ArtifactIntegrityError):
            crc._validate_canonical_relpath("artifact", "etc/passwd", ())

        # CRC-14: mixed Latin + Cyrillic homoglyph rejected
        with self.assertRaises(crc.CompilerError):
            crc._check_no_mixed_confusable_scripts("defense", "every l\u0430rge plan h\u0430s equal rates")

        # CRC-15: TSV tab allowed in verbatim quote; NUL byte rejected
        self.assertEqual(crc._check_multiline_clean("q", "col1\tcol2\n1\t2"), "col1\tcol2\n1\t2")
        with self.assertRaises(crc.CompilerError):
            crc._check_multiline_clean("q", "col1\x00col2")

    def test_claim_response_compiler_crc13_hardlink_circular_glass_and_0555_seal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            (repo / "results").mkdir(parents=True)
            secret_dir = repo / "results" / "sealed_box"
            secret_dir.mkdir()
            secret_file = secret_dir / "payload.json"
            payload = b'{"secret_metric": 12345, "status": "sealed_vault_value"}\n'
            secret_file.write_bytes(payload)
            sha = hashlib.sha256(payload).hexdigest()

            (repo / "results" / "BLIND_VAULT_LEDGER.json").write_text(
                json.dumps({"vaults": [{"path": "results/sealed_box", "state": "SEALED_HOLD"}]}),
                encoding="utf-8",
            )

            # Hardlink pointing from allowed path into sealed file must be rejected (st_nlink > 1)
            hardlink_path = repo / "results" / "hardlinked_leak.json"
            os.link(secret_file, hardlink_path)
            denied, _, _ = crc._load_sealed_denylist(repo)
            with self.assertRaises(crc.ArtifactIntegrityError):
                crc._read_and_verify_artifact(
                    repo_root=repo,
                    rel_path="results/hardlinked_leak.json",
                    expected_sha=sha,
                    quote_name="q",
                    quote_raw='"secret_metric": 12345, "status": "sealed_vault_value"',
                    denied_paths=denied,
                    allowed_roots=("results",),
                )

            # Non-object ledger JSON ("[]") fails closed with ArtifactIntegrityError (not AttributeError)
            (repo / "results" / "BLIND_VAULT_LEDGER.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(crc.ArtifactIntegrityError):
                crc._load_sealed_denylist(repo)

            # Restore valid ledger and verify circular glass SHA-256 == proof SHA-256 is rejected
            (repo / "results" / "BLIND_VAULT_LEDGER.json").write_text(
                json.dumps({"vaults": []}), encoding="utf-8"
            )
            proof = repo / "results" / "proof.json"
            proof_bytes = b'{"kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6, "n": 211}\n'
            proof.write_bytes(proof_bytes)
            proof_sha = hashlib.sha256(proof_bytes).hexdigest()

            glass = repo / "results" / "glass.json"
            glass_bytes = b'{"dmhc_adjudicated": 211, "dmhc_overturns": 66, "rank_lowest": true}\n'
            glass.write_bytes(glass_bytes)
            glass_sha = hashlib.sha256(glass_bytes).hexdigest()

            finding = {
                "finding_id": "F01",
                "polarity": "FALSIFIED",
                "provenance_tier": "CLASS_0_EXECUTED",
                "pvf": {
                    "statement_id": "PVF-F01",
                    "claim": "Observed rate (31.3%) is below peer mean (72.6%).",
                    "verify_spec": "Check counts 66/211 vs 1342/1849.",
                    "verify_id": "check_counts",
                    "kill_condition": "Kill if verified rate >= 72.6%.",
                },
                "proof_artifact_path": "results/proof.json",
                "proof_artifact_sha256": proof_sha,
                "proof_excerpt_quote": '"kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6',
                "verifier_receipt": {
                    "verifier_cmd": "python3 -B verify.py",
                    "exit_code": 0,
                    "observed_output": "rate=31.3 peer=72.6 PASS",
                },
                "denominator_and_scope": "Adjudicated cases only.",
            }
            edge_circular = {
                "edge_id": "E01",
                "target_doc_id": "doc_1",
                "target_citation": "Prior doc.",
                "target_retrieval_status": "PUBLIC_SUMMARY_OR_METADATA_ONLY",
                "logical_direction": "MODUS_TOLLENS_FALSIFIES",
                "target_premise": "Integrated plans have higher external overturn rates.",
                "implication_link": "Counts show 31.3% vs 72.6% peers, refuting universal claim.",
                "linked_finding_id": "F01",
                "mirror_twin_defense": "Lower filing volume could mask informal denials outside external review.",
                "mirror_twin_kill_test": "Kill response if audited informal denials exceed peer rates.",
                "mirror_twin_resolution": {
                    "resolution_status": "RESOLVED_BY_GLASS_BIIMPLICATION",
                    "biimplication_chain": "T<->T: counts match iff universal claim fails.",
                    "resolution_verdict": "RESPONSE_SURVIVES_TWIN_REFUTED",
                    "resolution_artifact_path": "results/proof.json",
                    "resolution_artifact_sha256": proof_sha,
                    "resolution_excerpt_quote": '"kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6',
                },
            }
            with self.assertRaises(crc.ArtifactIntegrityError):
                crc.compile_response_cards([finding], [edge_circular], repo, Path(td) / "out_circ")

            # Distinct glass artifact compiles and --seal locks dirs to 0o555
            edge_ok = dict(edge_circular)
            edge_ok["mirror_twin_resolution"] = {
                "resolution_status": "RESOLVED_BY_GLASS_BIIMPLICATION",
                "biimplication_chain": "T<->T: distinct external glass table confirms counts.",
                "resolution_verdict": "RESPONSE_SURVIVES_TWIN_REFUTED",
                "resolution_artifact_path": "results/glass.json",
                "resolution_artifact_sha256": glass_sha,
                "resolution_excerpt_quote": '"dmhc_adjudicated": 211, "dmhc_overturns": 66',
            }
            out_sealed = Path(td) / "out_sealed"
            try:
                crc.compile_response_cards([finding], [edge_ok], repo, out_sealed, seal_readonly=True)
                self.assertEqual(stat.S_IMODE(out_sealed.stat().st_mode), 0o555)
                self.assertEqual(stat.S_IMODE((out_sealed / "cards").stat().st_mode), 0o555)
            finally:
                if out_sealed.exists():
                    os.chmod(out_sealed, 0o755)
                    cards_d = out_sealed / "cards"
                    if cards_d.exists():
                        os.chmod(cards_d, 0o755)
                        for p in cards_d.iterdir():
                            os.chmod(p, 0o644)
                    for p in out_sealed.iterdir():
                        if p.is_file():
                            os.chmod(p, 0o644)


if __name__ == "__main__":
    unittest.main()
