# B9 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B9-*.md`,
`research/knowledge/K6-B9-*.md`, `research/hypotheses/H6-B9-*.md`,
`research/routes/B9/`, `tsp/routes/r6_b9/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** statistical physics, probability and complex systems

## Seeds (not a ceiling — add what you find)

- Simulated annealing, threshold accepting, adaptive cooling schedules
- Parallel tempering / replica exchange; simulated tempering; population annealing with resampling
- Sequential Monte Carlo, particle filters, importance sampling, resampling schemes
- Cross-entropy method; estimation-of-distribution algorithms (EDA); probabilistic model building
- Basin hopping; monotonic sequence basins; disconnectivity graphs / energy landscape analysis
- Extremal optimisation; tabu search; breakout method; record-to-record travel
- Belief propagation, survey propagation, cavity method, 1-step RSB
- Wang–Landau, umbrella sampling, free-energy estimation, large-deviation sampling
- Ant colony optimisation and pheromone-based construction
- Genetic algorithms, recombination operators, population diversity control
- MCMC convergence diagnostics; effective sample size; autocorrelation
- Random-graph models and configuration models for instance generation

## Questions that must be answered somewhere in your report

1. **Population annealing** keeps a weighted population and resamples by cost. At a fixed trial budget, is a resampled population better than independent LKH restarts? The mechanism (variance reduction by resampling) is absent from LKH's design.
2. **Replica exchange** across temperatures lets a cold replica borrow structure from a hot one. LKH has one temperature (acceptance rule). What is the correct transfer at fixed budget — and does it need multiple full tours in memory (cost)?
3. The **cross-entropy method** builds a distribution over edges and iterates. Round 4 closed *learned candidate ranking*; is a cross-entropy edge distribution a different object (it changes the *sampling* of tours, not the ranking of edges)?
4. **Disconnectivity graphs** are a hierarchy of basins. `E5-A7-001` gives exact barriers between optima. Does the landscape's basin hierarchy predict which perturb-and-descend moves pay, better than trial-gain history?
5. What is the correct **null model** for "this feature predicts search success"? M-F built tie- and stop-aware record-order tests; does any new physics-inspired statistic need the same treatment before it can be believed?
6. Ant-colony pheromone is a *memory of good edges with evaporation*. LKH's α is static. Is evaporating pheromone a cheap dynamic replacement for α that does not re-open the closed candidate-ranking line?

## Boundary — these belong to another route, do not duplicate

- Record-order hazard statistics and entropy conventions → M-F (closed; cite).
- Basin connectivity and barrier computation → M-D (closed; cite).
- ML-based distribution learning → B10; you own the probabilistic-model *mechanism*.
- Multiscale numerical solvers → B4.
- SAT local search → B8.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `research/notes/mf-inf.md` — M-F: record-order hazard law with tie- and stop-aware nulls; the old law and age verdict are **not established**; entropy conventions (marginal vs joint) matter.
- `research/notes/md-dyn.md` — M-D: basin connectivity, K(n), barrier heights, directed vs undirected transitions.
- `C-MF-002` replica overlap concentration; `C-MF-003` age is not a state variable (refuted).
- `E5-A7-002` — zero-gain exit vs double bridge at matched move count: 0.553 vs 0.124 return probability.
- `E5-A5-001` — coarse-scale structure empty at 2-opt optima.
- EAX (`tsp/baselines/eax/`) is a population method already measured: it cannot beat LKH at equal quality in the measured cells and is O(n²) memory. Any population proposal must explain why it escapes EAX's fate.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
