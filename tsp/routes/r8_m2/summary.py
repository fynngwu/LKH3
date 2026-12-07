#!/usr/bin/env python3
"""Aggregate tables for the M2 campaign (regenerates summary.md)."""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAMPAIGN = ROOT / "tsp" / "routes" / "r8_m2" / "data" / "campaign.jsonl"
OPTIMA = ROOT / "research" / "routes" / "R8M2" / "optima.json"
OUT = ROOT / "research" / "routes" / "R8M2" / "summary.md"


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", type=Path, default=CAMPAIGN)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    opt = json.loads(OPTIMA.read_text())["instances"]
    rows: dict[tuple, dict] = {}
    for line in args.campaign.read_text().splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        rows[(r["instance"], r["solver"], float(r["budget"]), r["seed"])] = r
    rows = list(rows.values())

    lines = ["# M2 aggregate tables", "",
             f"Source: `{args.campaign.relative_to(ROOT)}` (deduplicated), "
             f"optima: `{OPTIMA.relative_to(ROOT)}`.", ""]
    lines += ["## By arm and budget", "",
              "| arm | budget | cells | DNF/over | valid | optimal (all) | optimal (valid) | median gap % | p90 gap % | median wall s |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for solver in ["lkh2", "lkh3", "lkh3-multi", "lkh3-gen",
                   "eax-restart-85", "eax-restart", "eax-orig"]:
        for b in [0.1, 1.0, 10.0, 60.0]:
            v = [r for r in rows if r["solver"] == solver and r["budget"] == b]
            if not v:
                continue
            good = [r for r in v if r.get("verified_cost")]
            gaps = [100 * (r["verified_cost"] - opt[r["instance"]]["optimum"]) / opt[r["instance"]]["optimum"]
                    for r in good]
            n_opt = sum(1 for r in good if r["verified_cost"] == opt[r["instance"]]["optimum"])
            optr_all = n_opt / len(v)
            optr_valid = n_opt / len(good) if good else 0.0
            p90 = sorted(gaps)[min(len(gaps) - 1, int(0.9 * len(gaps)))] if gaps else None
            walls = [r["wall"] for r in v if r.get("wall")]
            lines.append(
                f"| `{solver}` | {b:g} | {len(v)} | {len(v)-len(good)} | {len(good)} | "
                f"{optr_all:.3f} | {optr_valid:.3f} | "
                f"{statistics.median(gaps):.5f} | {p90:.3f} | {statistics.median(walls):.3f} |")

    lines += ["", "## By family at 10 s", "",
              "| family | arm | cells | optimal | median gap % | p90 gap % |",
              "|---|---|---:|---:|---:|---:|"]
    for fam in ["eax", "lkh"]:
        for solver in ["lkh3-multi", "eax-restart-85"]:
            v = [r for r in rows if r["solver"] == solver and r["budget"] == 10.0
                 and r["instance"].startswith(fam + "_")]
            good = [r for r in v if r.get("verified_cost")]
            gaps = [100 * (r["verified_cost"] - opt[r["instance"]]["optimum"]) / opt[r["instance"]]["optimum"]
                    for r in good]
            optr = sum(1 for r in good if r["verified_cost"] == opt[r["instance"]]["optimum"]) / len(v)
            p90 = sorted(gaps)[min(len(gaps) - 1, int(0.9 * len(gaps)))] if gaps else None
            lines.append(f"| `{fam}_*` | `{solver}` | {len(v)} | {optr:.3f} | "
                         f"{statistics.median(gaps):.5f} | {p90:.3f} |")

    gen = [r for r in rows if r["solver"] == "lkh3-gen"]
    lines += ["", "## Genetic-feature activity (`lkh3-gen`)", "",
              f"* cells: {len(gen)}",
              f"* cells with at least one `Crossover(` event: "
              f"{sum(1 for r in gen if r.get('extra', {}).get('crossover_events', 0) > 0)}",
              f"* cells with at least one `Merged with` event: "
              f"{sum(1 for r in gen if r.get('extra', {}).get('merge_events', 0) > 0)}",
              f"* total crossover events: "
              f"{sum(r.get('extra', {}).get('crossover_events', 0) for r in gen)}",
              f"* total merge events: "
              f"{sum(r.get('extra', {}).get('merge_events', 0) for r in gen)}", ""]
    by_budget = Counter((r["budget"], r.get("extra", {}).get("crossover_events", 0) > 0) for r in gen)
    lines += ["| budget | cells with crossover | cells without |", "|---:|---:|---:|"]
    for b in [0.1, 1.0, 10.0, 60.0]:
        yes = by_budget.get((b, True), 0)
        no = by_budget.get((b, False), 0)
        if yes or no:
            lines.append(f"| {b:g} | {yes} | {no} |")

    args.out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
