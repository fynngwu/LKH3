#!/usr/bin/env python3
"""Cross-check CVRP instances with an independent specialist solver (PyVRP/HGS).

Gate 0 requirement: prove the same instance is feasible under the same problem
definition with a professional CVRP solver, and get a reference solution for
the verifier.  PyVRP's HGS runs in an isolated venv (`/tmp/venv_pyvrp`), is
excluded from the pinned solution files.

For every CVRP instance this writes, per fleet size K:
  * whether the number of vehicles PyVRP may use is K (it takes the instance's
    fleet or a given count),
  * the best cost it finds within a fixed budget,
  * the routes, so the independent verifier can re-check them.

usage: python scripts/pyvrp_check.py [--instances ...] [--seconds 60]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lkhbench.instances import evaluate_routes, parse_tsp_like  # noqa: E402
from lkhbench.problems import customer_demand, min_vehicles  # noqa: E402
from lkhbench.runner import manifest_entries  # noqa: E402

PYVRP_PY = "/tmp/venv_pyvrp/bin/python"
OUT = ROOT / "data" / "analysis" / "phase2_pyvrp.json"

DRIVER = r'''
import json, sys
import numpy as np
from pyvrp import Model
from pyvrp.stop import MaxRuntime

path, seconds, vehicles = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])

def parse(path):
    cap = n = None
    coords, demand = {}, {}
    section = None
    for line in open(path):
        s = line.strip()
        if s.startswith("CAPACITY"):
            cap = int(s.split(":")[1])
        elif s.startswith("DIMENSION"):
            n = int(s.split(":")[1])
        elif s.startswith("NODE_COORD_SECTION"):
            section = "coord"
        elif s.startswith("DEMAND_SECTION"):
            section = "demand"
        elif s.startswith("DEPOT_SECTION") or s == "EOF":
            section = None
        elif section == "coord":
            i, x, y = s.split()[:3]
            coords[int(i)] = (float(x), float(y))      # keyed by TSPLIB node id
        elif section == "demand":
            i, d = s.split()[:2]
            demand[int(i)] = int(d)                    # keyed by TSPLIB node id
    return cap, coords, demand

cap, coords, demand = parse(path)
n = len(coords)
assert sorted(coords) == list(range(1, n + 1)), "unexpected node id numbering"
def _file_rows(p):
    rows, sec = [], None
    for line in open(p):
        s = line.strip()
        if s.startswith("NODE_COORD_SECTION"):
            sec = "coord"
        elif sec == "coord" and s[:1].isdigit():
            rows.append(int(s.split()[0]))
        elif sec == "coord":
            sec = None
    return rows
rows = _file_rows(path)              # model row -> TSPLIB node id
scale = float(__import__("os").environ.get("PYVRP_SCALE", "1"))
# Capacity travels in the distance matrix, which PyVRP takes verbatim from the
# TSPLIB file: model location 0 is the depot and client label l is the TSPLIB
# node at 0-based coordinate row l.
coords = {k: coords[v] for k, v in enumerate(rows)}    # 0-based row -> (x, y)
demand = {k: demand[v] for k, v in enumerate(rows)}    # 0-based row -> demand
model = Model()
locs = [model.add_location(x=float(coords[i][0]) * scale, y=float(coords[i][1]) * scale) for i in range(n)]
depot = model.add_depot(location=locs[0])
for i in range(1, n):
    model.add_client(location=locs[i], delivery=int(round(demand[i] * scale)), required=True)
model.add_vehicle_type(num_available=vehicles, capacity=int(round(cap * scale)),
                       start_depot=depot, end_depot=depot)
profile = model.add_profile()
for i in range(n):
    for j in range(n):
        if i != j:
            dx = coords[i][0] - coords[j][0]
            dy = coords[i][1] - coords[j][1]
            model.add_edge(frm=locs[i], to=locs[j],
                           distance=int(round((dx * dx + dy * dy) ** 0.5) * scale), profile=profile)
res = model.solve(MaxRuntime(seconds), seed=1, display=False)
best = res.best
# client label l -> 0-based row l -> TSPLIB node rows[l]
# The schedule's client idx is the 0-based *client position*: the TSPLIB node
# at coordinate row idx + 1.
routes = [[rows[a.idx + 1] for a in r.schedule() if a.is_client()] for r in best.routes()]
routes = [r for r in routes if r]
matrix = [[0] * n for _ in range(n)]
for i in range(n):
    for j in range(n):
        if i != j:
            dx = coords[i][0] - coords[j][0]
            dy = coords[i][1] - coords[j][1]
            matrix[i][j] = int(round((dx * dx + dy * dy) ** 0.5) * scale)
index = {node: row for row, node in enumerate(rows)}
recomputed = sum(matrix[0][index[rt[0]]] +
                 sum(matrix[index[a]][index[b]] for a, b in zip(rt, rt[1:])) +
                 matrix[index[rt[-1]]][0] for rt in routes)
print(json.dumps({"cost": recomputed / scale, "feasible": best.is_feasible(),
                  "vehicles": len(routes), "routes": routes}))
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", nargs="*", default=["CVRP-X-n101-k25", "CVRP-X-n513-k21", "CVRP-X-n1001-k43"])
    ap.add_argument("--seconds", type=float, default=60.0)
    ap.add_argument("--vehicles", nargs="*", type=int, default=None, help="fleet sizes; default K_min and K_min+2")
    args = ap.parse_args()
    entries = manifest_entries()
    driver = ROOT / "data" / "analysis" / "_pyvrp_driver.py"
    driver.write_text(DRIVER)
    out = {}
    for iid in args.instances:
        inst = parse_tsp_like(ROOT / entries[iid]["files"]["instance"])
        k_min = min_vehicles(customer_demand(inst), inst.capacity)
        fleets = args.vehicles or [k_min, k_min + 2]
        for k in fleets:
            proc = subprocess.run([PYVRP_PY, str(driver), str(inst.source_path), str(args.seconds), str(k)],
                                  capture_output=True, text=True)
            if proc.returncode != 0:
                print(iid, k, "pyvrp failed:", proc.stderr[-400:])
                continue
            res = json.loads(proc.stdout.strip().splitlines()[-1])
            # The driver's C<idx> labels are model locations: 0 is the depot,
            # so a client label k is TSPLIB node k + 1.
            routes = res["routes"]   # already TSPLIB node ids (driver maps labels)
            if os.environ.get("PYVRP_DEBUG"):
                print("DEBUG route0", routes[0], "demands", [inst.demands[c] for c in routes[0]],
                      "load", sum(inst.demands[c] for c in routes[0]), file=sys.stderr)
            cost, reason = evaluate_routes(inst, routes)
            out.setdefault(iid, {})[str(k)] = {**{key: res[key] for key in ("cost", "feasible", "vehicles")},
                                               "verifier_cost": cost, "verifier_reason": reason,
                                               "bks": entries[iid]["bks"]}
            print(f"{iid} K={k}: pyvrp cost={res['cost']} feasible={res['feasible']} "
                  f"verifier cost={cost} reason={reason!r} BKS={entries[iid]['bks']}")
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
