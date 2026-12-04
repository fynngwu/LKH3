# K6-B9-003 — Cross-entropy over edge distributions, as a tour *sampler*

- **Domain:** statistical physics / stochastic optimisation (cross-entropy method)
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (CE method); research-frontier (as a TSP sampler)
- **Modules:** INIT, CAND, MEMORY
- **Scores:** gain=3 match=3 scope=3 overhead=3 difficulty=4 maturity=5 novelty=2 cheap=4 → priority=10
- **Sources:**
  - <https://arxiv.org/abs/1503.01842> (Benham, Duan, Kroese, Liquet, *CEoptim: Cross-Entropy R Package for Optimization*) — Algorithm 1 (elite quantile, MLE on elites), Remark 1 parameter smoothing v_t = α ṽ_t + (1−α) v_{t−1} and the "0 or 1 can no longer change" degeneracy, Remark 3 rarity 0.01–0.1 and N_e ≈ 10d, §3.2 categorical update p_ij = elite frequency, stopping at "all p_ij within ε of 0 or 1". Read as PDF in this session.
  - <https://cran.r-project.org/web/packages/CEoptim/index.html> and <https://cran.r-project.org/web/packages/CEoptim/DESCRIPTION> — version 1.3, `License: GPL (>= 2.0)`.
  - <https://arxiv.org/abs/2003.11902> — MMAS + 2-opt construction capability (the ACO construction this record's sampler resembles but whose learning rule it does not copy).
  - local `research/knowledge/` — E4-RK-001 / E4-AUX-001 are cited by ID from PRIOR_COVERAGE §B10 (learnt candidate *ranking* is closed); not re-read in this session beyond the prior-coverage table.

## 1. Origin problem and history
*[LIT]* The CE method is a model-based stochastic optimiser: it adapts a parameterised sampling distribution toward a rare-event region defined by a level γ, by repeated maximum-likelihood updates on the *elite* samples below γ. It was developed for rare-event simulation and then for combinatorial optimisation; CEoptim exposes it for continuous, discrete, mixed and constrained problems `[LIT]` 1503.01842 abstract. Its known weakness is structural to its own mechanism: independent-component models cannot encode a constraint (for TSP, that the sample be a tour), and once a component probability reaches 0 or 1 it is frozen `[LIT]` Remark 1.

## 2. Core mechanism and data structure
*[LIT] for the algorithm; [HYP] for the n×n adaptation.*
Algorithm 1 (verbatim structure): pick rarity ε (0.01–0.1 typical), N_e = ⌈εN⌉, initialise v_0; each iteration sample N iid draws from f(·;v_{t−1}), score them, set γ_t = the N_e-th smallest score, solve max_v Σ_k 1{S(X_k) ≤ γ_t} ln f(X_k; v). For a categorical vector this is p_ij ← (number of elites with component i = j)/N_e `[LIT]` §3.2 / Eq. 5. Smoothing v_t = α ṽ_t + (1−α)v_{t−1} with 0 ≤ α ≤ 1 is needed "especially for the multivariate Bernoulli case where, once a success probability reaches 0 or 1, it can no longer change" `[LIT]` Remark 1; the R default is `smoothProb = 1` (no smoothing) — the default is the degenerate one.
TSP adaptation (the only admissible form here):
- **Parameter object = a vector over *candidate edges* only**, length m = k·n (k = 10), not over the n² adjacency matrix: d = n² is impossible for elites (N_e ≈ 10d) and the n² object is the closed "learned edge ranking" line. The sampler is over the *candidate graph*, and the output is a distribution on its spanning structures.
- **Sampling a tour from Q:** sample a spanning tree of the candidate graph with a Wilson/Gumbel sampler using weights log p_e (O(n) tours per draw, O(n α) with α inverse-Ackermann), then close the tree by a cheapest-walk. Alternative, cheaper: α-proportional nearest-neighbour tour construction with p_e as the transition weight (this is the same object as ACO's construction, but the *learning rule* here is elite-MLE, not pheromone deposit).
- **Elite update:** keep the top ε of sampled tours by length; p_e ← smoothed frequency in elites. m = 10n parameters need N_e ≥ 10m = 100n samples per iteration by the paper's rule of thumb `[LIT]` Remark 3 — at n=1000 that is 10⁵ tours per iteration, each O(n log n) → this is the cost that decides whether the method exists, not the algorithm.
- **Stopping:** all p_e within ε of 0/1 `[LIT]` §3.2.

## 3. Why it wins
*[LIT]* The CE update is the MLE of the reference parameter under the elite set, which is the same as one importance-sampling step toward the rare event {c(X) ≤ γ}; when γ approaches the optimum, the CE distribution concentrates its mass near the optimiser `[LIT]` §3.1 discussion. *[HYP]* For TSP the win is not optimisation — sampling tours from a learned distribution does not compete with LKH — but **variance of the seed set**: the samples are *correlated in a controlled way* (they share high-p edges), which is exactly the property a restart stack or a population wants, and the programme's `C-MF-002` shows LKH's own ensembles collapse to N_eff ≈ 1, i.e. the restart stack has no controllable distance structure. CE supplies one.

## 4. Complexity
*[LIT]* Update O(N_e·n) per iteration; sampling O(N·n) per iteration with a linear-time tree sampler; memory O(m) = O(kn) for the parameters plus O(N) tours if they are kept. Constants that matter: N_e ≈ 10d rule ⇒ N ≈ 100n per iteration for d = kn (≈ 10⁵ tours at n=1000); that is the whole budget of a 20 s LKH run spent on one iteration.

## 5. Implementations
- CEoptim 1.3 (R), `License: GPL (>= 2.0)` (DESCRIPTION read) — reference for the update rules and smoothing, not usable at scale (R, dense categorical vectors) and not a TSP sampler.
- No Python CE-for-TSP package was verified: the PyPI name `ceoptim` returned HTTP 404 from the JSON API in this session, so no Python port is claimed.
- Re-implementation cost: ~150 lines (weights, elite selection, Wilson sampler), plus the α-proportional constructor.

## 6. Preconditions and known limitations
1. Independent-component sampling cannot produce a feasible object — here, a tour `[LIT]` (the paper handles this by choosing a parameterised *mechanism*; for TSP the mechanism is the tree sampler).
2. Degeneracy: without smoothing the distribution freezes `[LIT]` Remark 1.
3. Sample-size rule N_e ≈ 10d forces N ~ 100n per iteration — the method is affordable only when n is small or when the elite set is built from *existing* LKH tours (see §10).
4. Euclidean geometry is not represented: p_e learns from costs, so the learned distribution inherits whatever bias the sampler has.

## 7. TSP sub-problem match
INIT (the seed tours), CAND (weights over candidate edges, but as a sampling weight, not an admission score), MEMORY (across iterations). **Not** LOCAL, **not** SELECT.

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only.** Whole-algorithm transfer fails at the sample-size rule. What survives: the elite-MLE over a low-dimensional edge distribution (candidate edges) and the smoothing/averaging of the parameter.

## 9. Target instance families
Clustered and mixed instances at n 1k–2k, where a seed-tour distribution with controllable distance has the most room; uniform is the control (C-MF-002 says uniform restarts collapse).

## 10. Integration with LKH or our stack
Two admissible interfaces: (a) **offline**: build the elite set from the tours LKH already produces (tour files of an existing ensemble run), apply one (or two) smoothed CE updates, and use the resulting p_e to weight the restart seeds; (b) **online**: a sampler stage that produces 50–200 seeds at 1–2 % of the budget. Both are wrappers; neither touches LKH's candidate admission (closed line).

## 11. Expected gain and its source
*[HYP]* Predicted: among 50 CE-sampled seeds, the best LKH-after-100-trials result beats the best of 50 iid random seeds by 0.2–1 % on clustered instances, and the between-seed mean overlap q̄ lies strictly between the iid-restart value and 1 (C-MF-002's degenerate regime). Source: the seed distribution's between-cluster mass is a learned statistic, not a random one.

## 12. Expected cost
Offline path at n=1000, |elite| = 200 tours: O(200·n) to accumulate p_e and ~0.05 s. Online path: N=2000 seed tours at n=1000 with a linear-time sampler ≈ 0.5–2 s. Memory O(kn + 200n).

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | c1k, u1k, g1k (dev) |
| control | 50 uniform random permutation seeds |
| treatment | 50 seeds sampled from Q after 2 CE iterations on 200 elites from a 20 s LKH ensemble |
| budget | equal trials after seeding (100 trials per seed) |
| seeds | 10 |
| success threshold | best-of-50 cost lower in ≥ 7/10 seeds on c1k, and q̄ between the iid value and 0.99 |
| cost | ≤ 30 CPU-min |
| artifact | `tsp/routes/r6_b9/ce_sampler/` |

## 14. Prior TSP attempts
Learned *edge ranking/candidate admission* is closed (`E4-RK-001`, `E4-AUX-001`, PRIOR_COVERAGE §B10). EDA variants for TSP (univariate marginal distributions with edge-penalty repair) are standard textbook material, but no fetched source in this session reports a TSP benchmark for one — recorded as `[LIT-UNVERIFIED]` in the domain report §9, and **no number is claimed**. **Not the same line as the closed one:** the closed line ranks edges for LKH's admission and was measured to be inert because the admissible set is saturated; this record never touches admission, it changes which tours are *starts*.

## 15. Risks and kill criteria
1. All 50 CE seeds are "LKH tournaments" that converge to the same local optimum in ≤10 trials → the seed distribution has no effect; stop.
2. The sampler's trees close into tours of cost ≫ random tours → the closure step dominates and the distribution is not a tour prior; stop (do not repair at cost, that is the ACO line).
3. Elite set too small to estimate 10n parameters (n ≥ 2k) → the method reduces to a random seed generator; stop.
