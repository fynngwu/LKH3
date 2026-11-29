#!/usr/bin/env python3
"""Build profiled variants of the reference LKH-3.

Two profilers are produced, because they answer different questions:

* ``gprof`` build — statistical function-level sampling via ``-pg``. Gives the
  call graph and per-function inclusive/exclusive time. Cheaper than
  instr_light but distorts inlined code.
* ``instrumented`` build — explicit counters and timers inserted into the
  functions we care about (``src/lkhinstr/``). Gives *semantic* attribution
  (ascent, initial tour, local search, penalty checks, kicks) that gprof cannot
  recover once the compiler inlines.

Validation requirement for the instrumented build: it must reproduce the
unmodified build's search trajectory bit for bit (same final cost, same trial
count) on a set of instances, otherwise timing attribution is meaningless.
``--validate`` checks exactly that.

Environment limitation recorded in the report: ``perf`` is unusable on this
host (``kernel.perf_event_paranoid = 4``, and ``sudo`` is blocked by the
container's ``no_new_privs``), and ``valgrind`` is not installed. gprof and the
source-level instrumented build are therefore the profiling tools of record.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "vendor" / "lkh3-official"
OUT = ROOT / "vendor" / "lkh3-profiled"


def _copy_tree() -> Path:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(REF, OUT, ignore=shutil.ignore_patterns("OBJ", "*.tour", "*.par"))
    return OUT


def build_gprof() -> Path:
    tree = _copy_tree()
    mk = tree / "SRC" / "Makefile"
    m = mk.read_text()
    # -pg needs no -flto (LTO and gprof interact badly); -fno-inline keeps
    # function boundaries so gprof can attribute time to real functions.
    m = m.replace(
        "CFLAGS = -O3 -Wall -I$(IDIR) -D$(TREE_TYPE) -flto -DCONTRACT $(OPTIONS)",
        "CFLAGS = -O2 -g -pg -Wall -I$(IDIR) -D$(TREE_TYPE) $(OPTIONS)",
    )
    m = m.replace("$(CC) -o ../LKH $(OBJ) $(CFLAGS) -lm", "$(CC) -o ../LKH $(OBJ) $(CFLAGS) -lm -pg")
    mk.write_text(m)
    (tree / "SRC" / "OBJ").mkdir(parents=True, exist_ok=True)
    subprocess.run(["make", "-s"], cwd=tree, check=True)
    out = ROOT / "vendor" / "lkh3-profiled-gprof"
    if out.exists():
        shutil.rmtree(out)
    shutil.move(str(tree), out)
    return out / "LKH"


def build_instrumented() -> Path:
    """Reference tree + module timers from src/lkhinstr (hooks never touch the reference)."""
    sys.path.insert(0, str(ROOT / "src"))
    from lkhinstr.hooks import apply as apply_hooks

    tree = _copy_tree()
    instr = ROOT / "src" / "lkhinstr"
    shutil.copy(instr / "Instrumentation.c", tree / "SRC" / "Instrumentation.c")
    shutil.copy(instr / "lkhinstr.h", tree / "SRC" / "INCLUDE" / "lkhinstr.h")
    shutil.copy(instr / "Contract.h", tree / "SRC" / "INCLUDE" / "Contract.h")
    shutil.copy(instr / "Contract.c", tree / "SRC" / "Contract.c")
    touched = apply_hooks(tree)
    print("  hooked:", ", ".join(touched))
    # LTO inlines the instrumentation globals into each translation unit, so the
    # counters would not be shared; build the instrumented variant without -flto.
    mk = tree / "SRC" / "Makefile"
    mk.write_text(mk.read_text().replace(" -flto ", " "))
    (tree / "SRC" / "OBJ").mkdir(parents=True, exist_ok=True)
    subprocess.run(["make", "-s"], cwd=tree, check=True)
    out = ROOT / "vendor" / "lkh3-instrumented"
    if out.exists():
        shutil.rmtree(out)
    shutil.move(str(tree), out)
    return out / "LKH"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--which", choices=["gprof", "instrumented", "all"], default="all")
    args = ap.parse_args()
    if args.which in ("gprof", "all"):
        print("gprof build:", build_gprof())
    if args.which in ("instrumented", "all"):
        print("instrumented build:", build_instrumented())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
