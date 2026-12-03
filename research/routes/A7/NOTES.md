# A7 NOTES — working derivations and hand computations

Owner `a7`, Round 5, 2026-12-03.  These are the intermediate steps; the results
are in `REPORT.md` and the records listed there.

## 0. What the BRIEF asked, restated as computations

1. zero-gain graph over near-equal-cost tours at n = 5..9, **without assuming**
   equal cost ⇒ connectivity, components reported separately for {2-opt},
   {2-opt,3-opt}, {2-opt,Or-opt};
2. exact minimax barrier heights between optima over declared move families,
   plus an achieving path;
3. controlled migration experiment, ≥200 seeds/cell, five exit operators at
   matched move count, measuring P(same) / P(new) / P(better) / final-cost
   distribution, per family, never pooled.

## 1. Smallest case by hand, before any code: the `symmetric n=6 seed 0` optimum

Instance matrix (rows 0..5), exact integers:

```
[[    0 20004 10002 10004 20006    37]
 [20004     0 10002 10000    37 20002]
 [10002 10002     0     2 10004 10000]
 [10004 10000     2     0 10002 10002]
 [20006    37 10004 10002     0 20004]
 [   37 20002 10000 10002 20004     0]]
```

Two tight pairs `{2,3}` (distance 2) and `{0,5}` (distance 37) plus two tight
pairs at distance 37: the point set is three coincident clusters, closed under
the integer reflection `x → S − x` with `S` even.

`all_local_optima` finds **8** tours, all of cost **40082**:

```
[0,1,4,3,2,5] [0,2,1,4,3,5] [0,2,3,1,4,5] [0,2,3,4,1,5]
[0,2,4,1,3,5] [0,3,1,4,2,5] [0,3,4,1,2,5] [0,4,1,3,2,5]
```

Hand check of the plateau at the starting optimum `a = [0,1,4,3,2,5]`, 2-opt gain
`g(i,j) = D[T_i][T_j] + D[T_{i+1}][T_{j+1}] − D[T_i][T_{i+1}] − D[T_j][T_{j+1}]`:

| (i,j) | result | gain |
|---|---|---|
| (0,2) | `[0,4,1,3,2,5]` | **0** |
| (0,3) | `[0,3,4,1,2,5]` | **0** |
| (0,4) | `[0,2,3,4,1,5]` | **0** |
| (3,5) | `[0,1,4,3,5,2]` | 19965 |
| (1,3) | `[0,1,3,4,2,5]` | 19965 |
| (1,4) | `[0,1,2,3,4,5]` | 19969 |

Conclusion drawn by hand: the optimum level is a genuine zero-gain plateau (3
zero-gain 2-opt edges at `a`), the plateau is connected, and a *whole* level of
8 distinct tours shares the cost.  This is what made the family usable for the
experiment; contrast with the uniform family, where all_local_optima returns one
tour.

## 2. The 2-cycle that forced the descent design

**Correction to an earlier draft of this note.** The 2-cycle at the
`symmetric n=6 seed 0` optimum is *not* at gain 0: `(2,4)` has gain **4**, so
`a → [0,1,4,2,3,5]` costs +4.  The genuine oscillation mechanism in this code
is different and was measured directly: a best-improvement descent that accepts
`gain <= 0` re-selects an **identical self-loop** (`local.or_opt` returning the
input tour) and burns its whole budget in place — see §3.  Zero-gain 2-cycles do
occur on larger plateaus, which is why the simple-path rule is kept.

Two consequences, both implemented:

- every accept-zero descent keeps a `seen` set and forbids revisiting a tour
  (a **simple path** through the plateau) — `descent.best_move(..., forbid=...)`;
- the kickers likewise walk simple paths in the zero-gain graph.

## 3. The self-loop trap (`local.or_opt`)

`local.or_opt(T, 2, 1, 0, False)` on `[0,2,5,1,4,6,7,3]` returns exactly `T`,
with gain 0.  In this geometry **21 of 22** gain-0 Or-opt descriptors at
`symmetric n=9 seed 0` are such self-loops.  A "random zero-gain move" that
samples uniformly from the raw move list is therefore a no-op ~95% of the time,
and a best-improvement descent picks the identical self-loop forever and never
moves.

Fix: filter every move by `frozenset(tourio.edges(T')) != frozenset(tourio.edges(T))`
in `descent.best_move` and in `kicks._all_moves`.  This changed the measured
`zero_gain` operator from "SOD 0 for every γ" (do nothing) to "SOD 2–3" (a real
move).  It is the single most important instrument fix of the block.

## 4. Two barrier-sweep defects, and how they were caught

The threshold sweep "activate cost level `L`, union, test connectivity of `a` and
`b`" had two bugs that produced `β = None` (disconnected) on a pair that is in
fact connected at β = 0:

- **Activation order.** Activating tour-by-tour and unioning immediately misses
  edges between two tours that are *both* new at level `L`.  Fix: activate the
  whole level first, then union.
- **Endpoint on the lower level.** The sweep starts at `L₀ = max(c(a), c(b))`, so
  the cheaper endpoint is never in the active set and its edges are never
  scanned.  Fix: explicitly activate both endpoints at the first level at which
  they are eligible.

Both were caught by the **independent** DFS-over-simple-paths check
(`selftest.py` check [4]) disagreeing with the union-find, never by internal
consistency.  This is exactly the charter rule "a test derived from the same
belief as the code passes reliably".

Note the counterintuitive case: `symmetric n=6 seed 5` has a **single** optimum
(the zero-gain graph over `{c ≤ c*}` is one isolated vertex) yet `β = 0` to the
next-cheapest local optimum — because the level set `{c ≤ c(b)}` contains a
zero-gain 2-opt edge from the optimum that leaves it to a *worse* tour.  "The
optimum set is disconnected" and "the barrier is positive" are different
questions; the BRIEF's instruction concerns the first.

## 5. Why `P(better)` is empty

Three checks on 36 instances: `all_local_optima` distinct costs = 1;
`enumerate.descent_targets` returns one cost key per instance; and every
migration row has `start_is_opt == True`.  So the landscape has **one** local
optimum cost level, and a non-increasing descent can never terminate above it.

For a successor: the far-group construction (a clump of points pushed far from
the rest, with a backbone-free group) was measured during the family survey to
give `loc > opt` — e.g. `loc 2 … loc 32` local optima with only 1..6 of them
optimal.  That is the family in which the "better optimum" channel is non-empty.

## 6. Instance-family survey (why the shipped families are the shipped families)

Measured with `all_local_optima` at n = 7,8,9, 6 seeds each (optima/local optima):

| design | result |
|---|---|
| uniform points | 1/1 on 18/18 |
| Gaussian clumps | 1/1 on 17/18 |
| tight clumps on a line of centres | 2/2 on 4/18 |
| ring / annulus | 1/1 on 18/18 |
| exact circle (Kalmanson) | 1/1 — one tour is optimal for all n |
| rectangle, flat strip, grid | 1/1 on 18/18 |
| reflection-symmetric layout | 1/1 on 15/18; the reflection mapped the optimum to a 2-opt *neighbour* |
| **coincident points (duplicate clusters)** | **1..44 optima**, all local optima; 1/24 seeds gave 1 |
| **remoteness-tilted clumps** | 1..6 distinct local minima |
| far/floating extra group | 1..32 local optima, 1..6 optimal |

→ shipped: `symmetric` = coincident clusters closed under an exact integer
reflection (guarantees ≥2 optima); `clustered` = remoteness-tilted grid;
`generic` = uniform (the control).

A survey probe that must not be repeated: random symmetric *integer matrices*
produce multiple local-optimum cost levels at n = 7,9,10, but they are non-metric
and outside the BRIEF's declared families.

## 7. Numbers that must not be re-derived from memory

Anything in this file is reproducible with the commands in `REPORT.md` §7; the
raw JSON rows (not committed) can be regenerated at will.  Do not quote a number
from this notebook without re-running its command.
