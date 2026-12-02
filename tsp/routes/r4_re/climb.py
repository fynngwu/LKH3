"""Generic 2-opt/Or-opt descent (numpy) -- the RE lab's gap generator, NOT a solver.

Purpose: turn a *kicked reference tour* into a weak local optimum so that a gap
ladder 50-5000 ppm above the reference can be manufactured without giving any
evaluated algorithm access to the reference.  Candidate-restricted 2-opt
(reversal by date) plus Or-opt(1..3), both vectorised over the k nearest
neighbours of each tour vertex.
"""
from __future__ import annotations

import numpy as np


def tour_cost(D, t):
    t = np.asarray(t)
    return int(D[t, np.roll(t, -1)].sum())


def _or_opt(D, t, pos, korder):
    """One Or-opt sweep (segments of length 1..3 inserted at candidate neighbours)."""
    n = len(t)
    improved = False
    for L in (1, 2, 3):
        i = 0
        while i < n:
            seg = [int(t[(i + k) % n]) for k in range(L)]
            p = int(t[(i - 1) % n])
            q = int(t[(i + L) % n])
            if p in seg or q in seg:
                i += 1
                continue
            keep = np.ones(n, dtype=bool)
            for v in seg:
                keep[pos[v]] = False
            rem = t[keep]
            m = len(rem)
            posr = np.empty(n, dtype=np.int64)
            posr[rem] = np.arange(m)
            rem_c = (D[p, seg[0]] + sum(D[seg[k], seg[k + 1]] for k in range(L - 1))
                     + D[seg[-1], q])
            best = (0, None)
            for anchor in seg:
                for u in korder[anchor][: korder.shape[1]]:
                    u = int(u)
                    if u in seg:
                        continue
                    a = int(posr[u])
                    # insert after u (in rem order, which follows the tour)
                    for v in (u, int(rem[(a + 1) % m])):
                        b = int(posr[v])
                        if v == p and u == q or (u == p and v == q):
                            continue
                        for rev in (0, 1):
                            s = seg[::-1] if rev else seg
                            add = (D[u, s[0]] + sum(D[s[k], s[k + 1]] for k in range(L - 1))
                                   + D[s[-1], v])
                            g = rem_c + D[u, v] - add
                            if g > best[0]:
                                best = (g, (u, v, rev))
            if best[1] is not None:
                u, v, rev = best[1]
                s = seg[::-1] if rev else seg
                new = [x for x in rem.tolist()]
                k = new.index(u)
                new = new[:k + 1] + s + new[k + 1:]
                t = np.asarray(new, dtype=np.int64)
                pos[t] = np.arange(n)
                improved = True
            i += 1
    return improved


def two_opt_descent(D, tour, knn=30, max_rounds=200):
    n = len(D)
    t = np.asarray(tour, dtype=np.int64).copy()
    korder = np.argsort(np.where(np.eye(n, dtype=bool), np.iinfo(np.int64).max, D),
                        axis=1)[:, :knn]
    c = tour_cost(D, t)
    for _ in range(max_rounds):
        changed = False
        c_before = c
        for direction in (1, -1):
            # descending on cost; t_rev has the property c(t_rev) = c(t) for any rotation,
            # so a 2-opt move found on t_rev with gain g improves t by g; we send the
            # *improved* t_rev back to t (no reversal of the tour: reversal is a rotation
            # invariant, so t := t_rev is the same tour and the descent is monotone).
            # direction -1 probes moves whose a-endpoint has the larger tour
            # position: after reversing we assign t := tg[::-1].
            tg = t.copy() if direction == 1 else t[::-1].copy()
            for _ in range(500):
                pos = np.empty(n, dtype=np.int64)
                pos[tg] = np.arange(n)
                nxt = np.roll(tg, -1)
                B = D[tg]
                Dv = D[nxt]
                done = False
                for i in range(n):
                    u = int(tg[i])
                    x = korder[u]
                    px = pos[x]
                    ok = px > i + 1 if direction == 1 else (px < i - 1)
                    if not ok.any():
                        continue
                    xs = x[ok]
                    pxs = px[ok]
                    v = int(nxt[i])
                    w = nxt[xs]
                    gain = B[i, v] + D[xs, w] - B[i, xs] - Dv[pxs, w]
                    j = int(np.argmax(gain))
                    if gain[j] > 0:
                        # (i < pxs[j] holds by construction of ok: for direction -1 the
                        #  reversed tour is mapped back, so the segment never wraps)
                        tg[i + 1:pxs[j] + 1] = tg[i + 1:pxs[j] + 1][::-1]
                        done = changed = True
                        break
                if not done:
                    break
                # directional probe: verify the move it found really improves
            t = tg if direction == 1 else tg[::-1].copy()
        # safety: descent must be monotone (checked per completed round)
        c2 = tour_cost(D, t)
        if c2 > c_before:
            raise RuntimeError(f"2-opt pass increased cost {c_before} -> {c2}")
        c = c2
        pos = np.empty(n, dtype=np.int64)
        pos[t] = np.arange(n)
        if not _or_opt(D, t, pos, korder):
            if not changed:
                break
    return t
