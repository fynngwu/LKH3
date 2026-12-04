# K6-B3-008 — Lagrangian decomposition with fixing ratios (constraint-side multipliers through a partition)

- **Domain:** operations research (Lagrangian decomposition)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** DECOMP, SUBSOLVE
- **Scores:** gain=2 match=3 scope=3 overhead=4 difficulty=3 maturity=4 novelty=3 cheap=2 → priority=7
  (2+3+4+2+3−4−3 = 7)
- **Sources:** none fetched. The mechanism is reconstructed from the programme's own
  measurements (K6-B3-015 probe, `[MEASURED]`) and from standard theory
  [LIT-UNVERIFIED]. No fetched URL supports any claim in this record; the implementation
  note is the local probe only. Licence: n/a (no implementation fetched).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Lagrangian decomposition splits a hard problem into easy blocks by dualising the coupling
constraints (here: the blocks' boundary degree/connectivity constraints) with a price per
coupling. It gives a bound at least as strong as dualising the same constraints globally,
and it localises the multipliers so a block can be solved without knowing the rest
[LIT-UNVERIFIED: Guignard–Kim 1987; Fisher 1981]. The programme's Round 5 built exact block
solvers (`tsp/mathtools/coarsen.py`: `FIX`, `CONTIG`) — exactly the "easy block subproblems"
this decomposition needs.

## 2. Core mechanism and data structure

Partition V into blocks `B_b`, each with an interface set of ports. Dual multiplier λ per
coupled incidence (port, direction). The block subproblem is "shortest tour of the block
through its ports with direction", solved exactly by `locked_min_ports` / `solve_ports`.
Master: subgradient on λ, bound `Σ_b sub_b(λ) − correction`. Data: for each block the
interface matrix (port × port cost table) — the same object `T5-A2-001` builds.

## 3. Why it wins

The coupling between blocks is replaced by a price; when the price is right the blocks'
optimal choices are jointly optimal. The information moved is only the port-direction
λ's, O(k) per boundary, not the whole tour.

## 4. Complexity

Each block subproblem is exponential in block size (fine for ~10–15 vertices); master is
O(iterations × Σ block states). `[HYP]` at n = 1k with block size 12, the tables are the
memory issue, not the time.

## 5. Implementations

`tsp/mathtools/coarsen.py` (this repository, exact block solvers, validated 1200/1200
adversarially). No external decomposition library fetched.

## 6. Preconditions and known limitations

- **The bound is only useful if it is tight**, and the programme has measured that the
  compression loss of the `FIX`/`CONTIG` restricted spaces is large and *not* explainable
  by local interaction (`C5-A5-001`, `E5-A5-003`): the residual is fine-scale. A
  decomposition bound built on block interfaces inherits exactly that loss: the optimal
  tour may cross a boundary many times, and the "tour per block" restriction then forbids
  it.
- The programme's partition search (`E5-AUX-001`) showed partition dominates loss, and no
  local estimator predicts it (`X5-A3-002`) — so the λ master cannot be guided by a cheap
  loss signal.

## 7. TSP sub-problem match

`DECOMP` (the partition), `SUBSOLVE` (exact block tour). What it would compute: a valid
lower bound for the full graph = a fixing certificate source (K6-B3-004), if tight enough.
On the measured evidence the tightness is not there: `[MEASURED]` §3.1 of the domain report
shows the bound used for fixing must be within a few % of OPT; block decompositions of
Euclidean tours have compression error that the programme measured as tens of units on
n = 9 (`E5-A3-001`), i.e. a large relative loss.

## 8. Transfer

`analogy-only` unless a decomposition yields the *optimal* tour — which is the same object
Round 5 rejected. The mechanism (price the boundary, solve blocks exactly) is sound but the
measured precondition (tight bound) fails.

## 9. Target families

Clustered instances where inter-cluster travel is separable are the natural target; the
programme's measurements were on small clustered instances and the loss was large.

## 10. Integration

`coarsen.py` is the only interface; the λ master would be new code in `tsp/routes/r6_b3/`.

## 11. Expected gain

[HYP] ≤ 0.1 % tour cost on mature LKH tours (the bound would be used for fixing, and
fixing at a 10 % gap is vacuous as measured); falsified by any instance where the
per-block-tour restriction reaches OPT at n ≥ 100 with k ≥ 4 blocks. Round 5 suggests it
will not.

## 12. Expected cost

Block tables: Σ_b (ports² × 2) entries; at n = 1k and 100 blocks of 10 with 4 ports,
trivial; the master is cheap. The cost is in getting the partition right, which is B2's
problem.

## 13. Minimal falsifiable experiment

On the 3 dev instances: build a k = 4 partition (k-means on coordinates), compute the
`CONTIG`/`FIX` optimum via `coarsen.py`, and compare with OPT. If the restricted optimum
is > 1 % above OPT on 2 of 3, the decomposition's bound is vacuous for fixing and the line
closes. Cost ≈ 20 min, exact.

## 14. Prior TSP attempts

`E5-A3-001` (S1/S2 loss gap), `E5-A8-003` (multilevel coarsening is containment in the `FIX`
objective), `E5-AUX-001` (partition dominates loss), `research/notes/r2-block-lns.md`
(exact window re-opt 0 ppm). This record's novelty claim is nil: it is a re-statement of the
closed line with a promised λ, and the promised λ does not repair the loss.

## 15. Risks and kill criteria

1. Loss too big (measured repeatedly). 2. Multiplier master diverges on discrete blocks
   without a primal bound. 3. Cost of per-block exact solves at n = 10k.
Kill: `CONTIG` optimum > 1 % above the incumbent on 2 of 3 dev instances.
