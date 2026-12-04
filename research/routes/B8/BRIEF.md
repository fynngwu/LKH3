# B8 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B8-*.md`,
`research/knowledge/K6-B8-*.md`, `research/hypotheses/H6-B8-*.md`,
`research/routes/B8/`, `tsp/routes/r6_b8/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** constraint solving, SAT, compilers and program optimisation

## Seeds (not a ceiling — add what you find)

- CDCL: unit propagation, watched literals, 1-UIP conflict analysis, learned clauses
- Branching heuristics: VSIDS, EVSIDS, LRB, phase saving, chronological backtracking
- Restart policies: Luby, glucose-style EMA/LBD triggers, universal restarts
- Clause database management: LBD, tiered deletion, clause minimisation
- Preprocessing/inprocessing: variable elimination, subsumption, bounded variable addition, vivification
- Incremental solving: assumptions, unsat cores, proof logging (DRAT), cube-and-conquer
- MaxSAT, SMT, answer-set programming; optimisation via repeated SAT calls
- Local search for SAT: WalkSAT, probSAT, breakout method
- Constraint propagation: arc consistency, all-different, circuit, cost-based filtering
- Memoisation and transposition tables; hash-consing; dynamic programming with dominance
- E-graphs, equality saturation, rewrite systems, extraction of optimal programs
- Superoptimisation, peephole search, profile-guided optimisation
- Register allocation as graph colouring; instruction scheduling as sequencing
- Compiler phase ordering as a search problem (itself TSP-shaped)

## Questions that must be answered somewhere in your report

1. What is a **conflict** in TSP local search, precisely enough to learn from? A failed 2-opt move is not a conflict; a *pair of edges that cannot coexist in any improving tour* might be. Is there a sound clause form, and if not, what is the strongest sound approximation (a nogood over a small edge set verified by exhaustive local check)?
2. VSIDS decays activity and keeps recently-useful variables hot. LKH's candidate scores are static. Is there a **dynamic activity score over edges or over moves** that is cheap to maintain and beats the static ordering — given that Round 4 found static re-ranking at seed-noise level?
3. **Phase saving** remembers the last assignment. Is there a TSP analogue (remember the last successful move direction / kick type per region) with measurable effect?
4. Restart schedules: LKH restarts on stagnation with a fixed rule. Luby/glucose restarts are *proven* good for SAT. What is the correct transfer — the schedule, the trigger statistic (LBD analogue), or the interaction with clause learning?
5. E-graphs compactly represent many equivalent programs. Is there an e-graph-like structure that represents many *equivalent tours* (same cost, different order) compactly enough to search the plateau (`E5-A7-001` says optima are 3 edges apart but not zero-gain connected)?
6. Register allocation's graph colouring is degree-constrained assignment; TSP is degree-2 assignment plus connectivity. Does the colouring literature's *spilling* heuristic (which nodes to relax) map to which nodes to let LKH's patching handle?

## Boundary — these belong to another route, do not duplicate

- CP propagation for the `circuit` constraint → B3 (you own clause learning, activity, restarts, e-graphs).
- Memoisation as an HPC technique → B12.
- Local search metaheuristics (tabu, breakout) → B9.
- ML-guided branching (learned heuristics) → B10.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `E5-A7-001/002/003`, `T5-A7-001` — exact zero-gain census, matched-move-count migration, single cost level, exact minimax barriers. The plateau is real and *not* zero-gain connected.
- `E5-A6-002` — differences are single alternating cycles; no cut vertices. A clause over an edge set would have to be about that cycle.
- `research/notes/r1-anytime-scheduling.md` — stall-triggered restarts negative; the *trigger statistic* was crude, which is exactly the gap a LBD analogue would fill.
- `F4-LS-002` repeat detection, `F4-QV-001/002` kick closure separation — measured features, seed-noise level.
- `E4-RK-001`, `E4-AUX-001` — static candidate ranking closed; a *dynamic* activity score is not covered by that negative, but must beat the static ordering by more than seed noise.
- `X5-A5-002` integrity alarm H and `notes/tool-mathtools.md` alarm I — check any instrument you reuse for identity-returning descriptors.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
