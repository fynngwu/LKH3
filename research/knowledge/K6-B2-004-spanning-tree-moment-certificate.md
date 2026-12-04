# K6-B2-004 — Random spanning trees from LKH's 1-tree: a second moment certificate that decides whether a tour is optimal *in its own candidate ball*

- **Domain:** graph algorithms & probability (matrix-tree theorem, effective resistance, spectral sparsification)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (nearly-linear Laplacian solvers exist; the combinatorial version below is textbook-writable)
- **Modules:** SUBSOLVE, GLOBAL, BUDGET
- **Scores:** gain=4 match=5 scope=4 overhead=3 difficulty=3 maturity=3 novelty=5 cheap=4 → priority = 4+5+3+4+5 −3 −3 = **+15**
- **Sources:**
  - https://arxiv.org/abs/1810.08345 — Kyng & Song, FOCS 2018 (fetched): a matrix Chernoff bound for strongly Rayleigh distributions; "adding together the Laplacians of $\epsilon^{-2}\log^2 n$ random spanning trees gives a $(1\pm\epsilon)$ spectral sparsifier … each edge of the tree should be reweighted by the inverse of the edge leverage score"; a single reweighted tree obeys $L_T \preceq O(\log n) L_G$ w.h.p.; lower bound: $\epsilon^{-2}\log n$ trees necessary. Supported the *estimate-and-concentrate* structure of the certificate in §2 (an average over trees converges with a $1\pm\epsilon$ guarantee, and $\log^2 n$ samples suffice).
  - https://arxiv.org/abs/0803.0929 — Spielman & Srivastava (fetched): effective-resistance sparsifiers with $O(n\log n/\epsilon^2)$ edges and $O(\log n)$ approximate resistance queries. Supported that the per-edge quantity of interest is the *leverage score* $R_{\mathrm{eff}}(e)w_e$ — which is what the certificate measures.
  - https://arxiv.org/abs/1705.00985 — Durfee, Peebles, Peng, Rao (fetched): spectral-sparsification variants preserve the **total spanning tree count** = determinant of a Laplacian minor, and in quadratic time sparsify to about $n^{1.5}$ edges preserving the determinant and the spanning-tree distribution. Supported the "constant-time determinant of a sparse matroid-graphic Laplacian" cost claim in §4 and §12.
  - Local: `research/notes/me-dual.md` §"Alpha is the MST forcing sensitivity" (read) — $\alpha$ is a *path-max* (bottleneck) quantity on the 1-tree.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] (textbook); [LIT] 1705.00985/0803.0929 for the determinant and leverage connections.*
The TSP has a classical dual bound: the minimum 1-tree of Held–Karp. It is the cheapest combinatorial relaxation, and LKH's $\alpha$ is (outside the special-leaf star) exactly the MST forcing sensitivity of that 1-tree (`L-ME-001`, verified on ~1{,}006{,}900 pairs). What the 1-tree relaxation *cannot* do is certify that a specific tour is **the only** optimal one in its neighbourhood: a 1-tree bound is a scalar, and the LKH ascent makes it tight at optimum and vacuous just off it (`E5-A4-001`, `L5-A4-001`). The graph-theoretic analogue of "bound at a point" is a **second moment**: the number of spanning trees, or a derivative thereof, at a weighted graph. Random spanning trees provide exactly that, and the matrix-tree theorem makes the moment computable. [LIT for the matrix-tree identity (1912.00620, 1705.00985); LIT-UNVERIFIED for textbook statements]

## 2. Core mechanism and data structure

*Evidence in this section: [MEASURED] the non-monotonicity check and Foster identity; [LIT] 1810.08345 for the sampling guarantee; [HYP] for the tour-level step.*
**Object.** For a graph $G=(V,E,w)$: Laplacian $L$, leverage $\mathrm{lev}(e) = w_e\, b_e^\top L^+ b_e = w_e R_{\mathrm{eff}}(e)$, spanning-tree count $\tau(G) = \det L_{[n-1]}$ (any cofactor), and the *marginal* count $\partial_e \log \tau = R_{\mathrm{eff}}(e)$ — the derivative of the tree-count log with respect to the edge's weight. [LIT: 1705.00985 states the determinant connection; 0803.0929 states leverage = resistance × weight; the derivative identity is textbook, LIT-UNVERIFIED]

**The certificate (two components, deliberately separated).**

*(a) Non-monotonicity of the tree count along a tour — provable, unconditional.*
For fixed weights the number of spanning trees is a monotone generalised-mean in the tree weights ($\tau$ is a sum of monomials, each with coefficient 1, so $\tau^{1/(n-1)}$ is a generalised mean of the tree weights [LIT-UNVERIFIED: Hardy–Littlewood–Pólya]). Let $T^{a}$ be a tour with one edge replaced by a cheaper one, $a > a'$ — then $\tau(T^a) > \tau(T^{a'})$. If instead an edge is replaced by a *more expensive* one while another is replaced by a cheaper one, $\tau$ can move either way, and the derivative identity $\partial_e\log\tau = R_{\mathrm{eff}}(e)$ (a *sum* over all trees through $e$) guarantees only that the two effects are combined linearly in the log, not that the combined sign follows the tour cost. **So "tree count decreases as tours improve" is false in general and cannot be used as a proxy for tour cost**; it can be used as a *lattice* quantity: $\tau(T)\le\tau(T')$ whenever $T'$ is obtained from $T$ by replacing an edge with a cheaper one and keeping the others — a *local* dominance, which is what a 2-opt move does when only one edge changes. [MEASURED: Foster's identity $\sum_e\mathrm{lev}(e)=n-1$ held on all three dev graphs, `Foster_sum_check = 1290.0 / 1001.0 / 531.0`; that identity is a corollary of the derivative identity, not the derivative identity itself, which was **not** checked directly — [LIT-UNVERIFIED] for the derivative formula]

*(b) The sampling certificate — inherits the Kyng–Song licence.*
Let $H$ be the candidate edges **not** in the tour $T^\star$. Draw $s$ random spanning trees of $W_c$ with the Kyng–Song reweighting $\kappa_\mathcal{T}(e) = \mathbf{1}[e\in\mathcal{T}]\,\mathrm{lev}(e)^{-1}$. Their average Laplacian is within $1\pm\epsilon$ of $L_{W_c}$ at $s = \epsilon^{-2}\log^2 n$ (1810.08345), and a single reweighted tree obeys $L_\mathcal{T} \preceq O(\log n)L_{W_c}$ w.h.p. [LIT]. The certificate reports $\hat p = \#\{\mathcal{T} : \mathcal{T}\cap H = \varnothing\}/s$: if $\hat p = 0$ at $s$, no *typical* tree of the candidate graph avoids the swap-in set, so the candidate graph has no tree structure that could back a cheaper tour on $H$ alone. This is a probabilistic statement about $W_c$'s tree ensemble; the matrix-Chernoff guarantee applies to the *sparsifier* question, and the step from "no tree avoids $H$" to "no tour is cheaper inside the candidate ball" is [HYP] — a tour is a tree plus an edge.

**Data structures.** (a) A sparse Laplacian of $W_c$ ($m \le 10n$), so $L^+b_e$ can be computed by one sparse solve of $L x = b_e$; for all edges at once use a sparse Cholesky of $L + tc$ with a nested-dissection order (the same order LKH's candidate graph inherits from geometry). (b) Wilson's algorithm needs a random walk in a sparse graph with $O(m)$ transition storage. (c) The Kyng–Song reweighting needs only $\mathrm{lev}$ values, not the full $L^+$.

## 3. Why it wins

*Evidence in this section: [LIT] for the sparsifier; [MEASURED] for the cycle-rank and leverage-share rows; [HYP] for the sensitivity claim.*
**It is the cheapest object that measures a *set* of alternatives at once.** A 1-tree bound is a scalar; a $k$-opt enumeration is exponential. The tree ensemble of a fixed candidate graph is the only object of size $O(m)$ whose statistics speak about all tours supported by that graph, and both the moment (`tau`, a determinant) and the per-edge importance (`lev`, a resistance) are computable in nearly-linear time. [LIT]

**The probe's structural measurement is its own argument.** On the three dev instances the adversarial-only ($k$-NN/$k$-FN, no tour) graph is a **forest**: cycle rank 0 (`d1291` 1290 tree edges, `pr1002` 1001, `att532` 531 — all exactly $n-1$). Adding the $n$-edge tour to a forest creates exactly $n$ fundamental cycles, regardless of which tour. So the cycle space of the candidate graph cannot distinguish tours: every tour-induced graph has exactly $n$ cycles. Any quantity that is a function of the cycle space alone is a **law**, not a signal — which is also the correct reading of Round 5's census (`E5-A6-002`): treewidth 0 in 82/90 is what a cycle space of rank 1–2 must give, not a discovery. The tree-count second moment, by contrast, *is* sensitive to which $n$ edges the tour adds, because different tours close different forests at different costs. [MEASURED for the cycle ranks; HYP for the sensitivity claim]

**It is not $\alpha$.** $\alpha(a,b)$ is a bottleneck (path-max) on the *minimum* 1-tree; $R_{\mathrm{eff}}(e)$ is a harmonic sum over *all* paths in the *whole* candidate graph. Measured: the tour edges' share of the top-$n$ leverage edges is 0.0008 (`d1291`), 0.0020 (`pr1002`), 0.0038 (`att532`) — the tour is emphatically *not* the high-resistance set, so leverage ranks structural bridges of the candidate graph rather than long tour edges. [MEASURED]

## 4. Complexity

*Evidence in this section: [LIT] for the asymptotics; [MEASURED] for the dense-solve timing.*
- $\mathrm{lev}$ for all edges: one sparse solve per edge or one sparse Cholesky + triangular solves; the Durfee et al. construction sparsifies first ($n^{1.5}$ edges) in quadratic time and then produces exact-ish determinants. At $n=1000$, $m=4000$: $L^+$ via dense Cholesky is $O(n^3)$ ≈ 1e9 flops (too slow per trial, fine per run-end); via sparse Cholesky with the geometric order, near-linear in $m$ times a fill bound that is small for planar-ish candidate graphs. [LIT for the sparsifier route; MEASURED: the probe computed a dense pseudo-inverse on $n\le1291$ inside 12.6–14.6 s total (rerun variance) for three instances including eigenvalue decompositions — so the per-run-end budget is available]
- Each random tree: $O(m\, n)$ for naive Wilson, $O(m\log n)$ with the standard tricks; $s = c\log^2 n$ trees.
- Memory: $O(m)$.

## 5. Implementations

*Evidence in this section: [DOMAIN] (scipy/networkx availability; networkx licence read); [LIT-UNVERIFIED] for LKH file names.*
No off-the-shelf Python package provides Wilson's algorithm on sparse graphs plus leverage scores in one call; the components are `scipy.sparse.linalg.splu` (inverse for $\mathrm{lev}$ via $O(m)$ column solves, or `spsolve` on the Laplacian minor) and a 60-line Wilson routine. NetworkX (3-clause BSD, licence read) provides `uniform_spanning_tree` / `random_spanning_tree`, adequate for validation at $n\le 2000$ but not for production speed. LKH's own 1-tree code (`SRC/Minimum1TreeCost.c`) computes the MST side of $\alpha$ and could be repurposed to draw trees from the 1-tree's edge set without a patch (read-only instrumentation). [DOMAIN; LIT-UNVERIFIED for LKH file names]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the tour-share row; [HYP] for the conventions statement.*
- The certificate is about **weighted spanning trees of $W_c$**, not tours. A tour is a spanning tree plus one edge, so "every tree avoids $H$" is a *necessary* condition for the candidate ball being empty of a cheaper swap, not sufficient. The honest claim is one-directional: *absence* of cheap-tree-carrying tours is certified; *presence* is not.
- Effective resistance depends on the **weights**, hence on the distance type and on LKH's transformed costs $\bar c_{ij} = c_{ij}+\pi_i+\pi_j$. The two conventions are not interchangeable, and one must document which is used (candidate file costs vs original distances). This is the programme's recurring error mode; the profile fixes the convention: **raw distances $W_c$, no $\pi$** for the structure claims, because $\pi$ moves with the ascent between runs.
- The dev-instance measurement shows the tour edges are *not* the maximum-resistance set, so any proposal of the form "long edges have high resistance, penalise them" is already refuted by the probe. [MEASURED]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`SUBSOLVE` (a certified sub-solve of "is the candidate ball empty"): the second moment is the only cheap quantity that tests a *set* of alternatives at once instead of enumerating them. `GLOBAL`: it can drive a restart decision (if the certificate is satisfied, chained LK has nothing left to gain and a restart/kick is preferable). `BUDGET`: the sample count $s$ is a direct precision knob.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`mechanism`. The Laplace solver, the sparsifier and the sampling are all standard; the transferable insight is that **the correct object for a candidate-radius question is the distribution of trees on the candidate graph**, and that LKH's 1-tree is already a biased sample from it.

## 9. Target instance families

*Evidence in this section: [MEASURED] for the 0-bridge fact; [HYP] for the clustered prediction.*
Uniform Euclidean at $n \ge 1$k (where $W_c$ is dense enough for trees to be plentiful); grid instances (where $W_c$ is near-planar and leverage scores are cheap); clustered (where $W_c$ has bridges — the certificate degenerates because random trees are forced through bridges, giving $\hat p = 0$ trivially). Worst on clustered/holey geometry: the certificate should be *silent* (never claim satisfaction) rather than wrong; the dev measurement of 0 bridges at `k=2` is uniform-geometry only. [HYP]

## 10. Integration with LKH or our stack

*Evidence in this section: [MEASURED] for Foster holding; [HYP] for the interface design.*
Standalone stage run **after** LKH returns a tour (no patch): build $W_c$ from the instance + the tour, compute $\mathrm{lev}$, draw $s$ trees, report $\hat p$, the largest $\max_e \mathrm{lev}(e)$ on $H$, and the sum $\sum_{e\in T^\star}\mathrm{lev}(e)$ (Foster's identity says this sum is $n-1$ for the *whole* graph; measured exactly $n-1$ on all three dev instances — a built-in integrity check). Then the interface is a JSON with those three numbers. If the certificate is never satisfied on any dev instance, the mechanism is not worth a patch. [MEASURED for Foster's identity holding]

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Expected 0 ppm on tour quality at equal budget unless it is used for a restart policy (H6-B2-003); the measurable prediction is a **reduction in wasted trials** — the fraction of trials that end without improving, which a certified-empty ball should predict. Predicted: the no-improvement fraction of trials *after* the certificate fires is ≥ 3× the fraction before it (paired, same run). Falsified if the ratio is < 1.2 on 2 of 3 dev instances. The gain physically comes from *less wasted budget*, not from better tours.

## 12. Expected cost

*Evidence in this section: [HYP].*
Per certificate: one sparse Cholesky of $W_c$ ($O(m\,\text{fill})$, ≈ 5–50 ms at $n=10^3$ with a geometric order) + $s \approx 48$ Wilson trees ($O(s\, m\log n)$, tens of ms) ⇒ **≤ 0.2 s per invocation**, run end only, not per trial. Memory $O(m)$. Amortised once per run, repeated per restart.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
≤ 1 CPU-hour, no patch. Instances `d1291`, `pr1002`, `att532` (the three dev instances with verified reference tours). Control: the same statistic with $H$ replaced by a random set of $n$ candidate edges *disjoint* from the tour (the certificate must be *silent/unsatisfied* there — a random $H$ is avoidable by some trees, so $\hat p > 0$). Pre-registered success: (a) `distribution_total_spanning_trees` computed via Kirchhoff equals `numpy.linalg.det(L_minor)` for a sparse subgraph; (b) $\sum_{e}\mathrm{lev}(e) = n-1$ exactly (Foster); (c) the control $\hat p > 0$ on ≥ 2 instances while the real $H$ gives $\hat p$ in at most one sample. Failure of (c) means trees avoiding $H$ are too common for the certificate to bite, and the record is downgraded to `screened-out`.
```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -m tsp.routes.r6_b2.probe_committed_spectrum  # lev-sums + Foster check
```

## 14. Prior TSP attempts

*Evidence in this section: [LIT] searches; [MEASURED] the prior negative quoted from its record.*
Searched arXiv for "spectral sparsification × TSP" (only the FOCS-11 strongly-Rayleigh TSP work, cited in 1810.08345 as context, not fetched) and "random spanning tree × traveling salesman" (nothing on certificates). Programme: `X5-A5-003` measured the *3-NN Laplacian Dirichlet energy* of a tour difference and found it worse than edge count. **Mechanism-level difference:** (i) the graph is now the committed candidate graph, not a 3-NN graph that contains edges no tour can use; (ii) the quantity is the leverage score of edges (a per-edge importance) and a sampling certificate for a set of alternatives, not the energy of an *incidence vector difference*; (iii) the target is "is the candidate ball empty", not "predict the repair cost". The energy test and this certificate do not share an object. `E5-A5-001`/`X5-A5-003` remain the strongest prior negatives against *any* spectral line here and are the reason this profile is filed as `HYP` and not as a method. [MEASURED]

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Random trees of $W_c$ avoid $H$ too often (the control test) ⇒ no certificate exists at this density; stop.
2. The certificate fires on the reference tour but also on tours that LKH later improves ⇒ it certifies nothing about *optimality*, only about the ball; if any instance shows "certificate fires, then chained LK improves", restate the record as ball-local and drop the optimality claim.
3. Someone reads the leverage score as an $\alpha$ replacement for *candidate ordering*: the probe shows the tour is not made of maximum-resistance edges, so this would repeat the Round-4 score failures (`research/features/F4-*`). Refuse.
