"""Python driver for the C k-window DP: exact segment optimality of all k-windows.

Public API (also used by exp_q1.py):
    segment_stats(D, tour, k) -> dict(fo_bad, fb_bad, t2_bad, n, worst)

Tours may be given in any vertex order: the matrix is permuted into tour order,
so window t is the contiguous tour segment of k+1 vertices starting at position t.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
BIN = Path(__file__).resolve().parent / "kwindow_dp"


def _ensure_bin():
    if not BIN.exists():
        src = BIN.with_suffix(".c")
        subprocess.run(["cc", "-O3", "-march=native", "-o", str(BIN), str(src)], check=True)
    return BIN


def all_windows(D, tour, k):
    T = np.asarray(tour, dtype=np.int64)
    Dt = D[np.ix_(T, T)]
    n = len(T)
    feed = f"{n} {k} 0 1 {n}\n" + "\n".join(" ".join(map(str, r)) for r in Dt.astype(np.int64).tolist())
    out = subprocess.run([str(_ensure_bin())], input=feed, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[:500])
    rows = [list(map(int, l.split())) for l in out.stdout.strip().split("\n") if l.strip()]
    return rows          # (t, fo_gain, fb_gain, max2opt, first_vertex)


def segment_stats(D, tour, k):
    rows = all_windows(D, tour, k)
    fo = [r[1] for r in rows]
    fb = [r[2] for r in rows]
    t2 = [r[3] for r in rows]
    n = len(rows)
    return {
        "n": n, "k": k,
        "fo_ok": sum(1 for g in fo if g <= 0), "fo_bad": sum(1 for g in fo if g > 0),
        "fb_ok": sum(1 for g in fb if g <= 0), "fb_bad": sum(1 for g in fb if g > 0),
        "t2_ok": sum(1 for g in t2 if g <= 0), "t2_bad": sum(1 for g in t2 if g > 0),
        "fo_gain_sum": int(sum(g for g in fo if g > 0)),
        "fb_gain_sum": int(sum(g for g in fb if g > 0)),
        "worst_fo": int(max(fo)), "worst_fb": int(max(fb)),
        "bad_starts": [r[4] for r in rows if r[1] > 0],
    }


if __name__ == "__main__":
    import argparse
    sys.path.insert(0, str(ROOT))
    from tsp.mathtools import tourio
    ap = argparse.ArgumentParser()
    ap.add_argument("--inst", required=True)
    ap.add_argument("--tour", required=True)
    ap.add_argument("--k", nargs="*", type=int, default=[10, 12, 14])
    a = ap.parse_args()
    D = tourio.distance_matrix(a.inst)
    t = tourio.read_tour_file(a.tour)
    for k in a.k:
        s = segment_stats(D, t, k)
        print(a.inst, a.tour, s["k"], f"fo_bad={s['fo_bad']}/{s['n']} fb_bad={s['fb_bad']} t2_bad={s['t2_bad']}"
              f" fo_gain_sum={s['fo_gain_sum']} worst_fo={s['worst_fo']} fb_gain_sum={s['fb_gain_sum']}", flush=True)
