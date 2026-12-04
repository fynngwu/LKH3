# K6-B8-009 — Incremental solving: assumptions, unsat cores, cube-and-conquer (and their TSP translation is local search itself)

- **Domain:** constraint solving (incremental interfaces)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** DECOMP, BUDGET, GLOBAL
- **Scores:** gain=2 match=3 scope=3 overhead=3 difficulty=4 maturity=4 novelty=3 cheap=3 → priority=8
  (gain2+match3+maturity4+cheap3+novelty3 = 15; overhead 3 + difficulty 4 = 7; 15 − 7 = **8**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md (assumptions + repeated `solve` calls; MIT) and https://raw.githubusercontent.com/arminbiere/cadical/master/README.md (CDCL solver, `cadical [ dimacs [ proof ] ]`). No source for cube-and-conquer was retrieved — §1 stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] Incremental SAT keeps learned clauses across related queries; an
**assumption set** is a temporary set of literals added for one query, and the returned
**unsat core** is an *irreducible subset of the assumptions* that is already
unsatisfiable. **Cube-and-conquer** splits the space by a cube (a partial assignment)
and solves each leaf, with an option to reuse clauses across leaves (a form of
incremental solving).

## 2. Core mechanism and data structure
- Assumptions: a stack of literals; the solver reports "assumption-free unsat", or a
  core over the assumption stack, using the same conflict analysis.
- Core minimisation: delete each assumption, re-solve; keep those that are needed.
- Cube-and-conquer: a lookahead/cube heuristic produces the split; leaves are solved
  independently (parallel) and improvement is bounded by the split quality.

**TSP translation, with the exact correspondences:**

| SAT object | TSP object | status in the programme |
|---|---|---|
| assumption `l` | "keep edge `a`" / "drop edge `b`" | **this is 2-opt with a fixed port** — the move generator |
| unsat core | the subset of ports needed to force failure | the **template clause** `A = E(T*) \ {a, b}` (K6-B8-002): the core is the whole tour, which is the trivial core |
| incremental clause reuse | reuse of learned nogoods across queries | K6-B8-007 |
| cube-and-conquer split | destroy-and-repair LNS partition | **done and closed**: exact window/segment re-opt 0 ppm (`r2-block-lns.md`), partition selection dominates (`E5-AUX-001`) |

The important insight, and the reason this record is `screened-out` for a solver:
**local search *is* the incremental SAT loop already.** Each 2-opt evaluation is a
solve under a 2-literal assumption (`a`, `b` forced in, `E(T*) \ {a,b}` forced out);
each accepted move commits; and the "unsat core" for a failing query is the incumbent.
Cube-and-conquer is LKH's kernel + patching. So the *computational organisation* the
BRIEF asks about is not missing in this sub-area: it is closed, and the closure is
`r2-block-lns.md` + `E5-AUX-001`.

## 3. Why it wins
In SAT, assumption solving avoids re-learning. In TSP the re-learning is the tour
itself, and exact re-solving of subproblems has already been shown to yield 0 ppm on
mature tours. The only non-closed piece is the core *minimisation* (which assumptions are
truly needed), and §2 shows the unminimised core is already the tour.

## 4. Complexity
Assumption-based query: dominated by local search. Core minimisation: `k` re-solves for
a core of size `k` — for TSP that is `n` exact sub-tour solves, exponential each.
Cube-and-conquer: the number of leaves × leaf cost; both measured in Rounds 2/5.

## 5. Implementations
[LIT-UNVERIFIED] CryptoMiniSat/ PySAT assumption APIs; irrelevant to TSP after §2.

## 6. Preconditions and known limitations
Cube splits need independence between cubes for clause reuse to pay; TSP subproblems
share boundary vertices, so the reused clauses over boundary edges are exactly the
"boundary cycle" line already closed (`PRIOR_COVERAGE.md` standing negatives:
"hierarchical decomposition boundary cycles").

## 7. TSP sub-problem match
`DECOMP`, `BUDGET`, `GLOBAL`. What it would compute: a split of the tour space — which is
`E5-AUX-001`'s partition problem, owned by B2/B3.

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`. Nothing survives that is not already implemented (LS) or closed (LNS,
cube split).

## 9. Target instance families
n ≥ 5 000, where parallel cube-and-conquer (EAX) exists as a baseline; measured not to
beat LKH at equal quality (`PRIOR_COVERAGE.md` B9 row).

## 10. Integration with LKH or our stack
None recommended. The reusable artefact is the *language*: "assumption = forced port
pair", "core = template clause".

## 11. Expected gain and its source
[HYP] 0 by construction (§2). Falsified (i.e. made non-zero) if a core over a *partial*
port set is ever smaller than the full tour at a mature incumbent — which is S4
succeeding, measured at 0/1536 in K6-B8-002 §3.

## 12. Expected cost
Not applicable; the local-search loop already pays this cost.

## 13. Minimal falsifiable experiment
None needed for the solver claim; the one factual test (S4 recall) is in K6-B8-002.

## 14. Prior TSP attempts
`r2-block-lns.md` (0 ppm), `E5-AUX-001` (partition dominates), `E5-A8-003` /
`X5-A6-001` (contraction impossible), EAX as a population method (does not beat LKH).

## 15. Risks and kill criteria
1. Re-proposing LNS under a new name — kill by citation.
2. Re-proposing parallel EAX as cube-and-conquer — kill by citation.
3. Confusing "unsat core" with "a few bad moves" — the core of a failing 2-opt is the
   whole incumbent; kill any variant whose examples are not written out.
