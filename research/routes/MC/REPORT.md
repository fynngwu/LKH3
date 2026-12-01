# M-C — Probability & statistics: incremental results report

Route: M-C (`research/registry.md`), owner struct-stats. Date 2026-12-01.
Notebook `research/notes/mc-prob.md`; code `tsp/analysis/struct/`; raw data
`/tmp/r3/`. Status: first work block, session interrupted by a scheduled pivot;
results below are file-first and reproducible but partly partial (marked).

## 1. Definitions and formulas (published as D-MC-001)

For a symmetric TSP instance I with edge set E and optimal-tour set
OPT(I) = {T : T optimal Hamiltonian cycle, edge set}, m = |OPT(I)|:

- **Optimal-tour ensemble:** T ~ Uniform(OPT(I)).
  Edge-occurrence probability `p_e = Pr[e ∈ T] = f_e / m`,
  f_e = #{T ∈ OPT(I) : e ∈ T}.
- **Uncertainty:** uncertain edge iff 0 < f_e < m; universal iff f_e = m.
- **Overlap:** for iid T1,T2 ~ Uniform(OPT(I)),
  `E|T1∩T2| = Σ_e p_e²`, `E|T1△T2| = 2(n − Σ_e p_e²)`.
- **Edge entropy:** `H = −Σ_e [p_e log p_e + (1−p_e) log(1−p_e)]` (nats).
- **Single-optimum bias:** the estimator `1[e ∈ T0]` for a fixed optimal tour T0
  has E = p_e but variance p_e(1−p_e); probability that it is wrong for an
  uncertain edge is p_e (if T0 contains e) — reported as a methodological
  requirement, not yet quantified on data.
- **Near-optimal ensemble:** T_θ from one independent LKH-3 run at wall budget θ
  (default config, seed uniform); `p̂_e^{(k)} = (1/k) Σ_i 1[e ∈ T_i]`.
- **Edge rank:** for integer TSPLIB distances, directed rank of v w.r.t. u is
  `rank_uv = #{w ≠ u : (d(u,w), w) < (d(u,v), v)}` (lexicographic tie-break);
  `minrank = min(rank_uv, rank_vu)`, `maxrank = max(...)`; `d/nn1` = edge length
  over min first-NN distance of its two endpoints.

## 2. Verified claims with evidence

### E-MC-001 — edge-rank law of near-optimal tours (complete)
10 dev instances, verified best LKH tour each (costs recomputed by us; TSPLIB
optima reproduced). Fractions over n tour edges:

- `minrank ≤ 0` : 0.564 (eil101) … 0.591 (fnl4461); **range 0.564–0.591** over
  all 10 instances incl. grid, clustered, TSPLIB.
- `minrank ≤ 1` : 0.819–0.877; `minrank ≤ 2` : 0.913–1.000 (eil101 = 1.000).
- `maxrank ≤ 5` : 0.897–1.000; `maxrank ≤ 10` : 0.956–1.000.
- Clustered instances contain rare long bridge edges with huge rank
  (maxrank 268 c1k, 89 c5k, 71 pr1002) → any fixed-k candidate set (k=5) cannot
  represent 4–14% of such tours' edges; jittered grid g1k misses 0.
- `d/nn1` median 1.09–1.55, 95th pct 1.5–7.6.
Evidence: `/tmp/r3/edge_rank_summary.json`; computed by
`graphs.knn_ranks` + `tspio.tour_edges` (command in notebook §0).

### E-MC-002 — near-optimal ensemble (LKH seeds) statistics (partial)
Independent LKH-3 seeds, same instance/budget, pairwise common-edge statistics:
u1k, c1k: all 10 tours identical (symmetric difference 0, Jaccard 1.0);
g1k: mean symdiff 35.3/1000 (max 150); pr1002: 3.6/1002; eil101: 12.9/101 but
**all 10 runs optimal** (multiple optimal tours); u5k (8 seeds, 90 s): mean
symdiff 273/5000 = 5.5%, cost spread 0.04%. Data: `/tmp/r3/tours/`;
`backbone.py`. Full scaling fit / CIs pending.

### Local-optimality structure (auxiliary finding, complete)
Exact fixed-endpoint segment DP over all interior orderings, m ∈ {8,10,12,14},
on verified converged best tours: **0 improvable windows** for eil101, u1k, c1k,
g1k, pr1002, u5k. Tied optimal reorderings per window occur in 27–52% of eil101
windows (multi-optimum/degeneracy); 0% elsewhere. Evidence:
`/tmp/r3/local_structure.json`; code `local_structure.py`, `segdp.c` (validated).

### X-MC-001 — optimal tours are not subgraphs of the Delaunay/Gabriel/RNG graphs
Exhaustive Held–Karp on 300 random integer instances per n, exact Delaunay graph
(validated 20/20 against LKH), Gabriel/β=1.5/RNG tests. P(optimal tour contains
a non-Delaunay edge): n=8: .017, 9: .080, 10: .070, 11: .077, 12: .113.
Whenever non-Delaunay it is also non-Gabriel/non-RNG. Concrete unique optimum
(n=8, cost 2448, brute-force verified) at X-MC-001.

## 3. Pending / interrupted (do not overclaim)
- Optimal-tour ensemble ground truth (#optima, Σp², symmetric-difference cycle
  lengths) — enumerator `allopt.c` validated vs brute force, run `optensemble.py`
  was killed mid-run; no results published yet.
- Search-process record-law test: 12 TRACE_LEVEL=2 trial sequences collected
  (`/tmp/r3/traces/`), unanalysed. Preliminary on one log: u1k seed1, 1000
  trials, 2 improvements (harmonic i.i.d. expectation H_1000 = 7.49), both in
  trials 1–2 → motivates C-MC-001.
- Out-of-sample logistic model for p_e: not started.
