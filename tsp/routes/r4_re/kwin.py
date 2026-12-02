"""k-window segment-optimality instrument (route RE, Round 4).

Exact Held-Karp over every window of k consecutive vertices of a tour, with
integer TSPLIB distances, for the two predicates of D4-RE-001:

* **fixed-outside** (= the R2 block-LNS window): both boundary vertices keep
  their tour position, the k-1 interior vertices are permuted freely;
* **free-boundary**: the cheapest Hamiltonian path on the window's vertex set
  must be the window's own path (boundary vertices may change partners).  A
  violation certifies non-locality of the tour (an improving move whose
  endpoint set is inside one window exists).

Both are exact: distances are integers, ties are exact equalities.

Distances are the *independent* implementation `tsp.harness.parse_tsplib`
(TSPLIB rounding rules).  Reference/optimal tours are OFFLINE research
instruments; nothing here is part of an evaluated solver.

Cost model: one DP over the k interior vertices per (window, end pair), O(2^k k^2).
"""
from __future__ import annotations

import numpy as np

INF = np.int64(1 << 40)


def hk_path(dwi, a, b, first):
    """Min path from node ``first`` through all of ``0..kk-1`` once, ending at ``a``.

    dwi[a, b] costs of the interior nodes.  Reserved for the boundary-swap DP
    used by `free_boundary_fast` (unused in the plain instrument).
    """
    raise NotImplementedError


def _hk_internal(dw, first, last):
    m = dw.shape[0]
    inner = [v for v in range(m) if v != first and v != last]
    kk = len(inner)
    ident = sum(int(dw[inner[t], inner[t + 1]]) for t in range(kk - 1))
    ident += int(dw[first, inner[0]]) + int(dw[inner[-1], last])
    if kk <= 1:
        return ident, ident
    full = 1 << kk
    dp = np.full((full, kk), INF, dtype=np.int64)
    for j in range(kk):
        dp[1 << j, j] = dw[first, inner[j]]
    idxi = np.array(inner, dtype=np.int64)
    dwi = dw[np.ix_(idxi, idxi)]
    row_first = dw[first, idxi]
    for mask in range(1, full):
        row = dp[mask]
        ds = np.nonzero(row < INF)[0]
        if ds.size == 0:
            continue
        rem = (~mask) & (full - 1)
        if rem == 0:
            continue
        for l in range(kk):
            if not (rem >> l) & 1:
                continue
            nm = mask | (1 << l)
            c = row[ds] + dwi[ds, l]
            v = int(c.min())
            if v < dp[nm, l]:
                dp[nm, l] = v
    lastmask = full - 1
    best = int((dp[lastmask] + dw[idxi, last]).min())
    return best, ident


def fixed_outside(dw, first, last):
    """(best, identity) with both boundary vertices fixed in tour position."""
    return _hk_internal(dw, first, last)


def free_boundary(dw):
    """(best, identity): min Hamiltonian path over the window's vertex set vs own cost."""
    m = dw.shape[0]
    ident = sum(int(dw[t, t + 1]) for t in range(m - 1))
    best = INF
    for i in range(m):
        for j in range(m):
            if i == j:
                continue
            b, _ = _hk_internal(dw, i, j)
            if b < best:
                best = b
    return int(best), ident


def max_two_opt(dw):
    """Largest 2-opt gain with all four endpoints inside the window (<=0 if local)."""
    m = dw.shape[0]
    best = 0
    I, J = np.triu_indices(m, 1)
    # enumerate j < a < b via full loop (m<=17, ~2.4k quadruples)
    for i in range(m - 3):
        for j in range(i + 1, m - 2):
            for a in range(j + 1, m - 1):
                for b in range(a + 1, m):
                    g = int(dw[i, j] + dw[a, b] - dw[i, a] - dw[j, b])
                    if g > best:
                        best = g
                    g = int(dw[i, j] + dw[a, b] - dw[i, b] - dw[j, a])
                    if g > best:
                        best = g
    return best
