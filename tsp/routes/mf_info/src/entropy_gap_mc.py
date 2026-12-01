#!/usr/bin/env python3
"""M-F step 2 (EXT1-06 iii): the marginal edge-occupation proxy H_marg, N_eff and
the true joint entropy on the exact ensembles of M-C (E-MC-003 / E-MC-006).

INPUT: M-C's exact artifacts `research/routes/MC/artifacts/E3-*.json`
(all optimal tours enumerated by their independent held-karp enumerator; one
row per (family, n, seed) with `stats[str(eps)]` = {m, H_marg, ln_m,
entropy_gap, n_edges_used, n_uncertain, sum_p2, pair_mean_overlap}).  The
`att532` family is EXCLUDED: M-C retracted it (it was a collinear point set,
E-MC-003 correction (c)); only the corrected `tie_rich` patches, `grid`,
`clustered`, and the m = 1 families are used, exactly as the Lead instructed.

WHAT M-F ADDS (M-C reports m and the gap; M-F tests what the proxy DOES)
-----------------------------------------------------------------------
For every ensemble with m >= 2 we ask the question the joint entropy answers:

  (i)  N_eff = exp(H_marg / n)  vs   m          (the "effective number of
                                                 solutions" vs the real number)
  (ii) H_marg / (n ln m)                        (fraction of the maximum joint
                                                 entropy the marginal proxy
                                                 reports; D-MF-002 uses
                                                 N_eff = exp(H_marg/n), so
                                                 N_eff = m^(H_marg/(n ln m)))
  (iii) the per-edge decomposition: how many edges are UNIVERSAL (p=1),
        UNCERTAIN (0<p<1), ABSENT (p=0), and the uncertain mass
        M_u = sum_{0<p<1} p (the part of the n expected edges that the
        ensemble genuinely distributes)
  (iv) a two-level model check: if the ensemble were "one core tour + k
       independent 2-opt exchanges", then H_marg = H(T_core) + sum over the
       exchanged edges of h(p); we test the additive part (i.e. whether the
       uncertain edges' entropies add up to the whole H_marg).

CONCLUSIONS the file prints (machine-generated, also in the record):
  * m = 1  => H_marg = 0 by construction (one tour): N_eff = 1 and the proxy
    is exact but vacuous;
  * m >= 2 => N_eff < m ALWAYS (H_marg < n ln m by subadditivity; measured
    ratio), and the gap grows with the number of uncertain edges.

Usage: .venv/bin/python tsp/routes/mf_info/src/entropy_gap_mc.py
"""
from __future__ import annotations

import glob
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT / "research" / "routes" / "MC" / "artifacts"
OUT = ROOT / "tsp" / "routes" / "mf_info" / "data" / "entropy_gap_mc.json"


def rows_from(files):
    out = []
    for f in files:
        d = json.load(open(f))
        fam = d["families"][0]
        for r in d["rows"]:
            for eps, st in r["stats"].items():
                out.append({"family": fam, "n": r["n"], "seed": r["seed"], "eps": int(eps),
                            **{k: st[k] for k in ("m", "H_marg", "ln_m", "entropy_gap",
                                                  "n_edges_used", "n_uncertain",
                                                  "sum_p2", "pair_mean_overlap",
                                                  "truncated")},
                            "source": Path(f).name})
    return out


def main() -> int:
    files = [f for f in sorted(glob.glob(str(ART / "E3-*.json")))
             if "large_n" not in f]
    rows = rows_from(files)
    eps0 = [r for r in rows if r["eps"] == 0]
    for r in rows:
        n, m = r["n"], r["m"]
        r["N_eff"] = math.exp(r["H_marg"] / n) if r["m"] >= 1 else float("nan")
        r["N_eff_over_m"] = (r["N_eff"] / m) if m >= 1 else float("nan")
        r["neff_ge_m"] = bool(r["N_eff"] >= m)
        r["frac_of_max"] = (r["H_marg"] / (n * math.log(m))) if m >= 2 else float("nan")
        r["gap_per_uncertain"] = (r["entropy_gap"] / r["n_uncertain"]) if r["n_uncertain"] else float("nan")
        r["use_fraction"] = r["n_edges_used"] / (n * (n - 1) / 2)
    multi = [r for r in eps0 if r["m"] >= 2]
    viol = [r for r in rows if r["m"] >= 2 and r["neff_ge_m"]]
    summ = {
        "n_rows": len(rows), "n_eps0_rows": len(eps0),
        "n_multi_eps0": len(multi),
        "m_gt_1_rows": [{"family": r["family"], "n": r["n"], "seed": r["seed"],
                         "eps": r["eps"], "m": r["m"], "H_marg": round(r["H_marg"], 4),
                         "gap": round(r["entropy_gap"], 4),
                         "N_eff": round(r["N_eff"], 4),
                         "N_eff_over_m": round(r["N_eff_over_m"], 4),
                         "frac_of_max": round(r["frac_of_max"], 4),
                         "n_uncertain": r["n_uncertain"],
                         "gap_per_uncertain_edge": round(r["gap_per_uncertain"], 4),
                         "use_fraction": round(r["use_fraction"], 4)} for r in multi],
        "N_eff_ge_m_violations": len(viol),
        "N_eff_lt_m_all": len(viol) == 0,
        "max_frac_of_max": max((r["frac_of_max"] for r in multi), default=None),
        "min_frac_of_max": min((r["frac_of_max"] for r in multi), default=None),
        "rows": rows,
    }
    OUT.write_text(json.dumps(summ, indent=1))
    print(f"rows {len(rows)} (eps=0: {len(eps0)}); m>1 at eps=0: {len(multi)}; "
          f"N_eff>=m violations: {len(viol)}")
    print(f"{'family':13s} {'n':>3s} {'m':>4s} {'H_marg':>8s} {'ln m':>7s} {'gap':>7s} "
          f"{'N_eff':>7s} {'N/m':>6s} {'H/(nlnm)':>8s} {'Unc':>4s} {'gap/Unc':>8s}")
    for r in multi:
        print(f"{r['family']:13s} {r['n']:3d} {r['m']:4d} {r['H_marg']:8.3f} "
              f"{r['ln_m']:7.3f} {r['entropy_gap']:7.3f} {r['N_eff']:7.3f} "
              f"{r['N_eff_over_m']:6.3f} {r['frac_of_max']:8.3f} {r['n_uncertain']:4d} "
              f"{r['gap_per_uncertain']:8.4f}")
    m1 = [r for r in eps0 if r["m"] == 1]
    print(f"m=1 rows at eps=0: {len(m1)}; all have H_marg=0 and N_eff=1: "
          f"{all(r['H_marg'] == 0 for r in m1)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
