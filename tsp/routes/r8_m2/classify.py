#!/usr/bin/env python3
"""M2 analysis: per-instance difficulty of LKH vs GA-EAX at equal budget.

The classifier uses only the campaign ledger and the independent Concorde
optima.  An instance is *hard* for an arm at budget B when at least one of the
five seeds fails to reach the proven optimum within B; a DNF counts as a
failure.  This is deliberately stricter than a gap threshold: it asks whether
the arm is reliable, not merely close.

Outputs (small, committed):
    research/routes/R8M2/classification.json
    research/routes/R8M2/classification.md
    research/routes/R8M2/hard_instances.txt
    research/routes/R8M2/easy_instances.txt

Usage
-----
    .venv/bin/python tsp/routes/r8_m2/classify.py --budget 10
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

CAMPAIGN = ROOT / "tsp" / "routes" / "r8_m2" / "data" / "campaign.jsonl"
OPTIMA = ROOT / "research" / "routes" / "R8M2" / "optima.json"
OUTDIR = ROOT / "research" / "routes" / "R8M2"


def load_campaign(path: Path = CAMPAIGN) -> list[dict]:
    rows: dict[tuple, dict] = {}
    for line in path.read_text().splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        # A cell can appear twice if a smoke test and the campaign both ran it;
        # keep the last complete record.
        rows[(r["instance"], r["solver"], float(r["budget"]), r["seed"])] = r
    return list(rows.values())


def family(name: str) -> str:
    return name.split("_", 1)[0]


def generation(name: str) -> int | None:
    parts = name.split("_")
    try:
        return int(parts[-1])
    except (ValueError, IndexError):
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, default=10.0)
    ap.add_argument("--lkh-arm", default="lkh3")
    ap.add_argument("--eax-arm", default="eax-restart")
    ap.add_argument("--min-success", type=float, default=0.8,
                    help="an arm is hard if its success rate is at most this")
    ap.add_argument("--gap-threshold", type=float, default=0.05,
                    help="or if its median gap exceeds this percentage")
    ap.add_argument("--campaign", type=Path, default=CAMPAIGN)
    ap.add_argument("--tag", default="", help="suffix for output files")
    args = ap.parse_args()

    opt = json.loads(OPTIMA.read_text())["instances"]
    rows = load_campaign(args.campaign)
    cells: dict[tuple[str, str, float], list[dict]] = defaultdict(list)
    for r in rows:
        cells[(r["instance"], r["solver"], float(r["budget"]))].append(r)

    per: dict[str, dict] = {}
    for name, o in opt.items():
        if not o.get("proven"):
            continue
        rec = {"instance": name, "n": o["n"], "optimum": o["optimum"],
               "family": family(name), "generation": generation(name)}
        for arm in (args.lkh_arm, args.eax_arm):
            rs = cells.get((name, arm, args.budget), [])
            costs = [r.get("verified_cost") for r in rs]
            good = [c for c in costs if c is not None]
            dnf = len(costs) - len(good)
            gaps = [100.0 * (c - o["optimum"]) / o["optimum"] for c in good]
            rec[arm] = {
                "seeds": len(costs),
                "valid": len(good),
                "dnf": dnf,
                "success": sum(1 for c in good if c == o["optimum"]),
                "median_gap_pct": round(statistics.median(gaps), 6) if gaps else None,
                "max_gap_pct": round(max(gaps), 6) if gaps else None,
                "min_cost": min(good) if good else None,
                "max_cost": max(good) if good else None,
            }
        lk, ea = rec[args.lkh_arm], rec[args.eax_arm]
        lk_rate = lk["success"] / lk["seeds"] if lk["seeds"] else 0.0
        ea_rate = ea["success"] / ea["seeds"] if ea["seeds"] else 0.0
        lkh_hard = (lk_rate <= args.min_success
                    or (lk["median_gap_pct"] or 0) > args.gap_threshold)
        eax_hard = (ea_rate <= args.min_success
                    or (ea["median_gap_pct"] or 0) > args.gap_threshold)
        rec["lkh_hard"] = lkh_hard
        rec["eax_hard"] = eax_hard
        rec["category"] = (
            "both-hard" if lkh_hard and eax_hard else
            "lkh-hard/eax-easy" if lkh_hard else
            "eax-hard/lkh-easy" if eax_hard else
            "both-easy"
        )
        per[name] = rec

    counts = Counter(r["category"] for r in per.values())
    both_hard = sorted((r for r in per.values() if r["category"] == "both-hard"),
                       key=lambda r: (-(r[args.lkh_arm]["median_gap_pct"] or 0),
                                      -(r[args.eax_arm]["median_gap_pct"] or 0)))

    # Paired LKH-vs-EAX contrast at the same budget/seed/instance.
    wins = ties = losses = 0
    diffs = []
    for name, rec in per.items():
        lk = cells.get((name, args.lkh_arm, args.budget), [])
        ea = cells.get((name, args.eax_arm, args.budget), [])
        lm = {r["seed"]: r.get("verified_cost") for r in lk}
        em = {r["seed"]: r.get("verified_cost") for r in ea}
        for s in sorted(set(lm) & set(em)):
            a, b = lm[s], em[s]
            if a is None and b is None:
                ties += 1
            elif a is None:
                losses += 1
            elif b is None:
                wins += 1
            elif a < b:
                wins += 1
            elif a > b:
                losses += 1
            else:
                ties += 1
            if a is not None and b is not None:
                diffs.append(100.0 * (a - b) / per[name]["optimum"])

    OUTDIR.mkdir(parents=True, exist_ok=True)
    stem = f"classification_{args.budget:g}s{args.tag}"
    (OUTDIR / f"{stem}.json").write_text(json.dumps({
        "budget_s": args.budget, "lkh_arm": args.lkh_arm, "eax_arm": args.eax_arm,
        "min_success": args.min_success, "gap_threshold": args.gap_threshold,
        "n_instances": len(per), "counts": dict(counts),
        "paired": {"lkh_wins": wins, "ties": ties, "lkh_losses": losses,
                   "median_signed_gap_pct": round(statistics.median(diffs), 6) if diffs else None},
        "instances": per,
    }, indent=1, sort_keys=True) + "\n")

    (OUTDIR / f"hard_instances_{args.budget:g}s{args.tag}.txt").write_text(
        "\n".join(r["instance"] for r in both_hard) + "\n")
    (OUTDIR / f"easy_instances_{args.budget:g}s{args.tag}.txt").write_text(
        "\n".join(r["instance"] for r in per.values() if r["category"] == "both-easy") + "\n")

    lines = [
        f"# M2 classification at {args.budget:g} s",
        "",
        f"LKH arm: `{args.lkh_arm}`; EAX arm: `{args.eax_arm}`; "
        f"{len(per)} instances with a Concorde certificate.",
        "",
        f"An arm is **hard** on an instance when its success rate is at most "
        f"{args.min_success:.1f} or its median gap exceeds "
        f"{args.gap_threshold:g}% within the budget (DNF counts as failure).",
        "",
        "| category | count |",
        "|---|---:|",
    ]
    for k in ("both-easy", "lkh-hard/eax-easy", "eax-hard/lkh-easy", "both-hard"):
        lines.append(f"| {k} | {counts.get(k, 0)} |")
    lines += [
        "",
        f"Paired seed cells: LKH wins **{wins}**, ties **{ties}**, losses **{losses}**; "
        f"median signed gap (LKH−EAX) **{statistics.median(diffs):.6f}%**." if diffs else "",
        "",
        "## Both-hard instances",
        "",
        "| instance | n | family | gen | LKH median gap % | LKH success | EAX median gap % | EAX success |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in both_hard:
        lk, ea = r[args.lkh_arm], r[args.eax_arm]
        lines.append(
            f"| {r['instance']} | {r['n']} | {r['family']} | {r['generation']} | "
            f"{lk['median_gap_pct']} | {lk['success']}/{lk['seeds']} | "
            f"{ea['median_gap_pct']} | {ea['success']}/{ea['seeds']} |")
    (OUTDIR / f"{stem}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:20]))
    print(f"\nwrote {OUTDIR/(stem + '.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
