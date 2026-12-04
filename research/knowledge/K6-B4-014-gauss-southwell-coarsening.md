# K6-B4-014 — Gauss–Southwell compatible relaxation: density-based C/F splitting (the AMG coarsening rule itself)

- **Domain:** numerical mathematics — algebraic multigrid coarsening
- **Route:** B4
- **Owner:** b4-multiscale2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** research-frontier
- **Modules:** DECOMP, COARSE
- **Scores:** gain=2 match=3 scope=4 overhead=1 difficulty=2 maturity=2 novelty=3 cheap=4 → priority=13
  (arithmetic: 2+3+2+4+3 − 1 − 2 = 11; the sheet value is **11**.)
- **Sources:** fetched this session —
  - https://arxiv.org/abs/1703.10240 — supported: compatible relaxation as an estimate
    of coarse-grid quality and the statement that density-based/greedy C/F selection can
    be judged by it (the report of the *quality measure*).
  - https://arxiv.org/abs/2105.13280 — supported: the C/F split as an NP-hard
    constrained combinatorial problem and simulated annealing as a better-than-greedy
    coarsening policy.

## 1. Origin problem and history
Classical AMG's first step picks the coarse set `C`. Ruge–Stüben uses a strength-of-
connection graph and a greedy bucket sweep. **Gauss–Southwell / compatible-relaxation
coarsening** avoids strength heuristics entirely: assign each node a density, sift
nodes into `C` by density, and evaluate the result with compatible relaxation rather
than with strength. Its modern form is the *quality-measured* coarsening of 1703.10240.

## 2. Core mechanism and data structure
Per node: an accumulated relaxation error `x` (initially zero on `C`); a density
estimate (measures how strongly a node is coupled to neighbours). Loop: smooth `x` on
`F`, sift nodes with density above a threshold into `C`, reset `x` on them, re-smooth,
repeat until the reduction rate is satisfactory (compatible relaxation criterion).
Stored: `C`, `x` (one float per node), and a running rate estimate.

## 3. Why it wins
Selection is driven by the **measurable effect** (residual reduction of a special
vector), not by a proxy (connection strength). 1703.10240 makes the effect a sharp
lower bound; 2105.13280 confirms the optimum split is hard, so the honest goal is a good
measured split, not the best one.

## 4. Complexity
`O(nu · nnz)` per sifting round, a handful of rounds; `O(n)` memory.

## 5. Implementations
`PyAMG` (`classical.ruge_stuben` uses RS strength, not GS-compatible coarsening);
hypre's CLJP/PMIS; no GS-compatible implementation found in this session. Licences not read.

## 6. Preconditions and known limitations
Needs a relaxation whose effect matters. On a tour, the relaxation analogue is 2-opt —
and `E5-A5-001` says 2-opt already has no coarse residual to reduce at its optima. So
the mechanism's precondition is precisely what the programme measured as false.

## 7. TSP sub-problem match
`DECOMP`: choose the F/C split of vertices (F = "fine", still being improved; C =
"coarse", frozen) by *sifting on measured 2-opt success*: nodes that keep succeeding in
trials stay F, nodes that never succeed are frozen into C. That is a principled
version of LKH's fixed-edge/heuristic freeze — and it is a classification, not a
coarse move.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (the measured sifting loop).

## 9. Target instance families
Large n, where freezing is worth it: n ≥ 5k.

## 10. Integration with LKH or our stack
Preprocessing stage in front of LKH: freeze a fraction of edges as fixed after a
burn-in, based on the sifting loop over trial outcomes. Interface: tour + fixed-edge
list, exactly as LKH's candidate/fixed-edge files.

## 11. Expected gain and its source
`[HYP]` Source: fewer decisions per trial (frozen vertices leave the candidate
structure). Predicted 2–5 % trials/second at equal quality on n ≥ 5k; falsified if
quality drops > 0.02 % or speed-up < 1 %.

## 12. Expected cost
Burn-in trials plus one pass per round; `O(n)` memory.

## 13. Minimal falsifiable experiment
Instances: 2 dev n ≥ 5k. Control: no freezing. Metric: paired tour quality at equal wall
or equal trials. Threshold: ≥ 2 % fewer trials to target with quality within noise.

## 14. Prior TSP attempts
In-repo: A4's reduced-cost fixing is sound but vacuous at maturity (`L5-A4-001`,
`E5-A4-001`), and `PRIOR_COVERAGE.md` lists "intermediate-maturity reduced-cost fixing"
as OPEN. This record is a *different* freezing rule (measured 2-opt success, not reduced
cost) at intermediate maturity. Searched arXiv this session: no TSP coarsening by
compatible relaxation.

## 15. Risks and kill criteria
1. The mechanism's precondition is false by `E5-A5-001` — 2-opt success may be uniform
   over vertices at any maturity, making the density signal flat.
2. Freezing is LKH's existing territory.
Kill if the density map has no structure (entropy near its uniform maximum on two dev
instances).
