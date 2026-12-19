#!/usr/bin/env python3
"""Pure-stdlib consistency checker for ledger_public.json, README.md links, merged trees, and SHA256SUMS.txt."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
from typing import Any, Dict, List

DEFAULT_ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", "__pycache__"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def _files(root: pathlib.Path) -> List[pathlib.Path]:
    return sorted(p for p in root.rglob("*") if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS))


def _sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_counts(root: pathlib.Path, ledger: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    if ledger.get("certifies_zero_unknowns") is not False:
        errs.append("certifies_zero_unknowns must be false")
    expect = ledger["prior_commit5_baseline_studies"] + ledger["commit6_new_audited_studies"]
    if len(ledger["audited_studies"]) != expect:
        errs.append(f"audited_studies {len(ledger['audited_studies'])} != {expect}")
    ids = [s["study_id"] for s in ledger["audited_studies"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate study_id")
    for fig in ledger["figures"]:
        if not (root / fig["public_path"]).is_file() or _sha(root / fig["public_path"]) != fig["sha256"]:
            errs.append(f"figure mismatch {fig['public_path']}")
    return errs


def check_merges(root: pathlib.Path, ledger: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    prov = json.loads((root / "MERGE_PROVENANCE.json").read_text(encoding="utf-8"))
    for m in prov["merges"]:
        base = root / m["ledger_path"]
        lines = [f"{_sha(p)}  {p.relative_to(base).as_posix()}" for p in _files(base)]
        digest = hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()
        if len(lines) != m["file_count"]:
            errs.append(f"{m['ledger_path']} file_count {len(lines)} != {m['file_count']}")
        if digest != m["manifest_sha256"]:
            errs.append(f"{m['ledger_path']} manifest digest mismatch")
    fb = ledger["ferm_falsified_bundles"]
    if fb["bundle_count"] != len(fb["bundles"]):
        errs.append("ferm bundle_count mismatch")
    for b in fb["bundles"]:
        if not (root / b["path"]).is_file():
            errs.append(f"missing bundle path {b['path']}")
    fm = ledger["frm_falsified_maybes"]
    reg = json.loads((root / fm["registry"]).read_text(encoding="utf-8"))
    if fm["entries"] != reg["entries"] or fm["entry_count"] != len(reg["entries"]):
        errs.append("frm entries differ from registries/frm-falsified-maybes/REGISTRY.json")
    return errs


def check_s0(ledger: Dict[str, Any]) -> List[str]:
    errs: List[str] = []
    seen = set()
    for e in ledger["s0_public_falsification_entries"]:
        if e["entry_id"] in seen:
            errs.append(f"duplicate {e['entry_id']}")
        seen.add(e["entry_id"])
        prov = e["source_provenance"]
        if not HEX64.match(prov["sha256"]) or prov["bytes"] <= 0:
            errs.append(f"bad provenance {e['entry_id']}")
        if not all(isinstance(v, bool) for v in e["gates"].values()):
            errs.append(f"non-boolean gate {e['entry_id']}")
        if e["gates"] and all(e["gates"].values()) != e["verdict"].startswith("PASSED"):
            errs.append(f"verdict does not match gates {e['entry_id']}")
    return errs


def check_links(root: pathlib.Path) -> List[str]:
    errs: List[str] = []
    text = (root / "README.md").read_text(encoding="utf-8")
    for target in LINK.findall(text):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
            continue
        if not (root / target.split("#", 1)[0]).exists():
            errs.append(f"broken README link {target}")
    return errs


def check_sums(root: pathlib.Path) -> List[str]:
    errs: List[str] = []
    listed: Dict[str, str] = {}
    for ln in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            digest, rel = ln.split("  ", 1)
            listed[rel] = digest
    actual = {p.relative_to(root).as_posix() for p in _files(root)}
    actual.discard("SHA256SUMS.txt")
    for rel in sorted(actual - set(listed)):
        errs.append(f"unlisted file {rel}")
    for rel in sorted(set(listed) - actual):
        errs.append(f"listed but absent {rel}")
    for rel in sorted(actual & set(listed)):
        if _sha(root / rel) != listed[rel]:
            errs.append(f"digest mismatch {rel}")
    return errs


def run(root: pathlib.Path = DEFAULT_ROOT) -> Dict[str, Any]:
    ledger = json.loads((root / "ledger_public.json").read_text(encoding="utf-8"))
    checks = {
        "counts": check_counts(root, ledger),
        "merges": check_merges(root, ledger),
        "s0_entries": check_s0(ledger),
        "readme_links": check_links(root),
        "sha256sums": check_sums(root),
    }
    return {"passed": not any(checks.values()), "errors": checks, "certifies_zero_unknowns": False}


if __name__ == "__main__":
    result = run(pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_ROOT)
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
