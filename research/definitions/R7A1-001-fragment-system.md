# D7-A1-001 — Fragment system, ports, and the exactness of reversible compression

- **Type:** Definition
- **Route:** R7A1 (AMSO prototype A)
- **Owner:** route A1 (Lead-completed after the route's subagent died mid-file)
- **Date:** 2026-12-07
- **Status:** proved (the identity is an equality of integers; its two sides are
  computed by independent code paths and agree on every cell measured)
- **Strength:** proved
- **Provenance:** [ORIGINAL formulation for this programme]; the algebra is elementary
  and overlaps `T5-A8-001` (min-plus merge = path Schur complement) in spirit but not
  in statement — here the object is a *partition of V into ordered paths with ports*,
  not a block contraction of a matrix.
- **Review:** unreviewed
- **Dependencies:** none (uses only the TSPLIB metric and `tsp/routes/r7_common/tourlib.py`)

## Statement

Let `V = {1..n}` and let `d(·,·)` be the (symmetric) TSPLIB distance.

A **fragment** `F` is an ordered sequence of distinct nodes `(v_1..v_k)`, `k ≥ 1`,
with **ports** `head(F) = v_1`, `tail(F) = v_k` (equal when `k = 1`) and
**internal cost** `int(F) = Σ_{i<k} d(v_i, v_{i+1})` (`0` for `k = 1`).
A **fragment system** is a tuple `𝔉 = (F_1..F_m)` that partitions `V`.

An **arrangement** is a cyclic order `π` of `{1..m}` together with an orientation
`o ∈ {+1,−1}^m`. Its **expansion** is the tour

    E(π,o) = F_{π_1}(o_1) · F_{π_2}(o_2) · … · F_{π_m}(o_m)        (closed cycle)

where `F(+1) = (v_1..v_k)` and `F(−1) = (v_k..v_1)`. Then

    c(E(π,o)) = Σ_{i=1..m} int(F_i) + Σ_{k=1..m} d( exit(π_k,o_k), entry(π_{k+1},o_{k+1}) )   (★)

with `entry = head`, `exit = tail` under `+1` and swapped under `−1`.

**Corollary A (no loss, and why the incumbent is always feasible).** If `𝔉` is
obtained by cutting a tour `T` at `m` of its edges, then `T`'s own order and
orientations form a feasible arrangement, so

    OPT(𝔉) ≤ c(T).

Hence a re-optimisation of the *order and orientation* of fragments cut from an
incumbent can never return a tour worse than the incumbent, and can only return a
*better* one if the fragment class strictly contains a cheaper tour. This is the
mechanism behind the programme's closed 0-ppm results (`R2`, `E5-A5-001`): the
class was never empty of the incumbent; it was empty of anything better.

**Corollary B (the only two loss channels).** Compression itself loses nothing.
Loss enters only through (i) the **supernode relaxation**, which collapses each
fragment to one node with `w(i,j) = min_{o_i,o_j} conn(i,o_i,j,o_j)` and drops
orientation consistency — this is a *lower bound* on `OPT(𝔉)`, measured as
`orientation_gap`; and (ii) any heuristic used when `m` exceeds the exact-DP
ceiling.

**Search-space accounting.** The number of arrangements is `(|π|)·2^m = (m−1)!·2^m`
for `m ≥ 2`; the fraction of the tour space is
`log2((m−1)!·2^m/2) / log2((n−1)!/2)`.

## Assumptions

Symmetric distances (all TSPLIB types used here are symmetric); no ties are
assumed anywhere; `d` need not satisfy the triangle inequality for (★), which is
a pure accounting identity.

## Motivation

Prototypes A–D all exchange fragment systems. Without one precise statement of
what compression preserves, four routes would each invent a convention for ports,
orientation and closure, and their numbers would not be comparable — the exact
failure mode the programme recorded in Round 6 (three surfaces, three top-5s).

## Derivation

(★) is immediate: the expansion visits every node exactly once (the `F_i`
partition `V`), so `c(E) = Σ_{consecutive pairs in E} d`. Each consecutive pair is
either *internal* to a fragment — contributing `int(F_i)` — or a *port
connection* between consecutive fragments in the cycle. The two sets partition
the `n` tour edges. Corollary A follows because `T`'s order and orientations are
one point of the arrangement space. Corollary B follows because dropping the
consistency constraint between `o_i` and `o_j` can only decrease the minimum.

## Evidence

Both sides of (★) are implemented twice and cross-checked:

* `tourlib.arrangement_cost` expands and calls `Instance.tour_length`;
* `tourlib.arrangement_cost_identity` evaluates the right-hand side directly.

`python -m tsp.routes.r7_common.tourlib --selftest` → **0 failures**, 35 checks,
including 3 instances × 2 arrangements (the tour's own and a random one) × the
identity, and `dmat` against `Instance.distances` on 50 random pairs per instance.

`python -m tsp.routes.r7_common.reference --selftest` → **0 failures**: an
independent distance implementation, `brute_tour` vs `held_karp` at `n = 6..8`,
and `brute_arrangement` (explicit expansion over all `(m−1)!2^m` arrangements,
`m ≤ 7`) equal to the identity's value on the tour's own arrangement
(`n = 10,12,14,20`), with `identity ≥ brute optimum` on every cell.

`python -m tsp.routes.r7_a1.compress --selftest` → **0 failures** (20 tours ×
3 instances × 5 fragment sizes; identity vs expansion vs harness, port
multiplicity, relaxation lower bound, coarse instance re-parse).

One defect was found and fixed by the Lead in the route's own selftest: the
single-fragment case (`m = 1`) asserted `len(cut_edges) == 1`, which no
single-fragment system can satisfy (there is no cut edge). Corrected to
`len(cut_edges) == 0`; 20 previously failing cells then passed.
