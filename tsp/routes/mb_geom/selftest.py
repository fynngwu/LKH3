"""Self-test: exact predicates vs independent brute force (float, small ints)."""
import math, sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import exact as X


def brute_lune(a, b, c, beta):
    ux, uy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(ux, uy)
    for sgn_sign, t in ((1, 1 - beta / 2), (1, beta / 2)):
        Cx, Cy = a[0] + t * ux, a[1] + t * uy
        if math.hypot(c[0] - Cx, c[1] - Cy) > beta * d + 1e-9:
            return False
    return True


def brute_lens(a, b, c):
    return math.hypot(*(np.subtract(c, a))) <= math.hypot(*(np.subtract(b, a))) and \
        math.hypot(*(np.subtract(c, b))) <= math.hypot(*(np.subtract(b, a)))


def main():
    rng = np.random.default_rng(7)
    pts = rng.integers(-40, 40, (60, 2))
    bad = 0
    for beta, (bn, bd) in [(1.0, (1, 1)), (1.2, (6, 5)), (math.sqrt(2), X.bt_num_den(math.sqrt(2))), (1.5, (3, 2))]:
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                for k in range(len(pts)):
                    if k in (i, j):
                        continue
                    got = X.lune_contains_exact(pts[i], pts[j], pts[k], bn, bd)
                    exp = brute_lune(pts[i], pts[j], pts[k], beta)
                    # exact test rounds beta UP: allow disagreement only on the
                    # boundary sliver (|sum - beta|ab|| tiny) -> check by strict test too
                    if got != exp:
                        s = math.hypot(*(pts[k]-pts[i])) + math.hypot(*(pts[k]-pts[j])) - beta*math.hypot(*(pts[j]-pts[i]))
                        if abs(s) > 1e-6:
                            bad += 1
                            if bad < 5:
                                print('LUNE MISMATCH', beta, pts[i], pts[j], pts[k], got, exp, s)
    print('lune mismatches:', bad)
    bad = 0
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            for k in range(len(pts)):
                if k in (i, j):
                    continue
                if X.in_lens_exact(pts[i], pts[j], pts[k]) != brute_lens(pts[i], pts[j], pts[k]):
                    bad += 1
    print('lens mismatches:', bad)
    # order-k witness vs brute force (n=12, all triples)
    P = rng.integers(-30, 30, (12, 2))
    bad = 0
    for a in range(12):
        for b in range(a + 1, 12):
            w = X.order_k_witness(P, a, b)
            best = None
            for c in range(12):
                if c in (a, b) or X.orient(P[a], P[b], P[c]) == 0:
                    continue
                cnt = 0
                for q in range(12):
                    if q in (a, b, c):
                        continue
                    if X.circle_min_interior(P, a, b, [c]) is None:
                        continue
                    # brute in-circle via determinant
                    ax, ay = P[a]; bx, by = P[b][0]-ax, P[b][1]-ay
                    cx, cy = P[c][0]-ax, P[c][1]-ay
                    px, py = P[q][0]-ax, P[q][1]-ay
                    det = (bx*bx+by*by)*(cx*py-cy*px) + (cx*cx+cy*cy)*(px*by-py*bx) + (px*px+py*py)*(bx*cy-by*cx)
                    t = 1 if (bx*cy-by*cx) > 0 else -1
                    if t*det > 0:
                        cnt += 1
                best = cnt if best is None else min(best, cnt)
            if best is not None and best != w:
                bad += 1
                print('ORDER-K MISMATCH', a, b, best, w)
    print('order-k mismatches:', bad)


if __name__ == '__main__':
    main()
