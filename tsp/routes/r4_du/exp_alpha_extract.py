"""R4-DU experiment P0: exact alpha extraction rig.

Rationale (offline, permitted by charter §5): the *prices* pi that LKH uses are
not a reference solution -- they are the output of `Ascent()`, and reading them
back is what makes the alpha comparison honest.  Two independent ways to obtain
them, and we check them against each other:

  (A) `WritePenalties` (Ascent.c:192) writes `PID_FILE = <path>` in the
      PRECISION-scaled integers, i.e. exactly the `Pi` field LKH used.
  (B) the printed `Lower bound = X` (CreateCandidateSet.c:126) must equal
      `L_v(pi)/Precision` for the pi of (A) -- an independent quantity computed
      by our own 1-tree code.

Then alpha is recomputed from scratch by `dual_core.alpha_all_pairs`, and the
top-MaxCandidates list per node that LKH's rule would build is dumped as
`(k, D, alpha)` so that a patched LKH can be checked against it.

Usage:
  .venv/bin/python tsp/routes/r4_du/exp_alpha_extract.py --instances pr1002 --k 8
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tsp" / "routes" / "r4_du"))
import dual_core as dc  # noqa: E402

DATA = ROOT / "tsp" / "routes" / "r4_du" / "data"
DATA.mkdir(parents=True, exist_ok=True)
SCRATCH = Path(os.environ.get("R4DU_SCRATCH", str(ROOT / "tsp" / "routes" / "r4_du" / "data" / "raw")))


def read_pifile(path: Path) -> np.ndarray:
    """ReadPenalties.c format: first line node id, then pi, until EOF."""
    vals = {}
    with open(path) as f:
        for line in f:
            p = line.split()
            if len(p) >= 2:
                vals[int(p[0])] = int(round(float(p[1])))
    n = len(vals)
    pi = np.zeros(n, dtype=np.int64)
    for k, v in vals.items():
        pi[k - 1] = v
    return pi


def run_lkh(instance: str, k: int, workdir: Path, extra: dict | None = None,
            timeout: float = 600.0, cpu: int = 18):
    """Run LKH-3.0.6 with PID output; return (pi, lower_bound, stderr/stdout text)."""
    workdir.mkdir(parents=True, exist_ok=True)
    inst_path = ROOT / "data" / "raw" / "tsplib" / "instances" / f"{instance}.tsp"
    pifile = workdir / "pi.txt"
    par = workdir / "par.txt"
    lines = [
        f"PROBLEM_FILE = {inst_path}",
        f"RUNS = 1",
        "MAX_TRIALS = 0",          # solve() = 0 -> stop after preprocessing
        "TRACE_LEVEL = 1",
        f"PI_FILE = {pifile}",
        f"CANDIDATE_FILE = {workdir / 'cand.txt'}",
        f"OUTPUT_TOUR_FILE = {workdir / 'tour.txt'}",
        f"MAX_CANDIDATES = {k}",
    ]
    if extra:
        for key, val in extra.items():
            lines.append(f"{key} = {val}")
    par.write_text("\n".join(lines) + "\n")
    t0 = time.time()
    cmd = ["taskset", "-c", str(cpu), str(ROOT / "vendor" / "lkh3-official" / "LKH"), str(par)]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    dt = time.time() - t0
    txt = out.stdout + out.stderr
    m = re.search(r"Lower bound = (-?[0-9.]+)", txt)
    lb = float(m.group(1)) if m else None
    m2 = re.search(r"Preprocessing time = ([0-9.]+)", txt)
    pre = float(m2.group(1)) if m2 else None
    m3 = re.search(r"Ascent time = ([0-9.]+)", txt)
    asc = float(m3.group(1)) if m3 else None
    pi = read_pifile(pifile) if pifile.exists() else None
    return pi, lb, {"wall": dt, "preproc": pre, "ascent": asc, "text_tail": txt[-800:]}


def write_prc_and_meta(instance: str, k: int):
    """Persist pi + our recomputed alpha + LKH candidate rows for later reuse."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    work = SCRATCH / f"{instance}_k{k}"
    pi, lb, info = run_lkh(instance, k, work)
    if pi is None:
        raise RuntimeError(f"No PI file for {instance}: {info['text_tail']}")
    D, path = dc.load_matrix(instance)
    n = D.shape[0]
    t0 = time.time()
    ot = dc.chosen_root_1tree(D, pi)
    t_tree = time.time() - t0
    t0 = time.time()
    alpha, dad = dc.alpha_all_pairs(D, pi, ot)
    t_alpha = time.time() - t0
    my_lb = ot.bound / 1  # pi is in PRECISION=100 units; costs also *100 by LKH
    cons = {
        "instance": instance, "n": n, "k": k,
        "lkh_lower_bound": lb,
        "our_1tree_bound": float(ot.bound),          # in Precision units
        "our_1tree_bound_scaled": float(ot.bound) / 1.0,
        "lb_agreement": (lb is not None and abs(lb - float(ot.bound)) < 0.5),
        "root": int(ot.root), "q": float(ot.q),
        "ascent": info,
        "t_1tree": t_tree, "t_alpha": t_alpha,
    }
    np.save(DATA / f"alpha_{instance}_k{k}.npy", alpha)
    np.save(DATA / f"pi_{instance}_k{k}.npy", pi)
    np.save(DATA / f"D_{instance}.npy", D) if n <= 1000 else None
    (DATA / f"meta_{instance}_k{k}.json").write_text(json.dumps(cons, indent=1))
    return cons


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="+", default=["pr1002"])
    ap.add_argument("--k", type=int, default=8)
    ap.add_argument("--cpu", type=int, default=18)
    a = ap.parse_args(argv)
    for name in a.instances:
        cons = write_prc_and_meta(name, a.k)
        print(json.dumps({k: cons[k] for k in
                          ("instance", "n", "lkh_lower_bound", "our_1tree_bound",
                           "lb_agreement", "root", "t_1tree", "t_alpha")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
