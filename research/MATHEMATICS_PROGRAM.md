# Mathematics programme — TSP structural & algorithmic discovery

**Why this document exists.** The first phase of this project ran as an
engineering programme (baselines, time-budget scheduling, performance tables).
The Lead has redirected it: the primary goal is now **mathematical knowledge
about the TSP (structure of optimal and near-optimal tours, solution-space laws,
search dynamics) and algorithms derived from that knowledge**. Performance
against LKH-3/EAX remains a required evaluation, but it is one criterion among
several, and a route may legitimately spend a long time on a mathematical
question with no performance payoff yet. TSPLIB data, exact solvers, LKH/EAX and
the measurement harness are kept as *experimental instruments*.

## 1. Knowledge base

Location: `research/`. One concept per file, unique ID, cross-referenced by ID.

| type | directory | ID prefix | meaning |
|---|---|---|---|
| Definition | `definitions/` | `D-nnn` | a mathematical definition/object used by later results |
| Conjecture | `conjectures/` | `C-nnn` | precise, falsifiable unproved statement |
| Lemma | `lemmas/` | `L-nnn` | auxiliary statement with a complete proof |
| Theorem | `theorems/` | `T-nnn` | main statement with a complete proof |
| Empirical finding | `empirical-findings/` | `E-nnn` | statistical/regularity statement supported by experiments (not proof) |
| Counterexample | `counterexamples/` | `X-nnn` | explicit object refuting a stated (or literature) claim |
| Open problem | `open-problems/` | `O-nnn` | well-posed unsolved question, with what is known |
| Derivation | `derivations/` | `DR-nnn` | long mathematical derivation not yet a lemma/theorem |
| Algorithm | `algorithms/` | `ALG-nnn` | mechanism derived from knowledge IDs, with derivation chain |
| Audit | `audits/` | `AUD-nnn` | independent review of a record |

Every record uses `templates/KNOWLEDGE_RECORD.md` and contains **all** of:
Statement, Assumptions, Motivation, Derivation (with complete proof when
claiming proved), Evidence, Counterexamples, Status, Dependencies, Implications,
Open Questions. Additional mandatory fields: `ID`, `Type`, `Title`, `Route`,
`Owner`, `Date`, `Provenance` (one of `[LITERATURE: source]`, `[REDISCOVERED]`,
`[ORIGINAL]`), `Review` (`unreviewed` / `reviewed-by-AUD-nnn`), `Strength`
(`proved` / `proof-sketch` / `numerical` / `speculative`).

**Status vocabulary** (must match the evidence, no inflation):
`proved`, `proof-attempt` (gap stated explicitly), `conjecture`,
`numerically-supported`, `refuted`, `open`. A numerical experiment can never
promote a statement to `proved`.

**IDs are permanent.** Retracting a record = status change + note, never
deletion. A refuted conjecture keeps its ID; the replacement gets a new ID and
lists the old one under Dependencies/Counterexamples.

**ID namespacing (mandatory, avoids collisions across parallel labs).** An ID is
`<TYPE>-<ROUTE>-<NNN>`, e.g. `D-MA-001`, `C-MB-002`, `L-ME-001`, `E-MC-003`,
`X-MD-001`, `O-MF-001`, `T-MB-001`, `DR-MG2-001`, `ALG-FUSION-001`; review records
are `AUD-V-<NNN>`. Route codes: MA, MB, MC, MD, ME, MF, MG, TOOL, FUSION, V,
AUX. File names are `<ID>-<kebab-slug>.md` in the directory matching the type.
A record may cite any ID; cross-route references are the point of the KB.

## 2. Evidence standards

1. Proofs are written out completely (every step justified by a cited result, a
   standard theorem, or an elementary argument). If a step is believed but not
   proved, say so and use `proof-sketch`.
2. Every experiment names: instances (with provenance/seed), exact algorithm or
   solver with parameters/budget, code path, raw data path under `research/` or
   `tsp/`, and a reproducible command. Numbers without an artifact do not count.
3. Exact small-n computations (Held–Karp DP, exhaustive enumeration of tours,
   exhaustive enumeration of local optima) take precedence over heuristic tours
   when the claim is about *optimal* objects. State the largest n for which the
   computation is exhaustive.
4. **Euclidean vs general symmetric TSP**: geometry results must state the
   metric assumptions (Euclidean, strictly convex distance, triangle
   inequality). A property failing for general symmetric TSP but holding in
   Euclidean settings is a *different* theorem — record it that way.
5. **Multiple optima**: when a statement concerns "the optimal tour", enumerate
   all optimal tours for small n where possible (DP with multiplicity), and say
   whether evidence depends on one chosen optimum. Reference optima are for
   research only: solvers evaluated in performance experiments must not read
   reference tours/optimal values (certified bounds derived from theory are
   allowed, and must be explicitly labelled).
6. Literature: cite only works you can verify exist. Mark `[LITERATURE]` with the
   actual source; a classical/folklore result whose source you cannot verify is
   marked "classical, source to locate" — never fabricated. Do not present a
   rediscovery as original.
7. Statistical claims need controls, seed-paired comparisons, effect sizes and
   uncertainty (bootstrap CI / sign test), and a stated scope. Cross-validate on
   instances not used to form the conjecture.
8. A "new" statement must survive a literature check and an adversarial audit
   before it is described as a candidate theorem.

## 3. Research routes (initial entry points — agents may split/merge/create)

* **M-A Graph theory & combinatorics** — optimal/local-optimum tour structure;
  symmetric difference of tours; alternating cycles; subgraph decomposition;
  move-generated equivalence relations and invariants; sufficient/necessary
  conditions for an edge or subpath to lie in an optimal tour; edges excluded by
  pure combinatorial arguments.
* **M-B Computational geometry** — point-set geometry vs tour structure;
  uncrossing, angle/lune conditions; Delaunay/Gabriel/RNG/β-skeleton/K-skeleton
  containment (and counterexamples); convex position; clusters, hulls, strips;
  geometric necessary conditions usable as candidate filters. Euclidean-only.
* **M-C Probability & statistics** — probability that an edge/subpath belongs to
  an optimal or near-optimal tour; dependence between elite solutions; edge
  frequency vs replacement cost/geometry/duality; hazard rates and predictability
  of search improvements; laws across instance families; falsifiable models.
* **M-D Dynamical systems & solution-space topology** — local search as a
  discrete dynamical system; basins of attraction, attractor counts, transition
  graphs, metastability, spectral gaps; perturbation operators and connectivity;
  exhaustive small-instance solution-space graphs.
* **M-E Mathematical programming & duality** — 1-tree/Lagrangian duals,
  α-nearness theory, reduced costs, LP/2-matching/blossom relaxations; valid
  certified edge-exclusion and pruning criteria; new dual-derived scores; exact
  small-n LP experiments; what dual information provably implies.
* **M-F Information theory & statistical physics** — structure entropy,
  mutual information between solutions, ensemble diversity measures; energy
  landscapes/barriers/metastability; large deviations of search; information-
  theoretic quality/potential functions and their predictive power.
* **M-G Open-ended mathematics** — spectral graph theory, matrix analysis,
  optimal transport, algebra, random processes, coding theory, complex networks,
  asymptotics (BHH-type constants), and other representations; report what they
  explain and what they fail to.
* **V Math review board** — independent proof checking, counterexample hunting,
  statistical/leakage audits, literature-novelty checks, and math↔algorithm link
  audits.
* **T Mathematical toolkit** — exact solvers/enumerators, local-optimum and
  basin experiments, geometry/statistics helpers, reference-tour tooling.
* **AUX (demoted)** — R1 scheduling, R2 block-LNS engineering, R4 large-n
  decomposition, R0 baselines: retained as auxiliary measurement/tooling. They
  may be queried opportunistically but are not primary research.

Registry: `research/registry.md`.

## 4. Research loop (per agent, repeated)

1. Read the current knowledge base (`registry.md` + relevant records; do not
   redo work already recorded — extend or attack it).
2. Choose a concrete mathematical object/phenomenon; define it precisely.
3. Write the Definition record; state a conjecture with a falsifiable prediction.
4. Try to prove it; write the derivation/proof attempt, marking gaps.
5. Test numerically: exact enumeration for small n, then larger instance
   families; look for counterexamples on purpose.
6. Diagnose failures; refine the statement, add assumptions, split it, or
   replace it. Record counterexamples.
7. Persist records and a lab notebook entry (`research/notes/Mx-...md`, append-
   only: what was tried, exact commands, results, dead ends).
8. Ask what the result implies for search/algorithm mechanisms; only then derive
   an algorithm record with the explicit derivation chain.
9. Report to Lead concisely: new records (IDs), refuted claims, obstacles, next
   questions, and any performance payoff measured.

## 5. Algorithm derivation standard

An `ALG-nnn` record must state: (a) the knowledge IDs it uses, (b) the
derivation from knowledge to mechanism, (c) the search obstacle it targets, (d)
mathematical assumptions/limits, (e) difference from LKH-3/EAX mechanisms, (f)
the controlled experiment that tests the mechanism alone (ablation against the
identical configuration without it), and (g) fair performance protocol
(`tsp/PROGRAM.md`). Algorithms may use certified theoretical bounds; they may
not read reference optimal tours.

## 6. Fusion and review

When independent routes produce substantive results, the Lead starts a fusion
agent that reads ≥3 routes' records and attempts a joint object/theorem/score
(e.g. combining cycle structure + dual reduced costs + edge-occurrence
probabilities). Adversarial reviewers must independently: re-derive proofs,
reproduce counterexamples, rerun statistics, check scope/assumptions, check
novelty against literature. A record may only move to `proved` after review.

## 7. Persistence rules

* Knowledge lives in files, not in context. Every agent must be able to resume
  from `registry.md` + its notebook.
* Notebook entries are append-only; records are updated in place with status and
  date changes.
* Shared toolkit code lives in `tsp/mathtools/` (owner: toolsmith; API documented
  in its README). Other agents propose extensions instead of editing others'
  tools.
* Computational budget is shared and finite: small-n exact experiments are cheap;
  declare heavy jobs and pin cores as instructed in each task. Do not run
  unbounded sweeps without a question they can answer.
* **Push at the end of every research round (repository rule, user-mandated
  2026-12-02).** A round is not finished until its commits are on
  `origin/master`. Procedure, in order:
  1. `git status --short` must show no uncommitted research output. If a lab
     agent was killed mid-write, triage its partial files first: commit what is
     finished and self-consistent, and either finish or explicitly mark the rest.
  2. `git add` the knowledge base, route files, notebooks, instruments and any
     summary/JSON artifacts; keep the heavy/regenerable paths listed in
     `.gitignore` out (`tsp/runs/`, `tsp/routes/*/data/raw/`, `tsp/routes/*/data/logs/`,
     `tsp/routes/*/data/tours/`, `vendor/builds/`).
  3. Commit with a message naming the round and its headline results.
  4. `git push origin master`, then confirm with `git status -sb` that the branch
     shows no `ahead` marker and `git log --oneline origin/master -1` is the new
     commit.
  5. Record the pushed commit hash in `research/notes/lead-log.md` together with
     the round summary, so the next session can tell whether the last round was
     actually archived.
  Never leave a completed round uncommitted or unpushed; a session can end at
  any time and unpushed work is lost work.

## 8. Reporting cadence

Each lab sends the Lead a concise report (≤50 lines) at the end of its first
work block (roughly 60–90 min) and then per substantive advance: records
created/updated with IDs, claims refuted, obstacles, next mathematical questions,
performance signals if any. The Lead maintains the registry, starts fusion and
review agents, and keeps the knowledge dependency graph current.
