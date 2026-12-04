# B8 — Constraint solving, SAT, compilers and program optimisation

- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Technique profiles:** K6-B8-001 … K6-B8-014 (14 records; 4 deep dives: 001, 002, 003, 004)
- **Hypotheses:** H6-B8-001, H6-B8-002, H6-B8-003
- **Sources fetched:** 12 URLs on 2026-12-04 (source pass after Lead review); list and what each supports in §8. Failed fetches recorded there too.
- **Probes run:** one exhaustive enumeration, n = 8, 9, 6 cells (generic/symmetric/clustered × seed 0/1), ~10 s wall, single process, `OMP_NUM_THREADS=1`; no LKH runs. Results in §3.1 and K6-B8-002 §3. Regeneration: HANDOFF §Probe.

## 0. Scope and boundary

Covered: CDCL's four separable mechanisms (conflict analysis, activity, deletion,
restarts) as they translate to tour local search; preprocessing/inprocessing;
incremental solving and cores; proof logging; SLS clause weighting; e-graphs; band
automata; hash-consing/dominance.

Left to other routes by charter: CP `circuit` propagation and set partitioning (B3);
tabu/breakout metaheuristics (B9); memoisation as an HPC technique (B12); ML-guided
branching (B10 — so nothing here is "learn the branching", only "maintain a statistic");
local-search-exit operators (already measured in Round 5, A7).

Out of reach in block 1: no literature was fetched (no network access assumed for this
route), so every mechanism-level statement about SAT/compiler practice is
`[LIT-UNVERIFIED]` and carries no page number or benchmark number. Nothing in §2's
maturity column is a measured claim about a specific solver version.

## 1. Why this field matters for the TSP

**1.1 The shape that is shared.** A CDCL solver runs *decisions → propagation →
conflict → learned nogood → back-jump*, and the learned nogood is the minimal set of
decisions that caused the failure. Tour local search runs *candidate scan → 2-opt/k-opt
move → accept/reject*. The shared object is the **nogood**: a set of decisions that no
solution in the current domain can make at once. **Testable claim:** the TSP analogue of
a learned clause is *not* a failed move (a move is a decision attempt, not a conflict);
it is a set of edges that no tour below the incumbent contains. This reframing is
testable at small `n` by exhaustive enumeration, and it was tested (§3.1).

**1.2 The shape that is NOT shared, stated before any measurement.** In CDCL the
decision stack has depth `≥ 2` and the assignment is *partial*: a conflict can be
attributed to a small prefix of the stack. In TSP the decision "which tour am I on" is
total: every 2-opt move is `(E(T) \{a,b}) ∪ {u,v}`, so the premise of any failure
involving the move is the whole incumbent. Hence the minimal nogood derived from a
failing move is `E(T)` minus the ports — the incumbent itself. **Prediction: learned
nogoods are vacuous at a mature incumbent (they restate "no tour is better than the
incumbent"), and non-vacuous only when `c(T) − LB ≥ 1`.** This is the same shape as
`L5-A4-001` clause 4, derived independently from this field.

**1.3 What is left that is not plumbing.** Only three things: (i) *which* statistic to
carry (LBD/activity/phase — all are search-state memory, and *stateful* memory is not
what `E4-RK-001` closed); (ii) whether a *certified* exclusion is ever non-empty
(the template clause, §3.1); (iii) whether a *subsolver* over a fixed port set (band
automaton, hash-consed DP) can answer "is there any tour within `B`" exactly and
cheaply. Everything else in this field is either already in LKH (unit propagation ↔
move generation, cube-and-conquer ↔ LNS) or closed by Rounds 1–5.

**1.4 The measured landscape that any mechanism must fit** (`E5-A7-001/002/003`,
`T5-A7-001`): at n ≤ 9 the local optima of 2-opt+Or-opt lie on a **single cost level**;
equal cost does not imply zero-gain connectivity (two optima 3 edges apart, not
2-opt-connected; Or-opt is the connective family); the zero-gain restricted walk is a
*worse* exit than a random kick (P(same) 0.553 vs 0.124 at γ = 1); and the minimax
barriers between the two cheapest optima are 0 in the Or-opt family. **Testable claim:**
any "plateau representation" (e-graph, band automaton, phase saving) must beat a random
kick at *escape rate*, which is the bar `E5-A7-002` set. None of the candidate
representations in this route clears it on paper (§3.4).

## 2. Technique inventory

| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B8-001 | CDCL clause learning (1-UIP, watched literals) | learn nogood over decisions, back-jump to asserting level | production | LOCAL, MEMORY | 9 | deep-dive |
| K6-B8-002 | Sound nogoods for tour LS (template clause S4) | exhaustive extension check over ≤ 3 endpoint pairings | research-frontier | LOCAL, MEMORY | 13 | deep-dive |
| K6-B8-003 | LBD/VSIDS activity with decay | per-pair violation count, multiplicative forgetting | production (SAT) | MEMORY, LOCAL | 14 | deep-dive |
| K6-B8-004 | E-graphs / equality saturation | e-class = zero-gain component; congruence never fires on tours | research-frontier | COMPRESS, GLOBAL | 5 | deep-dive |
| K6-B8-005 | Phase saving | remember last successful partner per vertex | production | MEMORY, LOCAL, PERTURB | 16 | profiled |
| K6-B8-006 | Restart schedules (Luby, glucose EMA) | two-time-scale quality trigger vs LKH stagnation | production | RESTART, MEMORY | 11 | profiled |
| K6-B8-007 | Clause DB management | lifetime policy for the soft exclusion set | production | MEMORY, COMPRESS | 10 | profiled |
| K6-B8-008 | Preprocessing / vivification | shrink a nogood; negative edges already done in LKH | production | CAND, COMPRESS, MEMORY | 11 | profiled |
| K6-B8-009 | Incremental solving / unsat cores / cube-and-conquer | assumption = fixed port; core = template; cube = LNS | production | DECOMP, BUDGET, GLOBAL | 8 | profiled |
| K6-B8-010 | Band automaton | DP over reconnection matchings with a cost band | textbook | SUBSOLVE, BUDGET | 12 | profiled |
| K6-B8-011 | WalkSAT / probSAT / breakout | clause weights as soft penalty | production | PERTURB, MEMORY | 12 | screened-out (B9 owns) |
| K6-B8-012 | Register allocation / instruction scheduling | spilling ↔ patching; phase ordering ↔ parameter ordering | production | LOCAL, BUDGET, SELECT | 10 | profiled (analogy) |
| K6-B8-013 | Proof logging / DRAT, certified exclusion | (A, θ, oracle, witnesses) record + independent checker | production | MEMORY, LOCAL | 12 | profiled |
| K6-B8-014 | Hash-consing + dominance-pruned memoisation | 2^m DP over candidate edges, Pareto front | textbook | MEMORY, SUBSOLVE, COMPRESS | 14 | profiled |

Priorities use the charter §8 formula; the arithmetic is in each record header.

## 3. Deep dives

### 3.1 What a conflict is, and the strongest cheap sound nogood (K6-B8-002)

**Definition.** For a threshold `θ` and domain `Ω_θ = {S : c(S) < θ}`, an edge set `A` is a
nogood iff no `S ∈ Ω_θ` contains `A`. A failed 2-opt move is *not* a conflict: it is an
observation about one tour. A successful 2-opt move with gain `g` produces a new tour and
a new threshold; that is progress, not learning.

**The strongest cheap sound nogood we found: the template clause.** Take the incumbent
`T*`, `θ = c(T*)`, drop two of its edges `a, b`, and note that a tour containing
`E(T*) \ {a,b}` is the two paths plus exactly two reconnection edges. The space of
completions is *finite and enumerable*: the three endpoint pairings, each a unique tour
(the "closure"). Therefore:

> If every closure costs `≥ θ`, then `E(T*) \ {a,b}` is a nogood on `Ω_θ` — and the port
> pair `(a,b)` can be hard-excluded from every move that aims at `Ω_θ`.

Soundness is by exhaustive enumeration of a set of size ≤ 3 and needs no lower bound
machinery, no prices, and no full-graph oracle — unlike `L5-A4-001`, whose `(B1)` must
hold on the whole graph. Cost: one scan per template, `O(|K ∖ E(T*)|)` closures, each an
`O(1)` cost; verification is a ≤ 3-line exact integer check. Use it as **hard
exclusion**; it *is* a certificate (and by K6-B8-013 it should be emitted as a
`(A, θ, oracle, witnesses)` record and checked by a separate implementation).

**The measured verdict — the central negative of this route.** One exhaustive probe at
n = 8, 9 (9 distinct cells over 6 families×size×seed combinations): with `K` = 12 nearest
non-tour edges, **0 template scans out of 2 160 fired** (360 templates × 6 cells)
had an exhausted extension space, so S4 never fires as a pruning clause; star clauses (two
non-tour edges at one vertex) were **0 sound out of 80–135 per instance** (they are in
some tour, always). The reason is structural, not a tuning issue: at an optimum `θ = OPT`,
`Ω_θ = ∅`, so *every* extending set is a nogood — **all of them are true and none of them
prunes anything**. Moving `θ` up to the next cost level gives `|X| = 1` tour in 5 of 6
cells (`symmetric n=8`: `|X| = 3`, one `k = 2` pair) — a nogood against a single tour.
**Conclusion: clause learning in tour local search is exact and vacuous at mature
incumbents; it can only be non-vacuous when `c(T*) − LB ≥ 1`, and there its clauses are
about `Ω_θ` where `θ` is a certified bound the programme does not have at maturity
(`E5-A4-001`).** This is `L5-A4-001` clause 4 arriving from the SAT side, with the
template-level proof.

**The soft form is allowed to be wrong.** S4′ (scan until the first `q` with
`closure(q) < θ`) is not a nogood; it only says "we found an improving tour that does not
use both `a` and `b`". It may be used as a **penalty or activity signal** (H6-B8-001),
never as an exclusion. The separation is operational: a `(A, θ, oracle)` record that
replays is an exclusion; anything else is a score.

### 3.2 Activity / LBD with an exact TSP meaning (K6-B8-003)

The transferable object is not "VSIDS over edges" (that is a static re-ranking in
disguise and is closed, `E4-RK-001`). It is the **per-template violation count** with
multiplicative forgetting: `cnt(A)` = number of distinct better tours that contain `A`,
decayed by `γ` per trial. This *is* LBD read upside down: in CDCL, LBD counts distinct
*decision levels* among the literals of a learned clause; here the incumbent is the only
decision level, and the witnesses of `A` are the levels the search has already discarded.
`cnt(A) = 0` is the sound S4 clause; `cnt(A) ≥ 1` is a soft fact. The reason it can only
be a *statistic* at maturity is the measured landscape: `Ω_θ` is empty at an optimum
(`E5-A7-003` single cost level), so there is nothing to count. The interesting sign
question — is a frequently witnessed pair *hot* or *cold*? — is pre-registered as
H6-B8-001 and is the one cheap B8 experiment whose outcome is genuinely unknown.

### 3.3 Restarts: schedule vs trigger, and why Luby does not transfer (K6-B8-006)

Luby's sequence is optimal up to a constant for unknown run-time distributions; that is an
asymptotic, heavy-tail statement about a solver whose state (learned clauses) survives
restarts. LKH restarts by starting a **new trial**, which keeps ∝-values but not the tour;
the trial count is small (tens at 10–60 s), so asymptotic schedules are vacuous. The
glucose idea that survives is the **trigger**: compare a fast and a slow EMA of a per-trial
quality statistic. LKH's stagnation rule is a one-time-scale counter. Round 1 already
found stall-triggered restarts negative, and we do **not** claim that negative caused by a
different mechanism; we instead pre-register an offline gate (AUC ≥ 0.60 of a
two-feature model of "next trial improves") that will retire H6-B8-003 without spending
CPU if the statistic carries no information. This is the honest position: the transferable
content is the *statistic*, and the statistic is cheaply falsifiable offline.

### 3.4 E-graphs and the plateau (K6-B8-004)

The measured landscape is the constraint: equal cost does **not** imply zero-gain
connectivity under 2-opt (`E5-A7-001`), Or-opt is the connective family, and the zero-gain
walk is a *worse* exit than a random kick (`E5-A7-002`). An e-graph's power is
**congruence**: subterms shared between expressions get merged. A tour is a *single*
expression — a sequence — so 2-opt on positions `(i,j)` produces a different subterm pair
for every `(i,j)` and congruence never fires. What remains is union-find over
zero-gain edges, which is exactly the census the programme already has. Its "extraction"
step has a constant cost function (the whole e-class has one cost), so extraction
degenerates to a secondary objective — and the natural secondary objective (max common
edges with the incumbent) returns the incumbent, which is the anti-escape direction
`E5-A7-002` measured. **Verdict: analogy-only; the plateau needs a *credible-cost*
representation (band automaton, K6-B8-010), not an equality representation.**

### 3.5 What actually has a chance: subsolvers over fixed port sets (K6-B8-010, 014)

Fixed-port exchanges are the one place where the SAT-style "solve a small exact problem
to answer a global question" transfer is both sound and cheap. The band automaton returns
the cheapest tour reachable at a port set with excess `≤ B`, by DP over reconnection
matchings (`O(2^{2k}·B)` states). With `B` finite it answers "is there *any* tour within
`B` of the incumbent using these ports", which is an exact local-isolation certificate —
the kind of statement the programme can actually build on (`T5-A7-001` is the global
version). Its risk is also exact: the port enumeration, and the completeness of the
3-opt comparison (`X5-A5-002` alarm H says `mathtools.three_opt` misses 10–18 % of the
neighbourhood, so the control must be enumeration-complete).

## 4. Prior TSP work

[Tried and failed, prior coverage] static candidate re-ranking (`E4-RK-001`,
`E4-AUX-001`); stall-triggered restart and time-budget scheduling
(`research/notes/r1-anytime-scheduling.md`); exact window/segment LNS
(`r2-block-lns.md`); coarsening/contraction as a solver (`E5-A8-003`, `X5-A6-001`);
1-tree lock/ban certificates as permanent exclusions (`L5-A4-001`, `E5-A4-001`,
`X5-A4-001`); zero-gain plateau walks (`E5-A7-002`).

[Tried and helped — as instruments, not solvers] the exhaustive census of plateaus and
barriers (`E5-A7-001/003`, `T5-A7-001`), the dependency-graph census (`E5-A6-002`), the
repair-path decomposition (`E4-RE-002`).

[Never tried in the programme] learned nogoods over tour edge sets; dynamic per-pair
activity with decay; two-time-scale restart triggers; sub-solvers over free (non-
contiguous) port sets; certified exclusion records with an independent checker. These are
exactly the four B8 candidates that survive.

## 5. Cross-links to Rounds 1–5

- `L5-A4-001` clause 4 (vacuity at maturity) — B8 reproduces it from the SAT side at the
  template level, and adds the quantitative form: 0 fired scans out of 2 160 (360 templates
  × 6 cells; 0/1 536 was an earlier miscount and is retracted).
- `E5-A7-003` (single cost level) — this is *why* learned clauses are vacuous; B8 adds
  the "Ω_θ is empty, so all nogoods are trivially true" explanation.
- `E5-A7-001`/`T5-A7-001` — the plateau object the e-graph would represent; B8 argues the
  e-graph is the wrong algebra for it (congruence does not fire).
- `E5-A6-002` — the alternating cycle (one, treewidth ≤ 1) is also the reason a
  clause's *decision set* cannot be small: any failure set is tour-sized.
- `E4-RK-001` — bounds the "activity as ordering" channel; B8's activity proposal is
  stateful and per-pair, and must beat a static control by more than seed noise; the
  argument is recorded but not yet measured.
- **Contradiction we state explicitly:** `PRIOR_COVERAGE.md` B8 lists "E-graph-style
  plateau representation — OPEN (`E5-A7-001` shows the plateau is not zero-gain
  connected)". We submit that it is not merely unmeasured but **analogy-only on
  structural grounds** (§3.4): the parenthetical is the proof, not just a caution.

## 6. Top-3 nominations

1. **K6-B8-002 → H6-B8-001 (soft, witness-based pair statistics).** Cheapest decisive
   experiment in the whole route: post-hoc counting on existing trial logs plus a uniform
   sample at one incumbent (§H6-B8-001 minimal experiment). It decides the *sign* of the
   only stateful TSP statistic this field has to offer. Worth CPU because it is the one
   B8 question we cannot answer by argument.
2. **K6-B8-010/014 → H6-B8-002 (band automaton subsolver at near-mature incumbents).**
   The only sound *sub-solver* candidate; ~20 CPU-min and gives an exact local-isolation
   certificate, which is new instrumentation for the whole programme (`T5-A7-001` is the
   global version and only at n ≤ 9).
3. **K6-B8-006 → H6-B8-003 (two-time-scale restart trigger, gated offline).** Gated by a
   zero-CPU-cost predictive test; if it passes, 20 CPU-min; if not, it closes the
   *statistic* half of the restart question that r1 left open.

Deliberately **not** nominated: hard-exclusion clause learning (K6-B8-001/002) — the probe
already shows it vacuous at maturity; e-graphs (K6-B8-004); phase saving (K6-B8-005) — it
is the cheapest to implement (O(n) bytes) and could be a fourth item if B8's budget grows.

## 7. Rejected candidates

| candidate | reason |
|---|---|
| WalkSAT / probSAT / breakout (K6-B8-011) | B9 owns local-search metaheuristics; `E5-A7-002` bounds the restricted-walk family negatively |
| Luby sequence as a schedule | asymptotic heavy-tail statement; trials are few and state is lost at each trial |
| Register allocation / graph colouring (K6-B8-012) | degree is fixed at 2 → the colouring problem degenerates; the TSP's content (connectivity) has no allocator analogue |
| Cubing / cube-and-conquer, assumptions, cores (K6-B8-009) | local search *is* the incremental assumption loop; LNS/cube closed by `r2-block-lns.md`, `E5-AUX-001` |
| Vivification of nogoods (K6-B8-008 item 3) | in a metric instance, dropping three tour edges almost always admits an improvement; predicted no-op, testable in 10 min if anyone cares |
| Negative edges / ban certificates | already in LKH's ascent and already measured vacuous (`E5-A4-001`) |
| Clause DB management (K6-B8-007) | not independent of K6-B8-003; runs as a factor only |
| Proof logging as a *solver* (K6-B8-013) | its value is a discipline (certificate records), not an algorithm |

## 8. Sources fetched

All fetched 2026-12-04 in one pass (≤ 20 fetches). Each line says what it supported; no
number, page or licence below is reproduced unless it appears in the fetched text.

| URL | what it supported |
|---|---|
| https://raw.githubusercontent.com/arminbiere/cadical/master/README.md | CaDiCaL self-describes as a **CDCL** solver ("easy to understand and change"); build `./configure && make` producing `cadical` and `libcadical.a`; header `src/cadical.hpp`; CLI `cadical [ dimacs [ proof ] ]`; citation points to CaDiCaL 2.0 (CAV'24) and CaDiCaL 3.0 (SAT'26) tool papers. Does **not** describe restarts, LBD, or phase saving. |
| https://api.github.com/repos/arminbiere/cadical | licence **MIT** (`license.key = mit`), C++, default branch `master`. |
| https://api.github.com/repos/niklasso/minisat | licence **`Other` / `NOASSERTION`** — not an established open licence; C++, default branch `master`. |
| https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md | "advanced incremental SAT solver"; assumptions + repeated `solve` calls (C++ and Python); `set_option(name, value)`; README Licence section: "CryptoMiniSat is MIT licensed"; emits XLRUP proofs checked by `cake_xlrup`. |
| https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md | DRAT format: every clause **addition** must preserve satisfiability (RAT property, AT for the empty clause), **deletion** steps are not checked; compile with `gcc -O2`; usage `./drat-trim [INPUT] [PROOF]`. |
| https://www.cs.utexas.edu/~marijn/drat-trim/ | "validates proofs for all known satisfiability solving and preprocessing techniques"; RAT permits extended resolution, blocked clause addition, bounded variable addition; backward checking, core-first propagation, trimmed formulas for MUS extraction, TraceCheck+ dependency graphs (`-r`), `-c CORE`. |
| https://api.github.com/repos/marijnheule/drat-trim | licence **MIT**; C; author Marijn Heule (UT Austin, per README footer). |
| https://arxiv.org/abs/2004.03082 | *egg: Fast and Extensible Equality Saturation* (POPL 2021): e-graphs represent a **congruence relation over many expressions**, developed in the late 1970s for theorem provers; contributions are **rebuilding** and **e-class analyses**. |
| https://raw.githubusercontent.com/egraphs-good/egg/main/CITATION.bib | bibliographic record of the egg paper (Proc. ACM Program. Lang. 5(POPL), article 23, DOI 10.1145/3434304). |
| https://raw.githubusercontent.com/egraphs-good/egg/main/README.md | "egg is a library for e-graphs and equality saturation", Rust; crate usage `egg = "0.11.0"`; benchmarking hook `EGG_BENCH_CSV`; tests are lambda calculus / real arithmetic / propositional logic. |
| https://api.github.com/repos/egraphs-good/egg | licence **MIT**, Rust, default branch `main`. |
| https://egraphs-good.github.io/ | "An e-graph compactly represents many equivalent programs"; egg vs **egglog** (Datalog-based) distinction. |

**Failed fetches** (recorded so a successor does not repeat them): `https://www.cs.utexas.edu/~marijn/publications/cdcl.pdf` → HTTP 404; `https://doi.org/10.1613/jair.1354` → DOI not found; `https://www.lix.polytechnique.fr/~marques/audemard/glucose.php` → HTTP 404; `https://cca.informatik.uni-freiburg.de/biere/cadical/` → HTTP 404; `https://github.com/eqsat-benchmark-data/egraph-saturation-benchmark` → HTTP 404; Springer DOI pages redirect to an identity provider and were not followed.

**What this supports, and what it does not.** The fetched set supports exactly two
things used in the analysis: (a) the *certified-nogood* reading of learned clauses
(DRAT addition steps must be redundancy-checkable; a checker such as DRAT-trim exists and
exposes unsat cores), and (b) licence/implementation facts for the solver and e-graph
repositories named in K6-B8-001/003/004/006/013/014. It does **not** support any claim
about LBD, VSIDS, phase saving, restarts, Luby's sequence, WalkSAT/probSAT, register
allocation, vivification, cube-and-conquer or the band automaton — those records say so
explicitly in their `Sources:` header line.

## 9. Unverified background

`[LIT-UNVERIFIED]` items a successor should check first (standard references; **no page
number, DOI, arXiv id or benchmark number is given because none was read this session**):

- **VSIDS activity with exponential decay / lazy rescaling, EVSIDS** — the Glucose project
  page returned HTTP 404; the fetched CaDiCaL/CryptoMiniSat READMEs do not describe the
  rule. Needed by K6-B8-003 (the TSP statistic borrows only its *form*, not its constants).
- **LBD, clause tiers, LBD-based protection and deletion (Glucose)** — not retrieved.
  Needed by K6-B8-003 and K6-B8-007.
- **Phase saving** — not described in any fetched text. Needed by K6-B8-005.
- **Luby's universal restart sequence and universal-restart analyses; glucose EMA trigger**
  — not retrieved. Needed by K6-B8-006 (whose position stands on the programme's own r1
  negative regardless).
- **WalkSAT / probSAT / breakout / clause weighting** — no authoritative page retrieved.
  Needed only by K6-B8-011, which is screened out to B9.
- **Cube-and-conquer** — not retrieved. Needed by K6-B8-009, whose verdict is closed by
  the programme's own LNS negatives.
- **Preprocessing: bounded variable elimination, subsumption, blocked clauses,
  vivification** — only the DRAT page's *mention* of blocked-clause and bounded-variable
  addition was fetched; no algorithm description. Needed by K6-B8-008.
- **Register allocation (spilling, coalescing), instruction scheduling, phase ordering** —
  no page retrieved. Needed by K6-B8-012 (analogy only).
- **E-graph provenance: Nelson–Oppen congruence closure; =TLA (Reid & Demaine);
  tensat** — the egg abstract says e-graphs came from automated theorem provers in the
  late 1970s but names no paper; =TLA and tensat pages were not retrieved.
- **Bounded-cost / resource-constrained shortest path and dominance pruning in
  label-setting DP** — no authoritative source retrieved; K6-B8-010 and K6-B8-014 are
  build-from-scratch constructions.
- **TSP-side:** no literature on clause learning for TSP was retrieved; the prior-art
  claims in every K6 `## 14` are programme-internal records, not literature.
