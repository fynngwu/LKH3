"""Paired analysis of the Round-7 equal-budget table.

Primary metric: ``cost_at_budget`` (the best verified tour produced within the
wall budget, reconstructed from each arm's own stage trace).  ``cost`` = the
final tour is reported as a secondary column and is NEVER the basis of a claim,
because LKH checks its time limit only between trials and therefore overshoots.

Command:  .venv/bin/python -m tsp.routes.r7_a9.analyze
"""
import csv, math, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / "tsp" / "runs" / "r7_a9" / "results"


def load(path):
    rows = [r for r in csv.DictReader(open(path))]
    for r in rows:
        for k in ("cost", "cost_at_budget", "final_cost", "initial_cost", "m"):
            if r.get(k) in (None, "", "None", "null"):
                r[k] = None
            elif k != "m":
                r[k] = int(float(r[k]))
            else:
                r[k] = int(float(r[k]))
        r["budget"] = float(r["budget"])
        r["seed"] = int(r["seed"])
        r["wall_s"] = float(r["wall_s"]) if r.get("wall_s") else None
        r["verified"] = str(r.get("verified")).lower() in ("true", "1")
    return rows


def sign_test(w, l):
    n = w + l
    if n == 0:
        return 1.0
    k = min(w, l)
    # two-sided exact binomial under p=1/2
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main():
    path = RES / "main.csv"
    if not path.exists():
        print("no main.csv yet")
        return 1
    rows = load(path)
    base = {}
    for r in rows:
        if r["arm"] == "lkh":
            base[(r["instance"], r["budget"], r["seed"])] = r
    arms = sorted({r["arm"] for r in rows if r["arm"] != "lkh"})
    lines = ["# Round-7 equal-budget table (dev split)", "",
             "Primary metric `cost_at_budget`; `wall` is end-to-end seconds. "
             "LKH overshoots its TIME_LIMIT between trials, so its wall exceeds the budget; "
             "the same grace applies to both arms and the metric is what each arm had produced "
             "*within* the budget.", ""]
    summary = []
    for arm in arms:
        recs = [r for r in rows if r["arm"] == arm]
        ppm, wins, losses, ties, dnf = [], 0, 0, 0, 0
        for r in recs:
            b = base.get((r["instance"], r["budget"], r["seed"]))
            if b is None:
                continue
            a, c = r["cost_at_budget"], b["cost_at_budget"]
            if c is None:
                continue
            if a is None:
                dnf += 1
                continue
            d = 1e6 * (a - c) / c
            ppm.append(d)
            if a < c:
                wins += 1
            elif a > c:
                losses += 1
            else:
                ties += 1
        if ppm:
            mean = sum(ppm) / len(ppm)
            summary.append({"arm": arm, "cells": len(ppm), "mean_ppm": mean,
                            "median_ppm": sorted(ppm)[len(ppm) // 2],
                            "min_ppm": min(ppm), "max_ppm": max(ppm),
                            "wins": wins, "losses": losses, "ties": ties,
                            "dnf": dnf, "p": sign_test(wins, losses)})
    hdr = ("| arm | cells | mean ppm | median ppm | min | max | W | L | T | DNF | sign-test p |\n"
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    lines += [hdr]
    for s in summary:
        lines.append(f"| {s['arm']} | {s['cells']} | {s['mean_ppm']:+.1f} | {s['median_ppm']:+.1f} | "
                     f"{s['min_ppm']:+.1f} | {s['max_ppm']:+.1f} | {s['wins']} | {s['losses']} | "
                     f"{s['ties']} | {s['dnf']} | {s['p']:.3f} |")

    # per-cell detail
    lines += ["", "## Per-cell detail (cost_at_budget / wall s)", "",
              "| instance | n | B | seed | lkh | " + " | ".join(a.replace("amso_", "") for a in arms) + " |",
              "|---|---:|---:|---:|---:|" + "---:|" * len(arms)]
    by = defaultdict(dict)
    for r in rows:
        by[(r["instance"], r["budget"], r["seed"])][r["arm"]] = r
    for key in sorted(by, key=lambda k: (k[0], k[1], k[2])):
        d = by[key]
        b = d.get("lkh")
        cells = []
        for a in arms:
            r = d.get(a)
            cells.append("—" if r is None else
                         ("DNF" if r["cost_at_budget"] is None else
                          f"{r['cost_at_budget']} ({r['wall_s']:.1f}s)"))
        lines.append(f"| {key[0]} | {b['n'] if b else ''} | {key[1]:g} | {key[2]} | "
                     f"{b['cost_at_budget'] if b else '—'} ({b['wall_s']:.1f}s) | " + " | ".join(cells) + " |")
    (RES / "main_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    print(f"\nwrote {RES / 'main_table.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
