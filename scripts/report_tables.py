#!/usr/bin/env python3
"""Render Markdown evidence tables from the analysis artifacts."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "data" / "analysis"


def profiling_table() -> str:
    data = json.loads((A / "profiling.json").read_text())
    rows = ["| instance | family | n | total s | ascent s | ascent % | search s | overhead % | trajectory |",
            "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for iid, rec in sorted(data.items(), key=lambda kv: (kv[1]["family"], kv[1]["n"])):
        r = rec["reference"]
        total, asc = r.get("total_s"), r.get("ascent_s")
        pct = 100 * asc / total if total and asc is not None else float("nan")
        search = (total - asc) if total and asc is not None else float("nan")
        rows.append(f"| {iid} | {rec['family']} | {rec['n']} | {total:.2f} | {asc:.2f} | "
                    f"{pct:.0f} | {search:.2f} | {rec.get('overhead_pct', float('nan')):+.1f} | "
                    f"{'identical' if rec.get('same_trajectory') else 'DIFFERS'} |")
    return "\n".join(rows)


def module_table() -> str:
    data = json.loads((A / "profiling.json").read_text())
    rows = ["| instance | ascent s | candidates s | initial tour s | local search s | penalty s | penalty % of LS |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for iid, rec in sorted(data.items(), key=lambda kv: (kv[1]["family"], kv[1]["n"])):
        inst = rec.get("instrumented") or {}
        m = inst.get("modules") or {}
        if not m:
            continue
        g = lambda k: (m.get(k) or {}).get("sec") or 0.0
        rows.append(f"| {iid} | {g('ascent'):.2f} | {g('candidates'):.2f} | {g('initial_tour'):.2f} | "
                    f"{g('local_search'):.2f} | {g('penalty'):.2f} | "
                    f"{100*(inst.get('penalty_share_in_ls') or 0):.0f}% |")
    return "\n".join(rows)


def coverage_table() -> str:
    p = A / "candidate_coverage.json"
    if not p.exists():
        return "_(pending)_"
    data = json.loads(p.read_text())
    rows = ["| instance | n | reference edges | coverage % | candidate purity % |",
            "|---|---:|---:|---:|---:|"]
    for iid, rec in sorted(data.items()):
        rows.append(f"| {iid} | {rec['n']} | {rec['reference_edges']} | "
                    f"{rec['edge_coverage_pct']:.1f} | {rec['candidate_purity_pct']:.1f} |")
    return "\n".join(rows)


def main() -> int:
    out = A / "tables.md"
    out.write_text(
        "## Module decomposition (instrumented build, 30 trials)\n\n" + module_table() +
        "\n\n## Ascent share of wall time\n\n" + profiling_table() +
        "\n\n## Candidate coverage of the reference solution\n\n" + coverage_table() + "\n")
    print(out.read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
