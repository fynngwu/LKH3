"""a8_transmission_only — does the transmission operator alone close the tour?

T5-A8-001 Open Question (b): the Schur transmission A_S = min_{m} c(x,m)+Mac_S({m,u})
is exact (D5-A8-002 Lemma).  Can an elimination that replaces every block by
its transmission (dropping each block's own internal cost) recover the S1 tour
value?  Answer measured here: NO -- the internal cost is a term the Schur
operator of a *sum* objective would absorb into the reduced RHS, whereas the
path-strategy objective is a sum of path costs and the elimination only knows
the *minimum over ports*, so the internal term must be carried explicitly.
This is the discrete counterpart of "the reduced RHS r_b = f_b - K_bi K_ii^{-1} f_i
must be carried in FEM too".

Command: .venv/bin/python -m tsp.routes.r5_a8.a8_transmission_only
"""
import itertools

from tsp.routes.r5_a8.a8_schur import l1_instance, mac


def s1_value(C, blocks):
    """Exact S1 optimum: block order x direction, contiguous runs."""
    best = None
    k = len(blocks)
    for perm in itertools.permutations(range(k)):
        for dirs in itertools.product((0, 1), repeat=k):
            seq = []
            for b in perm:
                blk = list(blocks[b])
                seq += blk if dirs[b] == 0 else blk[::-1]
            m = len(seq)
            v = sum(int(C[seq[i], seq[(i + 1) % m]]) for i in range(m))
            best = v if best is None else min(best, v)
    return best


def transmission_only_value(C, blocks):
    """Replace every block by the cheapest way to enter at one port and leave at
    the other, using ONLY the transmission (no internal cost carried)."""
    best = None
    k = len(blocks)
    for perm in itertools.permutations(range(k)):
        for ports in itertools.product(*[list(itertools.permutations(blocks[b], 2)) for b in perm]):
            v = 0
            for t, b in enumerate(perm):
                (i, o) = ports[t]
                nxt = ports[(t + 1) % k][0]
                v += int(C[o, nxt])            # transmission only: no Mac terms
            best = v if best is None else min(best, v)
    return best


def main():
    print("seed  S1_value  transmission_only  missing (internal cost)")
    gaps = []
    for seed in range(5):
        C = l1_instance(seed, 6)
        blocks = [[0, 1], [2, 3], [4, 5]]
        a = s1_value(C, blocks)
        b = transmission_only_value(C, blocks)
        gaps.append(a - b)
        print("%4d %9d %18d %10d" % (seed, a, b, a - b))
    print("\nEvery gap is strictly positive:", all(g > 0 for g in gaps))
    print("The transmission alone is a lower bound (it drops the internal path")
    print("costs); the Schur reduction must carry the reduced RHS.  Therefore")
    print("T5-A8-001(5) stands: the reduced description is (transmission, Mac),")
    print("not the transmission alone.")


if __name__ == "__main__":
    main()
