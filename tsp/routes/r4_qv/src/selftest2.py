"""Independent self-test of core2.py: neighbours recomputed from scratch by
cut positions + path permutation + direction bits, compared as undirected edge
sets (no reuse of the engine's construction)."""
import itertools, random, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import core2 as C


def edges(seq):
    n = len(seq)
    out = []
    for i in range(n):
        a, b = seq[i], seq[(i + 1) % n]
        out.append((min(a, b), max(a, b)))
    out.sort()
    return tuple(out)


def indep_neighbours(t):
    n = len(t)
    out = {}
    for cuts in itertools.combinations(range(1, n), 3):
        c1, c2, c3 = cuts
        paths = [t[c3:] + t[:c1], t[c1:c2], t[c2:c3]]
        for perm in itertools.permutations(range(3)):
            for d0 in (0, 1):
                for d1 in (0, 1):
                    for d2 in (0, 1):
                        dirs = (d0, d1, d2)
                        seq = []
                        for pi in perm:
                            seg = paths[pi] if dirs[pi] == 0 else C.rev(paths[pi])
                            seq.extend(seg)
                        if len(set(seq)) != n:
                            continue
                        out[edges(seq)] = 1
    return out


def run(n, ntest=15):
    rng = random.Random(99)
    xy = [(rng.random(), rng.random()) for _ in range(n)]
    D = [[((xy[i][0] - xy[j][0]) ** 2 + (xy[i][1] - xy[j][1]) ** 2) ** 0.5
          for j in range(n)] for i in range(n)]
    tours = C.all_tours(n)
    L = C.build_landscape(tours, D)
    ok = True
    for i in rng.sample(range(len(tours)), min(ntest, len(tours))):
        ref = indep_neighbours(list(tours[i]))
        got = {}
        for j in L['nb'][i]:
            got[edges(list(tours[j]))] = 1
        if set(got) != set(ref):
            ok = False
            print(f"MISMATCH n={n} {tours[i]} missing={len(set(ref)-set(got))} extra={len(set(got)-set(ref))}")
    for i in range(len(tours)):
        j = L['target'][i]
        if j != i and not (L['cost'][j] < L['cost'][i] - C.TIE_EPS):
            ok = False
            print("NON-IMPROVING", n, tours[i])
        if L['target'][L['root'][i]] != L['root'][i]:
            ok = False
            print("ROOT NOT FIXED", n, tours[i])
    att = {}
    for r in L['root']:
        att[r] = 1
    best = min(L['cost'])
    nopt = 0
    for r in att:
        if abs(L['cost'][r] - best) < 1e-9:
            nopt += 1
    print(f"n={n} tours={len(tours)} attractors={len(att)} optimal_attractors={nopt}")
    return ok


if __name__ == "__main__":
    ns = [int(x) for x in sys.argv[1:]] or [6, 7]
    res = [run(n) for n in ns]
    print("SELFTEST", "PASS" if all(res) else "FAIL")
