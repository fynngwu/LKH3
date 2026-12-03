"""Statistical relations for route QV (numpy-free, deterministic).

separation(L, N, H) measures, for a deterministic descent-dynamics landscape,
how much future value Q is available in trajectories of length H:
  gap    = c(s) - min_{tau < H} c(x_tau)        realised amplitude
  Q      = c(s) - c(R(s))                        total available
  sep    = Q - gap                               amplitude not in the first H
A trajectory from s can only reach cost level < c(s) - Q; "action value beyond
the realised path" is bounded by sep.
"""
import engine3 as E


def value_available(lst):
    return lst


def separation(L, i, H):
    """Return dict(gap, Q, sep, path) for a start state i and horizon H."""
    path = [i]
    x = i
    for _ in range(H):
        if L['target'][x] == x:
            break
        x = L['target'][x]
        path.append(x)
    gap = L['cost'][i] - min(L['cost'][p] for p in path)
    Q = L['cost'][i] - L['cstar'][i]
    return dict(gap=gap, Q=Q, sep=Q - gap, path=len(path))
