#!/usr/bin/env python3
"""Consolidate R6 probe/control measurements into one CSV for the notebook."""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "tsp" / "runs" / "r6dual"
rows = []
# probe1: preprocessing decomposition, default LKH (TRACE_LEVEL=2, TIME_LIMIT=1)
for p in sorted((R / "probe").glob("*/probe.json")):
    d = json.loads(p.read_text())
    rows.append(dict(kind="probe1_default", instance=d["instance"], variant="default",
                     preproc_s=d.get("preproc_time"), ascent_s=d.get("ascent_time"),
                     lower_bound=d.get("lower_bound"), cand_avg=d.get("cand_avg"),
                     wall_s=d.get("wall_total")))
# probe2: variant probes
for p in sorted((R / "probe2").glob("*/probe.json")):
    d = json.loads(p.read_text())
    rows.append(dict(kind="probe2", instance=d["instance"], variant=d["variant"],
                     preproc_s=d.get("preproc"), ascent_s=None,
                     lower_bound=d.get("lower_bound") if d.get("lower_bound") is not None else d.get("ascent_bestw"),
                     cand_avg=d.get("cand_avg"), wall_s=d.get("time_total")))
# roundtrip control
sp = R / "controls" / "roundtrip" / "summary.json"
if sp.exists():
    for d in json.loads(sp.read_text()):
        rows.append(dict(kind="roundtrip", instance=d["instance"], variant="A_dump_vs_B_roundtrip",
                         preproc_s=d["A_preproc"], ascent_s=d["A_ascent"],
                         lower_bound=d["A_bestw"], cand_avg=None, wall_s=None))
out = R / "summary_probe.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print(out, len(rows), "rows")
