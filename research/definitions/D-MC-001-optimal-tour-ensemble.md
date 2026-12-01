# D-MC-001 — Optimal-tour ensemble and edge-occurrence probability

- **Type:** Definition
- **Route:** M-C
- **Owner:** struct-stats
- **Date:** 2026-12-01
- **Status:** numerically-supported (definition; estimator bias open)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] (standard probability language applied to TSP optimal-set; no external source claimed)
- **Review:** unreviewed
- **Dependencies:** none

## Statement

Let I be a symmetric TSP instance with node set V (|V|=n), edge set E,
edge lengths c_e, and optimal length L*. Define the **optimal-tour set**
OPT(I) = { T ⊆ E : T is a Hamiltonian cycle and c(T) = L* }, and
m = |OPT(I)|. If m ≥ 1, define the **optimal-tour ensemble** as the uniform
random variable T ~ Uniform(OPT(I)) (each optimal tour, as an edge set, equally
likely; note tours are undirected/unoriented). Define for every e ∈ E the
**edge-occurrence probability**

  p_e = Pr[e ∈ T] = f_e / m,   f_e = #{T ∈ OPT(I) : e ∈ T}.

Consequences (elementary, exact): Σ_e p_e = n; p_e ∈ {0} ∪ (0,1] ∪ {1};
e is *universal* iff f_e = m, *uncertain* iff 0 < f_e < m. For iid T1,T2:
E|T1∩T2| = Σ_e p_e² and E|T1△T2| = 2(n − Σ_e p_e²).
**Edge entropy** H = −Σ_e [p_e ln p_e + (1−p_e) ln(1−p_e)].
**Near-optimal ensemble** at budget θ: the law of one independent LKH-3 run
(default configuration, uniform seed) at wall-clock budget θ; the plug-in
estimator from k runs is p̂_e^{(k)} = k^{-1} Σ_{i≤k} 1[e ∈ T_i].
**Single-optimum estimator**: 1[e ∈ T0] for one fixed optimal tour T0.

## Assumptions

Symmetric TSP; OPT(I) nonempty (always, finite instance); no assumption on
metric (the definitions are combinatorial); for the LKH ensemble, an implicit
"independent random seed, fixed budget, default config" sampling protocol;
sampling distribution of LKH over local optima is NOT uniform over OPT and its
bias is unknown (stated as an open estimator assumption).

## Motivation

Feeds (i) candidate-set evaluation (probability that a fixed edge set covers an
optimal tour), (ii) R5-style recombination (which edges can be recombined), and
(iii) the programme-mandated methodological question "single optimal tour vs
all optimal tours". Also gives well-defined RVs for conjectures C-MC-*.

## Derivation

Definitions and the two elementary identities only. Proof of E|T1∩T2| = Σp_e²:
linearity of expectation over edge indicators, no independence needed. First
moment of p̂_e^{(k)} is the ensemble probability if runs are i.i.d.; bias under
LKH protocol is not identified (open, see Open Questions).

## Evidence

- Ground-truth machinery: `tsp/analysis/struct/allopt.c` — Held–Karp DP with
  path counts + backtracking enumeration of all optimal tours, validated against
  brute-force enumeration on 20 random instances n≤8 (cell counts and optimal
  cost exactly equal). Enumeration cap 400 tours; exact counts up to 10^15.
- Exact Delaunay graph used later: `counterexamples.py delaunay_graph`, validated
  20/20 against LKH's own `delaunay()` on random n=20–60.
- No empirical p_e results are claimed here (definition record).

## Counterexamples

None applicable (definition). Estimator counterexample: a single optimal tour
T0 assigns 1[e ∈ T0] to exactly n edges; when OPT(I) is large this is a
high-variance estimator of p_e — reasons are recorded in X-MC-001's discussion
and Open Questions.

## Status

numerically-supported (definition is standard; estimator bias unquantified).
2026-12-01.

## Dependencies

none (elementary probability). Supports E-MC-001, E-MC-002, C-MC-001.

## Implications

- Any "edge confidence" used by a candidate/pruning mechanism must distinguish
  p_e = 1 (necessary edges) from p_e < 1 (choice); a single optimal tour
  conflates them.
- Candidate-set coverage should be measured against the *union* of OPT(I), not
  one optimum (E-MC-001 uses near-optimal ensembles for this reason).
- For search: the quantity Σ_e p_e² bounds expected overlap of two independent
  optimal tours; it is the natural baseline for recombination gains.

## Open Questions

1. Estimator bias of p̂_e^{(k)} when tours are drawn by LKH rather than uniform
   on OPT (importance-weighting unknown).
2. Growth of E[m] with n (optimal-ensemble size distribution).
3. Whether p_e is a sufficient statistic for higher-order edge co-occurrence
   (dependence, see planned records).

## Review Notes

(vacant — for V)
