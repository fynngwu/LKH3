# K6-B2-005 — Effective-resistance / leverage-score edge importance with effective-resistance sampling

- **Domain:** graph algorithms & probability (randomised sparsification)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (Laplacian solvers), research-frontier (dynamic versions)
- **Modules:** CAND, COMPRESS
- **Scores:** gain=2 match=3 scope=3 overhead=2 difficulty=2 maturity=4 novelty=3 cheap=4 → priority = 2+3+4+3+4 −2 −2 = **+12**
- **Sources:**
  - https://arxiv.org/abs/0803.0929 (fetched) — Spielman–Srivastava: sparsifier with $O(n\log n/\epsilon^2)$ edges satisfying the Laplacian quadratic-form sandwich for all $x$; improvement over Benczúr–Karger (which held only for $x\in\{0,1\}$); $O(\log n)$ approximate resistance queries. Supported the leverage definition and the $\epsilon$ trade-off.
  - https://arxiv.org/abs/2112.03120 (fetched via search page) — Forster & de Vos, cut sparsifiers in $O(m\min(\alpha(n)\log(m/n),\log n))$; MSF packings replace Nagamochi–Ibaraki. Supported the cost estimate for the cut-sparsifier variant.
  - https://arxiv.org/abs/2008.05648 — Chen, Shi, Trevisan (fetched via search page): cut and spectral sparsification are separated; cut sparsifiers of the clique can beat the Ramanujan bound in cut error while spectral cannot. Supported the "do not conflate the two kinds" caveat in §6.
  - Local: probe `tsp/routes/r6_b2/probe_committed_spectrum.py` (this session) — measured leverage shares on 3 dev instances.

## 1. Origin problem and history

*Evidence in this section: [LIT] 0803.0929 etc.; [LIT-UNVERIFIED] for historical attribution.*
The question "which edges of a graph matter?" has an exact answer: the leverage score $\mathrm{lev}(e)=w_e R_{\mathrm{eff}}(e) = w_e b_e^\top L^+ b_e$, i.e. the squared length of the edge's incidence vector under the resistance metric. Benczúr–Karger's cut sparsification and Spielman–Teng's spectral sparsification are both "sample edges with probability proportional to leverage", and Spielman–Srivastava showed the sample size $O(n\log n/\epsilon^2)$ is independent of $m$. [LIT; LIT-UNVERIFIED for the historical attribution detail]

## 2. Core mechanism and data structure

*Evidence in this section: [LIT] for the algorithm; [MEASURED] for Foster's identity (the probe asserts it).*
Given weighted graph $G$: (1) compute $\mathrm{lev}(e)$ for every $e$ — one solves of $L x = b_e$ (or a sparse Cholesky); (2) sample with replacement until the sample contains ~$\rho\, n\log n/\epsilon^2$ edges, with $\rho \ge \mathrm{lev}(e)$ an oversampling factor (Laplacian-based estimators: use upper bounds such as the effective resistance in a low-stretch tree); (3) reweight the sampled edges by (counts × inverse probability) — the resulting $H$ satisfies the sandwich for every vector $x$. Data structure: a sparse Laplacian of size $O(n\log n)$ and a union-find/refinement to keep $H$ connected. [LIT]
Two exact side facts used below: for any graph $\sum_e \mathrm{lev}(e) = n-1$ (Foster's identity), and $\mathrm{lev}(e)\le 1$ for all $e$ in a weighted graph with positive weights (since $R_{\mathrm{eff}}(e)\le 1/w_e$). [LIT-UNVERIFIED for the second; MEASURED for the first — the probe asserts it on all three dev instances and it held]

## 3. Why it wins

*Evidence in this section: [LIT].*
It removes the dependence on $m$ from every downstream algorithm that only needs cut/spectral structure: min-cut, Laplacian solves, connectivity. In a TSP the candidate graph already has $m \approx 10n$, so there is *no* sparsification gain in size — only in *information*: the score tells which candidate edges are structurally load-bearing. [LIT for the sparsifier; HYP for the attribution]

## 4. Complexity

*Evidence in this section: [LIT] + [MEASURED] (probe timing).*
Exact $\mathrm{lev}$: $O(m)$ empty-graph solves, each $O(m)$ with a good solver but $O(n^3)$ dense; at $n\le1291$ the probe's dense pseudo-inverse took a few seconds per instance (12.6 s for 3 instances including two eigensolves each). Approximate: $O(m\log n/\epsilon^2)$ for the sparsifier, $O(m)$ for stretch-based estimates. [MEASURED; LIT for the asymptotic]

## 5. Implementations

*Evidence in this section: [DOMAIN] + [LIT] networkx licence.*
`scipy.sparse.linalg.splu` for the factor; no packaged leverage estimator in scipy/networkx. NetworkX (3-clause BSD, licence read this session) has `effective_resistance_matrix` built on `numpy.linalg.pinv` — correct but $O(n^3)$, usable for validation at $n\le 2000$. [DOMAIN]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the tour-share; [LIT] for the cut/spectral separation.*
- Leverage depends on weights: the same point set under `EUC_2D` and under LKH's transformed costs $\bar c = c + \pi_i + \pi_j$ gives different scores. Any use must fix the convention. [HYP]
- Measured: the tour is *not* the high-leverage set — the share of tour edges in the top-$n$ leverage edges is 0.0008/0.0020/0.0038 on `d1291`/`pr1002`/`att532`. So "high leverage = long edge" is false and any long-edge penalty built on resistance repeats the Round-4 score failures. [MEASURED]
- Cut sparsification and spectral sparsification are different guarantees and their best parameters differ (2008.05648); a proposal that uses one and claims the other is wrong. [LIT]
- Mirrored candidate units (LKH's (a,b) and (b,a)) are the same undirected edge for leverage but distinct for feasibility; the LP is unaffected, the move set is not. [HYP]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`CAND`: a per-edge importance for *ordering* candidate rows, to be tested only if it beats $\alpha$/path-max on the programme's own AUC protocol. `COMPRESS`: keep a leverage-sampled subgraph of the candidate file when memory binds at $n\ge 5000$. [HYP]

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism`: the score, not the sparsifier (there is nothing to sparsify at $m\approx10n$).

## 9. Target instance families

*Evidence in this section: [HYP].*
Uniform Euclidean at large $n$ (where the candidate file may need truncating); grid (near-planar, leverage cheap). Not clustered with bridges (resistance collapses to bridge values).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Preprocessing only: emit an alternative ordering of the candidate file. No patch until a ranking test justifies it. Interface: a JSON per instance with `lev` per candidate edge, keyed by (from,to).

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Unlikely to improve candidate *ordering* (Round 4 closed ~30 geometric scores at seed noise, `research/features/F4-*`); plausible only as a memory-control tool at $n\ge 20$k. Falsified if the leverage ordering's tour-edge AUC is ≤ the $\alpha$ ordering's on 3 dev instances (predicted).

## 12. Expected cost

*Evidence in this section: [HYP].*
Sparse factor $O(m\,\text{fill})$; sampling $O(m\log n/\epsilon^2)$. Memory $O(n\log n)$.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH. On `d1291`, `pr1002`, `att532`: AUC of leverage vs AUC of $\alpha$ for "edge is on the reference tour" over the candidate file. Threshold: leverage AUC ≥ $\alpha$ AUC + 0.02 on ≥ 2 of 3, otherwise screened out.
```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -m tsp.routes.r6_b2.probe_committed_spectrum
```

## 14. Prior TSP attempts

*Evidence in this section: [LIT] searches; prior negatives quoted from records.*
Searched arXiv ("effective resistance × traveling salesman" — no planning/algorithms paper). Programme: `F4-*` edge scores (~30, closed at seed noise); `X5-A5-003` (spectral energy worse than edge count). This record is a different quantity (per-edge leverage, not a tour-difference energy) but shares their failure mode if it is merely a proxy for edge length — measured not to be one (tour share ≈ 0), which is the only thing that keeps it alive.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. AUC ≤ $\alpha$: stop.
2. Leverage is dominated by a few bridges on clustered instances, making the ordering constant: stop there and keep it only for uniform.
3. Any claim that leverage replaces the dual bound (§"$\alpha$ is the MST forcing sensitivity") is wrong: it has no bound interpretation.
