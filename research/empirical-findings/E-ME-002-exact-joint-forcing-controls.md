# E-ME-002 — Exact controls for joint rooted 1-tree forcing, n=3–7

- **Type:** Empirical Finding
- **Route:** M-E
- **Owner:** dual-lab
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical
- **Provenance:** [ORIGINAL] this bounded deterministic control, not a novelty claim about the mathematics.
- **Review:** unreviewed
- **Dependencies:** [D-ME-002](../definitions/D-ME-002-joint-rooted-forcing.md), [T-ME-003](../theorems/T-ME-003-fixed-price-joint-supermodularity.md), [L-ME-002](../lemmas/L-ME-002-rollback-forced-one-tree.md).

## Statement

Across 20 deterministic cases, exhaustive rooted bases, rank layers, and the
rollback updater agreed on all 165,644 queried sets, of which 47,672 are
admissible. No negative mixed difference occurred in 328,896 finite local
checks; 39,049 are positive. Joint forcing beats the exact same-price
singleton sum on 26,758 admissible sets. With a predetermined tour upper
bound, 4,793 finite sets satisfy `singleton sum ≤ U < joint`; 1,183 of these
can occur in some tour. No bound exceeds the true forced-tour cost on the
26,644 tour-extendable sets (including 1,857 sets extendable to an optimum).

## Assumptions

Fixed root `seed mod n`; `n=3,4,5,6,7` with Python seeds `0,1,2,3` each. Even
seeds: distinct points in `{0,…,4}²`, exact L1 distances, zero prices. Odd
seeds: independent integer symmetric edge costs in `[1,12]`, prices in
`[−12,4]`; no triangle assumption. Transformed costs are negative on 61
edges in 10 cases. Ties are kept (9 cases have multiple optimal tours).
All edge sets are tested for `n≤6`; at `n=7` all sets of size at most 4.
Counts describe a deliberately small test corpus, not population estimates.

## Motivation

Validate update, rank formula, and pruning semantics against independent
feasible objects, and isolate joint interactions from even the stronger
singleton-*sum* control. Do not test solver quality or tune prices here.

## Derivation

Enumerate every `(n−2)`-edge interior subset and independently test graph
connectivity; attach each two-edge root combination. Minimize the exact
integer cost of every queried forced subset over those 83,184 bases. Use a
separate threshold calculation by connected-component counts (no greedy or
updater) and check two insertion orders plus LIFO restoration. The checker
inspects the selected basis, not only the reported value. There are
1,565,544 pushes including 235,944 rejected infeasible prefixes; all rejected
pushes leave state unchanged. Independently enumerate 1,744 undirected tours
with one orientation per reversal class, price in original costs, and use
all ties in the forced-optimum checks. `U` is the length of `0,1,…,n−1,0`;
no exact tour or reference value is passed to the bound instrument. Each
finite local inequality is `L(F)+L(F−{e,f})−L(F−e)−L(F−f)≥0`.

## Evidence

[Checker](../../tsp/routes/r6_dual/check_joint_one_tree.py), [updater](../../tsp/routes/r6_dual/joint_one_tree.py),
[compact JSON](../routes/ME/artifacts/joint_one_tree.json). Run from the
repository root, single process on CPU 14, Python standard library only:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 14 python3 -B tsp/routes/r6_dual/check_joint_one_tree.py
```

The JSON also records four explicit small controls:
[X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md)
(joint/sparse/transient) and
[X-ME-003](../counterexamples/X-ME-003-dense-lkh-not-best-root.md) (dense leaf
rule vs max all roots). It contains counts only, no tour or raw solver dump.

## Counterexamples

None to fixed-price supermodularity, exact update, or the full-graph bound in
this finite control. The positive mixed differences disprove submodularity;
[X-ME-002](../counterexamples/X-ME-002-joint-forcing-boundary-witnesses.md)
provides a hand-checkable positive one.

## Status

Numerically supported within the stated enumeration, 2026-12-02. Not a
solver benchmark or a formal audit.

## Dependencies

Exhaustive graph/tour enumeration uses no shared toolkit or solver, no
reference TSPLIB data, and no optimized-price hypothesis.

## Implications

A joint effect exists at fixed price even under the additive control. Counts
say nothing about benefit in LKH or exact solver throughput.

## Open Questions

Independent rerun of the JSON and witness arithmetic. Then test cached
updates vs independent quotient MST on bounded *committed* branch stacks;
compare query work under identical inputs, not tour quality.

## Review Notes

Pending V (oracles, exhaustiveness, rerun, no input leakage).
