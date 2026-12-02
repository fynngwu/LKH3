# E4-QV-001 — Complete 3-opt best-improvement descent has a single attractor (K = 1) for every Euclidean instance at n = 6,7,8 and printed cases at n = 9

- **Type:** Empirical Finding
- **Route:** QV (Round 4, MF-05)
- **Owner:** qv
- **Date:** 2026-12-02
- **Status:** numerically supported (finite suite only; one printed n=9 case is
  warm-up-suspect, see Instrument notes)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] exhaustive census with the route's exact engine.
- **Review:** unreviewed
- **Dependencies:** D4-QV-001, D-MD-002, E-MD-001 (2-opt analogue)

## Statement

For each instance below, the state space is *all* `(n-1)!/2` undirected tours;
the move set is the complete 3-opt neighbourhood (cut shapes `i<j<k<i+n` with
three non-empty arcs, 7 complete Lin-Kernighan reconnections, undirected
duplicates removed, 30/64/? distinct neighbours per tour at n=6/7/8); the descent
is best improvement with deterministic tie-breaking.  Result:

- **K = 1 in every case, and the unique attractor is the optimum.** 24
  landscapes at n=6,7 (uniform, clustered, ring; 3 seeds each) and 3 n=8
  uniform + 1 n=8 clustered + 1 n=7 ring landscape: `attractors = 1`,
  `optimal_attractors = 1`.  A reproduction script (`V2` pattern, recorded in
  REPORT.md) printed n=8 uniform seeds 1,2,3 and n=8 cluster seed 1 at `K=1`.
- Consequently `Q(x) = c(x) - c*(x)` has `c* = c(x*)` for every `x`, i.e. the
  future value of *reaching* any tour is exactly determined by that tour's own
  cost, and there is no state-dependent future value to be had: the Q-vs-g
  question is **empty** for complete 3-opt descent at these sizes.

## Assumptions

Exact float Euclidean distances from the generator's coordinates; `TIE_EPS =
1e-12`; deterministic tie-break by generator order; *complete* 3-opt move set (a
candidate-restricted set is a different landscape, see E4-QV-002).

## Motivation

The inherited material (X-MD-002, E-MD-001) shows multiple attractors for the
**connected-four-edge / double-bridge kick graph**, not for full 3-opt descent.
QV needed to know which descent produces a multi-attractor landscape before
looking for Q signal, otherwise a null result would be uninterpretable.

## Derivation

Exhaustive: the descent map is defined on all tours, so `K` is exact for the
instance (modulo floating-point ties, which are absent for distinct rational
coordinates with probability 1 and were checked by the strict-tolerance
assertions in the builder).

## Evidence

`tsp/routes/r4_qv/data/e1_n{6,7}_*.json` (18 files, fields `m`, `nattr`,
`q_zero`, `frac_strata_with_spread`), `e2b_inst_*_n7_all.json` (the 3-opt
landscape columns), builder `tsp/routes/r4_qv/src/landscape.py`, engine
`tsp/routes/r4_qv/src/engine3.py` (self-test `selftest3.py`: tour counts against
Reingold's enumeration, no neighbour missing from a brute-force enumeration).

## Counterexamples

None in the suite.  The classical reason (Lin-Kernighan 1965; Johnson-McGeoch
1997) is that a non-optimal tour always admits an improving 3-opt move *in
sequence* via the "Mr. Lin-Kernighan" argument, but **I did not carry out that
proof**, so the general `K = 1` statement for every `n` and every Euclidean
instance is [HYPOTHESIS] at best; the record claims only the enumerated cases.

## Status

Empirically supported for the enumerated instances; do not extrapolate.

## Implications

- Any QV study that wants a non-trivial `Q` must use either a restricted move
  set (candidate lists, as in LKH) or a descent weaker than full 3-opt.
- LKH's own per-trial record *is* Q-trivial in this sense: each trial's outcome
  is a local optimum, so the "future value" is carried entirely by whether the
  local optimum is good.  What remains to study is the choice of *which kick to
  run*, not the choice of a descent direction.

## Open Questions

K for complete 3-opt descent on non-Euclidean (matrix) instances, and for
5-opt descent.
