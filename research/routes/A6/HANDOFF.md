# A6 HANDOFF — next block

Round 5, block 1 -> block 2.  Written 2026-12-03 by A6.

## State

All four brief tasks are done and recorded; all six code modules have passing
selftests.  Records: E5-A6-001, E5-A6-002, T5-A6-001, X5-A6-001, ALG5-A6-001.
Code: `tsp/routes/r5_a6/{k8_fixture,contract,witness,altgraph,psearch,census}.py`.

Reproduce everything:

```
.venv/bin/python tsp/routes/r5_a6/k8_fixture.py    # 21 checks
.venv/bin/python tsp/routes/r5_a6/contract.py      # 7 checks  (~18 s)
.venv/bin/python tsp/routes/r5_a6/witness.py       # 6 checks
.venv/bin/python tsp/routes/r5_a6/altgraph.py      # 16 checks
.venv/bin/python tsp/routes/r5_a6/psearch.py       # 16 checks
.venv/bin/python tsp/routes/r5_a6/census.py        # 6 checks + writes data/census*.json
```

## Headline negatives (do not redo)

1. Contraction of two tours' common part is **not** a complete exchange
   algorithm: at `n = 4` a strict metric has `opt = 8` while every tour
   containing the common part costs >= 10 (X5-A6-001).
2. The alternating-cycle dependency graph at `n = 8..12` (exact optima,
   NN incumbent) is a **single cycle in 76 %** of pairs, treewidth <= 1, zero
   cut vertices: no decomposition leverage (E5-A6-002).
3. "Removed edges form two disjoint paths" is not the one-trail test; it
   under-counts from `n = 5` (E5-A6-001 evidence).

## Next computations, in priority order

1. **[highest value] `k` = number of common segments on real LKH-vs-optimum
   pairs, n = 14..16.**  Take TSPLIB-style Euclidean instances at n = 14..16
   with known optima (records may use reference optima as an *instrument*,
   `research/algorithm_eval_protocol.md`); run LKH-3.0.6 for a few seconds,
   take its tour as `T` and the optimum as `S`; count the maximal common paths
   (`contract.Contracted(C, T, S).k`).  The ports DP is exact to n = 16 in
   ~2.2 s, so `Omega(T ∩ S)` is directly solvable.
   *Decision it makes:* if `k` is near `n` (little agreement) the contraction
   is useless; if `k` is small (large agreement) the agreement sub-problem is
   cheap and the interesting question is whether `opt ∈ Omega(F)` — already
   answered negatively in general, but the *frequency* on real pairs is
   unknown and decides whether the sub-problem is worth solving at all.
2. **General-`w` assembly DP.**  Implement the join-tree DP of ALG5-A6-001 C
   and measure it where `w >= 2`.  The measured regime has `w <= 1`, so the
   DP is worthless at n <= 12; the *only* reason to build it is if step 1
   finds real pairs with `>= 3` interacting cycles.  Do step 1 first.
3. **Single-cycle dominance at scale.**  For n = 50..200, count alternating
   cycles of `LKH_tour △ OPT` (use the existing instrumented refdiff).  If the
   difference is also usually one cycle, multi-cycle assembly (EAX, LKH
   `PatchCycles`) has no headroom on that population and the round-5 Q4 answer
   is a clean negative.  This is the single cheapest high-value check left.

## Traps for the successor

* Gain sign: in the K8 fixture the two 4-circuits each have **gain +2** — the
  fixture is a *connectivity* counterexample.  Do not repeat my first draft's
  "−2".
* `coarsen.locked_min_ports` was fixed by the Lead at ~13:10 on 2026-12-03
  (forced sub-cycle was parsed as an open path).  Every number in A6's records
  is after the fix; do not mix in older numbers.
* A forced proper sub-cycle is a *rejection* (infeasible), while a disconnected
  intermediate exchange applied to `T` is *not*; keep these separate.
* Use a **weak** incumbent for census-type measurements; a 2-opt incumbent is
  optimal too often at n <= 11 and makes the census vacuous (30/36 in my
  first run).
* `cost(C, path)` closes cyclically — use `contract.path_cost` for open paths.

## Novelty statement

Nothing in A6 is claimed novel.  The ports DP is the same object as
`coarsen.locked_min_ports`; multi-cycle assembly is EAX's design and LKH's
`PatchCycles`; the contraction scope statement (X5-A6-001) is the only
genuinely A6-specific content and it is a *negative*.
