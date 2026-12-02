"""Check K5/K6 exactness and adversarial alternating/padding cases; stdlib only."""
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path

from base_common import canonical, connected, costs, edge, edges, simple, tours


def transition_systems(A, B):
    D = A ^ B
    routes = []
    nodes = sorted({v for e in D for v in e})
    for v in nodes:
        R = sorted(e for e in A - B if v in e)
        S = sorted(e for e in B - A if v in e)
        assert len(R) == len(S) in (1, 2)
        routes.append([{**dict(zip(R, p)), **dict(zip(p, R))} for p in permutations(S)])
    orderings, partitions = set(), set()
    for maps in product(*routes):
        table = dict(zip(nodes, maps))
        remaining, parts, walks = set(D), [], []
        while remaining:
            first = min(remaining)
            a, b = first
            first_state = a, b
            cyc, seq = [], []
            while True:
                f = edge(a, b)
                remaining.remove(f)
                cyc.append(f)
                seq.append(a)
                new = table[b][f]
                assert (new in A) != (f in A)
                a, b = b, new[0] if new[1] == b else new[1]
                if (a, b) == first_state:
                    break
            assert len(cyc) >= 4 and len(cyc) % 2 == 0
            rev = seq[::-1]
            walks.append(tuple(min(z[i:] + z[:i] for z in (seq, rev) for i in range(len(z)))))
            parts.append(tuple(sorted(cyc)))
        orderings.add(tuple(sorted(walks)))
        partitions.add(tuple(sorted(parts)))
    assert len(orderings) == 2 ** sum(len(m) == 2 for m in routes)
    assert connected(D) == any(len(p) == 1 for p in partitions)
    return orderings, partitions


def combo_check(n):
    E = list(combinations(range(n), 2))
    T = edges(tuple(range(n)))
    all_other = {t: edges(t) for t in tours(n)[1:]}
    tab = Counter(len(T - U) for U in all_other.values())
    X = {t: tuple(int(e in U) - int(e in T) for e in E) for t, U in all_other.items()}
    far = [t for t, U in all_other.items() if len(T - U) > (3 if n == 5 else 4)]
    close = [t for t in X if t not in far]
    if n == 5:
        assert len(far) == 1
        nb2 = [t for t, U in all_other.items() if len(T - U) == 2]
        assert tuple(map(sum, zip(*(X[t] for t in nb2)))) == tuple(2 * x for x in X[far[0]])
        certs = {far[0]: (2, nb2)}
    else:
        # Search equality certificates only: two unit multipliers or three 1/2 multipliers.
        pair, triple = {}, {}
        for k, box in ((2, pair), (3, triple)):
            for comb in combinations(close, k):
                box.setdefault(tuple(map(sum, zip(*(X[t] for t in comb)))), comb)
        certs = {}
        for t in far:
            target = X[t]
            if target in pair:
                certs[t] = (1, pair[target])
            else:
                certs[t] = (2, triple[tuple(2 * x for x in target)])
    for t, (den, terms) in certs.items():
        assert set(terms) <= set(close)
        assert tuple(map(sum, zip(*(X[s] for s in terms)))) == tuple(den * x for x in X[t])
    orbits = {}
    for t in far:
        rep = min(canonical(tuple((i * sig + j) % n for i in t))
                  for sig in (1, -1) for j in range(n))
        orbits[rep] = 1 + orbits.get(rep, 0)
    return {
        'distance_histogram': dict(sorted(tab.items())),
        'simple_by_k': dict(sorted(Counter(len(T - U) for U in all_other.values() if simple(T ^ U)).items())),
        'connected_by_k': dict(sorted(Counter(len(T - U) for U in all_other.values() if connected(T ^ U)).items())),
        'far_dihedral_orbits': [[code(t), size, len(T - all_other[t])] for t, size in sorted(orbits.items())],
        'certificates_far_denominator_near_terms': [[code(t), den, list(map(code, terms))]
                                                    for t, (den, terms) in certs.items()],
    }


def code(t):
    return ''.join(map(str, t))


def transition_control():
    by_n = {}
    for n in range(4, 8):
        T = edges(tuple(range(n)))
        hist, examples = defaultdict(set), {}
        for t in tours(n)[1:]:
            U = edges(t)
            Ws, Ps = transition_systems(T, U)
            z = (len(Ws) - 1).bit_length()
            hist[z].add(len(Ps))
            if len(Ps) > 1:
                examples.setdefault(z, code(t))
        by_n[n] = {z: [sorted(vals), examples.get(z)] for z, vals in sorted(hist.items())}
    A, B = edges((0, 1, 2, 3, 4)), edges((0, 1, 3, 4, 2))
    W, P = transition_systems(A, B)
    return {'counts_and_first_nonunique_by_z': by_n, 'XMA1_walks': sorted(W), 'XMA1_partitions': len(P)}


def witness_and_padding():
    c = dict(zip(combinations(range(5), 2), [10, 10, 20, 20, 10, 10, 20, 10, 10, 10]))
    T = tuple(range(5))
    U = (0, 1, 3, 4, 2)
    et = edges(T)
    tour_costs = [(t, costs(c, edges(t))) for t in tours(5)]
    nb_cs = sorted(v for t, v in tour_costs if len(et - edges(t)) == 2)
    assert nb_cs == [60, 60, 60, 60, 80]
    assert [t for t, v in tour_costs if v == min(y for _, y in tour_costs)] == [U]
    assert all(c[edge(a, b)] <= c[edge(a, d)] + c[edge(b, d)] for a, b, d in permutations(range(5), 3))
    # The Schoenberg form must be <=0 for EVERY zero-sum vector if c is Euclidean.
    z = (1, -1, 0, 1, -1)
    quadratic = 2 * sum(z[a] * z[b] * x ** 2 for (a, b), x in c.items())
    # A projection-compatible neighbour: T+ splits edge 12, and S+ contracts to an old 2-opt neighbour.
    b = 10 * 5 * max(c.values()) + 10
    cp = c | {(i, 5): b for i in range(5)}
    tp, sp = (0, 1, 5, 2, 3, 4), (0, 1, 5, 4, 3, 2)
    s = tuple(v for v in sp if v != 5)
    assert len(edges(tp) - edges(sp)) == len(et - edges(s)) == 2
    assert costs(cp, edges(sp)) < costs(cp, edges(tp)) and costs(c, edges(s)) == 60
    return {'XMA1_costs': [60, 50, nb_cs], 'zero_sum_z_c_squared_z': [z, quadratic],
            'B': b, 'padding_T_plus_S_plus': [code(tp), code(sp)],
            'padding_costs': [costs(cp, edges(tp)), costs(cp, edges(sp))],
            'contraction_costs': [60, costs(c, edges(s))]}


def main(snap):
    out = {'K5': combo_check(5), 'K6': combo_check(6), 'transitions': transition_control(),
           'witness': witness_and_padding()}
    rows = json.loads((snap / 'tsp/routes/ma_graph/exactlp.json').read_text())
    out['stored_zero_rows_no_weights'] = [[r['n'], r['family'], r['metric'], r['n_far'],
                                         all('lam' not in z for z in r['certificates'])]
                                        for r in rows if r.get('certificates')]
    print(json.dumps(out, sort_keys=True, separators=(',', ':')))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
