# D4-RE-001 — Segment stability: fixed-outside and free-boundary k-window predicates

- **Type:** Definition
- **Route:** RE (Round 4)
- **Owner:** re
- **Date:** 2026-12-02
- **Status:** proved (definitions)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (fixed-outside = the R2 block-LNS window, `research/notes/r2-block-lns.md`; free-boundary is the standard "is this window a shortest Hamiltonian path on its own vertex set" test)
- **Review:** unreviewed
- **Dependencies:** `tsp/harness.py parse_tsplib` (distances), R2 window definition

## Statement

Let `c` be symmetric integer costs on `K_n` (TSPLIB rules), `T = (v_0,…,v_{n-1})` a tour,
`4 ≤ k ≤ n`, and `W_i = (v_i, v_{i+1}, …, v_{i+k})` the **k-window** at `i` (indices mod n;
it has `k+1` vertices and `k` tour edges).

**(A) Fixed-outside stability.** `W_i` is `FO_k`-stable iff

    min over permutations π of {v_{i+1},…,v_{i+k-1}} of  c(v_i,π_1) + Σ c(π_j,π_{j+1}) + c(π_{k-1},v_{i+k})
  = c(W_i)   (the window's own path).

This is exactly the R2 block-LNS predicate (both boundary vertices fixed in position).

**(B) Free-boundary stability.** `W_i` is `FB_k`-stable iff

    min over Hamiltonian paths (p_1,…,p_{k+1}) of the induced subgraph of {v_i,…,v_{i+k}} of Σ c(p_j,p_{j+1})
  = c(W_i).

**(C)** `T` is `FO_k`-stable (`FB_k`-stable) if every window is. `bad_k(T) = #{i : W_i not FB_k-stable}`
is the *instability fraction* at k (reported per instance, never pooled across instances).

## Assumptions

Symmetric integer costs on the complete graph; `k ≤ n`; a window of `k = n` is the whole tour,
so `FB_n`-stability ⇔ optimality of T (this is the trivial consequence used in L4-RE-001(i)).
No metric assumption. Ties counted as stable (no strict improvement).

## Derivation

Both predicates are exact minima of a finite set, so they are decidable by Held–Karp DP over the
window: `FO` is O(2^{k-1}k²), `FB` is O(2^k k²) (one DP over all k+1 vertices, since the "boundary
vertices" are not distinguished). Implementation `tsp/routes/r4_re/kwindow_dp.c` (driver
`query_dp.py`), validated against brute force and against an independent numpy Held–Karp
(`kwin.py`) window-for-window; see E4-RE-001.

## Evidence

Exact predicates; agreement checks in E4-RE-001 (`query_dp` vs `kwin` 0/5 mismatches on random
windows, `kwin` vs brute force 0/40 on k = 4..8).

## Counterexamples

Not applicable (definition). The *fact* that (A) is nearly vacuous on LKH tours is E4-RE-001.

## Status

proved 2026-12-02 (definitions and their exact decision procedures).

## Dependencies

Used by L4-RE-001, E4-RE-001, F4-RE-001/002/003.
