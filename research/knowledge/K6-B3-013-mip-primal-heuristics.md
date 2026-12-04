# K6-B3-013 — MIP heuristics: feasibility pump, RINS, local branching, solution polishing

- **Domain:** operations research (primal heuristics inside MIP solvers)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** screened-out
- **Maturity:** production
- **Modules:** RESTORE, LOCAL
- **Scores:** gain=1 match=2 scope=2 overhead=3 difficulty=3 maturity=5 novelty=2 cheap=2 → priority=6
  (1+2+5+2+2−3−3 = 6)
- **Sources:** no MIP-solver documentation was successfully fetched for this profile
  (Gurobi's cutting-planes page redirected to the reference-manual index; SCIP doc pages
  404). The mechanism is therefore [LIT-UNVERIFIED] and the record relies on the
  programme's own measurements for its verdict. A Gurobi page was fetched but carried no
  usable content (`https://www.gurobi.com/documentation/current/refman/heuristics_dividing_cuts.html`,
  redirected), so nothing is cited from it.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

MIP solvers complement branch-and-bound with primal heuristics: feasibility pump alternates
rounding with LP re-optimisation; RINS fixes variables on which the incumbent and the LP
relaxation agree; local branching restricts a neighbourhood by a Hamming-radius constraint;
solution polishing is local search in an LP neighbourhood [LIT-UNVERIFIED].

## 2. Core mechanism and data structure

RINS: given incumbent x* (integer) and LP point x̂, fix all variables with x̂_j = x*_j
(within tolerance) and re-solve; iterate. Local branching: add `Σ_{j: x*_j=1} (1 − x_j) +
Σ_{x*_j=0} x_j ≤ k` and re-solve. Data: incumbent vector, LP vector, a small branching
radius k.

## 3. Why it wins

The LP point and the incumbent agree on most variables; solving only the disagreement
region with a global LP is cheap and often improves. The LP is essential: it is the source
of the *disagreement* and of the bound.

## 4. Complexity

One LP per iteration over the fixed set; radius k controls the subproblem.

## 5. Implementations

SCIP (Apache 2.0, licence fetched), Gurobi (commercial; page not retrieved). No licence
claim beyond the SCIP LICENSE file read.

## 6. Preconditions and known limitations — why screened out

The TSP analogue is "fix the edges where the relaxation and the incumbent agree". Without
an LP, the only available "relaxation point" is the 1-tree at π; §3.1 of the domain report
measured that this point fixes **nothing** beyond n/2 root-slot edges and that the
disagreement set is the whole tour. RINS with an empty disagreement set is either the
original tour or a random restart. Additionally, the destroy-and-repair loop around a
mature tour is *this programme's closed line* (`research/notes/r2-block-lns.md`, 0 ppm), and
"restart from incumbent with a radius" is LKH's own kick.

## 7. TSP sub-problem match

`RESTORE`/`LOCAL`. Nothing new to compute.

## 8. Transfer

`analogy-only`.

## 9. Target families

n/a.

## 10. Integration

None.

## 11. Expected gain

[HYP] < 0.1 % (falsified on sight by the measured emptiness of the fixing).

## 12. Expected cost

n/a.

## 13. Minimal falsifiable experiment

None: the precondition (a disagreement set between a relaxation point and the incumbent)
fails by measurement in K6-B3-015. Re-open only with an LP-based relaxation.

## 14. Prior TSP attempts

`research/notes/r2-block-lns.md`; `E5-A7-002` (zero-gain exits worse than kicks);
`research/notes/r1-anytime-scheduling.md` (stall restarts negative).

## 15. Risks and kill criteria

Screened out; re-open only with an LP.
