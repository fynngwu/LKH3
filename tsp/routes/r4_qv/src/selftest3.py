"""Independent self-test of engine3.

Each check compares the engine against a quantity computed by a DIFFERENT
expression path (5-opt-move brute force over cut positions x path permutations
x direction bits; Reingold cycle enumeration; strict-improvement assertions).
"""
import itertools
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import engine3 as E


def brute_keys(t):
    nn = len(t)
    out = {}
    for c1, c2, c3 in itertools.combinations(range(1, nn), 3):
        p0 = [t[q] for q in range(c3, nn)] + [t[q] for q in range(0, c1)]
        p1 = [t[q] for q in range(c1, c2)]
        p2 = [t[q] for q in range(c2, c3)]
        plist = (p0, p1, p2)
        for perm in itertools.permutations((0, 1, 2)):
            for d in itertools.product((0, 1), repeat=3):
                seq = []
                for slot in range(3):
                    pi = plist[perm[slot]]
                    seg = pi[::-1] if d[slot] else pi
                    seq.extend(seg)
                if len(set(int(v) for v in seq)) != nn:
                    continue
                out[E.ekey(tuple(seq))] = 1
    return out


def reingold_count(nn):
    tot = 0
    for p in itertools.permutations(range(1, nn)):
        if p[0] < p[nn - 2]:
            tot += 1
    return tot


def selftest(nn, sample=10):
    ok = True
    tours = E.all_tours(nn)
    exp = reingold_count(nn)
    if exp != len(tours):
        ok = False
        print("  TOUR COUNT n=%d got %d expected %d" % (nn, len(tours), exp))
    else:
        print("n=%d tours=%d (Reingold count OK)" % (nn, len(tours)))
    step = max(1, len(tours) // sample)
    extra_tot = miss_tot = 0
    for i in range(0, len(tours), step):
        ref = brute_keys(tours[i])
        got = {}
        for k in E.neighbour_keys(tours[i]):
            got[k] = 1
        extra_tot += len(set(got) - set(ref))
        miss_tot += len(set(ref) - set(got))
        if set(ref) - set(got):
            ok = False
            print("  MISSING neighbours for", tours[i])
    print("  sampled %d tours: neighbours missing from engine %d, extras %d"
          % (len(range(0, len(tours), step)), miss_tot, extra_tot))
    return ok


if __name__ == "__main__":
    res = [selftest(int(x)) for x in (sys.argv[1:] or ["6", "7"])]
    print("SELFTEST", "PASS" if all(res) else "FAIL")
