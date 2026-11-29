#!/usr/bin/env python3
"""Build the Gate 0 source-control matrix and record full provenance.

All builds come from ONE source tree (c4v4/LKH3 at its published HEAD), so the
only variable between them is the set of ``CAVA_*`` optimisation macros.

What the tree actually allows (measured, see reports/phase2-gate0.md):

* It does **not** compile with no macro at all, although the c4v4 README says
  that is "the original version": ``Penalty_CVRPTW.c``'s ``#else`` body still
  assigns the fork's ``petalP`` (line 337, and one earlier use at 104).
* The macros are not four free switches: ``CAVA_CUSTOM`` defines
  ``CAVA_CACHE`` + ``CAVA_PENALTY``; ``CAVA_FLIP`` only compiles with
  ``TREE_TYPE = ONE_LEVEL_TREE``.
* The ``SRC/Makefile`` knobs are ignored when ``CFLAGS`` on the next line
  substitutes ``$(OPTIONS)`` at parse time -- flipping a knob line changes
  nothing concrete.

So the matrix is:

    origin    no CAVA_* macro, TWO_LEVEL_TREE      (needs ``repair_fallback``)
    cache     CAVA_CACHE only                       (needs ``repair_fallback``)
    penalty   CAVA_PENALTY + CAVA_CACHE, TWO_LEVEL   (= c4v4 lines 1-3)
    all       CAVA_CUSTOM, ONE_LEVEL_TREE            (= c4v4 default build)

``repair_fallback`` applies exactly the repair ``build_reference_lkh3.py``
uses to derive the reference tree, and each build records it.

usage:
    python scripts/build_control_versions.py [--versions ...] [--noopt]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORK = ROOT / "vendor" / "c4v4" / "lkh3"
REFERENCE = ROOT / "vendor" / "lkh3-official"
BUILDS = ROOT / "vendor" / "builds"
MANIFEST = BUILDS / "manifest.json"

# name -> (macros, tree type, repair fallback?, description)
VERSIONS = {
    "origin": ("", "TWO_LEVEL_TREE", True,
               "fork tree, every CAVA_* path compiled out"),
    "cache": ("-DCAVA_CACHE", "TWO_LEVEL_TREE", True,
              "cost-function cache only, official O(n) penalty"),
    # CAVA_PENALTY pulls the cache in through the code (Penalty_CVRP.c uses
    # cava_NodeCache), so naming CAVA_CACHE on the command line only triggers
    # "redefined" warnings: the official way is CAVA_CUSTOM with a two-level tree.
    "penalty": ("-DCAVA_CUSTOM -DCAVA_CACHE -DCAVA_PENALTY", "TWO_LEVEL_TREE", False,
                "incremental CVRP/CVRPTW penalty + cache (c4v4 lines 1-3)"),
    "all": ("-DCAVA_CUSTOM -DCAVA_PENALTY -DCAVA_CACHE -DCAVA_FLIP", "ONE_LEVEL_TREE", False,
            "c4v4 default: everything, including the one-level tree flip"),
}

KNOBS = {
    "CUSTOM": ("-DCAVA_CUSTOM", " Uncomment to activate all changes"),
    "CUSTOM_PENALTY": ("-DCAVA_PENALTY", " Uncomment to activate CVRP and CVRPTW penalty optimization"),
    "CUSTOM_CACHE": ("-DCAVA_CACHE", " Uncomment to activate the cost function cache optimization"),
    "CUSTOM_FLIP": ("-DCAVA_FLIP",
                    " Uncomment to activate the one-level tree Flip optimization (needs ONE_LEVEL_TREE)"),
}


# --------------------------------------------------------------------------- #
# source repair
# --------------------------------------------------------------------------- #
def repair_fallback(text: str) -> str:
    """Make the fork's `#else` fallback of Penalty_CVRPTW compile without macros.

    The fallback is the last of the three ``Penalty_CVRPTW()`` definitions in
    the file.  It expects the fork's incremental variables, which only exist
    under ``CAVA_PENALTY``; the ``petalP += MTSPMinSize - Size`` statement must
    accumulate into ``P`` instead.  Identical to the repair in
    ``build_reference_lkh3.py``.
    """
    lines = text.splitlines(keepends=True)
    starts = [i for i, l in enumerate(lines) if l.rstrip() == "GainType Penalty_CVRPTW()"]
    if not starts:
        raise SystemExit("Penalty_CVRPTW(): no definition found")
    begin = starts[-1]
    end = next(i for i in range(begin, len(lines)) if lines[i].startswith("}"))
    for i in range(begin, end + 1):
        if "petalP += MTSPMinSize" in lines[i]:
            lines[i] = lines[i].replace("petalP", "P")
    text = "".join(lines)
    return text.replace("GainType DemandSum, CostSum, P = 0, petalP;",
                        "GainType DemandSum, CostSum, P = 0;", 1)


REPAIRS = {"repair_fallback": repair_fallback}


# --------------------------------------------------------------------------- #
# makefile
# --------------------------------------------------------------------------- #
def makefile_for(macros: str, opt: str = "-O3", tree: str = "TWO_LEVEL_TREE") -> str:
    """The stock c4v4 ``SRC/Makefile`` with exactly the listed macros enabled."""
    lines = (FORK / "SRC" / "Makefile").read_text().splitlines()
    on = set(macros.split())
    out = []
    for line in lines:
        m = re.match(r"^#?(CUSTOM(_PENALTY|_CACHE|_FLIP)?)=", line)
        if m:
            flag, comment = KNOBS[m.group(1)]
            on_flag = flag in on
            out.append(f"{'' if on_flag else '#'}{m.group(1)}={flag} #{comment}")
            continue
        if line.startswith("TREE_TYPE"):
            out.append(f"TREE_TYPE = {tree}")
            continue
        if line.startswith("CFLAGS"):
            line = line.replace("-O3", opt, 1)
        out.append(line)
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- #
# bookkeeping
# --------------------------------------------------------------------------- #
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_commit(repo: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def source_hashes(src: Path) -> dict[str, str]:
    return {p.relative_to(src).as_posix(): sha256(p)
            for p in sorted(src.rglob("*.c")) + sorted(src.rglob("*.h"))}


def tree_digest(hashes: dict[str, str]) -> str:
    h = hashlib.sha256()
    for name in sorted(hashes):
        h.update(name.encode())
        h.update(hashes[name].encode())
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# build
# --------------------------------------------------------------------------- #
def build(name: str, src: Path, macros: str, opt: str = "-O3",
          tree: str = "TWO_LEVEL_TREE", repair: bool = False) -> dict:
    out = BUILDS / name
    out.mkdir(parents=True, exist_ok=True)
    sdir = src / "SRC"
    mk = sdir / "Makefile"
    original_mk = mk.read_text()
    makefile = makefile_for(macros, opt, tree)
    mk.write_text(makefile)

    repairs: list[str] = []
    originals: dict[str, str] = {}
    if repair:
        target = sdir / "Penalty_CVRPTW.c"
        originals[target.name] = target.read_text()
        target.write_text(repair_fallback(originals[target.name]))
        repairs.append("Penalty_CVRPTW.c: repair_fallback")

    try:
        for stale in (sdir / "OBJ", src / "LKH", out / "LKH"):
            if stale.is_dir():
                shutil.rmtree(stale)
            elif stale.exists():
                stale.unlink()
        res = subprocess.run(["make", "-j", str(os.cpu_count() or 1)], cwd=sdir,
                             capture_output=True, text=True)
        log = res.stdout + res.stderr
        (out / "compile.log").write_text(log)
        if res.returncode != 0 or not (src / "LKH").exists():
            sys.stderr.write(log[-4000:])
            raise SystemExit(f"{name}: build failed")
        shutil.copy2(src / "LKH", out / "LKH")
    finally:
        mk.write_text(original_mk)
        for fname, text in originals.items():
            (sdir / fname).write_text(text)

    nm = subprocess.run(["nm", str(out / "LKH")], capture_output=True, text=True).stdout
    fork_symbols = sorted({l.split()[-1] for l in nm.splitlines() if "cava" in l.lower()})
    hashes = source_hashes(sdir)
    rec = {
        "name": name,
        "source": str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else str(src),
        "git_commit": git_commit(src),
        "tree_digest_sha256": tree_digest(hashes),
        "n_source_files": len(hashes),
        "macros": macros,
        "tree_representation": tree,
        "source_repairs": repairs,
        "optimisation": opt,
        "compiler": subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0],
        "makefile": makefile,
        "binary": str((out / "LKH").relative_to(ROOT)),
        "binary_sha256": sha256(out / "LKH"),
        "binary_bytes": (out / "LKH").stat().st_size,
        "warnings": len([l for l in log.splitlines() if "warning:" in l and "redefined" not in l]),
        "macro_redefinition_warnings": len([l for l in log.splitlines() if '"CAVA_' in l and "redefined" in l]),
        "warnings_note": "includes 'CAVA_* redefined' from LKH.h's #ifdef CAVA_CUSTOM "
                         "block; harmless, kept rather than patching upstream",
        "fork_symbols_in_binary": fork_symbols,
        "licence": "research use only; all rights reserved to K. Helsgaun (README.txt); not redistributed",
    }
    (out / "build.json").write_text(json.dumps(rec, indent=2) + "\n")
    print(f"{name:10s} {macros or '(no macros)':46s} {tree:15s} {rec['binary_bytes']:>8d} B "
          f"{rec['binary_sha256'][:12]} fork_syms={len(fork_symbols)} repairs={len(repairs)}",
          flush=True)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--versions", nargs="*", default=None)
    ap.add_argument("--noopt", action="store_true", help="also build -O0 origin/penalty variants")
    ap.add_argument("--skip-reference", action="store_true")
    args = ap.parse_args()

    if not (FORK / "SRC" / "Makefile").exists():
        raise SystemExit(f"c4v4 source tree missing: {FORK}")
    BUILDS.mkdir(parents=True, exist_ok=True)
    records = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    for name in args.versions or list(VERSIONS):
        macros, tree, repair, _ = VERSIONS[name]
        records[name] = build(name, FORK, macros, tree=tree, repair=repair)
    if not args.skip_reference and (REFERENCE / "SRC").exists():
        records["reference"] = build("reference", REFERENCE, "")
    if args.noopt:
        records["origin-O0"] = build("origin-O0", FORK, "", opt="-O0", repair=True)
        records["penalty-O0"] = build("penalty-O0", FORK, "-DCAVA_PENALTY -DCAVA_CACHE", opt="-O0")
    MANIFEST.write_text(json.dumps(records, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
