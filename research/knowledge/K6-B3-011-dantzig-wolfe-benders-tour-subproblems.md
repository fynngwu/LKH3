# K6-B3-011 — Dantzig–Wolfe / Benders with tours-on-subsets as subproblems

- **Domain:** operations research (decomposition)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research
- **Modules:** DECOMP
- **Scores:** gain=2 match=3 scope=2 overhead=4 difficulty=3 maturity=3 novelty=4 cheap=1 → priority=8
  (2+3+3+1+4−4−3 = 8)
- **Sources:** none fetched for the decomposition theory ([LIT-UNVERIFIED]). The only
  supporting artefact is the repository's own `tsp/mathtools/coarsen.py` (exact `CONTIG`
  block solver; Round-5 code, not a fetched URL). No licence question (in-repo).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Dantzig–Wolfe rewrites a problem over a partition as a master over per-block configurations
with a convex-combination constraint; Benders projects the block variables out into cuts on
the master variables. For the TSP the natural partition is a set of blocks with ports; the
master chooses port pairings and interface costs (the D5-A8-002 min-plus Schur object in
this programme), and the subproblem is "best tour of a block through given ports".

## 2. Core mechanism and data structure

Master variables: port pairing on each block boundary (a matching of the 2·|ports| half-edges
per boundary), with a cost `λ` per pairing. Subproblem per block: cost of the cheapest tour
of the block under the chosen entrance/exit, given by `solve_ports` / `locked_min_ports`
(exact, T5-A2-001, L5-A2-001). Benders cuts: if the composed pairing is not a single cycle,
add a no-good cut over the matching.

Data: interface matrices `I_b[p, q]` and the composed matching. The programme has proved
the min-plus merge is exact for the transmission operator but **not** the interface matrix
(D5-A8-002, T5-A8-001), and that the multi-port state is not closed on pairings alone
(T5-A2-002: 2/10/76/764 states at 2/4/6/8 ports).

## 3. Why it wins (in its field)

The master is small (a matching per boundary) and the subproblems are exactly solvable
for small blocks; the composition is a single cycle with high probability when the
partition respects geometry.

## 4. Complexity

Exact block tour over k ports × block size b: `O(b² 2^b * k)` DP (T5-A2-001); master
matching enumeration per boundary exponential in port count. At n = 10k with 1000 blocks of
10, the master must compose 1000 local matchings — no closed form.

## 5. Implementations

In-repo `tsp/mathtools/coarsen.py` (exact block solvers, validated 1200/1200). No external
Dantzig–Wolfe/Benders library fetched this block.

## 6. Preconditions and known limitations

- Exact composition requires the multi-port T-hull state (`T5-A2-002`), not just pairings.
- The decomposition is only useful if the optimal tour is *local* to blocks — measured
  false for mature tours: `research/notes/r2-block-lns.md` 0 ppm; `E5-A5-001` 0/17 coarse
  reorderings improve.
- Therefore the master would optimise within a restricted space whose optimum is not the
  true one, and no bound is produced to tell us how far.

## 7. TSP sub-module match

`DECOMP`. What it would compute: a certified lower bound only if the master is exact over
all matchings and the subproblems are exact — theoretically possible, computationally the
composition blows up (§4).

## 8. Transfer

`analogy-only`. The only transferable piece — exact block solvers — already exists in the
repo and feeds a closed line.

## 9. Target families

Clustered, with large inter-cluster gaps, where a block tour genuinely enters and leaves a
block once.

## 10. Integration

`coarsen.py`.

## 11. Expected gain

[HYP] Below 0.1 % on mature tours; falsified if the block-level Benders master reaches
the incumbent cost with < 10 % of the tour's edges changing (r2-block-lns says it will not).

## 12. Expected cost

Master grows with boundaries; interface tables O(k²·b) memory.

## 13. Minimal falsifiable experiment

On one clustered dev instance (c1k), take a k = 8 partition, solve the CONTIG block problem
exactly, and compare: if the exact block-contiguous optimum is < 1 % above the LKH
incumbent, continue; else stop. ≈ 20 min, uses `coarsen.py`.

## 14. Prior TSP attempts

`E5-A8-002` (progress-split has no tour analogue), `E5-A8-003` (coarsening is containment
in FIX), `E5-A3-001`, `E5-A5-001`, `research/notes/r2-block-lns.md`. Round 5 already shows
the decomposition's optimum is far from OPT, and no dual is carried.

## 15. Risks and kill criteria

1. Pairing state blow-up at ≥ 6 ports. 2. Block optimum far from OPT (measured).
3. No useful bound (master is a restriction, not a relaxation).
Kill: CONTIG-optimum ≥ 1 % above incumbent on 2 of 3 instances, or port-state growth
beyond ~10⁴ per boundary.
