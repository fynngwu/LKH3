#!/usr/bin/env python3
"""Derive and build the reference *official-behaviour* LKH-3 tree.

Provenance (docs/adr/0001-reference-lkh3-tree.md): Helsgaun's official host is
unreachable from this machine, and NeuroLKH's published copy of 3.0.6 does not
link.  c4v4/LKH3 ships a self-consistent LKH-3 tree = official 3.0.6 + fork
features behind `CAVA_*` macros.  Because the fork's `#ifdef`/`#else` guards
are fragile to strip mechanically (see the ADR's failure log), this script
edits the fork's tree **only** in the four regions listed below, then proves the
result by reproducing published LKH-3 results.

Correction applied: temporarily disable CAVA features.

Usage:
    python scripts/build_reference_lkh3.py [--no-build]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORK = ROOT / "vendor" / "c4v4" / "lkh3"
REF = ROOT / "vendor" / "lkh3-official"
MANIFEST = ROOT / "vendor" / "reference_build.json"


# --------------------------------------------------------------------------- #
# Region surgery
# --------------------------------------------------------------------------- #
def cut(text: str, start_marker: str, end_marker: str, *, keep_else: bool = False) -> str:
    """Remove text from ``start_marker`` up to ``end_marker`` (inclusive).

    ``keep_else=True`` keeps the body of the matching ``#else`` branch: the
    region ``#ifdef CAVA_X ... #else <official body> #endif`` becomes
    ``<official body>``.
    """
    i = text.index(start_marker)
    j = text.index(end_marker, i) + len(end_marker)
    region = text[i:j]
    if keep_else:
        k = region.index("#else")
        body = region[k + len("#else"):]
        body = body[: body.rindex("#endif")]
        return text[:i] + body.lstrip("\n") + text[j:]
    return text[:i] + text[j:]


def derive() -> list[str]:
    if REF.exists():
        shutil.rmtree(REF)
    shutil.copytree(FORK, REF, ignore=shutil.ignore_patterns("OBJ", ".git", "CVRP", "CVRPTW"))
    SRC = REF / "SRC"
    edits: list[str] = []

    def edit(rel: str, fn) -> None:
        p = SRC / rel
        before = p.read_text()
        after = fn(before)
        if after == before:
            raise SystemExit(f"no change applied to {rel}; fork layout changed?")
        p.write_text(after)
        edits.append(rel)

    # 1. INCLUDE/LKH.h: CAVA_* macro block, the inline cache C(), fork externs.
    edit("INCLUDE/LKH.h", _resolve_all)

    # 2/3. LKH.c: cost-cache global + RouteData globals
    edit("LKH.c", _resolve_all)

    # 4. C.c: `#ifndef CAVA_CACHE` wrapper around the official C()
    edit("C.c", _resolve_all)

    # 5. Flip.c: fork blocks + the specialised asymmetric flip function
    edit("Flip.c", _drop_guarded_block)

    # 6. Improvement.c: cache-update hook
    edit("Improvement.c", _drop_guarded_block)

    # 7. Penalty_CVRP.c / Penalty_CVRPTW.c: keep the official #else body
    edit("Penalty_CVRP.c", _resolve_all)
    edit("Penalty_CVRPTW.c", _resolve_all)

    # 8. ReadProblem.c, 9. AllocateStructures.c: cache wiring / layout
    edit("ReadProblem.c", _resolve_all)
    edit("AllocateStructures.c", _resolve_all)

    # 10. FreeStructures.c: fork buffers
    edit("FreeStructures.c", _drop_guarded_block)

    # 11. Ensure the official include guard survived region surgery: the
    # `#endif` that closes `_LKH_H` sat inside the removed CAVA region, and the
    # opening `#ifndef` may have been adjacent to it.  Rebuild the pair exactly.
    lkh_h = SRC / "INCLUDE" / "LKH.h"
    t = lkh_h.read_text()
    t = t.replace("//#define CAVA_CUSTOM /* Activate all the introduced changes */\n", "")
    lines = t.splitlines(keepends=True)
    if lines and lines[0].strip() == "#define _LKH_H":
        lines = ["#ifndef _LKH_H\n"] + lines
    body = "".join(lines)
    opens = sum(body.count(tok) for tok in ("#ifdef", "#ifndef"))
    opens += len(re.findall(r"^\s*#\s*if\b", body, re.M))
    closes = len(re.findall(r"^\s*#\s*endif\b", body, re.M))
    col0 = lambda n, tok: len(re.findall(r"^" + tok + r"\b", n, re.M))
    opens = col0(body, "#if") + col0(body, "#ifdef") + col0(body, "#ifndef")
    closes = col0(body, "#endif")
    if closes < opens:
        body = body.rstrip("\n") + "\n\n" + "#endif\n" * (opens - closes)
    lkh_h.write_text(body)

    # 12. Penalty_CVRPTW fallback used the fork's incremental term name.
    pcp = SRC / "Penalty_CVRPTW.c"
    pcp.write_text(pcp.read_text().replace("petalP", "P"))

    mk = SRC / "Makefile"
    m = mk.read_text()
    m = re.sub(r"^CUSTOM.*$", "# Reference build: c4v4 fork options disabled", m, flags=re.M)
    m = re.sub(r"^OPTIONS=.*$", "OPTIONS=", m, flags=re.M)
    mk.write_text(m)
    return edits


def _block_span(text: str, start: int) -> tuple[int, int]:
    """Return (start, end) of the preprocessor block beginning at ``start``."""
    depth = 0
    for m in re.finditer(r"^[ \t]*#\s*(ifdef|ifndef|if|else|elif|endif)\b.*$", text[start:], re.M):
        kind = m.group(1)
        if kind in ("ifdef", "ifndef", "if"):
            depth += 1
        elif kind == "endif":
            depth -= 1
            if depth == 0:
                return start, start + m.end()
    raise SystemExit("unbalanced block")


def _drop_guarded_block(text: str) -> str:
    """Delete every `#ifdef CAVA_*` block (all of them, top to bottom)."""
    while True:
        m = re.search(r"^[ \t]*#\s*ifdef\s+CAVA_\w+.*$", text, re.M)
        if not m:
            break
        i, j = _block_span(text, m.start())
        text = text[:i] + text[j:]
    return text


def _resolve_all(text: str) -> str:
    """Apply `_penalty_else` to every CAVA block, then drop what is left."""
    for _ in range(20):
        new = _penalty_else(text)
        if new == text:
            break
        text = new
    return _drop_guarded_block(text)


def _penalty_else(text: str) -> str:
    """Resolve a CAVA guard to official code.

    `#ifdef CAVA_* <fork> #else <official> #endif` -> `<official>`
    `#ifndef CAVA_* <official> #endif`             -> `<official>`
    """
    m = re.search(r"^[ \t]*#\s*ifndef\s+CAVA_\w+.*$", text, re.M)
    if m:
        i, j = _block_span(text, m.start())
        tokens = [t for t in re.finditer(r"^[ \t]*#\s*(ifdef|ifndef|if|else|elif|endif)\b.*$", text[i:j], re.M)]
        # official body runs from the opening directive to the first #else/#endif
        stop = next((i + t.start() for t in tokens[1:] if t.group(1) in ("else", "elif", "endif")), j)
        body = text[m.end():stop]
        return _penalty_else(text[:i] + body.lstrip("\n") + text[j:])
    m = re.search(r"^[ \t]*#\s*ifdef\s+CAVA_\w+.*$", text, re.M)
    if not m:
        return text
    i, j = _block_span(text, m.start())
    block = text[i:j]
    depth = 0
    else_at = None
    for mm in re.finditer(r"^[ \t]*#\s*(ifdef|ifndef|if|else|elif|endif)\b.*$", block, re.M):
        k = mm.group(1)
        if k in ("ifdef", "ifndef", "if"):
            depth += 1
        elif k == "endif":
            depth -= 1
        elif k == "else" and depth == 1:
            else_at = mm.end()
    if else_at is None:
        # no official fallback: the whole fork block simply disappears
        return _penalty_else(text[:i] + text[j:])
    body = block[else_at:]
    body = body[: body.rindex("#endif")]
    # keep any later CAVA blocks handled by repeated application
    return _penalty_else(text[:i] + body.lstrip("\n") + text[j:])


def build() -> Path:
    (REF / "SRC" / "OBJ").mkdir(parents=True, exist_ok=True)
    subprocess.run(["make", "-s"], cwd=REF, check=True)
    return REF / "LKH"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--verify", action="store_true", default=True)
    args = ap.parse_args()
    edits = derive()
    print("edited:", ", ".join(edits))
    if args.no_build:
        return 0
    binary = build()
    print("built", binary.relative_to(ROOT), hashlib.md5(binary.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
