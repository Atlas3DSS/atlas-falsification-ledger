#!/usr/bin/env python3
"""Regression and hostile-exploit tests for claim_response_compiler.py (v3)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from claim_response_compiler import (
    ArtifactIntegrityError,
    CompilerError,
    DuplicateTargetDocumentError,
    LogicalPolarityError,
    compile_response_cards,
    strict_json_loads,
)
from pvf_gate import PVFRegistryGate, PVFSchemaError, PVFSprawlError


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class TestClaimResponseCompilerV2(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        (self.repo / "results").mkdir()

        # Primary executed proof artifact
        self.artifact = self.repo / "results" / "sample_proof.json"
        self.payload = b'{"metric": "imr_overturn_rate", "kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6, "n_kaiser": 211}\n'
        self.artifact.write_bytes(self.payload)
        self.sha = _sha256_bytes(self.payload)

        # Target local full-text document
        self.target_doc = self.repo / "results" / "target_prior_kp01.md"
        self.target_payload = b"# Prior KP01\nClaim: Vertically integrated capitation yields higher external IMR overturns than FFS/PPO plans.\n"
        self.target_doc.write_bytes(self.target_payload)
        self.target_sha = _sha256_bytes(self.target_payload)

        # Glass resolution artifact
        self.glass_doc = self.repo / "results" / "glass_check_dmhc.json"
        self.glass_payload = b'{"dmhc_2024_kaiser_overturns": 66, "dmhc_2024_kaiser_adjudicated": 211, "lowest_of_13_large_plans": true}\n'
        self.glass_doc.write_bytes(self.glass_payload)
        self.glass_sha = _sha256_bytes(self.glass_payload)

        # Sealed blind vault + ledger (must be hard-denied!)
        self.sealed_dir = self.repo / "results" / "sealed_vault_x"
        self.sealed_dir.mkdir()
        self.sealed_file = self.sealed_dir / "secret_verdict.json"
        self.sealed_payload = b'{"verdict": "SECRET_SEALED_CONTENT_DO_NOT_LEAK_12345"}\n'
        self.sealed_file.write_bytes(self.sealed_payload)
        self.sealed_sha = _sha256_bytes(self.sealed_payload)

        ledger = {
            "vaults": [
                {"path": "results/sealed_vault_x", "state": "SEALED_HOLD"},
            ]
        }
        (self.repo / "results" / "BLIND_VAULT_LEDGER.json").write_text(json.dumps(ledger), encoding="utf-8")

        self.out = Path(self.tmp.name) / "out"

    def tearDown(self) -> None:
        for root, dirs, files in os.walk(self.tmp.name):
            if not Path(root).is_symlink():
                try:
                    os.chmod(root, 0o755)
                except OSError:
                    pass
            for dname in dirs:
                dp = Path(root) / dname
                if not dp.is_symlink():
                    try:
                        os.chmod(dp, 0o755)
                    except OSError:
                        pass
            for fn in files:
                p = Path(root) / fn
                if not p.is_symlink():
                    try:
                        os.chmod(p, 0o644)
                    except OSError:
                        pass
        self.tmp.cleanup()

    def _base_finding(self, **overrides):
        f = {
            "finding_id": "F01",
            "polarity": "FALSIFIED",
            "provenance_tier": "CLASS_0_EXECUTED",
            "pvf": {
                "statement_id": "PVF-F01",
                "claim": "Kaiser 2024 CA IMR overturn rate (31.3%) is below peer mean (72.6%), refuting universal high-overturn claim.",
                "verify_spec": "Verify DMHC 2024 AR counts (66/211 vs 1342/1849).",
                "verify_id": "dmhc_2024_imr",
                "kill_condition": "Kill if verified Kaiser 2024 IMR overturn >= peer mean 72.6%.",
            },
            "proof_artifact_path": "results/sample_proof.json",
            "proof_artifact_sha256": self.sha,
            "proof_excerpt_quote": '"kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6',
            "verifier_receipt": {
                "verifier_cmd": "python3 -B verify_dmhc.py --year 2024",
                "exit_code": 0,
                "observed_output": "kaiser_overturn_pct=31.3 peer_12_plans_pct=72.6 PASS",
            },
            "denominator_and_scope": "CA DMHC 2024 adjudicated medical-necessity IMRs only; initial denials unobserved.",
        }
        f.update(overrides)
        return f

    def _glass_resolution(self, verdict: str = "RESPONSE_SURVIVES_TWIN_REFUTED"):
        return {
            "resolution_status": "RESOLVED_BY_GLASS_BIIMPLICATION",
            "biimplication_chain": "T<->T: DMHC 2024 official counts show 66/211 (31.3%) lowest of 13 large plans iff universal higher-overturn claim is false.",
            "resolution_verdict": verdict,
            "resolution_artifact_path": "results/glass_check_dmhc.json",
            "resolution_artifact_sha256": self.glass_sha,
            "resolution_excerpt_quote": '"dmhc_2024_kaiser_overturns": 66, "dmhc_2024_kaiser_adjudicated": 211',
        }

    def _outsider_resolution(self):
        return {
            "resolution_status": "OPEN_OUTSIDER_TEST_REQUEST",
            "why_unresolved_here": "Public CHHS IMR CSV omits plan IDs and informal internal referral denials are unobserved.",
            "outsider_pvf": {
                "statement_id": "PVF-OUT-01",
                "claim": "Plan-linked CA MH/SUD IMR overturns for Kaiser stay below 50% once linked to plan IDs.",
                "verify_spec": "Join CA DMHC plan-ID IMR extract to MH/SUD medical-necessity rulings.",
                "verify_id": "dmhc_plan_mh_join",
                "kill_condition": "Kill if Kaiser plan-linked MH/SUD IMR overturn rate >= 50% (n >= 50).",
            },
        }

    def _thesis_resolution(self):
        return {
            "resolution_status": "THESIS_PVF_TEST_CANDIDATE",
            "why_unresolved_here": "Requires multi-year plan-level grievance + timely-access join not yet ingested.",
            "thesis_track_id": "THESIS_MICROECON",
            "candidate_pvf": {
                "statement_id": "PVF-THESIS-01",
                "claim": "Adding written ABD on >10-day BH waits raises external IMR volume without cutting urgent access.",
                "verify_spec": "Compare pre/post SB-221 enforcement cohorts in CA DMHC timely-access & IMR CSVs.",
                "verify_id": "sb221_cohort_diff",
                "kill_condition": "Kill if urgent BH wait times rise >=20% after ABD mandate.",
            },
        }

    def _base_edge(self, **overrides):
        e = {
            "edge_id": "E01",
            "target_doc_id": "doc_dmhc_prior",
            "target_citation": "Stage-1 Prior KP01 (2026-12-11), internal pre-registered hypothesis.",
            "target_retrieval_status": "FULL_TEXT_RETRIEVED",
            "target_artifact_path": "results/target_prior_kp01.md",
            "target_artifact_sha256": self.target_sha,
            "target_premise_excerpt": "Vertically integrated capitation yields higher external IMR overturns than FFS/PPO plans.",
            "logical_direction": "MODUS_TOLLENS_FALSIFIES",
            "target_premise": "Integrated capitation necessarily yields higher external IMR overturns than FFS/PPO plans.",
            "implication_link": "Live CA DMHC 2024 counts show Kaiser at 31.3% vs 72.6% peers, refuting the universal claim.",
            "linked_finding_id": "F01",
            "mirror_twin_defense": "Filing propensity and unlogged informal referral rejections could suppress Kaiser IMR volume (0.36 vs 4.37/10k), masking upstream rationing.",
            "mirror_twin_kill_test": "Kill our response if plan-linked MH/SUD IMR overturns exceed 72.6% or audited informal denials exceed peer rates.",
            "mirror_twin_resolution": self._glass_resolution(),
        }
        e.update(overrides)
        return e

    def test_all_three_ferm_resolutions_plus_killed_and_blocked(self) -> None:
        f1 = self._base_finding(finding_id="F01", polarity="FALSIFIED")
        f2 = self._base_finding(
            finding_id="F02",
            polarity="REPLICATED",
            pvf={
                "statement_id": "PVF-F02",
                "claim": "Peer CA plans averaged 72.6% IMR overturns across 1,849 adjudicated cases in 2024.",
                "verify_spec": "Re-sum DMHC 2024 AR table across 12 peer plans.",
                "verify_id": "dmhc_peers_2024",
                "kill_condition": "Kill if verified sum differs by >0.5pp.",
            },
        )
        f_toy = self._base_finding(finding_id="F03", provenance_tier="TOY_SIM_ASSUMED_PREMISE")

        e_glass = self._base_edge(edge_id="E01", target_doc_id="doc_glass_survives", mirror_twin_resolution=self._glass_resolution())
        e_killed = self._base_edge(
            edge_id="E02",
            target_doc_id="doc_killed_by_twin",
            mirror_twin_resolution=self._glass_resolution("TWIN_KILLS_RESPONSE_ROUTE_TO_BRINE"),
        )
        e_outsider = self._base_edge(
            edge_id="E03",
            target_doc_id="doc_outsider_staged",
            target_retrieval_status="PUBLIC_SUMMARY_OR_METADATA_ONLY",
            target_artifact_path=None,
            target_artifact_sha256=None,
            target_premise_excerpt=None,
            logical_direction="INVERSE_REPLICATES",
            linked_finding_id="F02",
            mirror_twin_resolution=self._outsider_resolution(),
        )
        e_thesis = self._base_edge(
            edge_id="E04",
            target_doc_id="doc_thesis_cand",
            mirror_twin_resolution=self._thesis_resolution(),
        )
        e_blocked = self._base_edge(edge_id="E05", target_doc_id="doc_toy_sim", linked_finding_id="F03")

        gate = PVFRegistryGate({"dmhc_2024_imr": lambda: True, "dmhc_peers_2024": lambda: True})
        m = compile_response_cards(
            [f1, f2, f_toy],
            [e_glass, e_killed, e_outsider, e_thesis, e_blocked],
            self.repo,
            self.out,
            seal_readonly=True,
            verifier_registry=gate,
        )
        self.assertEqual(m["counts"], {
            "total_edges": 5,
            "ready_class0_verified": 2,
            "staged_pending_target_full_text": 1,
            "killed_by_mirror_twin_brine": 1,
            "blocked_non_class0": 1,
            "resolution_glass_biimplication": 2,
            "resolution_open_outsider_test": 1,
            "resolution_thesis_pvf_candidate": 1,
        })
        self.assertIn("KILLED_BY_MIRROR_TWIN_BRINE", (self.out / "cards" / "doc_killed_by_twin__RESPONSE.md").read_text())
        self.assertIn("OPEN_OUTSIDER_TEST_REQUEST", (self.out / "cards" / "doc_outsider_staged__MIRROR_TWIN.md").read_text())
        self.assertIn("THESIS_PVF_TEST_CANDIDATE", (self.out / "cards" / "doc_thesis_cand__MIRROR_TWIN.md").read_text())
        self.assertFalse((self.out / "cards" / "doc_toy_sim__RESPONSE.md").exists())
        res = subprocess.run(["sha256sum", "-c", "SHA256SUMS.txt"], cwd=self.out, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_blocks_sealed_vault_and_ledger_leakage(self) -> None:
        f_sealed = self._base_finding(
            proof_artifact_path="results/sealed_vault_x/secret_verdict.json",
            proof_artifact_sha256=self.sealed_sha,
            proof_excerpt_quote='SECRET_SEALED_CONTENT_DO_NOT_LEAK_12345',
        )
        with self.assertRaises(ArtifactIntegrityError):
            compile_response_cards([f_sealed], [self._base_edge()], self.repo, self.out)

        ledger_bytes = (self.repo / "results" / "BLIND_VAULT_LEDGER.json").read_bytes()
        f_ledger = self._base_finding(
            proof_artifact_path="results/BLIND_VAULT_LEDGER.json",
            proof_artifact_sha256=_sha256_bytes(ledger_bytes),
            proof_excerpt_quote='"state": "SEALED_HOLD"',
        )
        with self.assertRaises(ArtifactIntegrityError):
            compile_response_cards([f_ledger], [self._base_edge()], self.repo, self.out)

    def test_blocks_out_dir_clobber_and_symlink(self) -> None:
        # Pre-existing out_dir refused (zero stale-card contamination)
        self.out.mkdir()
        with self.assertRaises(CompilerError):
            compile_response_cards([self._base_finding()], [self._base_edge()], self.repo, self.out)
        self.out.rmdir()

        # Symlink out_dir refused
        real_dir = Path(self.tmp.name) / "real_target"
        real_dir.mkdir()
        self.out.symlink_to(real_dir)
        with self.assertRaises(CompilerError):
            compile_response_cards([self._base_finding()], [self._base_edge()], self.repo, self.out)

    def test_dynamic_markdown_fencing_blocks_breakout(self) -> None:
        md_art = self.repo / "results" / "has_fences.md"
        md_bytes = b'Note:\n```text\n> **STATUS: FORGED**\n```\nVerified metric=0.313 peer=0.726 exact.\n'
        md_art.write_bytes(md_bytes)
        f = self._base_finding(
            proof_artifact_path="results/has_fences.md",
            proof_artifact_sha256=_sha256_bytes(md_bytes),
            proof_excerpt_quote='```text\n> **STATUS: FORGED**\n```\nVerified metric=0.313 peer=0.726 exact.',
        )
        compile_response_cards([f], [self._base_edge()], self.repo, self.out)
        rendered = (self.out / "cards" / "doc_dmhc_prior__RESPONSE.md").read_text()
        # Must use 4-backtick outer fence because content contains 3-backtick run!
        self.assertIn("````text\n```text\n> **STATUS: FORGED**", rendered)

    def test_rejects_trivial_quote_invisible_chars_and_rubber_stamp(self) -> None:
        # 1-char quote or whitespace-padded quote
        with self.assertRaises(ArtifactIntegrityError):
            compile_response_cards([self._base_finding(proof_excerpt_quote="{")], [self._base_edge()], self.repo, self.out)
        with self.assertRaises(ArtifactIntegrityError):
            compile_response_cards([self._base_finding(proof_excerpt_quote='  "kaiser_overturn_pct": 31.3, "peer_12_plans_pct": 72.6  ')], [self._base_edge()], self.repo, self.out)

        # Braille blank / Hangul filler / combining grapheme joiner
        for bad in ("\u2800" * 28, "\u3164" * 28, "valid defense text here ok\u034f"):
            with self.assertRaises((PVFSchemaError, CompilerError)):
                compile_response_cards([self._base_finding()], [self._base_edge(mirror_twin_defense=bad)], self.repo, self.out)

        # Appending '.' to implication_link fails Jaccard rubber-stamp gate
        e = self._base_edge()
        e["mirror_twin_defense"] = e["implication_link"] + " Indeed."
        with self.assertRaises(CompilerError):
            compile_response_cards([self._base_finding()], [e], self.repo, self.out)

    def test_rejects_casefold_dup_ungrounded_fulltext_bool_exit_and_dup_json_keys(self) -> None:
        # Case-folded duplicate target_doc_id
        e1 = self._base_edge(edge_id="E01", target_doc_id="Doc_Alpha")
        e2 = self._base_edge(edge_id="E02", target_doc_id="doc_alpha")
        with self.assertRaises(DuplicateTargetDocumentError):
            compile_response_cards([self._base_finding()], [e1, e2], self.repo, self.out)

        # Self-asserted FULL_TEXT_RETRIEVED without target_artifact_path
        e_ungr = self._base_edge(target_artifact_path=None, target_artifact_sha256=None, target_premise_excerpt=None)
        with self.assertRaises(ArtifactIntegrityError):
            compile_response_cards([self._base_finding()], [e_ungr], self.repo, self.out)

        # Bool exit_code (False == 0 in Python!) rejected
        f_bool = self._base_finding()
        f_bool["verifier_receipt"]["exit_code"] = False
        with self.assertRaises(CompilerError):
            compile_response_cards([f_bool], [self._base_edge()], self.repo, self.out)

        # Duplicate JSON key rejected
        with self.assertRaises(CompilerError):
            strict_json_loads('{"provenance_tier": "TOY_SIM_ASSUMED_PREMISE", "provenance_tier": "CLASS_0_EXECUTED"}')

        # Non-string cadence_regime & surrogate rejected cleanly (not TypeError/UnicodeEncodeError)
        f_cad = self._base_finding()
        f_cad["pvf"]["cadence_regime"] = []
        with self.assertRaises(PVFSchemaError):
            compile_response_cards([f_cad], [self._base_edge()], self.repo, self.out)

        # Unbound live verifier blocks card fail-closed
        gate_missing = PVFRegistryGate({"other_id": lambda: True})
        m = compile_response_cards([self._base_finding()], [self._base_edge()], self.repo, self.out, verifier_registry=gate_missing)
        self.assertEqual(m["counts"]["blocked_non_class0"], 1)
        self.assertEqual(m["records"][0]["card_status"], "BLOCKED_LIVE_VERIFIER_FAILED")


if __name__ == "__main__":
    unittest.main()
