#!/usr/bin/env python3
"""M-D: aggregate the exact sweep into published tables.

Reads  data/descent_stats.csv, data/transition_stats.csv
Writes data/agg_descent.csv, data/agg_transition.csv, data/SUMMARY.md

Usage:  taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
"""
import csv, collections, statistics, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def load(name):
    with open(DATA / name) as f:
        return list(csv.DictReader(f))


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    d = load("descent_stats.csv")
    t = load("transition_stats.csv")
    dg = collections.defaultdict(list)
    for r in d:
        dg[(r["family"], int(r["n"]), r["op"])].append(r)
    out = []
    for (fam, n, op), v in sorted(dg.items(), key=lambda z: (z[0][1], z[0][0], z[0][2])):
        K = [int(x["K_attractors"]) for x in v]
        out.append(dict(
            family=fam, n=n, op=op, n_inst=len(v),
            K_mean=mean(K), K_min=min(K), K_max=max(K),
            K_over_states=mean([int(x["K_attractors"]) / int(x["n_states"]) for x in v]),
            optimal_basin_mass=mean([float(x["optimal_basin_mass"]) for x in v]),
            largest_basin_frac=mean([float(x["largest_basin_frac"]) for x in v]),
            basin_entropy_nats=mean([float(x["basin_entropy_nats"]) for x in v]),
            basin_entropy_frac_of_max=mean([float(x["basin_entropy_frac_of_max"]) for x in v]),
            mean_depth=mean([float(x["mean_depth"]) for x in v]),
            max_depth=mean([int(x["max_depth"]) for x in v]),
            n_size1_basins=mean([int(x["n_size1_basins"]) for x in v]),
            n_multi_component_basins=sum(int(x["n_multi_component_basins"]) for x in v),
            basin_connected_frac=mean([float(x["basin_connected_frac"]) for x in v]),
            n_ties=mean([int(x["n_ties"]) for x in v]),
            mean_attractor_gap=mean([float(x["mean_attractor_gap"]) for x in v]),
        ))
    with open(DATA / "agg_descent.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)

    tg = collections.defaultdict(list)
    for r in t:
        tg[(r["family"], int(r["n"]))].append(r)
    tout = []
    for (fam, n), v in sorted(tg.items(), key=lambda z: (z[0][1], z[0][0])):
        multi = [x for x in v if int(x["K"]) > 1]
        tout.append(dict(
            family=fam, n=n, n_inst=len(v),
            K=mean([int(x["K"]) for x in v]),
            kicks_per_attractor=mean([int(x["kicks"]) / max(1, int(x["K"])) for x in v]),
            n_components_mean=mean([int(x["n_components"]) for x in v]),
            n_components_max=max(int(x["n_components"]) for x in v),
            diameter=mean([float(x["diameter"]) for x in multi]) if multi else 0.0,
            diameter_max=max((float(x["diameter"]) for x in multi), default=0.0),
            self_loop_frac=mean([float(x["self_loop_frac"]) for x in v]),
            spectral_gap=mean([float(x["spectral_gap"]) for x in v]),
            spectral_gap_nonvalid=mean([float(x["spectral_gap"]) for x in multi]) if multi else 0.0,
        ))
    with open(DATA / "agg_transition.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tout[0].keys()))
        w.writeheader(); w.writerows(tout)

    # family/seed inventory straight from the data, so the header cannot go stale
    fam_seeds = collections.defaultdict(set)
    ns = set()
    for r in d:
        fam_seeds[r["family"]].add(r["seed"])
        ns.add(int(r["n"]))
    inv = ", ".join(f"{f} ({len(fam_seeds[f])} seed"
                    f"{'s' if len(fam_seeds[f]) != 1 else ''})"
                    for f in sorted(fam_seeds))
    n_inst = len({(r["family"], r["n"], r["seed"]) for r in d})
    lines = ["# M-D exact sweep — aggregate tables", "",
             f"Instances: {n_inst} instance/n pairs, n = {min(ns)}..{max(ns)}, families: {inv}; "
             f"|X_n| = (n-1)!/2 exhaustive in every case (all states enumerated, no sampling). "
             f"Rows below = {len(d)} (instance x operator) cells.", "",
             "## Descent / basins (best and first improvement)", "",
             "| family | n | op | K | opt-basin mass | H/Hmax | mean depth | #inst |",
             "|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['family']} | {r['n']} | {r['op']} | {r['K_mean']:.2f} | "
                     f"{r['optimal_basin_mass']:.3f} | {r['basin_entropy_frac_of_max']:.3f} | "
                     f"{r['mean_depth']:.2f} | {r['n_inst']} |")
    lines += ["", "## Double-bridge attractor transition graph (best-improvement attractors)", "",
              "| family | n | K | self-loop | #components | diameter | spectral gap |",
              "|---|---|---|---|---|---|---|"]
    for r in tout:
        lines.append(f"| {r['family']} | {r['n']} | {r['K']:.2f} | {r['self_loop_frac']:.3f} | "
                     f"{r['n_components_max']} | {r['diameter_max']:.1f} | {r['spectral_gap']:.3f} |")
    (DATA / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {DATA/'agg_descent.csv'}, {DATA/'agg_transition.csv'}, {DATA/'SUMMARY.md'}")


if __name__ == "__main__":
    main()
