#!/usr/bin/env python3
"""R6 control 1: does candidate/pi-file injection reproduce the default run?

Run A: default LKH, PI_FILE + CANDIDATE_FILE paths do not exist
       -> ascent runs, poi + candidate files are written by LKH.
Run B: same params, both files now exist
       -> ReadPenalties() + ReadCandidates() succeed, ascent is SKIPPED.
Expected (if injection is faithful and the ascent does not consume RNG):
       identical trial-by-trial trajectories, with B merely starting earlier.

Usage: control_roundtrip.py [instance ...]
"""
import sys
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C

OUT = C.RUNS / "controls" / "roundtrip"
TIME_LIMIT = 10
SEED = 1


def main(instances):
    rows = []
    for name in instances:
        inst = C.get_inst(name)
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        pi = d / "pi.txt"
        cand = d / "cand.txt"
        for f in (pi, cand):
            if f.exists():
                f.unlink()
        base = {"PROBLEM_FILE": str(C.inst_path(name)),
                "OUTPUT_TOUR_FILE": str(d / "best.tour"),
                "RUNS": "1", "SEED": str(SEED),
                "TIME_LIMIT": str(TIME_LIMIT), "TRACE_LEVEL": "2"}
        a = C.run_lkh(dict(base, PI_FILE=str(pi), CANDIDATE_FILE=str(cand)),
                      d / "A_dump", cpu=CPU, wall_timeout=120, tag="A_dump")
        assert pi.exists() and cand.exists(), "LKH did not dump pi/candidate files"
        b = C.run_lkh(dict(base, PI_FILE=str(pi), CANDIDATE_FILE=str(cand)),
                      d / "B_roundtrip", cpu=CPU, wall_timeout=120, tag="B_roundtrip")
        ea, eb = a["events"], b["events"]
        same_len = len(ea) == len(eb)
        # compare (trial,cost) sequences; compare times too
        seq_same = same_len and all(x[:2] == y[:2] for x, y in zip(ea, eb))
        tmax = max(abs(x[2] - y[2]) for x, y in zip(ea, eb)) if same_len and ea else None
        row = dict(instance=name, n=inst.n,
                   A_preproc=a.get("preproc_time"), B_preproc=b.get("preproc_time"),
                   A_ascent=a.get("ascent_time"), A_bestw=a.get("ascent_bestw"),
                   A_cpu=a["cpu_s"], B_cpu=b["cpu_s"],
                   A_trials=a.get("trials_avg"), B_trials=b.get("trials_avg"),
                   A_n_events=len(ea), B_n_events=len(eb),
                   seq_same=bool(seq_same), max_dt=tmax,
                   A_cost=a.get("best_cost_min"), B_cost=b.get("best_cost_min"))
        rows.append(row)
        print(row, flush=True)
    C.RUNS.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(
        __import__("json").dumps(rows, indent=1))


CPU = 22
if __name__ == "__main__":
    main(sys.argv[1:] or ["u1k"])
