# E5-A7-001 — Zero-gain graph census: equal cost does NOT imply zero-gain connectivity, and the connecting family decides the answer

- **Type:** Empirical Finding
- **Route:** A7 (Round 5)
- **Owner:** a7
- **Date:** 2026-12-03
- **Status:** numerically-supported (exhaustive over all tours, finite suite)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] exhaustive enumeration with `tsp/mathtools/enumerate.py`
- **Review:** unreviewed
- **Dependencies:** D-MD-001 (tour space), D-MD-005 (barrier), L-MD-002 (minimax),
  `tsp/mathtools/enumerate.py`, `tsp/routes/r5_a7/zero_gain.py`

## Statement

For an integer symmetric instance `D`, level `theta`, and elementary-move family
`F ⊆ {2-opt, Or-opt(len ≤ 3)}`, let `L = {T : c(T) ≤ theta}` and let `G_F(L)` be
the graph on `L` whose edge `{T,T'}` exists iff some move of `F` maps `T` to `T'`
with `c(T') − c(T) = 0`.  Exhaustively over all `(n−1)!/2` tours, n = 5..9:

1. **Equal cost does not imply zero-gain connectivity.** At `theta = c*` the
   optimum set is often disconnected in `G_F`.  Concrete case
   (`symmetric, n=9, seed 0`): exactly 2 optimal tours, both of cost 40238,
   at 2-opt edge-distance 3, and `G_{2-opt}(L)` has **2 components of size 1**
   (`[1,1]`) — the optimum level contains no zero-gain 2-opt edge at all.
2. **The declared family decides the answer.** The same instance under
   `F = {Or-opt}` has `|components| = 2` at size 2, i.e. **one** component of
   size 2: a single zero-gain Or-opt move joins the two optima.  Under
   `F = {2-opt, Or-opt}` likewise 1 component.
3. **Component counts are family-monotone but the *level set* is not the graph.**
   Adding Or-opt only merges 2-opt components and never splits them: across all
   24 tabulated instance cells there is no cell where
   `#components(Or-opt) > #components(2-opt)` or
   `#components(2-opt,Or-opt) > #components(2-opt)`.
4. **Family structure.** `{Or-opt}` alone already achieves every merge that
   `{2-opt, Or-opt}` achieves in all 24 cells; 2-opt is the weaker of the two
   zero-gain families here, not the stronger.
5. **Multiplicity splits by family, not by size.** Optimum-set sizes >1 occur
   only in the `symmetric` family (n=6: up to 8 optima; n=7: 4; n=8: 4; n=9: 2..4).
   `generic` (uniform Euclidean) and `clustered` (remoteness-tilted grid) have a
   **unique** optimum on all 30 sampled instances and a zero-gain graph that is a
   single vertex.

## Assumptions

Integer `np.int64` matrices, exact Euclidean rounding of integer coordinates
(`np.rint`), no floating comparison anywhere.  Distances used exactly as given.
Ties handled by canonical tour identity (edge set).  `theta = c*` (the optimum
set).  n ≤ 9 so that *all* tours are enumerated — no sampling.

## Motivation

BRIEF step 1, and the standing Round-4 claim that "OPT Δ LKH-LS is … a near-zero-cost
plateau of hundreds of edges" (E4-RE-002).  That claim presumes plateaus are
connected.  This record shows the presumption is false at n ≤ 9 and that the
connective power lives in Or-opt, not 2-opt.

## Derivation

`G_F` is built **from the moves**, never from the costs: every move of `F` is
applied, its exact integer gain is computed with
`mathtools.local.two_opt_gain` / `or_opt_gain`, and the neighbour is inserted only
if the gain is exactly 0.  A second, independent construction (all pairs in `L` at
2-opt/Or-opt distance 1 with equal total cost) is compared edge-for-edge; the two
graphs agree on every instance tested (`selftest.py` check [3]).

The 3-opt column uses `mathtools.local.three_opt` and adds exact-zero-gain 3-opt
neighbours to the 2-opt graph; it changes no component count on any tabulated
cell, i.e. 3-opt adds nothing that Or-opt-3 does not already give here.

## Evidence

Command (regenerates the table):

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.census --n 5,6,7,8,9 --seeds 3 --jobs 1
```

| family | n | instances | opt-set size (level) | #inst with >1 optimum | E2 comps (sum/#comp) | E3 = {2-opt,Or} comps | EO = {Or} comps | E2+3-opt comps |
|---|---|---|---|---|---|---|---|---|
| symmetric | 5 | 3 | mean 1.00 | 0 | `1/1 1/1 1/1` | `1/1 1/1 1/1` | `1/1 1/1 1/1` | `1/1 1/1 1/1` |
| symmetric | 6 | 3 | mean 3.33 | 1 | `8/1 1/1 1/1` | `8/1 1/1 1/1` | `8/1 1/1 1/1` | `8/1 1/1 1/1` |
| symmetric | 7 | 3 | mean 3.00 | 2 | `1/1 4/1 4/2` | `1/1 4/1 4/1` | `1/1 4/1 4/1` | `1/1 4/1 4/1` |
| symmetric | 8 | 3 | mean 2.00 | 1 | `4/1 1/1 1/1` | `4/1 1/1 1/1` | `4/1 1/1 1/1` | `4/1 1/1 1/1` |
| symmetric | 9 | 3 | mean 2.67 | 3 | `2/2 4/2 2/2` | `2/1 4/1 2/1` | `2/1 4/1 2/1` | `2/1 4/1 2/1` |
| clustered | 5–9 | 15 | 1.00 | 0 | `1/1` each | `1/1` each | `1/1` each | `1/1` each |
| generic | 5–9 | 15 | 1.00 | 0 | `1/1` each | `1/1` each | `1/1` each | `1/1` each |

The `n=9` row is the decisive one: 3 of 3 instances have >1 optimum, and in
**all three** `G_{2-opt}` is disconnected (2 components) while `G_{Or-opt}` is one
component.  The `n=7` row has one instance where 2-opt splits 4 optima into two
pairs and Or-opt merges them.

## Counterexamples

None to clauses 1–5 within the enumerated suite.  What *is* contradicted is the
opposite intuition — see clause 1: at `symmetric n=9 seed 0` the two optima are
3 edges apart yet **not** 2-opt-reachable at zero gain.

## Status

Numerically supported, exhaustive over tours for n = 5..9 on 45 instances
(15 per family).  Not a proof for larger n; the mechanism (below) suggests the
disconnectivity *grows* with n, which is a conjecture for the follow-up.

## Implications

- A plateau-walking algorithm keyed on 2-opt alone will not leave an optimum
  level that Or-opt reaches in one move.  The BRIEF's "(a) 2-opt alone vs
  (b) 2-opt+Or-opt" question has a concrete answer: **the family that matters is
  Or-opt**, and 3-opt adds nothing at these sizes.
- The near-equivalence class at `theta = c*` is frequently a **single tour**, so
  "migration inside the near-equivalent set" has no room to act — see E5-A7-002.

## Open Questions

Does the 2-opt/Opt-opt gap widen at n = 12..16 (sampled tours + exact
`coarsen.locked_min_ports` optimum)?  Is there a 2-opt-isolated optimal tour for
every n ≥ 9 in the coincident-cluster family?

## Review Notes

Awaiting `AUD-V-5-*`.
