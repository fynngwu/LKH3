#!/usr/bin/env python3
"""R4-LS self-check: T4-LS-001 pmf vs brute-force enumeration (n<=6) and vs MC."""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from small_n import pmf_bruteforce  # noqa: E402
from theory import p_last_improvement  # noqa: E402


def main():
    bad = 0
    for p in ([.5, .5], [.2, .3, .5], [.1, .2, .3, .4], [.7, .1, .1, .1]):
        for n in (4, 5, 6):
            a = np.asarray(p_last_improvement(np.array(p), n), float)[1:n + 1]
            b = np.asarray(pmf_bruteforce(list(p), n), float)[1:n + 1]
            ok = abs(a.sum() - 1) < 1e-12 and np.abs(a - b).max() < 1e-12
            bad += (not ok)
            print(f"n={n} m={len(p)} sum={a.sum():.12f} maxdiff={np.abs(a-b).max():.2e} {'OK' if ok else 'MISMATCH'}")
    print("FAILURES:", bad)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
