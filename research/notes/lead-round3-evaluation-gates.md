# Lead notebook — gates for the first comparative test of joint exchange

Date: 2026-12-02. **No comparative solver benchmark was run for Round 3.**
The mathematical fixtures and source checks are not equal-budget performance
claims. This note records what must be true before the first such claim.

## What is already in the competition

- In the repository's baseline, [BestKOptMove](../../vendor/lkh3-official/SRC/BestKOptMove.c#L83-L153)
  follows candidate edges, gates gain, checks feasibility and can invoke
  patching. It also has a [backtracking/continuation path](../../vendor/lkh3-official/SRC/BestKOptMove.c#L155-L209).
  [PatchCycles](../../vendor/lkh3-official/SRC/PatchCycles.c#L4-L18) explicitly
  interleaves alternating cycles to turn a temporarily disconnected exchange
  into a tour, with [bounds on cycles, move size and patch attempts](../../vendor/lkh3-official/SRC/PatchCycles.c#L40-L69).
  “Use multiple components” alone is not a new operator.
- [IPT](../../vendor/lkh3-official/SRC/MergeWithTourIPT.c#L4-L28) operates on
  two-tour unions through compatible two-edge interfaces; [GPX2](../../vendor/lkh3-official/SRC/MergeWithTourGPX2.c#L4-L16)
  recombines parent partitions. Searching a parent union is not itself new.
  Distinguish an exact search of a declared conditional neighbourhood, the
  effect of extending its support, and the value of the joint bound *within*
  that search. Do not quote a global certificate from a candidate-restricted
  graph without a derivation that covers omitted edges.
- [Concorde's project page](https://www.math.uwaterloo.ca/tsp/concorde.html)
  identifies it as an exact symmetric TSP solver supporting an LP backend.
  This fact is not evidence about any particular forcing implementation; use
  the M-E primary-source note to compare specific fixing/branching rules.
- The directory named “official” is a [c4v4-derived tree](../../vendor/lkh3-official/README.md#L1-L28)
  whose [Makefile disables the listed extensions](../../vendor/lkh3-official/SRC/Makefile#L1-L14).
  Label it “repository LKH-3.0.6-derived reference configuration”, not a
  verified byte-identical upstream binary. Future cells need the code revision,
  compile flags, binary digest, and complete parameters. An unmodified upstream
  comparison is a separate control with its own digest.

## Three gates (in order)

1. **Coverage and correctness, offline.** For small research cases, enumerate
   legal completions and compare identical search with and without each rule.
   Assert no branch with a better completion is pruned. In separate flags, test
   a joint forced bound, safe geometric incompatibilities (correct metric),
   and probabilistic ordering (heuristic only). Record best achievable cost in
   the declared support, completion count, pruning reasons, visited nodes,
   time per decision, and selected incumbent. Preserve an out-of-union case and
   a case where a transient edge must be allowed. Reference optima and tours
   may be read by this offline verifier only.
2. **Operational dev ablation.** Same solver-generated parents and exact same
   candidate support per `(instance, seed)`. Compare (i) patched/stock LKH,
   (ii) same joint operator with the certificate disabled, (iii) singleton
   bounds only, (iv) joint bounds, and separately random/equal-count vs
   learned ordering. If support is augmented, include the round-trip candidate
   injection and budget-matched random support controls. Choose the branch and
   parent caps once on `dev`; confirm on `val`. Pre-register the smallest
   useful improvement and worst allowed runtime/coverage regressions before
   freezing `test`. Keep cases where parent union offers no gain.
3. **Unseen baseline comparison.** [Frozen split and budgets](../../tsp/PROGRAM.md#benchmark)
   and the [evaluation protocol](../algorithm_eval_protocol.md) govern controls,
   wall and CPU reporting, paired seeds, DNF and independent feasibility.
   Every tested solver gets the instance, seed and permitted solver-derived
   feasible incumbent, not the reference or a “stop at optimum” target.
   Timestamp buffered output and distinguish `cost_at_budget` from the final
   verified tour. Optimal-hit rates are computed after the run, only against
   certified reference values. Run serially/interleaved on one idle pinned
   CPU, not alongside the mathematics agents.

**Two measurement gates still open.** The harness's [EAX fallback](../../tsp/harness.py#L666-L673)
accepts a final result up to `budget + grace` if no timed cost was seen; this
is not evidence of `cost_at_budget`. A future benchmark must repair and audit
that path (and address unavailable CPU time) before use. M-F's trial-tape
recovery is not the harness's anytime test: the latter needs its own fixtures
for source-specific print syntax, missing timestamps, elapsed-vs-wall axes and
preprocessing overruns. This note does not invalidate unrelated parsers solely
on suspicion and does not change old measurements in place.

## Scope of vehicle-routing transfer

A TSP degree-two precondition does not hold at a shared multi-route depot.
For symmetric CVRP cost, a candidate relaxation is to split a fixed fleet's
returns into labeled zero-distance depot copies and concatenate routes into a
cycle, allowing empty routes only if the model does. Prove a cost-preserving
map for all feasible plans and a label-invariant meaning of forced features
before transferring any pruning guarantee. Capacity then needs separate
feasibility/cut checks. For VRPTW the route orientation, service, wait and time
windows are additional state; the same undirected rooted tree proof cannot be
substituted for resource-feasible completion. No transfer result was tested.
