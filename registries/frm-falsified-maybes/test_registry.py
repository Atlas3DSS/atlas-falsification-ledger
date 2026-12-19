#!/usr/bin/env python3
"""Pure-stdlib unit test suite for thin links-only frm-falsified-maybes registry."""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import verify_registry as VR


class TestFrmFalsifiedMaybes(unittest.TestCase):
    def test_01_apache2_license(self) -> None:
        lic = ROOT / "LICENSE"
        self.assertTrue(lic.is_file())
        self.assertEqual(VR.sha256_file(lic), VR.APACHE2_SHA256)

    def test_02_thin_links_only_no_subdirs(self) -> None:
        subdirs = [p.name for p in ROOT.iterdir() if p.is_dir() and p.name != ".git"]
        self.assertEqual(subdirs, [])

    def test_03_registry_entries_and_vivien_credit(self) -> None:
        reg = json.loads((ROOT / "REGISTRY.json").read_text(encoding="utf-8"))
        self.assertIs(reg["certifies_zero_unknowns"], False)
        self.assertTrue(reg["thin_links_only"])
        self.assertEqual([e["id"] for e in reg["entries"]], ["PRIOR_P01", "FM-01", "FM-02", "FM-03", "FM-04"])
        for md in ("README.md", "TOP_PAGE_SUMMARY.md"):
            txt = (ROOT / md).read_text(encoding="utf-8")
            self.assertIn("Vivien Cheng", txt)
            self.assertIn("Stanford Hazy Research", txt)
            self.assertIn("certifies_zero_unknowns: false", txt)

    def test_04_word_budget_leaks_and_checksums(self) -> None:
        rep = VR.verify_all(ROOT)
        self.assertTrue(rep["passed"], f"Verification failed: {rep}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
