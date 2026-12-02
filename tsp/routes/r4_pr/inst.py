"""R4-PR: driver around hkband (exact near-optimal tour enumeration).

The instance of record is integer coordinates P (n x 2) and the integer
distance matrix D = round(||p_u - p_v|| * MULT), MULT = 1000, as a float
Euclidean used for the rounding.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

BIN = Path(__file__).with_name("hkdp")
MULT = 1000


def int_matrix(P: np.ndarray, mult: int = MULT) -> np.ndarray:
    diff = P[:, None, :] - P[None, :, :]
    d = np.sqrt((diff.astype(float) ** 2).sum(-1)) * mult
    return np.rint(d).astype(np.int64)


@dataclass
class Band:
    opt: int
    m: int
    capped: bool
    n: int
    eps: int
    emul: dict = field(default_factory=dict)
    tours: list = field(default_factory=list)


def brute_force(D: np.ndarray, eps: int = 0):
    """Independent reference: all undirected tours of 0..n-1 (n <= 9)."""
    from itertools import permutations

    n = len(D)
    best = None
    for perm in permutations(range(1, n)):
        tour = (0,) + perm
        c = sum(D[tour[i], tour[(i + 1) % n]] for i in range(n))
        if best is None or c < best:
            best = c
    cnt = 0
    emul: dict = {}
    for perm in permutations(range(1, n)):
        if tuple(reversed(list(perm))) < perm:
            continue  # one direction per undirected cycle
        tour = (0,) + perm
        c = sum(D[tour[i], tour[(i + 1) % n]] for i in range(n))
        if c <= best + eps:
            cnt += 1
            for i in range(n):
                a, b = tour[i], tour[(i + 1) % n]
                k = (a, b) if a < b else (b, a)
                emul[k] = emul.get(k, 0) + 1
    return best, cnt, emul


_INF = float("inf")


def _dp_tables(D: np.ndarray):
    """(opt, W) from the C helper.
    W[S][a] = min cost of a path a -> (chain through exactly the vertices of
    S) -> 0, every edge counted; S is a bitmask over vertices 1..n-1,
    bit j <-> vertex j+1; a notin S, a != 0; W[S][0] = 0."""
    import subprocess
    n = len(D)
    parts = [str(n), "\n", "\n".join(" ".join(map(str, row)) for row in D), "\n"]
    out = subprocess.run([str(BIN), "0"], input="".join(parts),
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-2000:])
    k = n - 1
    K = 1 << k
    opt = None
    W = [[_INF] * n for _ in range(K)]
    for line in out.stdout.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == "D":
            break
        if p[0] == "F":
            continue
        if p[0] == "W":
            W[int(p[1])] = [float(x) for x in p[2:]]
            continue
        opt = int(p[1])
    pass
    return opt, W


def enumerate_band(D: np.ndarray, eps: int = 0, tours: bool = False) -> "Band":
    """Exact enumeration of NO = {T : c(T) <= opt+eps} with per-edge
    multiplicities (and tours if asked).

    DFS over simple paths 0 = v0, v1, ..., vt; at each node the EXACT bound
        T >= s + W[rem][bt]
    (s = committed path cost, rem = still-unvisited vertices as a bitmask over
    1..n-1, W as in _dp_tables) prunes the branch.  Every tour is generated
    twice (two orientations); the canonical one has t[1] < t[n-1]."""
    n = len(D)
    opt, W = _dp_tables(D)
    lim = opt + eps
    Dm = D.tolist()
    emul: dict = {}
    full = (1 << (n - 1)) - 1
    tours: list = []
    path = [0]

    def dfs(V, rem, bt, s):
        if s + W[rem][bt] > lim:
            return
        if rem == 0:
            tours.append(tuple(path))
            return
        m = rem
        while m:
            b = m & -m
            m ^= b
            nb = b.bit_length()
            path.append(nb)
            dfs(V | b, rem ^ b, nb, s + Dm[bt][nb])
            path.pop()

    dfs(1, full, 0, 0)
    tours = [t for t in tours if t[1] < t[-1]]
    for t in tours:
        c = sum(Dm[t[i]][t[(i + 1) % n]] for i in range(n))
        assert c <= lim, (c, lim)
        for i in range(n):
            key = (t[i], t[(i + 1) % n])
            key = key if key[0] < key[1] else (key[1], key[0])
            emul[key] = emul.get(key, 0) + 1
    return Band(opt, len(tours), False, n, eps, emul,
                [list(t) for t in tours] if tours else [])


def _bits(S):
    while S:
        b = S & -S
        yield b.bit_length() - 1
        S ^= b
