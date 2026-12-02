# METHOD_REGISTRY_ROUND4 — method families of Round 4

One entry per *method family*, not per experiment. A family is a way of making a
solver decision, stated so that two routes studying it can be recognised as the
same. Every entry carries the current strongest evidence and the smallest thing
that would move it. Update on every handoff; the Lead reconciles duplicates.

Legend: Evidence = strongest grade present (HYPOTHESIS/EMPIRICAL/REPLICATED/
PROVEN/FALSIFIED). Status = explore / active / stalled / merged / dead.

## MF-00 — Pre-Round-4 families (kept for reference, all status dead or aux)

| id | family | core idea | evidence | status |
|---|---|---|---|---|
| MF-00a | anytime scheduling | re-allocate trial budget over time | EMPIRICAL negative (R1) | dead |
| MF-00b | exact block LNS | solve exact segment sub-problems | EMPIRICAL 0 ppm (R2) | dead |
| MF-00c | hierarchical decomposition | solve on contracted instances | EMPIRICAL negative (R4) | dead |
| MF-00d | candidate injection | feed extra candidates to LKH | instrument (R6) | aux |
| MF-00e | stall-detect + restart | react to stagnation | EMPIRICAL negative (M-F/M-b) | dead (budget-dependent) |

## MF-01 — Feature-guided candidate ordering (ranking)

Core idea: replace or re-order LKH's candidate list by a score f(edge, local geometry/duals/statistics). Mathematical object: a deterministic function on local point configurations.
- Known literature: α-nearness (LKH), Delaunay/β-skeleton filters, NeuroLKH (dense GNN, inference cost large).
- Key expression: `s(e) = f(δ, α, rank, q_ij, radial rank, hullness, …)`.
- Current evidence: **CLOSED (block 1)**. Admission saturation at k≥5
  (E4-RK-001, independently E4-AUX-001: 94-100 % of the ceiling, 96-100 % of
  optimal-tour edges kept by plain kNN). Ordering inside LKH is at seed-noise
  level (`ResetCandidateSet.c:22-33` re-sorts by (Alpha,Cost) every trial; the
  Lead's `R4_CAND_ORDER` probe changes nothing measurable; DU's distance-order
  probe likewise neutral).
- Failed: R6 random augmentation; learned admission at k≥5; array reordering.
- Survivor: compressed sets (k = 1-2), where the kNN ceiling drops to 0.715
  (pr1002) — the only regime with slack.

## MF-02 — Geometric admissibility filters (pruning)

Core idea: rules that *prove* a pair of edges (or a sub-path) cannot be in the optimum / cannot support an improving move. Object: local geometric predicates.
- Known: proper crossing ⇒ strict improvement (T-MB-005); β-lune soundness at β ≤ √2 (T-MB-002). Both exclude **pairs of edges given a target**, not a single edge, hence not directly usable as a candidate filter.
- Research question: can a *single-edge* or *path* predicate (e.g. admissible pairings over a window of k consecutive vertices) prune candidate moves without losing any improving and, better, any optimal-containing move?
- Evidence: ____

## MF-03 — Dual/mathematical tightness features (α, forced penetration, cuts)

Core idea: features from the Held–Karp Lagrangian/α-nearness, forced-edge penalties, and SEC/matching imagery exposed to the learning model and/or used as a direct score.
- Known: α-nearness definition in `vendor/lkh3-official/SRC/CreateCandidateSet.c`; forced join/split predicates.
- Research question: cheaper and better α proxies.
- Evidence: **CLOSED (block 1, DU)**. Restricted α on an 8-NN subgraph is the
  *worst* proxy for LKH's own list (recall .849 vs distance .941) because it is
  the dual of the wrong programme (L4-DU-001: α is a leaf weight of a
  weight-preserving tree, α + pathmax = r^π); a sound local/price surrogate
  cannot be α-shaped at all, since prices cancel on cycles (L4-DU-002). LKH's
  α threshold never binds (100 % of pairs pass MaxAlpha): the list is decided by
  MAX_CANDIDATES alone. Also measured: LKH's evaluated α is a *connected
  sub-path* maximum via Dad pointers, not the textbook pair path maximum
  (agreement ~1e-5).
- Surviving lever: `R4_ASCENT_FRAC` (ascent budget), see the Lead's sweep:
  plateau in [0.15,1.0] of the budget at n≈1.3-2.4k, cliff below 0.1 on
  clustered geometry.

## MF-04 — Joint (multi-edge) exchange evaluation

Core idea: evaluate a candidate *set* of edges (a closed alternating cycle/trail of ≥ 2 k-opt moves) with a bound instead of per-move gain sums. Object: the gain identity (L-MA-001) and cycle-exchange domains (L-MA-003 thresholds).
- Research question: a sound joint lower bound on the completion cost of an exchange, and whether "profitable pairs of individually unprofitable moves" (k-opt chained improvements) occur with enough frequency and predictability in real LKH traces.
- Evidence: ____

## MF-05 — Long-horizon value of a move (QV)

Core idea: rank moves by expected future improvement Q_H(s,a), not immediate gain g(s,a).
- Research question: does any feature of (s,a) other than g predict the *future*; do low-gain moves with high future value exist; how much budget does a perturbation deserve.
- Evidence: ____

## MF-06 — Landscape/long-run control (LS)

Core idea: state features that identify low-quality basins; redirect budget, kick size, or acceptance accordingly.
- Known negative: stall detection + restart no gain at n=1k–2.4k, 60 s (M-F).
- Evidence: **CLOSED (block 1, LS)**. Pre-registered falsifier fired: 5 causal
  state features give AUC 0.847 vs 0.812 for elapsed trial fraction alone, paired
  bootstrap Δ = +0.025 [−0.088, +0.120], worse on 4/6 instances. Also corrected
  the inherited picture: the last-improvement fraction is heavy-tailed (median
  0.08–0.38, max 0.94, 3/16 improve after 0.5T) — not "by T/2".
- Survivor: repeat-detection (O4-LS-001) as the only state channel that survives
  the exchangeability argument; unmeasured.

## MF-07 — Reference-solution reverse engineering (RE)

Core idea: learn from optimal/near-optimal tours what properties genuine sub-paths have (e.g. ladder structure, segment optimality, k-opt stability), then convert into penalties/rewards in the search.
- Literature: Karp–Steele, backtracking optimum-tour generation.
- Research question: are optimal tours composed of *locally optimal sub-paths* (windows of length k, segments between backbone points) at a rate higher than near-optimals — and does rewarding segment-stability improve a solver?
- Evidence: ____

## MF-08 — Recombination / population solvers (SD)

Core idea: EAX/GPX2/IPT-style crossover, multiple populations, path relinking.
- Known: GA-EAX is strong at small n (=optimum on eil101/pr1002 quickly) and O(n²) memory-limited; LKH's IPT* and GPX2 exist in this repository's source.
- Research question: can learned or structural recombination (e.g. IPT restricted to *candidate-based* compatible edge sets, with a provable non-negative assembled-cost condition) beat LKH's own trial-only search at equal budget?
- Evidence: ____

## MF-09 — Attribution and automatic algorithm design (AT)

Core idea: decompose solver performance into component contributions (Shapley, random ablation) to direct future search.
- Research question: a cheap, unbiased estimator of component Shapley value over instance suites, and use of the result to allocate research effort.
- Evidence: ____

## MF-10 — Evaluation science (EV)

Core idea: the measurement layer everything depends on.
- Evidence: frozen suites + baseline protocol; see `research/solver-discovery/evaluation/`.

## Ledger of duplicates found by the Lead

(none yet)
