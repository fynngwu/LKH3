"""R4-PR: driver around hkband (exact near-optimal tour enumeration).

`enumerate_band(D, eps)` returns opt length, m = #NO tours, per-edge
multiplicities and (optionally) the tours.  Validated against brute force in
validate.py.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np

BIN = Path(__file__).with_name("hkband")


@dataclass
class Band:
    opt: int
    m: int
    capped: bool
    n: int
    eps: int
    emul: dict[tuple[int, int], int]
    tours: list[list[int]]


def enumerate_band(D: np.ndarray, eps: int = 0, tours: bool = False,
                   timeout: float = 600) -> Band:
    n = len(D)
    parts = [str(n), "\n", "\n".join(" ".join(map(str, row)) for row in D), "\n"]
    cmd = [str(BIN), str(eps)] + (["--tours"] if tours else [])
    out = subprocess.run(cmd, input="".join(parts), capture_output=True,
                         text=True, timeout=timeout)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-2000:])
    opt = m = None
    capped = False
    emul: dict[tuple[int, int], int] = {}
    tl: list[list[int]] = []
    for line in out.stdout.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == "H":
            opt, m, capped, n_, eps_ = int(p[1]), int(p[2]), bool(int(p[3])), int(p[4]), int(p[5])
        elif p[0] == "E":
            emul[(int(p[1]), int(p[2]))] = int(p[3])
        elif p[0] == "T":
            tl.append([int(x) for x in p[2:]])
    assert opt is not None
    return Band(opt, m, capped, n, eps, emul, tl)


def brute_force(D: np.ndarray, eps: int = 0):
    """Reference: enumerate all undirected tours (n<=9) by permutations of 1..n-1."""
    from itertools import permutations

    n = len(D)
    best = None
    cnt = 0
    emul: dict[tuple[int, int], int] = {}
    allc = []
    for perm in permutations(range(1, n)):
        tour = (0,) + perm
        c = sum(D[tour[i], tour[(i + 1) % n]] for i in range(n))
        allc.append(c)
        best = c if best is None or c < best else best
    for perm in permutations(range(1, n)):
        tour = (0,) + perm
        if tuple(reversed(list(perm))) < perm:
            continue  # one direction per undirected cycle
        c = sum(D[tour[i], tour[(i + 1) % n]] for i in range(n))
        if c <= best + eps:
            cnt += 1
            for i in range(n):
                a, b = tour[i], tour[(i + 1) % n]
                k = (a, b) if a < b else (b, a)
                emul[k] = emul.get(k, 0) + 1
    return best, cnt, emul
