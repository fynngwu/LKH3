"""Dump LKH's exact alpha table (base 1-tree + n(n-1) alpha values) for instances.

Uses the instrumented build `vendor/builds/r4du-src` (env R4DU_DUMP), which
prints LKH's own GenerateCandidates expressions right after preprocessing.

  .venv/bin/python tsp/routes/r4_du/dump_alpha.py --instances eil51 pr1002 --k 8
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"
BIN = ROOT / "vendor" / "builds" / "r4du-src" / "LKH"


def run(inst: str, k: int, cpu: int = 18, extra: dict | None = None,
        tag: str | None = None):
    work = DATA / "raw" / (f"dump_{inst}_k{k}" + (f"_{tag}" if tag else ""))
    work.mkdir(parents=True, exist_ok=True)
    out = work / "alpha.txt"
    if out.exists() and not extra:
        return work, out
    inst_path = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{inst}.tsp"
    lines = [
        f"PROBLEM_FILE = {inst_path}",
        "RUNS = 1",
        "MAX_TRIALS = 0",
        "TRACE_LEVEL = 1",
        f"MAX_CANDIDATES = {k}",
    ]
    for key, val in (extra or {}).items():
        lines.append(f"{key} = {val}")
    par = work / "par.txt"
    par.write_text("\n".join(lines) + "\n")
    env = dict(**__import__("os").environ, R4DU_DUMP=str(out))
    t0 = time.time()
    r = subprocess.run(["taskset", "-c", str(cpu), str(BIN), str(par)],
                       capture_output=True, text=True, timeout=900, env=env)
    dt = time.time() - t0
    txt = r.stdout + r.stderr
    m = re.search(r"Lower bound = (-?[0-9.]+)", txt)
    m2 = re.search(r"Preprocessing time = ([0-9.]+)", txt)
    m3 = re.search(r"Ascent time = ([0-9.]+)", txt)
    meta = {"instance": inst, "k": k, "wall": dt,
            "lower_bound": float(m.group(1)) if m else None,
            "preproc": float(m2.group(1)) if m2 else None,
            "ascent": float(m3.group(1)) if m3 else None,
            "extra": extra or {}}
    (work / "meta.json").write_text(json.dumps(meta, indent=1))
    return work, out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", required=True)
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--cpu", type=int, default=18)
    a = ap.parse_args(argv)
    for inst in a.instances:
        work, out = run(inst, a.k, a.cpu)
        meta = json.loads((work / "meta.json").read_text()) if (work / "meta.json").exists() else {}
        print(json.dumps({"inst": inst, **meta}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
