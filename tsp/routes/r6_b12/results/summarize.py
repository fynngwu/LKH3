#!/usr/bin/env python3
"""Summarise results/probe_layout_2026-12-04.csv: per-config medians over the
repeated passes and seeds (the file contains the same configs twice, interleaved
at the pass level, so medians absorb load drift). Prints a markdown table.
Regenerate: python3 results/summarize.py"""
import csv, statistics, sys
from collections import defaultdict
rows = defaultdict(list)
with open('results/probe_layout_2026-12-04.csv') as f:
    r = csv.DictReader(f)
    for d in r:
        k = (int(d['n']), int(d['deg']))
        rows[k].append({c: float(d[c]) for c in
                        ('aos_ns','soa_ns','soa_tourorder_ns','soa_morton_ns','tests')})
print('| n | deg | pass+seed rows | aos ns/test | soa ns/test | soa tour-order | soa morton | soa/aos |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for k in sorted(rows):
    d = rows[k]
    med = {c: statistics.median(x[c] for x in d) for c in ('aos_ns','soa_ns','soa_tourorder_ns','soa_morton_ns')}
    ratio = statistics.median(x['soa_ns']/x['aos_ns'] for x in d)
    print('| %d | %d | %d | %.3f | %.3f | %.3f | %.3f | %.3f |' %
          (k[0], k[1], len(d), med['aos_ns'], med['soa_ns'], med['soa_tourorder_ns'],
           med['soa_morton_ns'], ratio))
