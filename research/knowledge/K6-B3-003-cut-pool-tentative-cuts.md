# K6-B3-003 — Cut pool and tentative-cut management (keep, re-test, tighten, promote to branch)

- **Domain:** operations research (branch-and-cut engineering)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** MEMORY, SUBSOLVE
- **Scores:** gain=2 match=3 scope=3 overhead=1 difficulty=2 maturity=5 novelty=3 cheap=4 →
  priority=14 (2+3+5+4+3−1−2 = 14; a first draft of the domain-report row said 11 before the
  sum was written — the row now reads 14).
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/cutpool.c:30-160` (API
    and comments), `TSP/cutpool.c:265-480` (hash table + `read_cutpool`), `TSP/control.c:570-600`
    (pool searched before any generator) and `control.c:1310-1560` (pool tighten/decker/
    star/handling/teething gated by `newval < oldval + nexttol`), `TSP/poolcat.c` (pool
    concatenation), `INCLUDE/tsp.h:40-45` (tolerance constants).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: academic-use
    licence and the program list (no dedicated pool tool listed there).
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: the
    benchmark table; the fetched text notes that running times on harder instances are
    often improved with `-m -C 24` (multiple passes of the local-cuts routine).

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

In branch-and-cut the root LP is separated once but the tree's nodes separate again; a
cut that was not binding at the parent often binds at the child, and regenerating it costs a
separator call while testing it costs a dot product. Cut pools (and the related technique of
*promoting* a pool clique to a branching disjunction) are the standard answer and are part
of every serious MIP engine [LIT-UNVERIFIED: standard MIP branch-and-cut practice].

## 2. Core mechanism and data structure

[DOMAIN] `CCtsp_lpcuts` is a hash table keyed by the cut's clique structure, with
`CCtsp_init_cutpool(ncount, poolfilename, &pool)`, `CCtsp_search_cutpool(pool, &cuts,
&cutcount, &maxviol, ncount, xcount, xlist, x, ...)` (returns the most violated stored cuts
against the current x), `CCtsp_add_to_cutpool`, `CCtsp_tighten_lp` on the pool, and
`CCtsp_branch_cutpool_cliques`. In the pulse the pool search runs first, inside
`do { ... } while (cutcount && qqq < 1)`, and the pool re-tightening families run only
when `newval < oldval + sel->nexttol` (LP not moving).

The pool's information content is not "cuts" but "vertex partitions that were once cutting
against a nearby x". That is the analogue of a *memo of near-miss structures*, not of
solutions.

## 3. Why it wins

It removes the redundancy "regenerate a structure you have already found" and it makes the
expensive separator calls (tighten) cheap when applied to the pool instead of the LP
(severity 0.1 vs 0.5 — a lower floor because false positives cost only a test). It also
feeds branching: a pool clique suggests a disjunction.

## 4. Complexity

[DOMAIN] Testing a pool of C cuts against a support of size s costs O(C·s·clique) with the
stored clique encoding; `read_cutpool` is linear in the pool file. The pool grows during the
solve; no eviction policy is visible in the fetched code, only the option of writing it to
a `.pul` file (`CCtsp_write_cutpool`).

## 5. Implementations

Concorde (`TSP/cutpool.c`, `TSP/poolcat.c`; academic-use licence per README [LIT]).
No other implementation fetched.

## 6. Preconditions and known limitations

- The stored object must be a *valid inequality for all tours* — otherwise re-testing it
  at a different x is meaningless. In an LKH-style search the analogue must be a *valid
  statement* about tours (a lock/ban certificate, a lower bound on completions), not a
  rejected move, because a rejected move is not a statement about other tours.
- The pool is only useful when the x distribution shifts modestly between rounds; if it
  moves to a different region the pool is dead weight.

## 7. TSP sub-problem match

`MEMORY` — exactly the module the charter reserves for search-history exploitation — plus
`SUBSOLVE` for the cheap re-test. On our side the object would be a pool of *certificates*
(L5-A4-001 lock/ban or DR-FUSION-001 dead-end certificates) re-tested against the current
incumbent. That is a different object from LKH's current best-tour mask (lead-round6 note §1).

## 8. Transfer: whole algorithm or mechanism only

`mechanism`. The mechanism is "memoise valid structures and re-validate cheaply"; the LP
specifics and the branching promotion do not transfer.

## 9. Target instance families

All. The effect is largest when the incumbent changes slowly, i.e. mature phases — the
regime this programme lives in.

## 10. Integration with LKH or our stack

A pool file next to `PiFile`/`CandidateFile`, or a patch that keeps a per-trial pool in
memory with a re-test in `LinKernighan.c`. The existing instrumented binary
(`vendor/builds/r4-src/LKH`) can write per-trial state; a pool re-test needs no new solver
interface if implemented inside the patch.

## 11. Expected gain and its source

[HYP] Less wasted budget: a certificate re-test that fires costs microseconds and can save a
whole trial's exploration. 0–0.5 % predicted; falsified if < 0.1 % on 6 dev instances.

## 12. Expected cost

[HYP] Memory: a pool of O(n) certificates × O(1) bytes each; a re-test is O(n) per trial.
Negligible against a 8–13 ms trial at n≈2.4k (Round-4 handoff).

## 13. Minimal falsifiable experiment

Re-test the L5-A4-001 certificates of trial t against the incumbent of trial t+1 on one
1k instance from the existing per-trial CSV: what fraction still certify on the new
incumbent, and how often does a re-tested ban hold? Success threshold for further work:
≥ 5 % of stored certificates remain valid after 10 trials. If < 1 % the pool mechanism is
dead before any code is written. Cost ≈ 15 min.

## 14. Prior TSP attempts

Searched `PRIOR_COVERAGE` (B3 "column generation / set partitioning: OPEN", no pool line),
`research/notes/*` ("pool", "certificate"), `lead-round6.md` (best-tour mask). Found: the
programme has not tested a certificate pool. The nearest negative is E5-A4-001 (which
says certificates are few, not that they do not persist — persistence is the untested part).

## 15. Risks and kill criteria

1. Certificates are vacuous at maturity (§3.1: 0 non-trivial bans) so a pool would be
   empty — kill if the pilot's pool is dominated by "in every 1-tree" trivia.
2. Invalidation rate ~100 % per trial → pool never pays.
3. The re-test cost (O(n) per trial) is not negligible if done naively per edge.
