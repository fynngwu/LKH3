# K6-B8-001 — Conflictdriven clause learning (CDCL): 1-UIP analysis, asserting clauses, watched literals

- **Domain:** constraint solving / SAT
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** LOCAL, MEMORY
- **Scores:** gain=3 match=2 scope=4 overhead=3 difficulty=5 maturity=5 novelty=4 cheap=3 → priority=9
  (gain3+match2+maturity5+cheap3+novelty4 = 17; overhead 3 + difficulty 5 = 8; 17 − 8 = **9**)
- **Sources (fetched 2026-12-04):**
  - https://raw.githubusercontent.com/arminbiere/cadical/master/README.md — CaDiCaL self-description as a CDCL solver, build and citation pointers.
  - https://api.github.com/repos/arminbiere/cadical — licence MIT, language C++, default branch `master` (as reported by the registry).
  - https://api.github.com/repos/niklasso/minisat — licence "Other"/NOASSERTION (i.e. **not** an OSI licence string), language C++ (as reported by the registry).
  - https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md — "advanced incremental SAT solver", MIT licence, assumes API and multiple `solve` calls; emits XLRUP proofs checked by `cake_xlrup`.
  - https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md — DRAT format and checker semantics (clause additions must be RAT/AT-redundant; deletions unchecked).
  - https://www.cs.utexas.edu/~marijn/drat-trim/ — checking strategies (backward checking, core-first unit propagation, `-c CORE` core emission).

## 1. Origin problem and history
[LIT-UNVERIFIED] (the specific original papers were not fetched; no DOI is cited here) CDCL was introduced through Chaff/MiniSat/Zchaff-style solvers as a
replacement for plain DPLL: instead of chronological backtracking it learns a clause
from each conflict and back-jumps to the "asserting" level. It is the dominant SAT
architecture and underlies most SMT/MaxSAT front ends. Its four separable mechanisms
are (i) conflict analysis, (ii) activity-based branching, (iii) clause deletion, (iv)
restart policy. [LIT] The fetched CaDiCaL README states the project's goal as "to obtain
a CDCL solver, which is easy to understand and change"; the fetched DRAT-trim page
states the checker validates "proofs for all known satisfiability solving and
preprocessing techniques" and that RAT "permits all known techniques including extended
resolution, blocked clause addition, bounded variable addition, extended learning". The programme has touched only (ii)-in-its-static form, and that line
is closed (`E4-RK-001`, `E4-AUX-001`); mechanisms (i), (iii), (iv) are the ones B8
owns.

## 2. Core mechanism and data structure
[LIT-UNVERIFIED] A CDCL state is a partial assignment `α` over variables `V`, a clause
database `C` (long clauses + unit clauses + the learned set `L`), a trail (ordered
assignment list) and a decision level per literal.

- **Propagation.** Watched-literal lists: each clause watches 2 literals; when a
  watched literal becomes false the clause is scanned for another non-false literal,
  else it is unit under `α` and the last non-false literal is enqueued. Invariant: a
  clause is *never* scanned unless one of its two watches is false. This makes
  propagation O(clauses actually touched) with an amortised constant of ~2 literal
  reads per visited clause.
- **Conflict analysis (1-UIP).** Given the conflicting clause, walk backwards over
  the trail counting, for each variable, how many literals of the clause are false at
  each level; stop at the first point where *one* variable of the current decision
  level remains (the "first unique implication point"). The learned clause is the
  negation of the assignments on the path; it is *asserting* (unit) immediately after
  back-jumping to the second-highest level in the clause.
- **Minimisation.** A literal of the learned clause is dropped if its reason clause's
  literals are all implied by the remaining clause (local-1-antecedent removal).
- **Deletion.** Clauses are periodically removed by activity or LBD; binary clauses
  and the reason-of-a-literal-in-the-current-trail are protected.

The object this route takes from it is the **learned clause as a nogood over a small
set of decisions**: `clause = (A ⊆ decisions falsified)`. Its TSP analogue is *not*
"a failed move" and *not* "a pair of edges": it is a set `A` of edges such that no
TSP tour below the incumbent contains all of `A`, verified by a bounded proof. See
K6-B8-002 for the theorem and K6-B8-003 for the runtime form.

## 3. Why it wins
[LIT-UNVERIFIED] The gain is not the pruning of one branch. It is that the learned
clause is the *minimal reason* the branch failed, expressed over the decisions the
search actually made, so every other assignment that repeats the same decision class
is pruned **once**, without re-deriving the failure. In TSP the corresponding claim
is much weaker: our decisions are edges, but a conflict derived from one 2-opt move
involves `n` tour edges (the rest of the incumbent), so the "minimal reason" is
almost always the full tour (see §6 — this is the central failure mode, and the reason
a leaf template nogood is always true at a mature incumbent, L5-A4-001 clause 4).

## 4. Complexity
[LIT-UNVERIFIED] Per conflict: O(#clause literals) for analysis plus O(#implied) for
minimisation; per propagation step O(1) amortised with a constant of ~2 memory reads.
The constants that matter here (measured this host, see K6-B8-002 §4 for the
verification side): one template check against a witness list is O(|L|) set-inclusion
tests, ~0.3 µs per test in C and ~1.5 µs in the Python probe; a very-large-scale
neighbourhood over the incumbent's edge complement is O(n²) candidate pairs.

## 5. Implementations
[LIT] **CaDiCaL** (github.com/arminbiere/cadical): C++, **MIT** licence per the fetched
registry record (`license.key = mit`), default branch `master`. Fetched README: build with
`./configure && make`; the build produces the `cadical` binary and `libcadical.a`, header
`src/cadical.hpp`; CLI usage `cadical [ dimacs [ proof ] ]` (the optional third argument
is a proof file); README points to CaDiCaL 2.0 (CAV'24) and CaDiCaL 3.0 (SAT'26) tool
papers for citation.
[LIT] **CryptoMiniSat** (github.com/msoos/cryptominisat): README self-describes it as "an
advanced incremental SAT solver" with CLI, C++ and Python interfaces; the C++/Python
interfaces expose assumptions and repeated `solve` calls (the incremental mode K6-B8-009
relies on); README Licence section: "CryptoMiniSat is MIT licensed"; emits XLRUP proofs
checked by `cake_xlrup`.
[LIT] **MiniSat** (github.com/niklasso/minisat): C++; the fetched registry record reports
licence `Other` / `NOASSERTION`, so **its licence is not established** — do not vendor
without reading its own licence file.
[LIT] **DRAT-trim** (github.com/marijnheule/drat-trim): C, registry reports **MIT**;
compiles as `gcc -O2 -o drat-trim drat-trim.c` (fetched README).
[LIT] **egg** (github.com/egraphs-good/egg): **MIT** (registry) — cited here only because
e-graphs are the SAT/compiler side's congruence machinery (see K6-B8-004).

[LIT-UNVERIFIED] Kissat and Glucose: the Glucose project page
(`www.lix.polytechnique.fr/~marques/audemard/glucose.php`) returned HTTP 404 this
session; searched "Glucose SAT solver Audemard Simon LBD" and "Kissat SAT solver" via
these direct URLs only; no authoritative page retrieved. PySAT (Python bindings) not
fetched. Nothing here is vendorable for TSP as a whole: the transfer is the *analysis
discipline*, not the solver.

## 6. Preconditions and known limitations
The mechanism needs (P1) a clause language over a small decision set; (P2) a decision
set whose branching order the search already follows; (P3) conflicts that recur, so a
clause is re-used many times. On TSP: (P1) fails for 2-opt/3-opt-derived nogoods
(the clause is the incumbent), (P2) holds only for K-opt exchanges with a fixed port
set, (P3) holds only if the same edge set recurs in many incumbents — measured at
small n to be rare (`E5-A6-002`: the NN→OPT difference is one alternating cycle in
76/90 cases). On EXPLICIT matrices the same structure holds; on clustered instances
`E4-RE-002` reports hundreds of near-zero-cost differing edges, which is where
clauses over *sets* of clusters could recur (untested).

## 7. TSP sub-problem match
`LOCAL` (the exchange moves) + `MEMORY` (the learned set). What it would compute:
for each finished trial, the set of templates `A ⊆ E(T) \ {a,b}` whose extension space
is exhausted, and hard-exclude the pair `{a,b}` from every later move at the same
incumbent. That is a *branch-frame memory*, not a solver.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`. What survives: the *concept* of a nogood over a decision set, its
asserting form over an edge pair, and the requirement that a learned fact is
certified (Round-5 lesson, `L5-A4-001`). What does not survive: propagation (there is
no unit rule over edges), 1-UIP (there is no implication graph — 2-opt has one
premise, not a parity chain), and clause minimality (the minimal reason for a failing
2-opt is the whole tour).

## 9. Target instance families
Generic/uniform and clustered Euclidean, n = 200–20 000; grid too (where ties are
dense and template checks are cheap because the incumbent's complement is small).
Not measurable on the frozen test split during block 1.

## 10. Integration with LKH or our stack
Patch `SRC/LinKernighan.c` / `SRC/2-opt.c` at the `Best2OptMove` loop: after a trial,
run the bounded closure probe (K6-B8-002 §2, algorithm 2) over the current incumbent's
two port edges; store the resulting `{a,b}` pairs in a per-trial hash set consulted
before each 2-opt evaluation. Interface: a new struct in `SRC/` holding
`E(T*) \ {a,b}` plus the witness list returned by the probe.

## 11. Expected gain and its source
[HYP] Direction: fewer wasted move evaluations inside a trial, i.e. cheaper trials
rather than better tours. Magnitude bracket: 0–3 % of 2-opt evaluations saved at
mature incumbents; expected near 0 because the probe's answer is "no exclusive
extension" at mature incumbents (measured, K6-B8-002 §3). Falsified if zero
exclusions are produced on pr1002 at 50 % of the budget.

## 12. Expected cost
Probe: per finished trial, `2n` template checks; each check costs one scan of the
witness list (O(#witnesses) set comparisons). At n = 1000 with |witnesses| ≤ 8 this is
≈16 000 set tests per trial ≈ 1–3 ms in C — the same order as a whole trial's per-node
penalty (8–13 ms per trial at n≈2.4k, prior coverage). For n ≥ 5000 the probe must be
restricted to the first `q` elements of the complement, else O(n²).

## 13. Minimal falsifiable experiment
≤1 CPU-hour, ≤3 dev instances named by ID (pr1002, c1k, g1k), one control (identical
configuration with the probe disabled). Pre-registered threshold: the hard-exclusion
path is **kept** if the probe yields ≥ 1 exclusion per 100 trials on pr1002 and the
excluded pair never appears in any later improving move in the same run; otherwise the
hard-exclusion variant is **archived** and only the soft form (K6-B8-003) proceeds.
Command shape: `OMP_NUM_THREADS=1 vendor/builds/r4-src/LKH par/r6_b8_nogood.par`
with `R4_TRIAL_FILE` on, then a Python post-analysis of the trial log.

## 14. Prior TSP attempts
[DOMAIN] EAX and its clause-like assembly (`E5-A6-002` §Implications) already cover
single alternating cycles; LKH's `PatchCycles` covers `M ≥ 2`. Searched the programme
tree for "nogood", "clause learning", "unsat core", "explanation" in
`research/{empirical-findings,theorems,lemmas,notes}`: only the SAT/CP brief mentions
and no experiment. `L5-A4-001` is the closest formal result (lock/ban certificates) and
shows the vacuity at maturity. No prior TSP experiment with SAT-style clause learning
was found in the programme. Outsourced to B3: `circuit` propagation.

## 15. Risks and kill criteria
1. The learned clause is the incumbent (§6) → 100 % trivial clauses, gain 0. Kill:
   probe reports zero exclusions on two of three dev instances.
2. The probe cost (2n set scans per trial) exceeds the saved evaluations. Kill:
   wall-clock per trial grows > 10 % in a re-run with the probe on.
3. Hard exclusion loses a strictly improving tour because the probe's witness list was
   truncated by `q`; that is an unsoundness bug, not a hypothesis failure. Kill the
   *implementation*, not the idea: every hard exclusion must carry its witness set,
   and a single counterexample in a full re-check (n ≤ 9 enumeration) retires the
   variant.
