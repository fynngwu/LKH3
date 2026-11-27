"""The reference build must be the official-behaviour LKH-3, not the fork.

These are guard tests: if someone rebuilds vendor/lkh3-official from the wrong
tree, or a fork feature leaks in, the whole report's baseline changes.  They
check the *artifacts*, not the derivation script's internals.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "vendor" / "lkh3-official"
FORK = ROOT / "vendor" / "c4v4" / "lkh3"
LKH = REF / "LKH"

pytestmark = pytest.mark.skipif(not LKH.exists(), reason="reference LKH-3 not built")


def test_no_fork_symbols_in_reference_binary():
    out = subprocess.run(["nm", str(LKH)], capture_output=True, text=True).stdout
    assert "cava" not in out.lower(), "fork symbols leaked into the reference build"


def _code_only(text: str) -> str:
    """Strip /* */ and // comments; leftover fork prose is not fork code."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def test_no_cava_identifiers_in_reference_sources():
    offenders = [
        str(p.relative_to(REF)) for p in (REF / "SRC").rglob("*.c")
        # `_C` is fine: the official cache-macro reduces to `#define _C C`, and
        # LKH's own sources legitimately use `_C == C_EXPLICIT` as a distance
        # type test.  What must not survive is fork state and fork guards.
        if re.search(r"\bcava_|#\s*ifdef CAVA_|CAVA_(CACHE|PENALTY|FLIP|CUSTOM)",
                     _code_only(p.read_text(errors="replace")))
    ]
    assert offenders == []


def test_fork_tree_is_a_different_tree():
    """The two trees must not be byte-identical: that was a mid-setup accident."""
    diff = subprocess.run(["diff", "-rq", str(REF / "SRC"), str(FORK / "SRC")],
                          capture_output=True, text=True).stdout
    assert diff.strip(), "reference and fork source trees are identical"
    changed = [l for l in diff.splitlines() if "differ" in l]
    # the CAVA regions live in these files
    assert len(changed) >= 8


def test_reference_reproduces_published_tsp_optimum(tmp_path):
    """pr2392 -> 378032 (TSPLIB published optimum) is the smoke test."""
    import shutil

    shutil.copy(REF / "pr2392.tsp", tmp_path / "pr2392.tsp")
    (tmp_path / "p.par").write_text("PROBLEM_FILE = pr2392.tsp\nRUNS = 1\nSEED = 1\n")
    out = subprocess.run([str(LKH), "p.par"], cwd=tmp_path, capture_output=True,
                         text=True, timeout=900).stdout
    m = re.search(r"Cost\.min = (\d+)", out)
    assert m and int(m.group(1)) == 378032
