# D-MD-005 — Barrier height between basins (not transition-graph distance)

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** n/a (definition; measured exactly in E-MD-002 §barrier)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] barrier distances and basin-funnelling on
  combinatorial landscapes are the standard exit-time / metastability quantities
  (classical, source to locate: the "barrier" of a discrete landscape and
  widest-path / bottleneck distances). [ORIGINAL] the particular normalisation and
  the contrast with the kick-graph distance that EXT1-05 asks for.
- **Review:** unreviewed
- **Dependencies:** D-MD-001 (move graph), D-MD-002 (maps, basins), D-MD-003 (kicks,
  transition graph — the object this definition *replaces* for landscape purposes)

## Statement

Fix an instance with costs `c`, the best-improvement map `B`, its attractors
`a_1..a_K` and basins `Bas(a)` (D-MD-002).

**Path height.** For a walk `s_0, s_1, …, s_L` in the 2-opt move graph `G_n`
(D-MD-001), the *height* is `H = max_{0<=k<=L} c(s_k)`.

**Barrier height.**

```
beta(a, b) = min { H(walk) : walk starts in Bas(a) and ends at b }  -  max(c(a), c(b)).
```

`beta >= 0` because the walk ends at `b` and starts below both endpoints (a basin is
the set of tours whose descent ends at its attractor, and every descent step strictly
decreases cost, so `c(s) < c(a)` for `s` in `Bas(a) \ {a}`). The normalised version
`beta_norm = beta / (max_t c(t) - c_opt)` is used to compare across `n`.

**Relation to the transition graph (the EXT1-05 point).** Let `d_kick(a,b)` be the
number of double-bridge rounds (kick + full descent) needed to get from `a` to `b`,
i.e. the distance in the transition graph of D-MD-003. `beta` and `d_kick` measure
different things:

* `d_kick` counts *rounds* and is **blind to cost** — two attractors one round apart
  may be separated by a wall of any height;
* `beta` measures the **cost that must be paid** above the better endpoint, whatever
  the number of rounds.

Neither dominates the other. A statement about "how hard it is to move between basins"
is a statement about `beta`; `d_kick` is a statement about reachability under a
particular kick operator.

**Optimal-basin bottleneck.** `phi_out = max_b beta(opt, b)` = the height of the
lowest barrier separating the optimal basin from any other attractor, and
`phi_in = max_a beta(a, opt)`. `phi_out = 0` means every other attractor is reachable
from the optimal basin without ever exceeding `c(opt)` — i.e. by cost-neutral moves.

## Assumptions

Symmetric costs; Euclidean for the family results. `n <= 10` (exhaustive over `X_n`).
Tie tolerance `TIE_EPS = 1e-12` as in D-MD-002. Because descent steps are strictly
decreasing, the walk optimum is attained by a path whose maximum is one of the tour
costs, which makes the search finite.

## Motivation

EXT1-05 is explicit: *do not confuse transition-graph distance with cost-barrier
height*. The maths of iterated local search depends on exit times, and exit times from
a basin are governed by the height of the lowest exit, not by how many kicks it takes
in *some* other path. `beta` is the minimal-cost escape/entry price; it is the object
whose distribution decides whether a landscape is a funnel (`phi_out` small) or a
multi-funnel trap (`phi_out` comparable to the cost gap to the optimum).

## Derivation

`beta(a,b)` is the bottleneck ("widest path") distance in the vertex-weighted graph
`G_n` with weight `c`: for a walk, the maximum weight on it is minimax-monotone, so a
greedy Dijkstra with the relaxation `best[v] = min(best[v], max(d, c(v)))` — max-min
instead of add — computes it exactly from a multi-source initialisation over
`Bas(a)` (each source seeded with its own cost, so a basin containing tours above both
endpoints still contributes its true maximum). The subsequent subtraction of
`max(c(a), c(b))` gives the "height above the better endpoint" form. Exactness is not
assumed: `selftest_barrier` compares against a brute-force binary search on the
threshold graphs `{s : c(s) <= theta}` for every ordered attractor pair, using raw
costs and the literal definition, on the sweep instances themselves.

**Trivial lower bound.** If some tour in `Bas(a)` or `Bas(b)` already exceeds
`max(c(a),c(b))`, the barrier is carried entirely by that basin; in particular when all
attractors share the optimal cost (which happens on degenerate geometry — see
E-MD-002), `beta = 0` for all pairs and the landscape has **no** barrier to pay.

## Evidence

`tsp/routes/md_dyn/descent.py`: `barrier_matrix` (max-min Dijkstra),
`barrier_vs_distance` (the comparison statistics), `selftest_barrier` /
`_barrier_selftest_one` (brute-force verification).

`--selftest --selftest-n 6` and `... 7` run the brute-force check on the sweep
instances (uniform, collinear, clustered): at n = 6, 8+8+2 attractors over
3 instances = **114 ordered pairs** match exactly (max |diff| = 0.0); at n = 7,
16+16 = 32 attractors over 2 collinear instances = **480 ordered pairs** match
exactly. Both n pass, so the Dijkstra is verified on multi-attractor landscapes, not
just on the K = 1 case.

Measured values: `data/barrier_stats.csv`, `data/raw/*_barrier.npy`.

## Counterexamples

The first formulation attempted for this record — defining the height as the **excess**
`c(s) - max(c(a), c(b))` with a zero floor — is **wrong for collinear/clustered
instances**: the brute-force check returned *negative* barriers
(`-0.0110396` at `collinear_n6_s0`, pair (0,1)), because a basin legitimately contains
tours whose cost is below both attractors (symmetric-difference-2 2-opt moves can raise
a cost and land in a different basin after further descent). The defect is recorded
here and in `research/notes/md-dyn.md`; the definition above is the corrected one, and
it is what the selftest now checks.

## Status

Definition fixed and verified against brute force 2026-12-02 (n = 6, 7, > 500 ordered
pairs). Used for every barrier number in E-MD-002.

## Dependencies

D-MD-001, D-MD-002; D-MD-003 for the `d_kick` contrast. External: barriers /
metastability in discrete landscapes (classical, source to locate).

## Implications

* Gives the correct object for "how hard is it to move from basin A to basin B", and
  forbids using kick-graph distance (or its diameter) for that purpose. E-MD-002 shows
  the kick distance is *constant 1* on every multi-attractor instance at `n <= 8`,
  so its correlation with the barrier is undefined — there is literally no variation
  to correlate.
* `phi_out` is a funnel-width statistic computable exactly at small `n`; it is the
  small-`n` ground truth against which any cheap surrogate (dual weights, candidate
  edges, edge frequencies) should be validated.

## Open Questions

* Does `phi_out` grow with `n` for uniform instances (funnel → multi-funnel
  transition)? At `n <= 10` the barriers are 0–0.11 in absolute cost on a cost scale of
  about 3–5, i.e. < 4 % — the transition has not happened.
* Is `beta(a,b) = beta(b,a)` in general? Not implied by the definition (the basin
  maximum is one-sided), and the measured matrices are not symmetric in general; the
  asymmetric part is exactly the "basin floor" effect above.
* Smallest decisive experiment: `beta` on uniform instances at `n = 11..12` for a
  *sampled* subset of `G_n` (exhaustive is out of reach), with an interval bound from
  the sampled subgraph.

## Review Notes

*(awaiting V review)*
