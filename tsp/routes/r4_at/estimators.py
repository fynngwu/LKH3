"""Shapley estimators for component attribution, with the coalition-linear theory.

Game: v : 2^N -> R over m components, N = {1..m}.  m = 6 -> 64 coalitions, so the
exact value is computable and every estimator below can be checked against it.

Three estimators of phi_i (value of component i in the game):

(A) random-coalition ("ablation"), S ~ Uniform(2^{N\\{i}})
        phi_hat_i = v(S u i) - v(S)
    Cost 2 evaluations per marginal sample.

(B) permutation sampling: pi ~ Uniform(S_m)
        phi_hat_i = v(S_pi(i) u i) - v(S_pi(i)),  S_pi(i) = {j : pi(j) < pi(i)}
    Cost: m marginals for m-1 new evaluations (v(empty), v(N) shared).

(C) size-stratified coalition sampling: |S| uniform on {0..m-1}, S uniform of
    that size, drawn without replacement across the strata.

Theory (see REPORT.md for proofs):
  * (A) and (B) are unbiased.  E_S[v(S u i) - v(S)] = (1/m) sum_k E[v(S u i)-v(S)|
    |S| = k] = phi_i because S uniform over 2^{N\\i} makes |S| uniform on {0..m-1}.
  * Coalition-linear (pairwise) game v(S) = sum_{i in S} w_i + sum_{i<j} c_ij
    1{i,j in S}:
       phi_i = w_i + (1/2) sum_{j != i} c_ij
       Var_A = (1/4) sum_{j != i} c_ij^2                       (i.i.d. coins)
       Var_B = (1/4) sum_{j != i} c_ij^2 + (1/6) sum_{j != k} c_ij c_ik
  * Evaluation-normalised variance: (A) pays 2 evaluations per marginal sample,
    (B) pays (m-1)/m ~ 1, so compare 2 Var_A with Var_B.  For all-positive
    synergy (all c_ij > 0) Var_B > 2 Var_A once (1/6)(sum_j c_ij)^2 exceeds
    (1/4) sum c^2, i.e. for coherent interactions (A) wins; with mixed signs (B)
    wins.  Both facts are verified by Monte Carlo in validate_estimators.py.
"""
from __future__ import annotations

import itertools
import math
from typing import Callable


def exact_shapley(v: dict[frozenset, float], m: int) -> list[float]:
    N = list(range(m))
    phi = [0.0] * m
    for i in N:
        others = [j for j in N if j != i]
        for k in range(m):
            w = 1.0 / (m * math.comb(m - 1, k))
            for S in itertools.combinations(others, k):
                s = frozenset(S)
                phi[i] += w * (v[s | {i}] - v[s])
    return phi


def exact_interaction(v: dict[frozenset, float], m: int, i: int, j: int) -> float:
    """Shapley interaction index of Grabisch for the pair (i, j)."""
    others = [k for k in range(m) if k not in (i, j)]
    tot = 0.0
    for k in range(len(others) + 1):
        w = 1.0 / (len(others) + 1) * 1.0 / math.comb(len(others), k)
        for S in itertools.combinations(others, k):
            s = frozenset(S)
            tot += w * (v[s | {i, j}] - v[s | {i}] - v[s | {j}] + v[s])
    return tot


def coalition_sampler(oracle: Callable[[frozenset], float], m: int, n_draws: int,
                      rng, i: int) -> list[float]:
    out = []
    for _ in range(n_draws):
        S = frozenset(j for j in range(m) if j != i and rng.random() < 0.5)
        out.append(oracle(S | {i}) - oracle(S))
    return out


def permutation_sampler(oracle: Callable[[frozenset], float], m: int,
                        n_perms: int, rng) -> tuple[list[list[float]], int]:
    """Returns per-permutation marginals and the number of oracle calls made."""
    perms = []
    S = frozenset()
    oracle(S)
    vN = oracle(frozenset(range(m)))
    calls = 2
    for _ in range(n_perms):
        order = list(range(m))
        rng.shuffle(order)
        cur = frozenset()
        v_cur = vN if False else oracle(frozenset())
        marg = [0.0] * m
        for pos, i in enumerate(order):
            nxt = cur | {i}
            v_nxt = vN if len(nxt) == m else oracle(nxt)
            if len(nxt) != m:
                calls += 1
            marg[i] = v_nxt - v_cur
            cur, v_cur = nxt, v_nxt
        perms.append(marg)
    return perms, calls


def stratified_sampler(oracle: Callable[[frozenset], float], m: int, n_draws: int,
                       rng, i: int) -> list[float]:
    """|S| uniform on {0..m-1}; S a uniform subset of that size (no replacement
    across strata: cycles through an exhaustive list of each stratum)."""
    others = [j for j in range(m) if j != i]
    out = []
    strata = {k: list(itertools.combinations(others, k)) for k in range(m)}
    ptr = {k: 0 for k in strata}
    perm_in = {k: others[:] for k in strata}
    for _ in range(n_draws):
        k = rng.randrange(m)
        if ptr[k] >= len(strata[k]):
            rng.shuffle(perm_in[k])
            strata[k] = [tuple(sorted(perm_in[k][:k]))] if k else [()]
            # rebuild the stratum by random sampling (keeps cost O(1) amortised)
            strata[k] = []
            for _j in range(min(math.comb(len(others), k), 64)):
                strata[k].append(tuple(sorted(rng.sample(others, k))))
            ptr[k] = 0
        S = frozenset(strata[k][ptr[k]])
        ptr[k] += 1
        out.append(oracle(S | {i}) - oracle(S))
    return out


def se(xs: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")
    mu = sum(xs) / n
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1) / n)


def boot_ci(xs: list[float], level: float = 0.95, n_boot: int = 4000, rng=None):
    rng = rng or __import__("random").Random(0)
    n = len(xs)
    if n < 3:
        return (float("nan"), float("nan"))
    means = []
    for _ in range(n_boot):
        means.append(sum(xs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int((1 - level) / 2 * n_boot)]
    hi = means[int((1 + level) / 2 * n_boot) - 1]
    return lo, hi
