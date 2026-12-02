"""Generate LKH-3.0.6 tours at several budgets/seeds on dev instances (offline analysis only).

Writes: tsp/routes/r4_re/data/tours/<inst>/<budget>s_seed<s>/tour.tsp + meta.json
Command: .venv/bin/python tsp/routes/r4_re/gen_tours.py [--insts ...] [--budgets ...]
"""
import argparse, json, os, subprocess, sys, time, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tsp.mathtools import tourio

ROOT = Path(__file__).resolve().parents[3]
LKH = ROOT / "vendor/lkh3-official/LKH"
OUT = ROOT / "tsp/routes/r4_re/data/tours"

DEV = ["pr1002", "d1291", "nrw1379", "fl1400", "d1655", "pr2392"]


def run(inst, budget, seed, core):
    d = OUT / inst / f"{int(budget)}s_seed{seed}"
    d.mkdir(parents=True, exist_ok=True)
    tourf = d / "tour.tsp"
    if tourf.exists():
        return d
    ip = tourio.resolve_instance_path(inst)
    par = d / "run.par"
    par.write_text(f"PROBLEM_FILE = {ip}\nOUTPUT_TOUR_FILE = {tourf}\nRUNS = 1\nSEED = {seed}\n"
                   f"TIME_LIMIT = {budget}\nTRACE_LEVEL = 1\n")
    t0 = time.time()
    r = subprocess.run(["taskset", "-c", str(core), str(LKH), str(par)], capture_output=True, text=True)
    wall = time.time() - t0
    (d / "solver.log").write_text(r.stdout + r.stderr)
    meta = {"inst": inst, "budget": budget, "seed": seed, "core": core, "wall_s": wall,
            "binary": str(LKH), "digest": hashlib.sha256(LKH.read_bytes()).hexdigest()[:16],
            "params": par.read_text()}
    if tourf.exists():
        D = tourio.distance_matrix(inst)
        t = tourio.read_tour_file(tourf)
        ok, cost, msg = tourio.check_tour_0based(tourio.load_instance(inst), t)
        meta.update({"cost": cost, "verified": ok, "msg": msg})
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--insts", nargs="*", default=DEV)
    ap.add_argument("--budgets", nargs="*", type=float, default=[2, 10, 60])
    ap.add_argument("--seeds", nargs="*", type=int, default=[1])
    ap.add_argument("--core", type=int, default=15)
    a = ap.parse_args()
    for inst in a.insts:
        for b in a.budgets:
            for s in a.seeds:
                d = run(inst, b, s, a.core)
                m = json.loads((d / "meta.json").read_text()) if (d / "meta.json").exists() else {}
                print(inst, b, s, m.get("cost"), f"{m.get('wall_s',0):.1f}s", flush=True)
