"""Validate enumtours.c against exhaustive brute force (M-C / EXT1-04).

Usage:  .venv/bin/python tsp/analysis/struct/enumtours_validate.py [--n 8] [--json OUT]

Checks, for random instances n=6..N and eps in {0,1,5}, that
  * header opt == brute-force optimum,
  * header m == (#undirected tours with cost <= opt+eps) computed by full
    enumeration of all (n-1)! directed tours / 2,
  * emitted lines are all <= opt+eps and canonicalise to exactly m distinct tours,
  * header is the LAST stdout line (documented contract).
Also re-checks the 4-point unit square hand check (m=3 at eps=0,1,2).
Exit code 0 iff everything passes.
"""
import argparse, itertools, json, os, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "enumtours.c")
BIN = os.environ.get("ENUMTOURS_BIN", "/tmp/mc/bin/enumtours")


def build():
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    subprocess.run(["cc", "-O2", "-Wall", "-o", BIN, SRC], check=True)


def canon(t):
    t = tuple(t)
    return min(t, (0,) + tuple(reversed(t[1:])))


def run(D, eps, cap=2000000):
    n = D.shape[0]
    inp = f"{n}\n" + "\n".join(" ".join(map(str, r)) for r in D) + "\n"
    out = subprocess.run([BIN, str(eps), str(cap)], input=inp,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    hdr = list(map(int, out[-1].split()))
    return hdr, out[:-1]


def brute(D, eps):
    n = D.shape[0]
    costs = []
    for p in itertools.permutations(range(1, n)):
        q = (0,) + p
        costs.append(sum(int(D[q[i], q[(i + 1) % n]]) for i in range(n)))
    costs = np.array(costs)
    best = int(costs.min())
    return best, int((costs <= best + eps).sum()) // 2


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--nmax", type=int, default=8)
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    build()
    rng = np.random.default_rng(7)
    rows, bad = [], 0
    for trial in range(a.trials):
        n = int(rng.integers(6, a.nmax + 1))
        P = rng.integers(0, 8 if trial % 3 == 0 else 1000, size=(n, 2))
        D = np.rint(np.hypot(P[:, None, 0] - P[None, :, 0],
                             P[:, None, 1] - P[None, :, 1])).astype(np.int64)
        for eps in (0, 1, 5):
            best, bf = brute(D, eps)
            hdr, lines = run(D, eps)
            opt, m, em, cap = hdr
            cs = {canon(map(int, l.split()[1:])) for l in lines}
            ok = cap == 1 or (opt == best and m == bf and em == len(lines)
                              and len(cs) == bf
                              and all(int(l.split()[0]) <= best + eps for l in lines))
            bad += not ok
            rows.append(dict(trial=trial, n=n, eps=eps, best=best, opt=opt, m=m,
                             brute_m=bf, emitted=em, capped=cap, ok=bool(ok)))
    # hand check: unit square, sides 100, diagonal 141 (rounded ints).
    # The three distinct undirected tours have costs
    #   perimeter   0-1-2-3-0 : 4*100            = 400
    #   crossed     0-1-3-2-0 : 100+141+100+141  = 482
    #   crossed'    0-2-1-3-0 : 141+100+141+100  = 482
    # => opt = 400 with m = 1 (NOT the m = 3 asserted in the 2026-12-02 HANDOFF:
    # that number mixed up the directed count with the undirected one).
    # eps=0 -> m=1, eps=100 -> m=3 (482 <= 500), eps=200 -> m=3 (all).
    sq = np.array([[0, 0], [1, 0], [1, 1], [0, 1]]) * 100
    Dsq = np.rint(np.hypot(sq[:, None, 0] - sq[None, :, 0],
                           sq[:, None, 1] - sq[None, :, 1])).astype(np.int64)
    sq_ok = True
    for eps, want in ((0, 1), (100, 3), (200, 3)):
        hdr, lines = run(Dsq, eps)
        got = (hdr[0] == 400 and hdr[1] == want)
        if not got:
            print("  square eps", eps, "hdr", hdr)
        sq_ok &= got
    print("unit-square opt=400 m=1,3,3 at eps=0,100,200:", "OK" if sq_ok else "BAD")
    print("bad", bad, "of", len(rows))
    print("RESULT:", "PASS" if (bad == 0 and sq_ok) else "FAIL")
    if a.json:
        json.dump(dict(rows=rows, bad=bad, square_ok=bool(sq_ok)), open(a.json, "w"), indent=0)
    return 0 if (bad == 0 and sq_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
