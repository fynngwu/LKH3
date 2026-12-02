"""Sampling-design pass (the cheap estimator) for a budget where the exhaustive
2^m factorial is not affordable.

The game is only evaluated through a disk-cached oracle: one call = one LKH run
per instance in the cell set, and every coalition is measured once.  Three
designs (see estimators.py):

  perm      permutation sampling, T permutations      cost 2 + T(m-1) game evals
  strat     |S| drawn uniformly at random per draw     cost 2 m n_draws
  stratbal  |S| balanced (needs n_draws % m == 0)      cost 2 m n_draws

All three are unbiased; they differ only in variance per evaluation.
"""
from __future__ import annotations

import itertools
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import DATA, run_cell  # noqa: E402
from components import COMPONENT_ORDER, config_from_bits  # noqa: E402

OPT = {"pr1002": 259045, "d1291": 50801, "nrw1379": 56638, "fl1400": 20127,
       "d1655": 62128, "pr2392": 378032}
M = len(COMPONENT_ORDER)


class Game:
    def __init__(self, instances, budget, seed, outdir: Path):
        self.instances = instances
        self.budget, self.seed, self.outdir = budget, seed, outdir
        outdir.mkdir(parents=True, exist_ok=True)
        self.cache: dict[tuple[str, frozenset], float] = {}
        self.rows: list[dict] = []
        p = outdir / "rows.json"
        if p.exists():
            for r in json.loads(p.read_text()):
                self.rows.append(r)
                S = (r["instance"], frozenset(r["coalitions"]))
                self.cache[S] = -r["v"]
        self.n_evals = len({k[1] for k in self.cache})  # game evals spent (per-inst)
        self.t0 = time.time()

    def tags(self, S):
        bits = "".join("1" if nm in S else "0" for nm in COMPONENT_ORDER)
        return bits

    def __call__(self, S: frozenset) -> float:
        # the estimators work with integer indices, the game with component
        # names: normalise (a mismatch silently maps every coalition to the
        # default configuration and yields a zero attribution)
        S = frozenset(COMPONENT_ORDER[i] if isinstance(i, int) else i for i in S)
        vals = []
        for inst in self.instances:
            key = (inst, S)
            if key not in self.cache:
                bits = self.tags(S)
                _, params = config_from_bits(bits)
                params = dict(params, MAX_TRIALS=10000000)
                rec = run_cell(inst, self.budget, self.seed, params,
                               self.outdir / "cells", bits)
                c = rec["cost_at_budget"] or rec["final_cost"]
                if c is None:
                    raise RuntimeError(f"DNF {inst} {bits}")
                gap = 1e6 * (c / OPT[inst] - 1.0)
                self.cache[key] = gap
                self.rows.append({"instance": inst, "coalitions": sorted(S),
                                  "gap_ppm": gap, "v": -gap,
                                  "wall_s": rec["wall_s"], "tag": bits})
                (self.outdir / "rows.json").write_text(json.dumps(self.rows))
                print(f"  cell {inst:9s} {bits} gap={gap:8.1f} "
                      f"wall={rec['wall_s']:.1f} load={rec['load1']}", flush=True)
            vals.append(self.cache[key])
        self.n_evals = len({k[1] for k in self.cache})
        return -float(np.mean(vals))


def main() -> int:
    budget = float(sys.argv[1])
    insts = sys.argv[2].split(",")
    design = sys.argv[3]           # perm | strat | stratbal
    n = int(sys.argv[4])           # permutations or draws
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    outdir = DATA / f"sample_{design}_b{budget:g}_s{seed}"
    g = Game(insts, budget, seed, outdir)
    rng = random.Random(9000 + seed)
    t0 = time.time()
    perms = []
    if design == "perm":
        from estimators import permutation_sampler
        perms, calls = permutation_sampler(g, M, n, rng)
        est = np.mean(np.array(perms), axis=0)
        draws = np.array(perms).tolist()
        cost = calls
        sd = np.array(perms).std(axis=0, ddof=1) / np.sqrt(len(perms))
    else:
        draws = []
        est = []
        for i in range(M):
            xs = []
            for t in range(n):
                k = t % M if design == "stratbal" else rng.randrange(M)
                others = [j for j in range(M) if j != i]
                S = frozenset(rng.sample(others, k))
                xs.append(g(S | {i}) - g(S))
                draws.append(xs[-1])
            est.append(float(np.mean(xs)))
            draws[-1] = xs[-1]
        cost = g.n_evals
        sd = float("nan")
    out = {"budget_s": budget, "instances": insts, "design": design, "n": n,
           "seed": seed, "shapley_ppm": {nm: round(float(v), 1)
                                         for nm, v in zip(COMPONENT_ORDER, est)},
           "game_evals_used": g.n_evals, "declared_cost": cost,
           "wall_s": round(time.time() - t0, 1)}
    if design != "perm":
        # per-component CI from the draws
        idx = 0
        per = {}
        for i, nm in enumerate(COMPONENT_ORDER):
            xs = np.array(draws[i * n:(i + 1) * n])
            per[nm] = [round(float(xs.mean() - 1.96 * xs.std(ddof=1) / np.sqrt(n)), 1),
                       round(float(xs.mean() + 1.96 * xs.std(ddof=1) / np.sqrt(n)), 1)]
        out["ci95_from_draws"] = per
    else:
        per = {}
        A = np.array(perms)
        for i, nm in enumerate(COMPONENT_ORDER):
            per[nm] = [round(float(A[:, i].mean() - 1.96 * A[:, i].std(ddof=1)
                                    / np.sqrt(len(perms))), 1),
                       round(float(A[:, i].mean() + 1.96 * A[:, i].std(ddof=1)
                                    / np.sqrt(len(perms))), 1)]
        out["ci95_from_draws"] = per
    (outdir / "result.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
