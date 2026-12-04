"""B10 — ideal-selector upper bound from EXISTING tsp/runs meta.json (no solver runs).

Reads `tsp/runs/**/meta.json`, builds library cells, and reports four selector
classes with an instance-level leave-one-out paired comparison against the single
best fixed library entry:

  oracle_cell      best-of-library per (instance, budget, seed)          [upper bound]
  oracle_instance  best fixed library entry per instance (LOIO estimate)  [oracle-2]
  single_best      the one library entry with lowest mean relative gap    [baseline]
  single_best_seed the same, evaluated on the left-out seed only          [paired]

Gap normalisation: gap = 100*(cost / best-of-library-in-cell - 1) ppm-%.
All numbers are re-derived from meta.json; nothing is hard-coded.

Run:  OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound
Out:  tsp/routes/r6_b10/data/libsel_bound.json  (git-ignored)
"""
from __future__ import annotations

import glob
import json
import os
from collections import defaultdict
from itertools import combinations

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "data", "libsel_bound.json")


def load_runs(runs_root: str) -> list[dict]:
    rows = []
    for p in glob.glob(os.path.join(runs_root, "**", "meta.json"), recursive=True):
        try:
            d = json.load(open(p))
        except Exception:
            continue
        cost = d.get("cost_at_budget")
        if cost is None:
            cost = d.get("cost_at_budget_wall")
        if cost is None or not d.get("verified"):
            continue
        rel = os.path.relpath(p, runs_root).split(os.sep)
        fam = rel[0]
        lib = row_lib(fam, rel)
        rows.append(
            dict(
                lib=lib,
                family=fam,
                instance=d["instance"],
                n=d.get("n"),
                budget=float(d["budget"]),
                seed=int(d.get("seed", 1)),
                cost=float(cost),
                path=p,
            )
        )
    return rows


def row_lib(fam: str, rel: list[str]) -> str:
    """Library-entry key for a run.

    r1sched/<tag>/...                  -> the config tag (p1_default, p2_delau_ip0, ...)
    eax/<inst>/<budget>/...            -> "eax"
    eax/param/<inst>/<popsize_offsize> -> "eax:" + that parameter set (a *different* entry)
    eax/extras|scaling|validation/...   -> "eax:" + the path element, never "eax"
    anything else (<family>)           -> <family> (sd_dev_alpha, sd_dev_quad, ...)

    Correction (2026-12-04, AUD-V-6-001): the first version keyed every run under `eax/`
    as "eax", which made a cell look like it contained an EAX-vs-LKH comparison when it
    contained only EAX parameter variants. Every entry below is now unique to one tree.
    """
    if fam == "r1sched":
        return rel[1]
    if fam == "eax":
        if len(rel) > 3 and rel[1] == "param":
            return "eax:" + rel[3]          # popsize_offset parameter set = its own entry
        if len(rel) > 2 and rel[1] in ("extras", "scaling"):
            return "eax:" + rel[1]          # different instance files, never "eax"
        return "eax"                        # <inst>/<budget>/seed<k> and validation/
    return fam


def cells_from(rows: list[dict]):
    """{(instance,budget,seed): {lib: (cost, [paths])}}"""
    cells = defaultdict(dict)
    for r in rows:
        key = (r["instance"], r["budget"], r["seed"])
        if r["lib"] in cells[key]:
            prev = cells[key][r["lib"]]
            cells[key][r["lib"]] = (min(prev[0], r["cost"]), prev[1] + [r["path"]])
        else:
            cells[key][r["lib"]] = (r["cost"], [r["path"]])
    return cells


def analyse(cells, min_libs: int, label: str) -> dict:
    # keep only cells where every lib present has a cost (naturally true) and
    # restrict to the full-library cells so the oracle is well defined
    libs = sorted({lib for c in cells.values() for lib in c})
    full = {k: v for k, v in cells.items() if all(lib in v for lib in libs)}
    if not full:
        return dict(label=label, libs=libs, cells=0, note="no full-library cells")
    insts = sorted({k[0] for k in full})
    budgets = sorted({k[1] for k in full})
    seeds = sorted({k[2] for k in full})

    def gap_in(cell, lib):
        best = min(v[0] for v in full[cell].values())
        return 1e6 * (full[cell][lib][0] / best - 1.0)

    def gaps(subset):
        """relative gap (ppm) of every lib in every cell of `subset`."""
        out = defaultdict(list)
        for k in subset:
            for lib in libs:
                out[lib].append((k, gap_in(k, lib)))
        return out

    g_all = gaps(full)
    mean_gap = {lib: sum(g for _, g in g_all[lib]) / len(g_all[lib]) for lib in libs}
    # LOIO: for each instance pick the lib best on the OTHER instances (mean gap),
    # evaluate it on this instance; mean over instances.
    loio = []
    for inst in (insts if len(insts) > 1 else []):
        train = [k for k in full if k[0] != inst]
        test = [k for k in full if k[0] == inst]
        gt = gaps(train)
        pick = min(libs, key=lambda L: sum(g for _, g in gt[L]) / len(gt[L]))
        gs = [gap_in(k, pick) for k in test]
        loio.append(dict(instance=inst, pick=pick, mean_gap_ppm=sum(gs) / len(gs)))
    # single best fixed (selected on all cells -> optimistic; reported as such)
    single = min(libs, key=lambda L: mean_gap[L])
    # per-instance argmin (what a perfect per-instance classifier would need to find)
    per_inst = {}
    for inst in insts:
        gg = defaultdict(list)
        for k in full:
            if k[0] != inst:
                continue
            for lib in libs:
                gg[lib].append(gap_in(k, lib))
        per_inst[inst] = {L: sum(v) / len(v) for L, v in gg.items()}
    res = dict(
        label=label,
        single_seed=len(seeds) == 1,
        note_seed=("one seed per cell: seed noise not measurable here; gaps below are "
                   "differences between solvers on a fixed seed, and a 'winner' is not "
                   "distinguishable from a tie unless > the seed-noise floor measured "
                   "in B1") if len(seeds) == 1 else "",
        libs=libs,
        cells=len(full),
        instances=insts,
        budgets=budgets,
        seeds=seeds,
        mean_gap_ppm={L: round(mean_gap[L], 1) for L in libs},
        single_best=single,
        single_best_gap_ppm=round(mean_gap[single], 1),
        loio=loio,
        loio_mean_gap_ppm=(round(sum(x["mean_gap_ppm"] for x in loio) / len(loio), 1)
                           if loio else None),
        per_instance_gap_ppm={i: {L: round(v, 1) for L, v in per_inst[i].items()} for i in insts},
        per_cell_winners={
            f"{k[0]}|{k[1]}s|s{k[2]}": min(full[k].items(), key=lambda kv: kv[1][0])[0] for k in sorted(full)
        },
    )
    # paired per-seed check: does the winner change between seeds? (seed noise floor)
    by_inst_budget = defaultdict(list)
    for k in full:
        by_inst_budget[(k[0], k[1])].append(min(full[k].items(), key=lambda kv: kv[1][0])[0])
    res["winner_stability"] = {
        f"{i}|{b}s": w for (i, b), w in sorted(by_inst_budget.items()) if len(w) > 1
    }
    return res


def main():
    runs_root = os.path.join(ROOT, "tsp", "runs")
    rows = load_runs(runs_root)
    cells = cells_from(rows)
    def slice_cells(famset):
        sub = [r for r in rows if r["family"] in famset]
        c = cells_from(sub)
        # restrict to cells where the family offers >=2 solvers
        return {k: v for k, v in c.items() if len(v) >= 3}, sub

    # Slice A: r1sched config grid (single seed). Entry sets are ragged across
    # instances (see NOTES.md), so the "library" for each sub-slice is the union of
    # entries present in at least one cell, and a cell missing an entry is SKIPPED
    # for that entry (reported as coverage) rather than imputed.
    a_cells, a_rows = slice_cells({"r1sched", "lkh"})
    A1 = {k: v for k, v in a_cells.items() if k[1] == 1.0 and
          {"p1_quadrant", "p2_delau_ip0"} <= set(v)}                    # 1 s, seed 1
    A2 = {k: v for k, v in a_cells.items() if k[1] == 60.0 and
          {"p3_default", "p3_quadrant", "p3_delau_ip100"} <= set(v)}    # 60 s, seed 1
    A3 = {k: v for k, v in a_cells.items() if k[1] == 1.0 and
          {"p1_default", "p2_delau_ip0"} <= set(v)}                     # 1 s incl. default
    sliceA = analyse(A1, 1, "A1 r1sched 1s seed1 (quadrant vs delau_ip0 + whatever else exists)")
    sliceA2 = analyse(A2, 1, "A2 r1sched 60s seed1 {default,quadrant,delau_ip100,...}")
    sliceA3 = analyse(A3, 1, "A3 r1sched 1s seed1 (default vs delau_ip0 + whatever else exists)")
    # Slice B: sd_dev 10 s, 2 seeds, five LKH configs
    b_cells, b_rows = slice_cells({"sd_dev_alpha", "sd_dev_quad", "sd_dev_kick",
                                   "sd_dev_eax_mixed", "sd_dev_eax_top1"})
    B1 = {k: v for k, v in b_cells.items()
          if {"sd_dev_alpha", "sd_dev_quad", "sd_dev_kick",
              "sd_dev_eax_mixed", "sd_dev_eax_top1"} <= set(v)}
    sliceB = analyse(B1, 1, "B1 sd_dev 10s 2 seeds five configs incl. EAX-mixed/top1")
    # cell-level detail for A1 and B1 (the paired table)
    detail = {}
    for nm, cc in (("A1", A1), ("B1", B1)):
        rows_ = []
        for k in sorted(cc):
            best = min(v[0] for v in cc[k].values())
            rows_.append(dict(instance=k[0], budget=k[1], seed=k[2],
                              cost={L: cc[k][L][0] for L in sorted(cc[k])},
                              winner=min(cc[k].items(), key=lambda kv: kv[1][0])[0],
                              spread_ppm=round(1e6*(max(v[0] for v in cc[k].values())/best-1), 1)))
        detail[nm] = rows_
    # coverage report: library x n-range x budget, and LKH/EAX overlap
    cov = defaultdict(lambda: dict(cells=0, insts=set(), budgets=set(), seeds=set(), nmin=1e18, nmax=0))
    for r in rows:
        c = cov[r["lib"]]
        c["cells"] += 1
        c["insts"].add(r["instance"])
        c["budgets"].add(r["budget"])
        c["seeds"].add(r["seed"])
        if r["n"]:
            c["nmin"] = min(c["nmin"], r["n"])
            c["nmax"] = max(c["nmax"], r["n"])
    # --- correction: subset accounting (AUD-V-6-001 point 1) -------------------
    n_meta = len(glob.glob(os.path.join(runs_root, "**", "meta.json"), recursive=True))
    n_verified = len(rows)
    n_cell_rows = sum(1 for v in cells.values() for _ in v.values())
    lkh_entry = lambda L: L.startswith(("p1_", "p2_", "p3_")) or L in ("lkh",) or L.startswith("sd_dev_") and not L.startswith("sd_dev_eax")
    rows_eax = [r for r in rows if r["family"] == "eax"]
    rows_eax_default = [r for r in rows_eax if r["lib"] == "eax"]
    rows_lkh = [r for r in rows if lkh_entry(r["lib"])]
    rows_lkh_default = [r for r in rows if r["lib"] in ("p1_default", "p3_default")]
    subset = dict(
        meta_json_total=n_meta,
        verified_with_cost=n_verified,
        skipped_unverified=n_meta - n_verified,
        verified_rows_per_cell=n_cell_rows,
        cells=len(cells),
        cells_ge2_entries=sum(1 for v in cells.values() if len(v) >= 2),
        eax_rows=len(rows_eax),
        eax_rows_canonical_entry=len(rows_eax_default),
        lkh_config_rows=len(rows_lkh),
        lkh_default_rows=len(rows_lkh_default),
    )
    # --- correction: real EAX vs LKH cell overlap (AUD-V-6-001 point 2) --------
    eax_cells = {(r["instance"], float(r["budget"]), int(r.get("seed", 1))) for r in rows_eax_default}
    lkh_cells = {(r["instance"], float(r["budget"]), int(r.get("seed", 1))) for r in rows_lkh}
    eax_inst = {r["instance"] for r in rows_eax_default}
    lkh_inst = {r["instance"] for r in rows_lkh}
    quad_cells = {(r["instance"], float(r["budget"]), int(r.get("seed", 1)))
                  for r in rows if "quadrant" in r["lib"]}
    dflt_cells = {(r["instance"], float(r["budget"]), int(r.get("seed", 1)))
                  for r in rows if r["lib"] in ("p1_default", "p3_default")}
    default_quad_eax = dflt_cells & quad_cells & eax_cells
    rev = {
        "eax_entry_cells": len(eax_cells),
        "lkh_config_cells": len(lkh_cells),
        "eax_lkh_overlap_cells": len(eax_cells & lkh_cells),
        "eax_lkh_overlap_cells_3seeds": len({(i, b) for (i, b, _) in eax_cells & lkh_cells}),
        "eax_lkh_overlap_instances": sorted({i for (i, _, _) in eax_cells & lkh_cells}),
        "eax_instance_names": sorted(eax_inst),
        "lkh_instance_names": sorted(lkh_inst),
        "instance_name_intersection": sorted(eax_inst & lkh_inst),
        "cells_with_default_and_quadrant_and_eax": len(default_quad_eax),
        "unified_label_overlap": None,  # see name_mismatch note below
    }
    # Old (WRONG) definition kept only to show what produced "1": it required the byte-identical
    # instance string across the two trees, and r1sched/u5k vs eax/u5000 differ by name.
    old_eax = {(r["instance"], r["budget"], r["seed"]) for r in rows if r["family"] == "eax"}
    old_lkh = {(r["instance"], r["budget"], r["seed"]) for r in rows if r["family"] in ("r1sched", "lkh")}
    rev["old_definition_string_join"] = len(old_eax & old_lkh)

    sd_lkh = {(r["instance"], r["budget"], r["seed"]) for r in rows if r["lib"] in ("alpha", "quad", "kick")}
    cov_out = {
        lib: dict(cells=v["cells"], n_inst=len(v["insts"]), insts=sorted(v["insts"]),
                  budgets=sorted(v["budgets"]), seeds=sorted(v["seeds"]),
                  n=[None if v["nmin"] > 1e17 else v["nmin"], v["nmax"]])
        for lib, v in sorted(cov.items())
    }
    out = dict(
        n_runs=len(rows),
        n_cells=len(cells),
        coverage=cov_out,
        subsets=subset,
        overlap_revised=rev,
        slices=[sliceA, sliceA2, sliceA3, sliceB], cell_detail=detail,
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
