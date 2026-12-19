import json
import pathlib
import tempfile
import unittest

import check_ledger

ROOT = check_ledger.DEFAULT_ROOT


class CheckLedgerTests(unittest.TestCase):
    def test_repository_passes(self):
        result = check_ledger.run(ROOT)
        self.assertTrue(result["passed"], json.dumps(result["errors"], indent=2))

    def test_detects_broken_link_and_unlisted_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "README.md").write_text("[x](missing/file.md)\n[ok](#anchor)\n", encoding="utf-8")
            (root / "SHA256SUMS.txt").write_text("", encoding="utf-8")
            (root / "extra.txt").write_text("x", encoding="utf-8")
            self.assertEqual(check_ledger.check_links(root), ["broken README link missing/file.md"])
            self.assertIn("unlisted file extra.txt", check_ledger.check_sums(root))

    def test_detects_s0_provenance_defect(self):
        bad = {"s0_public_falsification_entries": [
            {"entry_id": "A", "verdict": "PASSED 1/1 gates", "gates": {"G": True},
             "source_provenance": {"sha256": "zz", "bytes": 1}}]}
        self.assertEqual(check_ledger.check_s0(bad), ["bad provenance A"])

    def test_detects_verdict_gate_mismatch(self):
        bad = {"s0_public_falsification_entries": [
            {"entry_id": "B", "verdict": "PASSED 1/2 gates", "gates": {"G1": True, "G2": False},
             "source_provenance": {"sha256": "0" * 64, "bytes": 1}}]}
        self.assertEqual(check_ledger.check_s0(bad), ["verdict does not match gates B"])


if __name__ == "__main__":
    unittest.main()
