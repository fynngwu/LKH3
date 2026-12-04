# B10 — route brief (Round 6, CDM)

**Read first, in this order:** `AGENTS.md` → `research/ROUND6_CHARTER.md` →
`research/domains/PRIOR_COVERAGE.md` → `research/RESEARCH_STATE_ROUND6.md` →
`research/templates/{TECHNIQUE_PROFILE,DOMAIN_REPORT,TRANSFER_HYPOTHESIS}.md`.

**Write scope:** `research/domains/B10-*.md`,
`research/knowledge/K6-B10-*.md`, `research/hypotheses/H6-B10-*.md`,
`research/routes/B10/`, `tsp/routes/r6_b10/`. Nothing else. Do not commit.

**Deliverables:** (1) domain report 150–300 lines; (2) 10–14 technique profiles,
all 15 sections, ≥4 deep dives; (3) 2–3 transfer hypotheses; (4) `REPORT.md` +
`HANDOFF.md`; (5) append your rows to `research/knowledge/INDEX.md` and
`research/hypotheses/INDEX.md`.

**Domain:** machine learning, information retrieval and algorithm selection

## Seeds (not a ceiling — add what you find)

- Algorithm portfolios: SATzilla-style feature-based selection, per-instance scheduling, parallel portfolios
- Automated algorithm configuration: SMAC, irace, ParamILS, racing, Hyperband/BOHB
- Bayesian optimisation; surrogate models; Gaussian processes; expected improvement
- Contextual bandits, EXP3, UCB, Thompson sampling for online algorithm choice
- Learning to rank (closed for candidates — do not redo; the *selection* use is open)
- Meta-learning: learn-to-learn, transfer across instance families, few-shot
- Instance embeddings: graph kernels, spectral embeddings, feature hashing, autoencoders
- Mixture of experts, gating networks, dynamic algorithm switching
- Active learning for expensive experiments; experimental design
- Locality-sensitive hashing, HNSW, IVF, product quantisation, approximate NN search
- Feature selection, feature cost accounting, cheap-vs-expensive feature ladders
- Conformal prediction / calibrated uncertainty for performance prediction
- Decision trees, rule lists, small interpretable models (preferred over deep models)
- Performance prediction and survival analysis of runs

## Questions that must be answered somewhere in your report

1. With a library of specialist solvers (to be built), what is the **ideal-selector upper bound** per instance class, and how much of it is reachable with ≤10 cheap features? Specify the estimator and its cost.
2. Which features are *cheap* (O(n log n), <1 % of budget) and predictive? Coordinate with S1's taxonomy; do not invent features S1 already measures.
3. Is mid-run **switching** (contextual bandit over trial outcomes) better than a static per-instance choice? What is the exploration cost, and does it fit in a 60 s budget?
4. Round 4's negative was about ranking candidates *inside* one solver. Is algorithm *selection* across solvers subject to the same saturation, and what evidence would distinguish the two?
5. Approximate NN search (HNSW/LSH) is how IR handles billion-scale retrieval. Does an ANN index give a better candidate set at n=50k than a KD-tree or a grid — measured on recall of near-optimal tour edges?
6. What is the honest cost of the selector itself (feature extraction + model), and at what budget does it stop being worth it? Give the break-even formula.

## Boundary — these belong to another route, do not duplicate

- Candidate ranking inside LKH → closed (Round 4); do not re-open.
- Instance features and their computation → S1 (you consume, you do not re-implement).
- Spectral embeddings as *graph* methods → B2.
- ANN as a *geometric* data structure → B1 (you own the IR/ANN systems view and the recall measurement).
- Statistical-physics sampling → B9.

## Prior-coverage hooks (read the linked records before claiming novelty)

- `E4-RK-001`, `E4-AUX-001` — candidate admission saturated at k≥5; ordering at seed-noise level; learning candidates closed.
- `research/notes/lead-round4-candidates.md` — "within-instance rank normalisation is mandatory; `rank:ndcg` degenerates on all-positive groups; EXPLICIT instances (pa561, si535, si1032, si175) have no usable coordinates".
- `F4-*` (≈30 feature records) — a large measured feature set at seed-noise level; reuse the *measurement protocol*, not the features.
- `E5-A5-001` — spectral energy failed as a predictor; beware "predictor looks plausible, is worse than edge count".
- Harness splits (`tsp/harness.py` `SUITE`): dev = eil101, pr1002, pr2392, pcb3038, fnl4461, u1k, u5k, c1k, c5k, g1k; val = att532, vm1084, rl5915, pla7397, u20k, c20k, m5k; **test = brd14051, u10k, c10k, g10k, m10k, u50k (frozen)**.
- `research/algorithm_eval_protocol.md` — preconditions, controls, reporting.

## Optional probe

At most one ≤2-minute single-process probe on ≤3 dev instances, only if it
changes a ranking. No LKH timing runs. Record command + artifact or write "no
probe".
