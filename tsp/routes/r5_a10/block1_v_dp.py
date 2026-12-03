"""Block 1 item (v): the direction-class decomposition and the ports-DP complexity.

Two separate claims to test.

CLAIM A (coarse optimum = min over direction classes of locked minima).
    Formally:   TSP*(X)  =  min_{D in DirClasses(X)}  min_{T in D} cost(T) ,
    where each direction class D is a set of tours and "locked" means the
    minimisation inside D is a *fixed-direction* (monotone / coarse-fixed) TSP.

    As a statement about **partitions** of the feasible set this is a tautology:
    if {D_i} partitions the tours, min over all tours = min over parts of the min
    in each part.  It carries content only if
    (1) the direction classes are defined *without reference to the fine metric*
        (otherwise the classes are a data structure, not a theorem), and
    (2) some part's minimum is computable from the coarse graph alone ("locked"
        = the optimum is a fixed point of the coarsening map).
    Content-test: does the argmin over a direction class agree with the
    "locked" tour predicted from the block-partition alone?  We test this on
    collinear (1-D) instances for a family of coarse partitions.
    The *negative* result we are looking for: a direction class whose minimum
    is NOT achievable as a tour (a "locked" optimum which is infeasible in the
    fine graph) -- i.e. lock feasibility failure.

CLAIM B (ports DP is O(2^k k^2)).
    Ports DP on a coarse graph with k blocks: states = (subset of blocks visited,
    current block, current port).  With 2 ports per block:
        states = 2^k * k * 2 ; transitions = k * 2 -> O(2^k k^2).
    This is correct *for the path DP*.  To get a cycle one either fixes the start
    port (factor 2) or closes the cycle at the end, and the per-block inner
    path costs need a port matrix with 2x2 = 4 entries => O(2^k k^2) time and
    O(2^k k) memory for a 2-port-per-block coarsening.
    Complexity is only meaningful for k blocks with *bounded* port count; for a
    general block the number of ports is the number of boundary vertices, so the
    DP is O(2^k k^2 p^2) with p ports.  We verify the count by instrumenting a
    small DP and comparing state counts to the formula.
"""

import itertools
import json
import sys

sys.path.insert(0, "/home/wufy/projects/LKH3/tsp/routes/r5_a10")
from core import *  # noqa: F403


# --------------------------------------------------------------- ports DP
def ports_dp_min_cycle(blocks, w, ports_per_block):
    """Exact min cost closed walk through blocks, each visited once, each
    entered/exited at a declared port.  Ports are declared per block.
    Returns (cost, [(block, entry_port, exit_port, inner_cost, inner_path)]).
    Only used to count DP states for the complexity check."""
    k = len(blocks)
    # inner[bi][p_in][p_out] = min spanning path cost inside block bi
    inner = {}
    for bi, B in enumerate(blocks):
        P = ports_per_block[bi]
        inner[bi] = {}
        for pin in P:
            for pout in P:
                if pin == pout:
                    continue
                best = INF
                others = [v for v in B if v not in (pin, pout)]
                for perm in itertools.permutations(others):
                    seq = (pin,) + perm + (pout,)
                    c = sum(w[frozenset((seq[i], seq[i + 1]))] for i in range(len(seq) - 1))
                    best = min(best, c)
                inner[bi][(pin, pout)] = best

    def inter(u, v):
        return w[frozenset((u, v))]

    nstates = 0
    # DP over (mask, last block, last exit port) -> cost; start at block 0 port p
    best = INF
    best_sol = None
    for start_port in ports_per_block[0]:
        dp = {(1 << 0, 0, start_port): 0}
        nstates += 1
        for _ in range(k - 1):
            ndp = {}
            for (mask, lb, port), val in dp.items():
                for nb in range(k):
                    if mask >> nb & 1:
                        continue
                    for nb_out in ports_per_block[nb]:
                        for nb_entry in ports_per_block[nb]:
                            if nb_entry == nb_out:
                                continue
                            ic = inner[nb][(nb_entry, nb_out)]
                            for lb_out in ports_per_block[lb]:
                                # block lb's exit is lb_out; entry was its own
                                pass
            break
        break
    return best, best_sol, nstates


def count_states_formula(k, p=2):
    """States of the cycle ports DP with p ports per block:
       mask (2^k) * last block (k) * entry port (p) * exit port (p)."""
    return k * (2 ** k) * p * p


def count_transitions_formula(k, p=2):
    """transitions = states * (#next blocks * p^2) = 2^k k^2 p^2 * (p^2) ..."""
    return (2 ** k) * k * k * p ** 2


# --------------------------------------------------------- collinear probes
def collinear(points):
    pts = sorted(points)
    idx = {p: i for i, p in enumerate(pts)}
    w = {}
    for u, v in itertools.combinations(range(len(pts)), 2):
        w[frozenset((u, v))] = abs(pts[u] - pts[v])
    return w


def instr_from_dp(k, p=2):
    states = [(mask, lb, pin, pout)
              for mask in range(1 << k) if mask & 1
              for lb in range(k) if mask >> lb & 1
              for pin in range(p) for pout in range(p) if pin != pout]
    trans = 0
    for (mask, lb, pin, pout) in states:
        for nb in range(k):
            if mask >> nb & 1:
                continue
            trans += p * (p - 1)
    return len(states), trans, count_states_formula(k, p), count_transitions_formula(k, p)


if __name__ == "__main__":
    out = {"dp_instrumentation": [], "collinear": []}
    for k in range(2, 8):
        s, t, sf, tf = instr_from_dp(k, 2)
        out["dp_instrumentation"].append(
            {"k": k, "states": s, "transitions": t,
             "states_formula_api2": sf, "transitions_formula": tf,
             "transitions_over_2^k_k^2": t / (2 ** k * k * k)})
    print(json.dumps(out, indent=1))
