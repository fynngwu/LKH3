#!/usr/bin/env python3
"""Parse probe2 logs into probe.json (recovery/standalone version)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROBE2 = ROOT / "tsp" / "runs" / "r6dual" / "probe2"

rows = []
for d in sorted(PROBE2.iterdir()):
    lg = d / "probe.log"
    if not lg.exists():
        continue
    name, variant = d.name.rsplit("_", 1)
    text = lg.read_text(errors="replace")

    def g(pat, cast=float):
        m = re.search(pat, text)
        return cast(m.group(1)) if m else None

    row = dict(instance=name, variant=variant,
               ascent_bestw=g(r"Ascent: BestW = ([0-9.]+)"),
               lower_bound=g(r"Lower bound = ([0-9.]+)"),
               preproc=g(r"Preprocessing time = ([0-9.]+) sec"),
               time_total=g(r"Time.total = ([0-9.]+)"),
               cand_min=g(r"Cand.min = ([0-9]+)", int),
               cand_avg=g(r"Cand.avg = ([0-9.]+)"),
               cand_max=g(r"Cand.max = ([0-9]+)", int),
               wrote_cand=bool(re.search(r"Writing CANDIDATE_FILE", text)),
               wrote_pi=bool(re.search(r"Writing PI_FILE", text)),
               trial_lines=len(re.findall(r": Cost = ", text)))
    (d / "probe.json").write_text(json.dumps(row, indent=1))
    rows.append(row)
    print(json.dumps(row))
print(f"\n{len(rows)} probes parsed")
