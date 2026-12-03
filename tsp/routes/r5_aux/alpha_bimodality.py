"""Where does the joint compression loss sit between max and sum? (Round 5, AUX)

R(F) = min{c(S) : F subset S} - opt.  For two disjoint edges with different
single losses, alpha = (R(ef) - max) / (sum - max) localises the joint value:
alpha = 0 is a pure bottleneck (redundant locks), alpha = 1 is additive,
alpha > 1 is strictly super-additive.  Record E5-AUX-001.

Run: .venv/bin/python -m tsp.routes.r5_aux.alpha_bimodality
"""
from __future__ import annotations
import itertools, random, statistics
import numpy as np
import networkx as nx
from tsp.mathtools.coarsen import locked_min, locked_min_ports, opt_ports


def Rfun(C):
    o = opt_ports(C)
    memo = {}

    def R(F):
        key = frozenset(F)
        if key not in memo:
            m = locked_min_ports(C, key)
            memo[key] = None if m is None else m - o
        return memo[key]
    return R


def gen_metric(n, rs):
    G = nx.Graph(); G.add_nodes_from(range(n)); perm = list(range(n)); rs.shuffle(perm)
    for i in range(1, n):
        G.add_edge(perm[i], perm[int(rs.randint(0, i))], weight=int(rs.randint(1, 9)))
    for i in range(n):
        for j in range(i + 1, n):
            if not G.has_edge(i, j) and rs.random() < 0.8:
                G.add_edge(i, j, weight=int(rs.randint(1, 9)))
    return np.round(nx.floyd_warshall_numpy(G)).astype(np.int64)


def gen_l1(n, rs, clustered=False):
    if clustered:
        pts = []
        for c in range(3):
            cx, cy = int(rs.randint(0, 100)), int(rs.randint(0, 100))
            for _ in range((n + 2) // 3):
                if len(pts) < n:
                    pts.append((cx + int(rs.randint(0, 6)), cy + int(rs.randint(0, 6))))
        pts = pts[:n]
    else:
        pts = [(int(rs.randint(0, 100)), int(rs.randint(0, 100))) for _ in range(n)]
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1])
    return C


def gen_euclid(n, rs):
    pts = [(int(rs.randint(0, 100)), int(rs.randint(0, 100))) for _ in range(n)]
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            C[i, j] = int(round(((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2) ** 0.5))
    return C


FAMILIES = {"euclid": gen_euclid,
            "L1-random": lambda n, rs: gen_l1(n, rs, False),
            "L1-clustered": lambda n, rs: gen_l1(n, rs, True),
            "metric": gen_metric}

INSTANCE = np.array([[0, 10, 9, 19, 12, 22, 20], [10, 0, 1, 29, 22, 32, 12],
                     [9, 1, 0, 28, 21, 31, 11], [19, 29, 28, 0, 7, 3, 17],
                     [12, 22, 21, 7, 0, 10, 10], [22, 32, 31, 3, 10, 0, 20],
                     [20, 12, 11, 17, 10, 20, 0]], dtype=np.int64)


def check_instance():
    """The record's n=7 instance: ports DP and full enumeration must agree."""
    def E(*p): return frozenset(frozenset(x) for x in p)
    cases = [E(), E((0, 6)), E((1, 3)), E((2, 4)), E((0, 6), (1, 3)),
             E((0, 6), (2, 4)), E((1, 3), (2, 4)), E((0, 6), (1, 3), (2, 4))]
    for F in cases:
        a, b = locked_min(INSTANCE, F), locked_min_ports(INSTANCE, F)
        assert a == b, (sorted(map(sorted, F)), a, b)
    return True


def main():
    assert check_instance()
    print("instance check: 8 lock sets agree between enumeration and ports DP")
    rng = random.Random(11)
    for fam, gen in FAMILIES.items():
        alphas = []
        for trial in range(12):
            n = rng.choice([6, 7, 8])
            C = gen(n, np.random.RandomState(trial * 17 + 3))
            R = Rfun(C)
            singles = {e: R({frozenset(e)}) for e in itertools.combinations(range(n), 2)}
            keys = list(singles)
            for e, f in list(itertools.combinations(keys, 2))[:300]:
                if set(e) & set(f):
                    continue
                a, b = singles[e], singles[f]
                if a is None or b is None:
                    continue
                j = R({frozenset(e), frozenset(f)})
                if j is None:
                    continue
                lo, hi = max(a, b), a + b
                if hi > lo:
                    alphas.append((j - lo) / (hi - lo))
        if not alphas:
            print(fam, "no data")
            continue
        xs = sorted(alphas)
        print("%-13s n=%3d  mean=%.3f median=%.3f  alpha=0: %.2f  (0,1): %.2f  "
              ">=1: %.2f  max=%.2f"
              % (fam, len(xs), statistics.mean(xs), statistics.median(xs),
                 sum(x <= 1e-9 for x in xs) / len(xs),
                 sum(1e-9 < x < 1 - 1e-9 for x in xs) / len(xs),
                 sum(x >= 1 - 1e-9 for x in xs) / len(xs), max(xs)))


if __name__ == "__main__":
    main()
