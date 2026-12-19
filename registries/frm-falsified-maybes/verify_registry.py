#!/usr/bin/env python3
"""Pure-stdlib verifier for the thin links-only frm-falsified-maybes registry."""
from __future__ import annotations

import getpass
import hashlib
import json
import os
import pathlib
import re
import socket
import types
from typing import Any, Dict, Iterable, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parent
APACHE2_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"

GENERIC_LEAK_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("abs_home_or_mount", re.compile(r"/(?:home|Users|mnt|root)/[A-Za-z0-9._-]+")),
    ("win_user_path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+")),
    ("rfc1918_ip", re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")),
    ("internal_gpu_job_id", re.compile(r"\bgpu-\d{8}T\d{6}Z-[0-9a-f]{8}\b")),
    ("internal_attest_id", re.compile(r"\batt-[0-9a-f]{8}\b")),
    ("vault_prefix_rule", re.compile(r"\bblind[-_][a-z0-9_-]+\b", re.IGNORECASE)),
    ("vault_suffix_rule", re.compile(r"\b[a-z0-9]+_blind(?:_[a-z0-9]+)?\b", re.IGNORECASE)),
)


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_identity_tokens() -> List[str]:
    raw = set()
    for getter in (getpass.getuser, socket.gethostname):
        try:
            v = getter()
            if v and len(v) >= 4:
                raw.add(v)
        except Exception:
            pass
    for k in ("USER", "LOGNAME", "HOSTNAME"):
        v = os.environ.get(k, "").strip()
        if v and len(v) >= 4:
            raw.add(v)
    try:
        hn = pathlib.Path.home().name
        if hn and len(hn) >= 4:
            raw.add(hn)
    except Exception:
        pass
    skip = {"root", "user", "admin", "runner", "ubuntu", "linux", "localhost", "build", "test"}
    return sorted(t for t in raw if t.lower() not in skip)


def _walk_consts(code_obj: types.CodeType) -> Iterable[str]:
    for c in code_obj.co_consts:
        if isinstance(c, types.CodeType):
            yield from _walk_consts(c)
        elif isinstance(c, str):
            yield c
        elif isinstance(c, bytes):
            yield c.decode("latin-1", errors="replace")
        elif isinstance(c, (tuple, frozenset)):
            for item in c:
                if isinstance(item, types.CodeType):
                    yield from _walk_consts(item)
                elif isinstance(item, str):
                    yield item


def count_four_word_metrics(text: str) -> Dict[str, int]:
    c_ws = len(text.split())
    stripped = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    stripped = re.sub(r"[#*_`>|~]", " ", stripped)
    return {
        "whitespace": c_ws,
        "md_stripped": len(stripped.split()),
        "regex_words": len(re.findall(r"\b\w+\b", stripped)),
        "hyphen_split": len([t for w in stripped.split() for t in re.split(r"[-–—/]+", w) if re.search(r"[A-Za-z0-9]", t)]),
    }


def scan_leaks(root: pathlib.Path = ROOT) -> Dict[str, List[str]]:
    id_pats = [(f"id_{i}", re.compile(r"\b" + re.escape(tok) + r"\b", re.IGNORECASE)) for i, tok in enumerate(runtime_identity_tokens())]
    hits: Dict[str, List[str]] = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts:
            continue
        rel = str(p.relative_to(root))
        txt = p.read_text(encoding="utf-8")
        found: List[str] = []
        for lbl, pat in (*GENERIC_LEAK_PATTERNS, *id_pats):
            m = pat.search(txt)
            if m:
                found.append(f"{lbl}:{m.group(0)[:48]}")
        if p.suffix == ".py":
            code = compile(txt, rel, "exec")
            for cs in _walk_consts(code):
                for lbl, pat in (*GENERIC_LEAK_PATTERNS, *id_pats):
                    m = pat.search(cs)
                    if m:
                        found.append(f"co_consts:{lbl}:{m.group(0)[:48]}")
        if found:
            hits[rel] = found
    return hits


def verify_sha256sums(root: pathlib.Path = ROOT) -> Dict[str, Any]:
    sums = root / "SHA256SUMS.txt"
    if not sums.is_file():
        return {"passed": False, "error": "Missing SHA256SUMS.txt"}
    listed = {}
    for ln in sums.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            d, rel = ln.split("  ", 1)
            listed[rel] = d
    expected = {
        str(p.relative_to(root))
        for p in sorted(root.rglob("*"))
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and p.name != "SHA256SUMS.txt"
    }
    missing = sorted(expected - set(listed))
    extra = sorted(set(listed) - expected)
    bad = [rel for rel, d in sorted(listed.items()) if not (root / rel).is_file() or sha256_file(root / rel) != d]
    return {"passed": not missing and not extra and not bad, "count": len(listed), "missing": missing, "extra": extra, "mismatched": bad}


def verify_all(root: pathlib.Path = ROOT) -> Dict[str, Any]:
    lic_ok = (root / "LICENSE").is_file() and sha256_file(root / "LICENSE") == APACHE2_SHA256
    subdirs = [p.name for p in root.iterdir() if p.is_dir() and p.name != ".git"]
    reg = json.loads((root / "REGISTRY.json").read_text(encoding="utf-8"))
    ids = [e["id"] for e in reg.get("entries", [])]
    ids_ok = ids == ["PRIOR_P01", "FM-01", "FM-02", "FM-03", "FM-04"] and reg.get("certifies_zero_unknowns") is False
    top_counts = count_four_word_metrics((root / "TOP_PAGE_SUMMARY.md").read_text(encoding="utf-8"))
    leaks = scan_leaks(root)
    sums = verify_sha256sums(root)
    passed = (
        lic_ok
        and not subdirs
        and ids_ok
        and all(v <= 400 for v in top_counts.values())
        and not leaks
        and sums["passed"]
    )
    return {
        "passed": passed,
        "license_apache2_ok": lic_ok,
        "unexpected_subdirs": subdirs,
        "registry_ids_ok": ids_ok,
        "top_page_word_counts": top_counts,
        "leaks": leaks,
        "sha256sums": sums,
        "certifies_zero_unknowns": False,
    }


def main() -> int:
    res = verify_all(ROOT)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
