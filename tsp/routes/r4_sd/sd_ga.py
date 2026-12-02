#!/usr/bin/env python3
"""sd_ga.py — population driver for candidate-graph AB-cycle recombination (R4/SD).

Solver contract (tsp/harness.py::run_contract):
    sd_ga.py --instance <tsp> --budget <sec> --seed <int> --tour-out <path>
             [--stats-out <json>] [--mode eax|kick] [--pop P] [--children K]
             [--eset neg|single|double|mixed] [--lkh BIN] [--xover BIN]

Everything inside the budget is accounted for: population initialisation, the
crossover, and every LKH descent.  Anytime lines ``T <elapsed_s> <cost>`` are
printed to stdout on every improvement of the incumbent.

Design (see research/algorithms/ALG4-SD-001):
  * individuals are LKH local optima obtained by a *warm-start descent*:
    `MAX_TRIALS = 1` with `INITIAL_TOUR_FILE = child` makes LKH build its trial-1
    initial tour greedily along the given tour (for plain TSP `Fixed()` is never
    satisfied so ChooseInitialTour.c:130 Case B always drives the construction),
    then run one Lin-Kernighan descent.  Cost of one descent 0.06 s at n=2392.
  * recombination = AB-cycle decomposition of the two parents, E-set selection,
    and repair restricted to the k-NN candidate graph (sd_x).
  * `--mode kick` is the matched control: identical loop, identical LKH
    invocations, but the "child" is the current best tour (so LKH performs one
    ordinary double-bridge kick + descent instead of a recombination).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LKH = HERE.parents[2] / "vendor" / "builds" / "r4-src" / "LKH"
DEFAULT_XOVER = HERE / "bin" / "sd_x"
ALGOS = ["WALK", "GREEDY", "NEAREST-NEIGHBOR", "BORUVKA"]


class Deadline:
    def __init__(self, budget):
        self.t0 = time.time()
        self.budget = budget
        self.margin = max(0.20, 0.06 * budget)

    def elapsed(self):
        return time.time() - self.t0

    def left(self):
        return self.budget - self.margin - self.elapsed()

    def ok(self, need=0.0):
        return self.left() > need


def read_tour_order(path):
    order = []
    started = False
    for line in open(path):
        s = line.strip()
        if not s:
            continue
        if s.startswith("TOUR_SECTION"):
            started = True
            continue
        if not started:
            continue
        v = int(s.split()[0])
        if v == -1:
            break
        order.append(v)
    return order


def lkh_run(lkh, instance, out_tour, seed, max_trials, initial=None,
            algo=None, workdir=None, time_limit=None):
    """One LKH process.  Returns (cost, wall_seconds) or (None, wall)."""
    par = Path(workdir) / "run.par"
    lines = [f"PROBLEM_FILE = {Path(instance).resolve()}",
             "CANDIDATE_SET_TYPE = QUADRANT",
             "RUNS = 1",
             f"SEED = {seed}",
             f"MAX_TRIALS = {max_trials}",
             "TRACE_LEVEL = 0",
             "OUTPUT_TOUR_FILE = " + str(Path(out_tour).resolve())]
    if initial is not None:
        lines.append("INITIAL_TOUR_FILE = " + str(Path(initial).resolve()))
    if algo is not None:
        lines.append(f"INITIAL_TOUR_ALGORITHM = {algo}")
    if time_limit is not None:
        lines.append(f"TIME_LIMIT = {time_limit}")
    par.write_text("\n".join(lines) + "\n")
    t = time.time()
    p = subprocess.run([str(lkh), str(par)], capture_output=True, text=True)
    wall = time.time() - t
    m = None
    for mm in re.finditer(r"Cost\.min = (-?\d+)", p.stdout):
        m = mm
    if m is None:
        return None, wall
    return int(m.group(1)), wall


class Xover:
    """Persistent sd_x --serve subprocess (one instance parse per run)."""

    def __init__(self, binary, instance, eset):
        self.p = subprocess.Popen([str(binary), "--instance", str(instance),
                                   "--eset", eset, "--serve"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1)

    def children(self, p1, p2, seed, nch, prefix):
        self.p.stdin.write(f"{p1} {p2} {seed} {nch} {prefix}\n")
        self.p.stdin.flush()
        out = []
        while len(out) < nch:
            line = self.p.stdout.readline()
            if not line:
                break
            f = line.split()
            if f and f[0] == "CHILD":
                out.append((f[1], int(f[2])))
        return out

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", required=True)
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tour-out", required=True)
    ap.add_argument("--stats-out", default=None)
    ap.add_argument("--mode", default="eax", choices=["eax", "kick"])
    ap.add_argument("--pop", type=int, default=8)
    ap.add_argument("--children", type=int, default=1)
    ap.add_argument("--eset", default="mixed")
    ap.add_argument("--lkh", default=str(DEFAULT_LKH))
    ap.add_argument("--xover", default=str(DEFAULT_XOVER))
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--seed-frac", type=float, default=0.15,
                    help="max fraction of the budget used to build the population")
    a = ap.parse_args()

    dl = Deadline(a.budget)
    wd = Path(a.workdir) if a.workdir else Path(os.environ.get("TMPDIR", "/tmp")) / f"sdga_{os.getpid()}"
    wd.mkdir(parents=True, exist_ok=True)
    stats = {"mode": a.mode, "pop": a.pop, "children": a.children, "eset": a.eset,
             "solver": "sd_ga", "instance": Path(a.instance).name, "budget": a.budget,
             "seed": a.seed, "lkh": str(a.lkh)}
    t_start = time.time()
    best_cost = None
    best_tour = None

    def emit(cost):
        print(f"T {time.time() - t_start:.3f} {cost}", flush=True)

    # ---------- population ----------
    pop = []          # list of [cost, path]
    nfiles = [0]

    def new_path():
        nfiles[0] += 1
        return str(wd / f"ind{nfiles[0]:05d}.tour")

    if a.mode == "kick":
        # one individual; the loop applies single LKH trials to it
        p0 = new_path()
        c, w = lkh_run(a.lkh, a.instance, p0, a.seed, 1, algo="GREEDY", workdir=wd)
        pop = [[c, p0]]
    else:
        init_deadline = t_start + max(0.4, a.seed_frac * a.budget)
        for i in range(a.pop):
            if time.time() > init_deadline and len(pop) >= 3:
                break
            p = new_path()
            c, w = lkh_run(a.lkh, a.instance, p, a.seed * 1000 + i, 1,
                           algo=ALGOS[i % len(ALGOS)], workdir=wd)
            if c is None:
                continue
            pop.append([c, p])
        if not pop:
            print("sd_ga: population initialisation failed", file=sys.stderr)
            return 1
    pop.sort(key=lambda x: x[0])
    best_cost, best_tour = pop[0][0], pop[0][1]
    emit(best_cost)
    stats["init_cost"] = best_cost
    stats["init_time"] = time.time() - t_start
    stats["init_size"] = len(pop)

    # ---------- iterate ----------
    if a.mode == "eax":
        xov = Xover(a.xover, a.instance, a.eset)
    child_times = []
    n_gen = 0
    n_children = 0
    n_accepted = 0
    n_improved = 0
    while True:
        avg = sum(child_times) / len(child_times) if child_times else 0.08
        if not dl.ok(need=1.6 * avg):
            break
        if a.mode == "eax":
            if len(pop) < 2:
                break
            # tournament of 2 for each parent (diversity: second parent uniform)
            i1 = _rand2(a.seed, n_gen, 0, len(pop))
            i2 = _rand2(a.seed, n_gen, 1, len(pop) - 1)
            if i2 >= i1:
                i2 += 1
            c1, t1 = pop[i1]
            c2, t2 = pop[i2]
            pref = str(wd / f"ch{n_gen:05d}")
            kids = xov.children(t1, t2, a.seed * 7919 + n_gen, a.children, pref)
        else:
            # matched control: the "child" is the incumbent itself
            kids = [(pop[0][1], pop[0][0])]
        if not kids:
            break
        for path, kcost in kids:
            if not dl.ok(need=0.5 * avg):
                break
            out = new_path()
            t = time.time()
            c, w = lkh_run(a.lkh, a.instance, out, a.seed * 31 + n_gen * 17 + n_children,
                           1, initial=path, workdir=wd)
            child_times.append(time.time() - t)
            n_children += 1
            if c is None:
                continue
            if a.mode == "eax" and len(pop) >= a.pop:
                if c < pop[-1][0]:
                    pop[-1] = [c, out]
                    n_accepted += 1
                    pop.sort(key=lambda x: x[0])
            elif a.mode == "eax":
                pop.append([c, out])
                n_accepted += 1
                pop.sort(key=lambda x: x[0])
            if c < best_cost:
                best_cost, best_tour = c, out
                n_improved += 1
                emit(best_cost)
        n_gen += 1

    if a.mode == "eax":
        xov.close()
    shutil.copy(best_tour, a.tour_out)
    stats.update({
        "best_cost": best_cost, "generations": n_gen, "children": n_children,
        "accepted": n_accepted, "improvements": n_improved,
        "wall_s": time.time() - t_start,
        "mean_child_s": (sum(child_times) / len(child_times)) if child_times else None,
    })
    if a.stats_out:
        Path(a.stats_out).write_text(json.dumps(stats, indent=1))
    print(f"# sd_ga done best={best_cost} gen={n_gen} children={n_children} "
          f"wall={stats['wall_s']:.2f}", file=sys.stderr)
    return 0


def _rand2(seed, gen, which, m):
    """cheap deterministic 'tournament' index (LCG, no numpy in the loop)"""
    x = (seed * 2654435761 + gen * 40503 + which * 9973) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 2246822519) & 0xFFFFFFFF
    x ^= x >> 16
    return x % max(1, m)


if __name__ == "__main__":
    sys.exit(main())
