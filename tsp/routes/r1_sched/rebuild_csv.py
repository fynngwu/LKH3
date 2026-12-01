#!/usr/bin/env python3
"""Rebuild the R1 sweep CSVs from per-cell meta.json (source of truth)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / "tsp" / "runs" / "r1sched"
RESULTS = ROOT / "tsp" / "routes" / "r1_sched" / "results"


def main(tag_glob: str, out: str) -> None:
    import csv
    rows = []
    for meta in sorted(RUNS.glob(f"{tag_glob}/*/*/seed*/meta.json")):
        d = json.loads(meta.read_text())
        d["run_dir"] = str(meta.parent.relative_to(ROOT))
        rows.append(d)
    if not rows:
        print("no rows")
        return
    fields = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in fields:
                fields.append(k)
    with open(RESULTS / out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    print(f"wrote {len(rows)} rows -> {RESULTS / out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "p*",
         sys.argv[2] if len(sys.argv) > 2 else "rebuilt.csv")
