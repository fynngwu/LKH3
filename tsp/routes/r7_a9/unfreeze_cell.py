"""Prototype C, part 3: recovery from a *wrong compression*.

The question the user's brief asks: if the frozen content is wrong (built from a
worse ensemble), can the solver detect and recover? The machinery is route A3's
`unfreeze`, which refines the fragment system by releasing the interior of a
fragment while keeping its two ports frozen — the arrangement, and therefore the
current tour, is preserved exactly, but the class the DP searches becomes larger.

Cell design (dev, cheap):
  ensemble   = K = 5 LKH runs at 1 s            -> consensus edges (min_frac 1.0)
  incumbent  = LKH at 2 s                        -> the tour to be compressed
  F0         = incumbent cut at non-consensus edges
  solve      = exact DP over F0                  -> c_dp  (<= c_inc by D7-A1-001)
  unfreeze   = "headtail" and ("budget", beta)   -> re-solve -> c_ht, c_beta
  reference  = the fully converged cost of the instance (LKH at 20 s)

Command:  OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r7_a9.unfreeze_cell
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import tsp.harness as H
from tsp.routes.r7_common import tourlib as TL
from tsp.routes.r7_common import reference as R
from tsp.routes.r7_a3 import consensus as C
from tsp.routes.r7_a9 import amso

OUT = ROOT / "tsp" / "runs" / "r7_a9" / "results"
CACHE = ROOT / "tsp" / "runs" / "r7_a9" / "inputs"


def lkh_tour(inst, budget, seed, tag):
    p = CACHE / f"{tag}_B{budget:g}_s{seed}.tour"
    if p.exists():
        t = H.read_tour(p)
        ok, c, _ = H.check_tour(inst, t)
        if ok:
            return c, t
    res = H.run_lkh(Path(inst.path), budget, seed, solver="r7_unfreeze")
    if res.status == "ok" and res.run_dir:
        src = Path(res.run_dir) / "tour.tsp"
        if src.exists():
            p.write_text(src.read_text())
            t = H.read_tour(p)
            ok, c, _ = H.check_tour(inst, t)
            if ok:
                return c, t
    raise RuntimeError(f"{tag} B={budget} s={seed}: no verified tour")


def main():
    rows = []
    for name, mk in (("r7_uniform_500_s42", lambda: TL.small_instance(500, "uniform", 42)),
                     ("r7_uniform_300_s41", lambda: TL.small_instance(300, "uniform", 41))):
        inst = mk()
        tag = inst.name
        c_ref, _ = lkh_tour(inst, 20.0, 1, f"{tag}_ref")
        c_inc, inc = lkh_tour(inst, 2.0, 1, f"{tag}_inc")
        ens = [lkh_tour(inst, 1.0, s, f"{tag}_ens")[1] for s in range(1, 6)]
        edges, _ = C.consensus_edges(ens, 1.0)
        frags0, n_frozen = amso.cut_frozen_from_tours(inc, ens, 1.0)
        m0 = len(frags0)
        if m0 > 16:
            frags0 = frags0[:16] + [TL.Fragment(tuple(v for f in frags0[16:] for v in f.nodes))]
            m0 = len(frags0)
        order0, orient0 = TL.arrangement_of_tour(frags0, inc)
        c0 = TL.arrangement_cost(inst, frags0, order0, orient0)
        assert c0 == c_inc, (c0, c_inc)

        def solve(frags, order, orient):
            cf, of, orf, _ = R.exact_arrangement_dp(inst, frags)
            exp = TL.expand(frags, of, orf)
            ok, cfv, _ = H.check_tour(inst, exp)
            assert ok and cfv == cf
            return cf, len(frags)

        c_dp, m_dp = solve(frags0, order0, orient0)
        arm = {}
        for pol_name, pol in (("headtail", "headtail"),
                              ("budget0.005", ("budget", 0.005)),
                              ("budget0.01", ("budget", 0.01)),
                              ("budget0.02", ("budget", 0.02))):
            fr, orr, ori = C.unfreeze(frags0, order0, orient0, inst, pol)
            # the refinement must not change the tour it comes from
            assert TL.arrangement_cost(inst, fr, orr, ori) == c_inc
            m_u = len(fr)
            if m_u > 16:
                # the tension this cell exists to expose: node-level unfreezing
                # leaves the exact-DP regime immediately
                arm[pol_name] = {"m": m_u, "cost": None, "ppm_vs_inc": None,
                                 "frac_of_inc_gap": None,
                                 "note": "m > 16: exact DP infeasible"}
                continue
            c_u, m_u2 = solve(fr, orr, ori)
            arm[pol_name] = {"m": m_u2, "cost": c_u,
                             "ppm_vs_inc": round(1e6 * (c_inc - c_u) / c_inc, 2),
                             "frac_of_inc_gap": round((c_inc - c_u) / max(1, c_inc - c_ref), 3)}
        row = {"instance": tag, "n": inst.n, "reference_20s": c_ref, "incumbent_2s": c_inc,
               "inc_gap_ppm": round(1e6 * (c_inc - c_ref) / c_ref, 2),
               "ensemble_B": 1.0, "consensus_edges": len(edges), "frozen_edges": n_frozen,
               "m0": m0, "dp_cost": c_dp,
               "dp_gain_ppm": round(1e6 * (c_inc - c_dp) / c_inc, 2), "arms": arm}
        rows.append(row)
        print(json.dumps(row), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUT / "unfreeze_cell.json", "w"), indent=1)
    lines = ["# Prototype C, part 3 — recovery from a wrong compression", "",
             "Ensemble = 5 LKH runs at 1 s; incumbent = LKH at 2 s; reference = LKH at 20 s.",
             "`dp_gain_ppm` = exact DP over the consensus-frozen compression.",
             "`frac_of_inc_gap` = fraction of the incumbent's gap to the reference that",
             "an unfreeze policy recovers.", "",
             "| instance | ref 20 s | inc 2 s | inc gap ppm | consensus edges | m0 | dp gain ppm | policy | m | cost | ppm vs inc | frac of gap |",
             "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|"]
    for r in rows:
        for pol, a in r["arms"].items():
            if a["cost"] is None:
                lines.append(f"| {r['instance']} | {r['reference_20s']} | {r['incumbent_2s']} | "
                             f"{r['inc_gap_ppm']} | {r['consensus_edges']} | {r['m0']} | {r['dp_gain_ppm']} | "
                             f"{pol} | {a['m']} | — | — | — (m > 16) |")
            else:
                lines.append(f"| {r['instance']} | {r['reference_20s']} | {r['incumbent_2s']} | "
                             f"{r['inc_gap_ppm']} | {r['consensus_edges']} | {r['m0']} | {r['dp_gain_ppm']} | "
                             f"{pol} | {a['m']} | {a['cost']} | {a['ppm_vs_inc']} | {a['frac_of_inc_gap']} |")
    (OUT / "unfreeze_cell.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
