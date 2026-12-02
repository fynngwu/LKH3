#!/usr/bin/env python3
"""Route PF driver: run one LKH cell with arbitrary parameters and record everything.

Serial by design (shared host). Used for the identity gate and for exploratory
single-seed mechanism probes; the pre-registered comparison is the Lead's.

  .venv/bin/python tsp/routes/r4_pf/run_pf.py \
      --binary vendor/builds/r4-pf/LKH --out tsp/routes/r4_pf/data/runs \
      --instances pr1002 a280 --cells trials100:1,2 \
      --extra R4_TURN_LAMBDA=1 R4_TURN_MODE=2 R4_TURN_STATS="{dir}/turn.csv"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tsp.harness import parse_tsplib, read_tour, check_tour  # noqa: E402

INST = ROOT / "data" / "raw" / "tsplib" / "instances"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cell(binary: Path, inst: str, cell: str, seed: int, out: Path, extra: dict,
             no_r4: bool = False) -> dict:
    d = out / inst / cell / f"seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    kind, _, val = cell.partition(":")
    params = {
        "PROBLEM_FILE": str(INST / f"{inst}.tsp"),
        "OUTPUT_TOUR_FILE": str(d / "tour.tsp"),
        "RUNS": 1,
        "SEED": seed,
        "TRACE_LEVEL": 1,
        "R4_TRIAL_FILE": str(d / "trials.csv"),
    }
    if kind == "trials":
        params["MAX_TRIALS"] = str(int(val))
    elif kind == "secs":
        params["TIME_LIMIT"] = str(float(val))
    else:
        raise SystemExit(f"bad cell {cell}")
    for k, v in extra.items():
        params[k] = str(v).replace("{dir}", str(d))
    if no_r4:
        params = {k: v for k, v in params.items() if not k.startswith("R4_")}
    par = d / "run.par"
    par.write_text("\n".join(f"{k} = {v}" for k, v in params.items()) + "\n")
    t0 = time.time()
    with open(d / "solver.log", "w") as log:
        rc = subprocess.call([str(binary), str(par.resolve())], stdout=log, stderr=subprocess.STDOUT, cwd=d)
    wall = time.time() - t0
    ok = length = None
    tour = None
    if (d / "tour.tsp").exists():
        tour = read_tour(d / "tour.tsp")
        ok, length, _ = check_tour(parse_tsplib(INST / f"{inst}.tsp"), tour)
    meta = {"instance": inst, "cell": cell, "seed": seed, "params": params,
            "returncode": rc, "wall_s": wall, "verified": ok, "final_cost": length,
            "binary": str(binary), "binary_sha256": sha256(binary),
            "load": os.getloadavg(), "tour_sha1": hashlib.sha1(
                json.dumps(tour).encode()).hexdigest() if tour else None,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--binary", default="vendor/builds/r4-pf/LKH")
    ap.add_argument("--out", default="tsp/routes/r4_pf/data/runs")
    ap.add_argument("--instances", nargs="+", default=["pr1002", "a280"])
    ap.add_argument("--cells", nargs="+", default=["trials:100"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[1])
    ap.add_argument("--extra", nargs="*", default=[], metavar="K=V")
    ap.add_argument("--no-r4", action="store_true", help="drop R4_* params (reference binary)")
    a = ap.parse_args()
    extra = dict(kv.split("=", 1) for kv in a.extra)
    binary = ROOT / a.binary if not Path(a.binary).is_absolute() else Path(a.binary)
    out = ROOT / a.out if not Path(a.out).is_absolute() else Path(a.out)
    res = []
    for inst in a.instances:
        for cell in a.cells:
            for seed in a.seeds:
                m = run_cell(binary, inst, cell, seed, out, extra, a.no_r4)
                res.append(m)
                print(json.dumps({k: m[k] for k in
                                  ("instance", "cell", "seed", "final_cost", "verified",
                                   "wall_s", "tour_sha1")}))
    (out / "last_run.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
