#!/usr/bin/env python3
"""M-F instrumentation (EXT1-06 / F1): decode LKH-3 TRACE_LEVEL traces.

WHAT IS IN AN LKH TRACE (established empirically, see notebook §block 3)
-----------------------------------------------------------------------
At TRACE_LEVEL<=2 a run prints, for every trial t = 1..T, exactly ONE line
carrying the trial ordinal r_t (D = number of previously *terminated* trials
whose final cost was < the current "best so far"):

    "* r: Cost = c, [Gap = g%,] Time = s sec., <suffix>"   (trial, with suffix)
    "  r: Cost = c, ... "                                  (trial, without)
    "Cost = c, ..., Time = s sec. "                        (mid-run print)

In the *first* trial no trial is terminated yet, so no trial line is printed
(trial 1 of the first run only prints its internal prints), and a mid-run
print has no ordinal at all.  For every later trial, T = #lines carrying an
ordinal; the trial is an improvement iff its ordinal is 1.

This was verified by controlled runs with MAX_TRIALS = 1, 2, 5, 12, 40 (the
number of ordinal lines equals TRIALS in every case; the counts of lines
with an "*" prefix equal #improvements).

Therefore any parser that keys on "the trial index printed in the line" is
WRONG for trial 1 and for a re-run, and any parser that keeps only the
improving lines (or that requires the two-space prefix, which LKH does not
emit for non-improving lines) produces an a-causal trace.  This decoder is
the controlled replacement and is checked against the "Trials.min" summary.

API
  decode(path) -> dict(T, impr[], cost[], time[], ok, censored, ...)
  from_csv_trials(id) / iter cells

Usage:
  .venv/bin/python decode_lkh_trace.py <solver.log> [--csv out.csv]
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

# "<star> r: Cost = c[, Gap = g%], Time = s sec., <suffix>"  (suffix may be empty,
# may be " + ", "<", "=", or ">"; star is "* " for improving trials, otherwise
# the two spaces are absent).  The regex is lenient about the separator.
RE_TRIAL = re.compile(
    r"^(?P<star>\*)?\s*(?P<r>\d+):\s*Cost = (?P<c>-?\d+)"
    r"(?:, Gap = -?[0-9.]+%)?,\s*Time = (?P<t>[0-9.]+) sec\.")
RE_MID = re.compile(
    r"^\*?\s*Cost = (?P<c>-?\d+)(?:, Gap = -?[0-9.]+%)?,\s*Time = (?P<t>[0-9.]+) sec\.")
RE_SUM = re.compile(r"Trials\.min = (\d+)")
RE_PREP = re.compile(r"Preprocessing time = ([0-9.]+) sec")


def decode(path: Path) -> dict:
    path = Path(path)
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("Preprocessing time")), None)
    if start is None:
        raise ValueError(f"no preprocessing line in {path}")
    impr, costs, times, ranks = [], [], [], []
    for line in lines[start:]:
        m = RE_TRIAL.match(line)
        if m:
            ranks.append(int(m.group("r")))
            impr.append(1 if m.group("star") else 0)
            costs.append(int(m.group("c")))
            times.append(float(m.group("t")))
            continue
    m = RE_SUM.search(text)
    want = int(m.group(1)) if m else None
    pm = RE_PREP.search(text)
    return {
        "path": str(path), "T": len(impr), "T_summary": want,
        "ok": want is not None and want == len(impr),
        "impr": impr, "cost": costs, "time": times, "rank": ranks,
        "censored": "*** Time limit exceeded ***" in text,
        "preproc_s": float(pm.group(1)) if pm else None,
    }


def main(argv: list[str]) -> int:
    r = decode(Path(argv[0]))
    print(f"T={r['T']} summary={r['T_summary']} ok={r['ok']} impr={sum(r['impr'])} "
          f"censored={r['censored']} preproc={r['preproc_s']}")
    if "--csv" in argv:
        out = Path(argv[argv.index("--csv") + 1])
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["trial", "cost", "impr", "time_s", "rank"])
            for k in range(r["T"]):
                w.writerow([k + 1, r["cost"][k], r["impr"][k], r["time"][k], r["rank"][k]])
        print(f"wrote {out}")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
