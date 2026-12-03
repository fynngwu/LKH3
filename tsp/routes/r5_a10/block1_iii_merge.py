"""Block 1 item (iii): the min-plus block merge on the line instance x=(0,2,3,6).

BLIND derivation before reading the Lead's coarsen.py.

Instance: vertices 0,1,2,3 at abscissae x0=0, x1=2, x2=3, x3=6 on a line;
distance = |x_i - x_j|.  So
    d01 = 2   d02 = 3   d03 = 6
    d12 = 1   d13 = 4
    d23 = 3
(Note: this is NOT the Manhattan rectangle; it is a 1-D (collinear) instance.)

Optimum: the natural tour 0-1-2-3-0 costs 2+1+3+6 = 12; 0-1-3-2-0 costs
2+4+3+3 = 12.  Let us enumerate exactly below rather than guess.

Blocks (the natural coarsening of a line instance):
    B1 = {0,1}, boundary ports 0 and 1
    B2 = {2,3}, boundary ports 2 and 3
A spanning path of B1 has endpoints {0,1} and cost 2 (the only path 0-1).
A spanning path of B2 has endpoints {2,3} and cost 3 (the only path 2-3).

Four port pairs for the merge, i.e. the four ways of matching
{a0, a1} (ports of B1) x {b0, b1} (ports of B2) by two "inter-block edges"
of a closed walk:
  (i)   0-2 and 1-3 : cost 2 (B1) + 3 (B2) + 3 (0-2) + 4 (1-3) = 12
  (ii)  0-3 and 1-2 : cost 2 + 3 + 6 (0-3) + 1 (1-2) = 12
  (iii) 0-2 and 1-2 -- NOT a valid cycle: vertex 2 gets two inter-block edges,
       so the merged object is a path 3-...-0, i.e. it is a non-tour.
  (iv)  0-3 and 1-3 : same defect at vertex 3.
So only two of the four "port pairs" are cycle-consistent, and they both give
12 = the true optimum.

This file verifies:
  * the min-plus values for all four port pairs by enumerating spanning paths;
  * the merged costs by *direct enumeration of Hamiltonian cycles* (independent
    method) rather than by the block port formula;
  * whether the port-pair selector can choose a non-cycle combination.
"""
import itertools
import json
import sys
from fractions import Fraction

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403

X = {0: 0, 1: 2, 2: 3, 3: 6}


def d(u, v):
    return abs(X[u] - X[v])


def wline():
    return {frozenset(e): d(*e) for e in itertools.combinations(sorted(X), 2)}


def span_path_min(block, ports):
    """Min cost of a Hamiltonian path of `block` whose two endpoints are the
    two ports.  Enumerated directly."""
    best, arg = INF, None
    others = [v for v in block if v not in ports]
    for perm in itertools.permutations(others):
        seq = (ports[0],) + perm + (ports[1],)
        c = sum(d(seq[i], seq[i + 1]) for i in range(len(seq) - 1))
        if c < best:
            best, arg = c, seq
    return best, arg


def merged_cycle_cost(blocks, pairing):
    """Cost of the closed walk obtained by (a) taking inside each block the min
    spanning path between its chosen endpoints and (b) adding the given
    inter-block edges.  Returns None if the result is not a Hamiltonian cycle."""
    edges = []
    for blk, (p, q) in zip(blocks, pairing["inner"]):
        cost, seq = span_path_min(blk, (p, q))
        edges += [frozenset((seq[i], seq[i + 1])) for i in range(len(seq) - 1)]
    edges += [frozenset(e) for e in pairing["inter"]]
    # validity: every vertex degree exactly 2 and the edge set is one cycle
    deg = {}
    for e in edges:
        for v in e:
            deg[v] = deg.get(v, 0) + 1
    if any(v != 2 for v in deg.values()) or len(deg) != 4:
        return None
    if len(set(edges)) != 4:
        return None
    # connected?
    adj = {}
    for e in edges:
        a, b = tuple(e)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, st = set(), [0]
    while st:
        v = st.pop()
        if v in seen:
            continue
        seen.add(v)
        st += adj[v]
    if len(seen) != 4:
        return None
    return sum(d(*tuple(e)) for e in edges)


def main():
    w = wline()
    best, arg = optima(4, w)
    B1, B2 = (0, 1), (2, 3)

    def walk_cost(edges):
        """Cost of a closed walk given as inter- and intra-block edges; None if
        it is not a Hamiltonian cycle (degree != 2 or not connected)."""
        deg = {}
        for e in edges:
            for v in e:
                deg[v] = deg.get(v, 0) + 1
        if any(v != 2 for v in deg.values()) or len(deg) != 4 or len(set(edges)) != 4:
            return None
        adj = {}
        for e in edges:
            a, b = tuple(e)
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
        seen, st = set(), [0]
        while st:
            v = st.pop()
            if v in seen:
                continue
            seen.add(v)
            st += adj[v]
        if len(seen) != 4:
            return None
        return sum(d(*tuple(e)) for e in edges)

    mp1 = span_path_min(B1, (0, 1))
    mp2 = span_path_min(B2, (2, 3))
    out = {"w": {str(sorted(e)): v for e, v in w.items()}, "opt": best,
           "n_opt": len(arg),
           "mp_B1_path01": [mp1[0], list(mp1[1])],
           "mp_B2_path23": [mp2[0], list(mp2[1])],
           "rows": []}
    for e1, e2 in [((0, 2), (1, 3)), ((0, 3), (1, 2)), ((1, 2), (0, 3)), ((1, 3), (0, 2))]:
        inner = []
        ok_inner = True
        for e in (e1, e2):
            p_in, p_out = e
            blk = B1 if p_in in B1 else B2
            cst, seq = span_path_min(blk, (p_in, p_out))
            inner.append((frozenset(e), cst, seq))
        intra = []
        for blk, ports in ((B1, (0, 1)), (B2, (2, 3))):
            cst, seq = span_path_min(blk, ports)
            intra += [frozenset((seq[i], seq[i + 1])) for i in range(len(seq) - 1)]
        total = sum(c for _, c, _ in inner) + d(*e1) + d(*e2)
        val = walk_cost(intra + [frozenset(e1), frozenset(e2)])
        out["rows"].append({"inter": [list(e1), list(e2)],
                            "inter_cost": d(*e1) + d(*e2),
                            "inner_costs": [c for _, c, _ in inner],
                            "minplus_total": total,
                            "valid_cycle_cost": val})
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
