"""Or-opt / 2-opt  descent on a numpy distance matrix -- RE lab gap generator.

NOT a solver: it exists only so that a *kicked reference tour* can be relaxed
into a weak local optimum, producing an artificial gap ladder (50-5000 ppm above
the reference) for the offline segment-stability study.  No evaluated algorithm
sees these tours.

Two-opt uses the exact gain d(u,v)+d(x,w)-d(u,x)-d(v,w) with u=tour[i],
v=s(i), x=s(y), w=s(x); a move found for (i, y) is executed as
tour[i : pos(y)+1] reversed (with the [i] endpoint included; this is legal
when x != v, which the candidate filter guarantees).
"""
from __future__ import annotations

import numpy as np


def tour_cost(D, t):
    t = np.asarray(t)
    return int(D[t, np.roll(t, -1)].sum())


def _or_opt(D, t):
    """One Or-opt sweep (segments of length 1..3, both orientations)."""
    n = len(t)
    improved = False
    for L in (1, 2, 3):
        i = 0
        while i < n:
            seg = t[[(i + k) % n for k in range(L)]].tolist()
            p = int(t[(i - 1) % n])
            q = int(t[(i + L) % n])
            if p in seg or q in seg:
                i += 1
                continue
            keep = np.ones(n, dtype=bool)
            keep[[(i + k) % n for k in range(L)]] = False
            rem = t[keep].tolist()
            m = len(rem)
            rem_c = D[p, seg[0]] + sum(D[seg[k], seg[k + 1]] for k in range(L - 1)) + D[seg[-1], q]
            best = (0, None)
            for a in range(m):
                for u, v in ((rem[a], rem[(a + 1) % m]), (rem[a], rem[a - 1])):
                    if not ({u, v}.isdisjoint(seg)):
                        continue
                    if {u, v} == {p, q}:
                        continue
                    for rev in (0, 1):
                        s = seg[::-1] if rev else seg
                        add = D[u, s[0]] + sum(D[s[k], s[k + 1]] for k in range(L - 1)) + D[s[-1], v]
                        g = rem_c + D[u, v] - add
                        if g > best[0]:
                            best = (g, (u, rev))
            if best[1] is not None:
                u, rev = best[1]
                s = seg[::-1] if rev else seg
                k = rem.index(u)
                new = rem[:k + 1] + s + rem[k + 1:]
                t = np.asarray(new, dtype=np.int64)
                improved = True
            i += 1
    return t, improved


def two_opt_descent(D, tour, knn=20, max_rounds=100):
    n = len(D)
    t = np.asarray(tour, dtype=np.int64).copy()
    korder = np.argsort(np.where(np.eye(n, dtype=bool), np.iinfo(np.int64).max, D),
                        axis=1)[:, :knn]
    c0 = tour_cost(D, t)
    for _ in range(max_rounds):
        moved = False
        for _ in range(2000):
            s = np.roll(t, -1)
            pos = np.empty(n, dtype=np.int64)
            pos[t] = np.arange(n)
            improved = False
            for i in range(n):
                u = int(t[i])
                v = int(s[i])
                x = korder[u]
                x = x[(x != u) & (x != v)]
                px = pos[x]
                ok = np.abs(px - i) >= 2
                if not ok.any():
                    continue
                xs = x[ok]
                pxs = px[ok]
                xv = t[pxs]
                wv = s[pxs]
                g = D[u, v] + D[xv, wv] - D[u, xv] - D[v, wv]
                j = int(np.argmax(g))
                if g[j] > 0:
                    y = int(pxs[j])
                    if i < y:
                        t[i:y + 1] = t[i:y + 1][::-1]
                    else:
                        # i > y: the same 2-opt move is the reversal of the *complement*
                        # arc y+1 .. i-1 (which contains v = t[i+1] and x = t[y]); reverse
                        # the whole tour first (same edge set) and re-derive positions.
                        t = t[::-1].copy()
                        s = np.roll(t, -1)
                        pos = np.empty(n, dtype=np.int64)
                        pos[t] = np.arange(n)
                        i2, y2 = n - i, n - y
                        t[i2:y2 + 1] = t[i2:y2 + 1][::-1]
                    pos[t] = np.arange(n)
                    improved = True
                    break
            if not improved:
                break
            moved = True
        if tour_cost(D, t) > c0:
            raise RuntimeError(f"2-opt increased cost {c0} -> {tour_cost(D, t)}")
        c0 = tour_cost(D, t)
        t, oi = _or_opt(D, t)
        if tour_cost(D, t) > c0:
            raise RuntimeError("Or-opt increased cost")
        c0 = tour_cost(D, t)
        if not moved and not oi:
            break
    return t


def short_descent(D, tour, max_moves, knn=20):
    """At most ``max_moves`` improving 2-opt moves (for ladder construction)."""
    n = len(D)
    t = np.asarray(tour, dtype=np.int64).copy()
    korder = np.argsort(np.where(np.eye(n, dtype=bool), np.iinfo(np.int64).max, D),
                        axis=1)[:, :knn]
    for _ in range(max_moves):
        s = np.roll(t, -1)
        pos = np.empty(n, dtype=np.int64)
        pos[t] = np.arange(n)
        improved = False
        for i in range(n):
            u = int(t[i])
            v = int(s[i])
            x = korder[u]
            x = x[(x != u) & (x != v)]
            px = pos[x]
            ok = np.abs(px - i) >= 2
            if not ok.any():
                continue
            xs = x[ok]
            pxs = px[ok]
            xv = t[pxs]
            wv = s[pxs]
            g = D[u, v] + D[xv, wv] - D[u, xv] - D[v, wv]
            j = int(np.argmax(g))
            if g[j] > 0:
                y = pxs[j]
                lo, hi = (i, y) if i < y else (y, i)
                t[lo:hi + 1] = t[lo:hi + 1][::-1]
                improved = True
                break
        if not improved:
            break
    return t
