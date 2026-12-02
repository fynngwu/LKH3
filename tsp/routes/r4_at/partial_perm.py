"""Partial-safe estimate of the 10 s permutation pass.

Reads rows.json (coalition -> gap) and replays the permutation sampler's random
order (random.Random(9000+seed)) to recover the completed permutations, so an
estimate and its standard error are available even if the run is stopped early.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from components import COMPONENT_ORDER  # noqa: E402
from bench import DATA  # noqa: E402

M = len(COMPONENT_ORDER)


def main() -> int:
    budget = float(sys.argv[1])
    seed = int(sys.argv[2])
    n_perms = int(sys.argv[3])
    d = DATA / f"sample_perm_b{budget:g}_s{seed}"
    rows = json.loads((d / "rows.json").read_text())
    v = {}
    for r in rows:
        v[frozenset(r["coalitions"])] = r["v"]
    insts = sorted({r["instance"] for r in rows})
    print(f"measured coalitions: {len(v)} over {insts}")
    rng = random.Random(9000 + seed)
    done = []
    for t in range(n_perms):
        order = list(range(M))
        rng.shuffle(order)
        cur = frozenset()
        marg = {}
        ok = True
        for i in order:
            nxt = cur | {COMPONENT_ORDER[i]}
            if nxt not in v:
                ok = False
                break
            marg[COMPONENT_ORDER[i]] = v[nxt] - v[cur]
            cur = nxt
        if ok:
            done.append(marg)
    print(f"completed permutations: {len(done)} / {n_perms}")
    if not done:
        return 1
    A = np.array([[m.get(nm, np.nan) for nm in COMPONENT_ORDER] for m in done])
    est = np.nanmean(A, axis=0)
    se = np.nanstd(A, axis=0, ddof=1) / np.sqrt(A.shape[0])
    out = {}
    for k, nm in enumerate(COMPONENT_ORDER):
        out[nm] = {"shapley_ppm": round(float(est[k]), 1),
                   "se_ppm": round(float(se[k]), 1),
                   "ci95": [round(float(est[k] - 1.96 * se[k]), 1),
                            round(float(est[k] + 1.96 * se[k]), 1)]}
    res = {"budget_s": budget, "instances": insts, "design": "permutation",
           "n_perms_completed": len(done), "n_perms_planned": n_perms,
           "components": out,
           "raw_marginals": [[None if np.isnan(x) else round(float(x), 1)
                              for x in row] for row in A]}
    (d / "partial_result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
