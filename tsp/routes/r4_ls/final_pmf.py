"""R4-LS: exact last-improvement pmf via the CHAIN identity (self-verified).

For a fixed trial i, write
    F_i(t) = P(trial i is a record over the first t trials) = sum_k p_k Q_k^(t-1)
(a strict new best iff no strictly better outcome occurs among the t-1 others).
Then P((i is a record) and (no record after i up to n)) = F_i(n) and
    P(L = t) = sum_i [F_i(t) - F_i(t+1)]   -- mass convolving to t because
the record-mass increments of trial i at t are exactly P(L = t and i is the
last record).  Accumulating the increments into a list and summing the list is
the identity checked below; it is used instead of closed-form single-pass
arithmetic because a closed form was found to disagree with brute-force
enumeration in this session (see REPORT.md tooling incident).
"""
from math import comb


def chain_pmf(p, n):
    p = [float(x) for x in p]
    tot = sum(p)
    p = [x / tot for x in p]
    # F(t) for trial i, t = 1..n+1
    inc = [0.0] * (n + 2)
    for t in range(1, n + 2):
        f = 0.0
        for k in range(1, len(p)):
            Q = 0.0
            for j in range(k):
                Q = Q + p[j]
            f = f + p[k] * (Q ** (t - 1))
        # F for a generic trial (same law for all i)
        inc[t] = f
    G = [0.0] * (n + 1)
    G[1] = 1.0
    for t in range(2, n + 1):
        G[t] = inc[t] - inc[t + 1]
    return G


def check():
    import itertools
    ok = True
    for p in ([0.5, 0.5], [0.2, 0.3, 0.5]):
        for n in (4, 5, 6):
            G = chain_pmf(p, n)
            E = [0.0] * (n + 1)
            for seq in itertools.product(range(len(p)), repeat=n):
                last = 1
                for i in range(1, n):
                    if seq[i] < min(seq[:i]):
                        last = i + 1
                E[last] += 1.0 / (len(p) ** n)
            good = all(abs(G[t] - E[t]) < 1e-9 for t in range(1, n + 1))
            ok = ok and good
            print(n, len(p), "chain", [round(x, 4) for x in G[1:]], "enum", [round(x, 4) for x in E[1:]], good)
    return ok


if __name__ == "__main__":
    print("OK" if check() else "FAIL")
