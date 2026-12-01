#!/usr/bin/env python3
"""Memory / scalability probe for GA-EAX-restart (O(n^2) memory).

Generates deterministic uniform TSPLIB instances of increasing n, runs EAX with
a short CPU cutoff, and records /usr/bin/time peak RSS (%M).  A hard
RLIMIT_AS ceiling is applied so a run can never exceed the declared memory
budget (a failed allocation shows up as an error cell instead of risking the
whole machine).  Runs are strictly sequential: only one EAX process at a time.

Layout: tsp/runs/eax/scaling/gen_n<N>/<cutoff>s/seed1/
        tsp/runs/eax/instances/gen_n<N>.tsp

Usage:
    python3 measure_scaling.py [--cutoffs 10] [--ns 6000,8000,10000,11000,12000]
                               [--rlimit-mb 1536] [--extra60 N]
"""

from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_campaign as rc  # noqa: E402

SCALING = rc.RUNS / "scaling"
GEN_DIR = rc.RUNS / "instances"
SIDE = 100000.0  # same coordinate side as the harness-generated suite instances


def make_instance(n: int) -> Path:
    """Deterministic uniform instance; independent of iteration order."""
    path = GEN_DIR / f"gen_n{n}.tsp"
    if path.exists():
        return path
    rng = random.Random(0xEA5 + n)  # fixed, reproducible
    lines = [
        f"NAME : gen_n{n}",
        f"COMMENT : generated uniform n={n} seed=0xEA5+n",
        "TYPE : TSP",
        f"DIMENSION : {n}",
        "EDGE_WEIGHT_TYPE : EUC_2D",
        "NODE_COORD_SECTION",
    ]
    for i in range(1, n + 1):
        lines.append(f"{i} {rng.uniform(0, SIDE):.0f} {rng.uniform(0, SIDE):.0f}")
    lines.append("EOF")
    path.write_text("\n".join(lines) + "\n")
    return path


def run_one(n: int, cutoff: int, rlimit_mb: int) -> dict:
    name = f"gen_n{n}"
    path = make_instance(n)
    rc.INSTANCES[name] = (path, None)
    outdir = SCALING / name / f"{cutoff}s" / "seed1"
    t0 = time.time()
    meta = rc.run_cell(
        outdir=outdir,
        instance_name=name,
        pop=rc.DEFAULT_POP,
        offspring=rc.DEFAULT_OFF,
        optimum=-1,
        cutoff=cutoff,
        seed=1,
        core=22,
        kind="scaling",
        force=False,
        ulimit_virt_mb=rlimit_mb,
    )
    meta["_elapsed_s"] = round(time.time() - t0, 2)
    return meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns", default="6000,8000,10000,11000,12000")
    ap.add_argument("--cutoffs", default="10")
    ap.add_argument("--rlimit-mb", type=int, default=1536)
    ap.add_argument("--extra60", type=int, default=0,
                    help="also run a 60s cell at this n (largest feasible)")
    args = ap.parse_args(argv)
    ns = [int(x) for x in args.ns.split(",")]
    cutoffs = [int(x) for x in args.cutoffs.split(",")]

    print(f"scaling probe: ns={ns} cutoffs={cutoffs} RLIMIT_AS={args.rlimit_mb} MB",
          flush=True)
    results = []
    for n in ns:
        for cutoff in cutoffs:
            m = run_one(n, cutoff, args.rlimit_mb)
            results.append(m)
            v = m.get("verification", {})
            print(
                f"  n={n:<6} cutoff={cutoff:<3}s rss={m.get('maxrss_kb')}KB "
                f"cpu={m.get('cpu_s')}s wall={m.get('wall_s')}s "
                f"cost={v.get('verified_cost')} status={m.get('status')} "
                f"rlimit={m.get('rlimit_as_mb')}MB elapsed={m['_elapsed_s']}s",
                flush=True,
            )
            if m.get("status") != "ok" and (m.get("maxrss_kb") or 0) == 0:
                print("  -> allocation failed under RLIMIT_AS; stopping chain",
                      flush=True)
                break
    if args.extra60:
        m = run_one(args.extra60, 60, args.rlimit_mb)
        results.append(m)
        v = m.get("verification", {})
        print(
            f"  n={args.extra60:<6} cutoff=60s rss={m.get('maxrss_kb')}KB "
            f"cpu={m.get('cpu_s')}s wall={m.get('wall_s')}s "
            f"cost={v.get('verified_cost')} status={m.get('status')}",
            flush=True,
        )
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
