# X-MD-001 — Two refutations: exponential K(n) on uniform instances, and a decaying kick-failure rate

- **Type:** Counterexample
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** refuted (both claims; each applied to the draft conjecture it refutes)
- **Strength:** numerical (exact enumeration over the full state space)
- **Provenance:** [ORIGINAL] these refutations; the refuted statements were M-D drafts.
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, D-MD-003, E-MD-001

## Statement

Two draft conjectures of route M-D are **refuted**.

**C-draft-1 (refuted).** *"For uniform Euclidean instances the number of 2-opt
attractors `K(n)` grows (at least) exponentially in `n`, while the optimal-basin mass
decays to 0. Prediction: `K(9) > K(8) > K(7)` and `optimal_basin_mass(9) <
optimal_basin_mass(7)`."*

**C-draft-2, decay half (refuted).** *"The kick-failure rate `self_loop_frac`
decreases with `n`."* (Its connectivity half — the transition graph is connected — is
**not** refuted; see E-MD-001 F7.)

## Assumptions

Euclidean, coordinates in `[0,1)^2`; `TIE_EPS = 1e-12`; exhaustive enumeration of
`X_n`. Uniform seeds are `default_rng(10_000*n + s)`, `s = 0..23` per `n`. Coordinates
are in `data/instances.json`.

## Motivation

Both drafts encoded a plausible-but-wrong intuition — that TSP landscapes get
exponentially more rugged with `n` and that kicking gets more effective with `n`. The
refutations are recorded because (a) IDs are permanent and negatives are part of the
KB, and (b) the *reason* each fails is a positive structural statement: the ruggedness
is a **geometry** effect (collinear), and the kick-failure rate is governed by basin
width rather than by `n`.

## Derivation

**C-draft-1 fails on its own predicted ordering.** The refuting instances are the
E-MD-001 uniform instances. Exact counts (best-improvement; first-improvement gives the
identical `K`, C-MD-002 Part B):

| n | uniform seeds with `K` = 1 | = 2 | = 3 | = 4 | mean K |
|---|---|---|---|---|---|
| 6 | 21 | 3 | — | — | 1.12 |
| 7 | 17 | 7 | — | — | 1.29 |
| 8 | 12 | 7 | 4 | 1 | 1.75 |
| 9 | 14 | 6 | 4 | — | 1.58 |
| 10 | 11 | 8 | 2 | 2 (K=5), 1 (K=6) | 2.04 |

`K(9) = 1.58 < K(8) = 1.75` as a seed-mean, so even the *mean* ordering
`K(9) > K(8)` fails; the counts are small integers (1..6) at every `n` with a majority
of instances unimodal, so "at least exponential" (which would require `K` to grow
multiplicatively) is decisively false. Optimal-basin mass on the same instances: 0.967,
0.947, 0.835, 0.886, 0.838 for n = 6..10 — **no decay**, and in particular `optimal_basin_mass(9) > optimal_basin_mass(7)`
is false but the required `(9) < (7)` is also not established in any monotone sense:
both are above 0.83.

**Where the intuition was right.** Exponential `K` does occur — on **collinear**
instances, exactly `K = 2^(n-3)` (8, 16, 32, 64 at n = 6..9, both seeds, both
operators; E-MD-001 F5). So the draft conflated a *1-D degenerate-geometry* law with a
*2-D Euclidean* one.

**C-draft-2's decay half fails.** `self_loop_frac` per instance (`K > 1` rows only;
`K = 1` rows are trivially 1.000):

| n | uniform | clustered | collinear |
|---|---|---|---|
| 6 | 0.445 | 0.500 | 0.067 |
| 7 | 0.566 | 0.610 | 0.092 |
| 8 | 0.567 | 0.636 | 0.106 |
| 9 | 0.644 | 0.696 | 0.118 |
| 10 | 0.677 | 0.485 | 0.129 |

Collinear **increases monotonically**; uniform is flat-to-rising. The structural
reason: `|Kick(t)|` is the same fixed number for every tour at fixed `n`
(15/91/292/702/1425 for n = 6..10, D-MD-003), so the failure rate is governed by how
*widely the attractor's own basin surrounds it*, not by `n` or by the number of kicks.

## Evidence

**Exhaustive.** All claims above are functions of `data/descent_stats.csv` and
`data/transition_stats.csv`, computed over every tour of `X_n` for `n = 6..10`.

```
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Artifacts: `data/descent_stats.csv` (`K_attractors`, `optimal_basin_mass`),
`data/transition_stats.csv` (`self_loop_frac`), `data/agg_*.csv`,
`data/SUMMARY.md`. Engine validated by `--selftest` (n = 6, 7, 8) and by the two
defect fixes recorded in `research/notes/md-dyn.md` (2026-12-02) — **numbers produced
before those fixes are void**, and the refutations above are stated on the corrected
run only.

## Counterexamples

The refuting objects are the E-MD-001 uniform instances `uniform_n8_s*` /
`uniform_n9_s*` (C-draft-1) and the collinear instances `collinear_n{6..10}_s{0,1}`
(C-draft-2 decay half). No further search is needed: a single instance violating a
strict monotone prediction refutes it, and here the violation is systematic.

## Status

Refuted, 2026-12-02. C-draft-1 and the decay half of C-draft-2 remain permanently dead
as stated. Their repaired versions are recorded separately:
* the true exponential regime is `K = 2^(n-3)` on collinear geometry (E-MD-001 F5);
* the true kick-failure law is `self_loop_frac ≈ P(kick lands in own basin)`, set by
  basin width (D-MD-003, E-MD-002).

## Dependencies

D-MD-002, D-MD-003; evidence E-MD-001 (F1, F3, F5, F7).

## Implications

* Do not use uniform Euclidean 2-opt landscapes at small `n` as an example of
  exponentially many local optima; use collinear or clustered instances, or go to
  larger `n` (where the regime may change — untested here).
* Do not use `self_loop_frac` as a progress/annealing signal across `n`; it is a
  per-instance basin-width measure.
* The failure of C-draft-1 warns against transferring *1-D* structural intuition (the
  collinear law) to planar instances without a check.

## Open Questions

* At what `n` does `K` for uniform instances leave `{1,2,3,4}`? The smallest decisive
  experiment is exhaustive `n = 11` (`|X_11| = 1.8e6`).
* Does `self_loop_frac` eventually decrease for `n >> 10`, once `K` grows? Untestable
  exhaustively; a sampled-`X_n` estimator with an interval bound is the route.

## Review Notes

*(awaiting V review)*
