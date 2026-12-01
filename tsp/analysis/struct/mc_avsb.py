"""M-C Step 4 (EXT1-04): LKH-induced law (B) vs exact optimum set (A), n <= 12.

For each instance we
  1. enumerate OPT(I) exactly (uniform law (A), `mc_ensemble.enumerate_band`);
  2. run LKH-3 `--seeds 1..S` with a fixed configuration and budget on the SAME
     integer distance matrix (EXPLICIT matrix, so there is no coordinate
     rounding ambiguity), collecting the tours (empirical law (D), an estimate
     of the solver law (B));
  3. report, at the (B)/(D) level next to the exact (A) level:
       - which optimal tours were hit, and which (A)-support tours were missed;
       - edge marginal agreement: mean |q_e - p_e|, max |q_e - p_e|,
         q_e = 0 while p_e > 0 (missed (A)-edges), q_e > 0 while p_e = 0
         (edges of no optimal tour, "P0-type" error);
       - whether every returned tour is optimal (support containment B ⊆ OPT).

Every claim about (A) here is exact; every claim about LKH is labelled (B)/(D)
and depends on the stated configuration, budget and machine.

Usage::

    taskset -c 10 .venv/bin/python tsp/analysis/struct/mc_avsb.py \
        --json research/routes/MC/artifacts/E-MC-005-avsb.json
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tsp.analysis.struct.mc_ensemble import (          # noqa: E402
    enumerate_band, distance_matrix, family_coords, edge_keys,
)

LKH = os.environ.get("LKH_BIN", str(ROOT / "vendor" / "lkh3-official" / "LKH"))


def write_matrix(D: np.ndarray, path: Path, name: str = "mcgen"):
    n = D.shape[0]
    lines = [f"NAME : {name}", "TYPE : TSP", f"DIMENSION : {n}",
             "EDGE_WEIGHT_TYPE : EXPLICIT", "EDGE_WEIGHT_FORMAT : FULL_MATRIX",
             "EDGE_WEIGHT_SECTION"]
    for r in D:
        lines.append(" ".join(str(int(x)) for x in r))
    lines.append("EOF")
    path.write_text("\n".join(lines) + "\n")


def read_tour(path: Path, n: int):
    vals, seen = [], False
    for ln in path.read_text().splitlines():
        s = ln.strip()
        if s.startswith("TOUR_SECTION"):
            seen = True
            continue
        if not seen:
            continue
        if s in ("-1", "EOF", ""):
            break
        vals.append(int(s) - 1)                      # TSPLIB is 1-based
    if len(vals) != n or len(set(vals)) != n:
        return None
    return tuple(vals)


def canon(t):
    rev = (t[0],) + tuple(reversed(t[1:]))
    return t if t < rev else rev


def tour_cost(D, t):
    n = len(t)
    return int(sum(int(D[t[i], t[(i + 1) % n]]) for i in range(n)))


def run_lkh(D, workdir: Path, seed: int, budget: float, runs: int, cand: int):
    n = D.shape[0]
    inst = workdir / "inst.tsp"
    write_matrix(D, inst)
    out = workdir / f"tour_{seed}.tsp"
    par = workdir / f"run_{seed}.par"
    par.write_text("\n".join([
        f"PROBLEM_FILE = {inst}",
        f"OUTPUT_TOUR_FILE = {out}",
        f"SEED = {seed}",
        f"RUNS = {runs}",
        f"TIME_LIMIT = {budget:g}",
        f"MAX_CANDIDATES = {cand}",
        "TRACE_LEVEL = 0",
    ]) + "\n")
    t0 = time.time()
    subprocess.run([LKH, str(par)], capture_output=True, text=True,
                   timeout=budget + 60, cwd=str(workdir))
    dt = time.time() - t0
    tours = []
    if out.exists():
        # a RUNS>1 output file holds several TOUR_SECTIONs; split on them
        txt = out.read_text().splitlines()
        cur, inside = [], False
        for ln in txt:
            s = ln.strip()
            if s.startswith("TOUR_SECTION"):
                if cur:
                    tours.append(tuple(cur))
                cur, inside = [], True
                continue
            if not inside:
                continue
            if s in ("-1", "EOF", ""):
                if cur:
                    tours.append(tuple(cur))
                cur, inside = [], False
                continue
            cur.append(int(s) - 1)
        if cur:
            tours.append(tuple(cur))
    ok = [t for t in tours if len(t) == n and len(set(t)) == n]
    return ok, dt


def analyse_row(family, n, seed_inst, S, budget, runs, cand):
    P = family_coords(family, n, seed_inst)
    D = distance_matrix(P)
    opt, opt_tours, trunc = enumerate_band(D, 0)
    if trunc:
        return dict(family=family, n=n, seed=seed_inst, skipped="enum truncated")
    A_edges = set()
    for t in opt_tours:
        A_edges |= {tuple(sorted(e)) for e in edge_keys(t)}
    E = [(i, j) for i in range(n) for j in range(i + 1, n)]
    # (A) marginals
    m = len(opt_tours)
    F = np.zeros(len(E))
    for t in opt_tours:
        for e in edge_keys(t):
            F[E.index(tuple(sorted(e)))] += 1
    p = F / m
    # One invocation per seed: LKH's RUNS=k keeps only its best run, so it is
    # not k independent draws; independent processes with distinct SEED values
    # are the correct (B)/(D) protocol.
    got, wall = [], 0.0
    with tempfile.TemporaryDirectory() as td:
        for k in range(1, S + 1):
            g, w = run_lkh(D, Path(td), seed=k, budget=budget, runs=1, cand=cand)
            got += g
            wall += w
    n_runs = len(got)
    costs = [tour_cost(D, t) for t in got]
    # (B)/(D) marginals
    q = np.zeros(len(E))
    for t in got:
        for e in edge_keys(t):
            idx = E.index(tuple(sorted(e)))
            q[idx] += 1
    q = q / max(1, n_runs)
    P0 = (q > 0) & (p == 0)
    missed = (q == 0) & (p > 0)
    hit = {canon(t) for t in got}
    A_set = {canon(t) for t in opt_tours}
    return dict(
        family=family, n=n, seed=seed_inst, m=m, A_opt=opt,
        solver_runs=n_runs, runs_requested=S,
        all_optimal=bool(all(c == opt for c in costs)),
        cost_min=min(costs) if costs else None, cost_max=max(costs) if costs else None,
        frac_runs_optimal=float(np.mean([c == opt for c in costs])) if costs else None,
        distinct_tours_B=len({canon(t) for t in got}),
        optima_hit=len(hit & A_set), optima_total=len(A_set),
        optima_missed=len(A_set - hit),
        mean_abs_q_minus_p=float(np.mean(np.abs(q - p))),
        max_abs_q_minus_p=float(np.max(np.abs(q - p))),
        n_P0_edges_vs_A=int(P0.sum()),
        frac_P0_edges=float(P0.mean()),
        n_A_edges_with_q0=int(missed.sum()),
        edge_marginal_corr=float(np.corrcoef(p, q)[0, 1]) if q.std() > 0 and p.std() > 0 else None,
        wall_s=round(wall, 2),
    )


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", nargs="+",
                    default=["uniform", "clustered", "grid", "att532"])
    ap.add_argument("--n", type=int, nargs="+", default=[6, 8, 10, 12])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--S", type=int, default=20, help="LKH runs (RUNS=S)")
    ap.add_argument("--budget", type=float, default=5.0)
    ap.add_argument("--cand", type=int, default=10)
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    rows = []
    for fam in a.families:
        for n in a.n:
            if fam in ("grid", "jittered_grid") and int(n ** .5) ** 2 != n:
                continue
            for s in a.seeds:
                r = analyse_row(fam, n, s, a.S, a.budget, 1, a.cand)
                rows.append(r)
                if "skipped" in r:
                    print(fam, n, s, "SKIPPED", r["skipped"], flush=True)
                    continue
                print(f"{fam:10s} n={n:2d} s={s} m={r['m']:4d} runs={r['solver_runs']:2d} "
                      f"allopt={r['all_optimal']!s:5s} hit {r['optima_hit']}/{r['optima_total']} "
                      f"|q-p|={r['mean_abs_q_minus_p']:.4f} P0edges={r['n_P0_edges_vs_A']} "
                      f"missed={r['n_A_edges_with_q0']} distinct={r['distinct_tours_B']}",
                      flush=True)
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(dict(rows=rows, S=a.S, budget=a.budget,
                                                cand=a.cand, lkh=LKH), indent=0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
