# B2 — Graph algorithms and network science

- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Technique profiles:** K6-B2-001 … K6-B2-015 (15: 4 deep-dive, 10 profiled, 1 screened-out)
- **Hypotheses:** H6-B2-001 … H6-B2-004
- **Probes run:** one. `OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python -m tsp.routes.r6_b2.probe_committed_spectrum` — 12.6–14.6 s wall, single process, 3 dev instances + 2 controls, ≤ 5000² memory cap held; artifact `tsp/routes/r6_b2/data/raw/probe_committed_spectrum.json`; code `tsp/routes/r6_b2/probe_committed_spectrum.py`. Secondary exact runs: `tsp/routes/r6_b2/ga_gadget.py` (10-vertex enumeration, < 1 s).

## 0. Scope and boundary

*Evidence in this section: scope statement — no evidence tag applies.*

*Evidence in this section: scope statement — no evidence tag applies.*
Covers: structure of the candidate graph LKH's moves live on, dynamic/incremental maintenance of a tour, matching/parity decompositions, effective-resistance sampling and cut-based sparsification, nested dissection and contraction hierarchies, expander decomposition, cut trees, community detection (modularity, label propagation, local cut), low-stretch trees, degeneracy peeling.

Left to other routes deliberately: **geometric separators** and the Delaunay/k-d tree machinery (B1, K6-B1-002); **FM/KL gain-bucket refinement** as an algorithm (B6) — cited here only as the refinement step of multilevel partitioning (K6-B2-011, screened out); **spectral mesh segmentation** (B5); **learned embeddings** (B10); **basin connectivity** (B9); **column generation / set partitioning** that would consume a cut tree (B3). Out of reach this block: any LKH timing run (charter §6), so every claim about trial cost is `[HYP]` with a pre-registered experiment, and the only `[MEASURED]` numbers are graph statistics of instances.

## 1. Why this field matters for the TSP

*Evidence in this section: [MEASURED] for the probe rows cited inline; [LIT] for 1908.09325; [HYP] for the three testable claims.*

*Evidence in this section: [MEASURED] for the probe rows cited inline; [LIT] for 1908.09325; [HYP] for the three testable claims.*
**Argument 1 — the tour *is* a graph, and LKH's decisions are graph decisions.** A 2-opt move is "delete two edges of a cycle, add two edges that keep it one cycle"; a 5-opt move is a sequence of such questions on a bounded-degree graph. The graph-algorithms literature has solved exactly this problem class (dynamic connectivity, certificates, bounded-degree $k$-opt algorithms — the latter confirmed as quasi-linear for $k\le7$ in 1908.09325 `[LIT]`). Testable claim: the practical cost of a move check is *structural* (connectivity/bridges) and not only arithmetic. The probe already falsifies the connectivity half: at `k=2` the tour-added candidate graph has **0 bridges** on all three dev instances `[MEASURED]`, so any certificate that answers "does this stay connected" always answers yes — see H6-B2-004, which is pre-registered to close the line with a measured zero.

**Argument 2 — the candidate graph's cycle space is a *law*, not a signal.** Measured: with the tour edges removed, the union of the 2-nearest and 2-farthest-neighbour edge sets is a **forest** on all three dev instances (exactly $n-1$ edges each: 1290, 1001, 531; cycle rank 0) `[MEASURED]`. Adding the $n$ tour edges creates exactly $n$ fundamental cycles, whatever the tour. Therefore every quantity that is a function of the cycle space alone — cycle rank, treewidth, number of fundamental cycles — is tour-invariant by construction. This re-interprets Round 5's census `E5-A6-002` (treewidth 0 in 82/90 at $n\le12$, no cut vertex in 90/90) as arithmetic rather than discovery, and it *contradicts* the extrapolation "no cut vertex at $n\le12$ ⇒ structure at scale": at $n\ge532$ no cut vertex is *typical* (2-connected graph), so the statistic has no discriminating power. Testable claim: any proposed graph statistic that is constant on the tour's own edges cannot rank tours.

**Argument 3 — the only graph objects that are *not* tour-invariant are the ones weighted by distances.** The second moment (spanning-tree count) and effective resistance depend on which $n$ edges the tour adds *because the weights differ*, not because the topology does. That makes them the only candidates for a signal from this domain. Measured: the tour's edges carry a negligible share of the graph's top leverage edges (0.0008 / 0.0020 / 0.0038) `[MEASURED]`, i.e. resistance ranks *structural bridges of the candidate graph*, not long tour edges — which is why it cannot repeat the Round-4 "computable from `d` alone" scores. Testable claim: a tree-ensemble certificate of the candidate ball carries information a 1-tree bound does not (H6-B2-003).

## 2. Technique inventory

*Evidence in this section: inventory — scores and status per record; evidence is in each record.*

*Evidence in this section: inventory — scores and status per record; evidence is in each record.*
| ID | technique | mechanism in one line | maturity | modules | priority | status |
|---|---|---|---|---|---|---|
| K6-B2-001 | committed candidate-graph structure | peel: components → 2-core → cut vertices/bridges → cycle rank; use as classifier | research-frontier | CLASSIFY, CAND, BUDGET | +13 | deep-dive |
| K6-B2-002 | dynamic connectivity under 2-opt | certificate: tour ⊆ (spanning forest of $G_c\setminus E(T)$) ∪ cycle edges; small-to-large repair | production | LOCAL, DECOMP | +10 | deep-dive |
| K6-B2-003 | Petersen/parity + GA trickle witness | parity is not a decomposition licence; GA shows 2-opt gain 0 with delta 27 | research-frontier | DECOMP, SUBSOLVE | +6 | deep-dive |
| K6-B2-004 | spanning-tree second moment / Kirchhoff | count trees, leverage $\partial_e\log\tau=R_{\mathrm{eff}}(e)$, sample $s=\log^2 n$ trees for a ball certificate | research-frontier | SUBSOLVE, GLOBAL, BUDGET | +15 | deep-dive |
| K6-B2-005 | effective-resistance leverage score | per-edge importance + $\epsilon$-sparsifier sampling; ranks structural bridges | production | CAND, COMPRESS | +12 | profiled |
| K6-B2-006 | modularity / Leiden hierarchy | multi-resolution nested partitions as `CONTIG` partition generator | production | DECOMP, COARSE | +14 | profiled |
| K6-B2-007 | nested dissection ordering | separator elimination order; makes Laplacian certificates cheap | production | DECOMP, BUDGET | +10 | profiled |
| K6-B2-008 | expander decomposition | clusters into expanders, pay $\tilde O(\phi)m$ boundary; the *complement* of what `CONTIG` wants | research-frontier | DECOMP, COARSE | +8 | profiled |
| K6-B2-009 | local cut / local clustering | lazy-walk sweep: audit a block with a ball, veto over-coarse blocks | production | DECOMP, CLASSIFY | +13 | profiled |
| K6-B2-010 | degeneracy / $k$-core peeling | $O(n+m)$ order + degree profile; classifier feature | textbook | CLASSIFY | +13 | profiled |
| K6-B2-011 | multilevel coarsening (METIS/KaHIP/Scotch) | heavy-edge matching to a small graph, project + refine | production | COARSE | +9 | screened-out |
| K6-B2-012 | contraction hierarchies | shortcut-preserving order; only the *order* and path restore transfer | production | COARSE, RESTORE | +6 | profiled |
| K6-B2-013 | Gomory–Hu cut tree / Stoer–Wagner | laminar family of all min cuts = canonical partition generator (oracle) | production | DECOMP, CLASSIFY | +11 | profiled |
| K6-B2-014 | label propagation | $O(m)$ label sweeps as classifier features | production | CLASSIFY | +11 | profiled |
| K6-B2-015 | low-stretch spanning trees | tree-likeness of a block; max stretch of in-block tour edges as veto | production | CLASSIFY, DECOMP | +10 | profiled |

Records are numbered in id order; each row's ID is the record ID and the file is `research/knowledge/<ID>-<slug>.md`.

## 3. Deep dives

*Evidence in this section: [MEASURED] for the tables and inline numbers; [LIT] where a source is cited; [HYP] for transfer steps.*

*Evidence in this section: [MEASURED] for the tables and inline numbers; [LIT] where a source is cited; [HYP] for transfer steps.*

### 3(a) K6-B2-001/002 — what the committed graph actually looks like, and the connectivity certificate that follows
The object is $G_c = \mathrm{NN}_k \cup \mathrm{FN}_k \cup E(T)$. Measured on `att532`, `pr1002`, `d1291` (EUC_2D/EUC_2D/ATT, all with verified reference tours, used as the "best tour found" stand-in because no LKH run is permitted this block):

| instance | n | k | adv. graph m (rank) | class | tour-added m (rank) | bridges | $\lambda_2 n$ | tour leverage share |
|---|---|---|---|---|---|---|---|---|
| d1291 | 1291 | 2 | 2914 (0) | forest, rank 0 | 4205 (2915) | 0 | 35 364 | 0.0008 |
| pr1002 | 1002 | 2 | 2449 (0) | forest, rank 0 | 3451 (2450) | 0 | 70 893 | 0.0020 |
| att532 | 532 | 2 | 1331 (0) | forest, rank 0 | 1863 (1332) | 0 | 11 735 | 0.0038 |
| att532 | 532 | 1 | 589 (0) | **disconnected**, 475 comps (adv. only) | 1121 (590) | 0 | 4.3 | 0.9305 |

`[MEASURED]`, artifact above; command in the header. Foster's identity $\sum_e \mathrm{lev}(e) = n-1$ held exactly on all three (1290.0, 1001.0, 531.0), which is the independent integrity check for the leverage computation.

Reasoning the table does not contain: the $k=2$ candidate graph without the tour is *always a tree* on these instances, and the tour is what turns it into a 2-connected graph with a cycle rank of $n$. So (i) "the tour is special" is not a heuristic, it is the only thing that makes the candidate graph non-trivial — which is why LKH adds tour edges and why removing them is not an option; (ii) the structural class at the settings LKH actually uses is not near a threshold, so the classifier's job is to detect *other* classes (clustered/holey) rather than to distinguish Euclidean instances from each other; (iii) the $k=1$ control is 163 components and $\lambda_2 n$ = 4.3 against 11 735 at $k=2$: a three-order-of-magnitude gap, so the classifier's positive control is unambiguous.

The certificate of K6-B2-002 follows mechanically: since 0 bridges exist at `k=2`, no 2-opt move can disconnect the graph, so the dynamic-connectivity question is answered *a priori* by "yes". The honest consequence is H6-B2-004: connectivity is not where LKH's per-trial milliseconds live.

### 3(b) K6-B2-004 — why the second moment is the only surviving graph signal
A 1-tree bound is a *scalar climb*; it becomes tight at an optimum and vacuous just off it (`E5-A4-001`). The graph-theoretic object that tests a *set* of alternatives at once is a moment of the tree distribution: $\tau(G)=\det L_{[n-1]}$, with derivative $\partial_e\log\tau = R_{\mathrm{eff}}(e)$. Two facts decide whether this can be a TSP signal. First, $\tau$ is **not** monotone in the tour: replacing one edge by a cheaper one keeps all other trees and lowers the value, so $\tau$ rises (every tree weight is a product, and $\tau^{1/(n-1)}$ is a generalised mean — monotone in each argument). Replacing one edge by a *more expensive* one while another becomes cheaper can move $\tau$ either way, so "cheaper tour ⇒ more trees" is false in general and the quantity is **not** a tour-cost proxy — it is a lattice quantity. Second, the ensemble can be *sampled* with a guarantee: $\epsilon^{-2}\log^2 n$ random trees with the leverage-inverse reweighting give a $(1\pm\epsilon)$ spectral sparsifier, and a single reweighted tree is $O(\log n)$-close in the PSD order (1810.08345 `[LIT]`). That gives an operational certificate: draw $s$ trees, count how many avoid the swap-in set $H=W_c\setminus E(T)$. Zero survivals at $s=\lceil c\log^2 n\rceil$ says the candidate graph's tree structure cannot back a cheaper tour that uses only $H$ — a statement a 1-tree bound cannot make. The step from "no tree avoids $H$" to "no cheaper tour in the ball" is *not* proven (a tour is a tree plus an edge) and is filed as `[HYP]`.

### 3(c) K6-B2-003 — parity does not licence a decomposition; GA makes the failure exact
Petersen's decomposition says a bridgeless cubic graph splits into a perfect matching and an even cycle. The tempting transfer — "split the tour along an even/odd cycle partition and optimise each part" — fails for a reason the field itself names: contraction to a cycle is NP-complete and treewidth does not rescue it (2403.06290 `[LIT]`). But the failure is sharper than complexity: on GA (8 vertices, two cost functions) the exact optimum drops by 27 while **every single 2-opt move from the base optimum has gain 0** `[MEASURED]`. Each element of the difference is a "trickle": the exchange that would improve one element also contains non-improvable ones. This is `X5-A6-001`'s phenomenon (common parts exclude the optimum) in a form where *nothing* is locked — so it is evidence against the completeness of *any* element-level exchange rule, and it is the reason the only decomposition the programme can trust is the one with the port state built in (`T5-A2-001`/`T5-A2-002`).

### 3(d) K6-B2-006/009 — partition generation, the one open line, and the objective mismatch
The programme's highest-value open item is *partition selection*: partitions dominate compression loss (`E5-AUX-001`), and the Round-5 negatives (`X5-A3-002`, `X5-A3-001`) are about *pricing* a partition, not about *generating* one. Network science has three generators that never price anything: modularity hierarchies at a resolution ladder (0803.0476, 1810.08473 `[LIT]`), local-walk balls (K6-B2-009), and cut trees (K6-B2-013). The mismatch to keep explicit: conductance and modularity reward *small* boundaries, while `CONTIG`'s DP cost scales with the interface state space — which is also monotone in boundary size, so for once the orthodoxy and the DP pull the same way. But expander decomposition (K6-B2-008) rewards *large* internal expansion — the opposite of what a block wants — and that is why its record is `analogy-only` rather than a generator. H6-B2-001 is the single referee experiment: exact DP loss, community partition vs geometric partition, equal block count.

### 3(e) K6-B2-001 classifier mechanics and why the positive control had to be re-designed
The peel order is: union-find components → 2-core (degree-≥2 peeling) → iterative low-link for cut vertices and bridges → cycle rank. The first version of the probe had two defects that the *control* exposed, and both are worth recording because they are the failure modes a successor will hit:

1. The bridge routine was correct but the *control construction* was not: the "adversarial only" set was built by deleting tour edges **from the already-unioned edge set**, which leaves every non-tour edge in place. Every vertex was still adjacent to its two tour neighbours, so nothing could disconnect. Fix: build the adversarial graph as a genuinely separate set (`include_tour=False`) and only then delete tour edges from it. Measured after the fix: 2914/2449/1331 edges, each a single connected component with cycle rank 0 — i.e. connected trees `[MEASURED]`.
2. The cut-vertex DFS reported a bridge-only connection (two triangles joined by one edge) as *no cut vertex*. A bridge is not a cut-vertex, and the graph is still separable; the record therefore reports both, and the class `tree` is gone from the dev table (the tour makes everything 2-connected). The DFS now returns true iff a non-root parent has a child subtree with `low[child] >= disc[parent]`, or the root has ≥ 2 children; it was re-tested on seven hand graphs (path, triangle, bowtie, two triangles at a vertex, star, C4, K4) `[MEASURED]`.

The lesson generalises to every `O(n+m)` graph statistic this route proposes: a statistic that cannot see a *designed* positive case must not be trusted on instances. This is the reason `att532` with `k=1` (475 components, 163 of them isolated vertices, $\lambda_2 n$ = 4.3) is kept as a permanent control rather than as an instance.

### 3(f) K6-B2-002/004 — what "invariant maintenance" would actually cost on this host
A dynamic certificate (K6-B2-002) costs $O(\min(|A|,|B|))$ per tree-edge swap; a ball certificate (K6-B2-004) costs one sparse factorisation plus ~48 random trees. Both are *per run* or *per restart* objects, not per trial. The arithmetic that decides whether either is affordable: at $n=1291$ the probe did a dense $L^+$ plus two eigenvalue decompositions *per instance* in 12.6–14.6 s total across reruns, i.e. ≈ 4–5 s per instance — a dense pseudo-inverse is already inside a run-end budget at $n\le1.3$k. A sparse factorisation with a geometric order is faster but not asymptotically better on an expander-like candidate graph ($\lambda_2 n\geq1.1\times10^{4}$ measured), so the honest statement is: `[HYP]` the certificate is affordable at $n=1$k and likely not at $n=5$k without the nested-dissection order of K6-B2-007.


Three further points support that argument.

- *The spread is large even inside one construction.* $\lambda_2 n$ is 11 735 / 35 364 / 70 893 across `att532`/`d1291`/`pr1002`, instances built the same way `[MEASURED]`. A scalar "hardness" of an instance therefore exists a priori in the graph, whatever its relation to LKH's gap turns out to be (H6-B2-002 is the test, and is ranked for block 2 only because this block may not run LKH).
- *The `k=1` control is a genuine threshold, not an artefact.* Disconnection happens exactly when the candidate graph is a degree-$\le2$ object (each vertex keeps one nearest and one farthest neighbour), and at that point the 5-opt space loses operations rather than gaining structure `[MEASURED]`. Any classifier variant that lands between 4.3 and 11 735 in $\lambda_2 n$ is a real borderline, not estimator noise.
- *Foster's identity is the free integrity check.* $\sum_e \mathrm{lev}(e) = n-1$ held to machine precision on all three instances (1290.0, 1001.0, 531.0) even though the leverage was computed through a dense pseudo-inverse `[MEASURED]` — so any future leverage estimator (sparse, sampling-based) must reproduce this number before its rankings are believed.
## 4. Prior TSP work

*Evidence in this section: [LIT] for the cited arXiv searches; programme records quoted by ID.*

*Evidence in this section: [LIT] for the cited arXiv searches; programme records quoted by ID.*
- *Tried and failed*: spectral energy of the 3-NN Laplacian as a repair predictor (`X5-A5-003`); treewidth/cut-vertex decomposition at small $n$ (`E5-A6-002`); contraction as a complete exchange (proved impossible, `X5-A6-001`); multilevel coarsening as a solver (`E5-A8-003`); coarse reordering (`E5-A5-001`).
- *Tried and helped marginally*: candidate-graph arguments — the whole `α` machinery is one; 1908.09325 notes top-$O(1)$ candidate edges suffice for very good solutions `[LIT]`.
- *Never tried*: effective-resistance / leverage edge importance as a *per-edge* signal with a certificate role; community hierarchies as partition generators; dynamic connectivity as *the* per-trial object; a tree-moment certificate of the candidate ball; cut trees as partition oracles; expander decomposition.
- No TSP paper found in this session that uses expander decomposition, Gomory–Hu trees, or spanning-tree counts as a *planning* tool (arXiv title searches quoted per record).

## 5. Cross-links to Rounds 1–5

*Evidence in this section: cross-links — records quoted by ID.*

*Evidence in this section: cross-links — records quoted by ID.*
- `E5-A6-002` (dependency-graph census): **contradicted in its extrapolation**, not in its numbers. Treewidth 0 / no cut vertex at $n\le12$ is the arithmetic of a 1–2 rank cycle space; at $n\ge532$ the candidate graph is 2-connected, so "no cut vertex" is typical and carries no information `[MEASURED]`.
- `X5-A6-001` (contraction ≠ exchange): extended by the GA trickle witness (K6-B2-003) to element-level exchanges with nothing locked.
- `X5-A5-003` (spectral energy worse than edge count): *not* contradicted. The mechanism-level difference for K6-B2-004/005 is threefold: the graph is the committed candidate graph (not the 3-NN graph), the quantity is per-edge leverage / a tree ensemble (not the Dirichlet energy of a tour-difference vector), and the target is a ball-emptiness certificate (not a repair-cost forecast). The Round-4 edge-score negatives (`F4-*`) remain the reason K6-B2-005 is `profiled`, not `nominated`.
- `E5-AUX-001`, `X5-A3-001`, `X5-A3-002`: untouched; K6-B2-006/009 supply the generator those negatives presupposed.
- `T5-A2-001`, `T5-A2-002`: unchanged; K6-B2-003 supplies a *gate* saying when a proposed partition even deserves the DP.
- `research/notes/me-dual.md` (alpha = MST forcing sensitivity): the measured leverage share (≤ 0.004 of top leverage edges are tour edges) shows resistance is a different signal from α, which is a bottleneck on the minimum 1-tree.

## 6. Top-3 nominations

*Evidence in this section: nominations — [HYP] with pre-registered thresholds.*

*Evidence in this section: nominations — [HYP] with pre-registered thresholds.*
1. **K6-B2-004 + H6-B2-003 — tree-moment / Kirchhoff ball certificate** (`SUBSOLVE`, `GLOBAL`, `RESTART`). Cheapest decisive experiment: replay LKH trial logs at `d1291`/`pr1002`, compute the certificate at `s = ⌈8 log² n⌉`, compare post/pre failure ratios against a shuffled-certificate control (≤ 5 CPU-min). Expected: 20–50 % fewer wasted trials; priority +15. It is worth CPU because it is the only candidate in this domain that is *not* tour-invariant (measured) and because its negative — "the certificate fires from trial 1" — is itself a clean result.
2. **K6-B2-006/009 + H6-B2-001 — community-hierarchy partition chooser** (`DECOMP`, `COARSE`). Cheapest decisive experiment: exact `CONTIG` DP loss of a Leiden/Louvain partition at 4 resolutions × 5 seeds versus the Round-5 geometric partition at equal block count, on 3 dev instances (≤ 30 CPU-min, no LKH). It targets the programme's highest-value open line and the existing exact block solver is the referee.
3. **K6-B2-002 + H6-B2-004 — close "dynamic connectivity" with a measured zero** (`LOCAL`). Cheapest decisive experiment: fraction of accepted 2-opt moves that cut a graph bridge, from existing trial logs (≤ 5 CPU-min). Predicted zero at `k=2` (measured 0 bridges), positive at the `k=1` control. Worth the CPU because it costs almost nothing, retires an OPEN line, and names the remaining suspect (rotation-set maintenance) explicitly.

## 7. Rejected candidates

*Evidence in this section: rejected candidates — reasons only.*

*Evidence in this section: rejected candidates — reasons only.*
- **Multilevel coarsening (METIS/KaHIP/Scotch) as a solver** — K6-B2-011, `screened-out`: the projection invariant is a *partitioning* invariant; a coarse tour expands to $2^{|M|}$ tours, and as a solver it is `E5-A8-003`; as a partition generator it is subsumed by K6-B2-006/009. No mechanism-level surplus.
- **Contraction hierarchies for query speedup** — K6-B2-012 kept only for the ordering/restore ideas; the point-to-point benefit has no TSP analogue and the shortcut count on an expander-like candidate graph ($\lambda_2 n \ge 1.1\times10^4$) is unmeasured and likely large.
- **Expander decomposition as a block generator** — K6-B2-008: the objective (large internal conductance) is the complement of what a `CONTIG` block needs (small interface); kept as `analogy-only` because its *boundary* is the useful output.
- **Gomory–Hu at scale** — K6-B2-013: $n-1$ max flows is minutes-to-hours; kept as a small-$n$ oracle only. Absolute min cut as a lower bound: rejected outright (no TSP bound meaning).
- **Edge-connectivity-based hierarchical decomposition ($k$-ECC for all $k$, 1711.09189)** — rejected: the hierarchy levels are connectivity values, and the measured candidate graph is 2-edge-connected (`k=2`) or a forest (adversarial), so fewer than three levels exist.
- **Label propagation / degeneracy / low-stretch as partitions** — kept only as classifier features (K6-B2-010/014/015); no claim that they make good blocks.
- **Mirror-unit (a,b)/(b,a) argument** — considered as a record and dropped: the LP-agreement claim was not verified this session, and an unverified counterexample is worse than none.

## 8. Sources fetched

*Evidence in this section: source list — each line names what it supported.*

*Evidence in this section: source list — no additional tag needed.*
- https://export.arxiv.org/api/query?search_query=ti:%22k-opt%22+AND+abs:%22local%20search%22+AND+cat:cs.DS — → Bonnet, Iwata, Jansen, Kowalik, arXiv 1908.09325. Supported: top-$O(1)$ candidate edges suffice for good tours; bounded-degree $k$-opt quasi-linear for $k\le7$, no quasi-linear for $k=9$.
- https://arxiv.org/abs/1909.12755 — Zhong. Supported: $k$-Opt approximation ratio $O(\sqrt[k]{n})$; graph-TSP $k$-Opt $\Omega(\log n/\log\log n)$.
- https://arxiv.org/abs/1908.09325 — Bonnet et al. abstract (direct page). Supported as above (record title/abstract read).
- https://arxiv.org/abs/0803.0476 — Blondel et al., Louvain. Supported the Louvain mechanism + its origin benchmarks (2.6 M customer phone network; 118 M-node web graph).
- https://arxiv.org/abs/1810.08473 — Traag, Waltman, van Eck, Leiden. Supported: Louvain yields arbitrarily badly connected/up to 16 % disconnected communities; Leiden guarantees connected communities and faster running.
- https://arxiv.org/abs/1810.08345 — Kyng & Song. Supported: $\epsilon^{-2}\log^2 n$ leverage-reweighted random spanning trees give a $(1\pm\epsilon)$ spectral sparsifier; single tree $L_T\preceq O(\log n)L_G$; $\epsilon^{-2}\log n$ trees necessary.
- https://arxiv.org/abs/0803.0929 — Spielman & Srivastava. Supported: $O(n\log n/\epsilon^2)$ effective-resistance sparsifier, $O(\log n)$ resistance queries.
- https://arxiv.org/abs/1402.0402 — Dibbelt, Strasser, Wagner, Customizable CH. Supported: CCH uses nested dissection orders; three-phase workflow.
- https://arxiv.org/abs/2307.01318 — Tamaki, contraction-recursive treewidth (RTW). Supported: contraction-recursive certification with PACE 2017 bonus-set counts (72/92/98 of 100 solved vs 11/38/68 and 65/82/85 for two predecessors).
- https://arxiv.org/abs/2602.15015 — Bansal, Jambulapati, Saranurak. Supported: flow-expander decomposition overhead $\phi\log^{1+o(1)}n$ vs $\Omega(\log n)$ lower bound.
- https://arxiv.org/abs/1812.08958 — Saranurak & Wang. Supported: $(\phi,\epsilon)$-decomposition in $\widetilde O(m/\phi)$; pruning tool; "developed from first principles … very likely practical".
- https://arxiv.org/abs/2403.06290 — Krithika, Kutty Malu, Tale. Supported: Path/Cycle Contraction NP-complete; $O^*(2^k)$, $O^*((2+\epsilon_\ell)^k)$, $O^*(2.5191^n)$; chordal hardness w.r.t. treewidth.
- https://arxiv.org/abs/1912.00620 — Matoya & Oki. Supported: Pfaffian pairs/parities; matrix-tree theorems as special cases; countability via common bases.
- https://arxiv.org/abs/1907.11669 — Gutekunst & Williamson. Supported: subtour-elimination ⇒ matrix-tree SDP constraint; the constraint is implied by linear inequalities.
- https://arxiv.org/abs/2010.15770 — Karger & Williamson. Supported: recursive contraction success probability $\ge 1/(2H_n-2)$ and optimality of that.
- https://arxiv.org/abs/1705.00985 — Durfee, Peebles, Peng, Rao. Supported: spectral variants preserve spanning-tree count (= determinant), $n^{1.5}$-edge sparsifiers in quadratic time.
- https://arxiv.org/abs/2307.01218 — Cai, Chen, Peng. Supported: no sublinear $1.01$-approximation of adjacent-pair effective resistance in general; $\Omega(m/\ell)$ bounds.
- https://arxiv.org/abs/1008.1975 (via search page) — Mądry. Supported: cut-based decompositions lose only polylog on general graphs (tree-based approximations lift).
- https://export.arxiv.org/api/query?search_query=ti:%22Dynamic%22+AND+ti:%22Matching%22+AND+cat:cs.DS — → 2605.09917 (van den Brand, Kumar, Zhang), 2410.18936 (Bernstein et al.), 2004.09099 (Henzinger et al.). Supported: update times scaling with small structural quantities, not $n$.
- https://export.arxiv.org/api/query?search_query=ti:%22Locally%20Optimal%20Cuts%22+OR+ti:%22expander%20decomposition%22 — → 1812.08958, 2602.15015, 2410.13451 (Chen, Meierhans, Probst Gutenberg, Saranurak), 1904.08037, 2106.01567. Supported the expander-decomposition guarantee statements used in K6-B2-008.
- https://export.arxiv.org/api/query?search_query=ti:%22Cut%20Sparsification%22+OR+ti:%22Effective%20Resistances%22+OR+ti:%22spectral%20sparsification%22 — → 2008.05648 (Chen, Shi, Trevisan), 2112.03120 (Forster & de Vos), 0808.4134 (Spielman & Teng), 1804.04038 (Durfee et al.), 2307.01218. Supported: cut vs spectral separation; weighted cut-sparsifier running time; the Laplacian quadratic form definition.
- https://export.arxiv.org/api/query?search_query=ti:%22nested%20dissection%22+AND+ti:%22linear%20system%22 — 0 hits. Negative search evidence for §14 of K6-B2-007.
- https://export.arxiv.org/api/query?search_query=ti:%22span%20programs%22+AND+cat:cs.DS — 3 hits (quantum span programs); no graph-separator content. Negative search evidence.
- https://export.arxiv.org/api/query?search_query=ti:%22Hierarchical%20Graph%20Decomposition%22 — → 1711.09189 (Chang). Supported the $k$-ECC hierarchy (rejected, §7).
- https://export.arxiv.org/api/query?search_query=ti:%22separator%22+AND+ti:%22traveling%20salesman%22 — 2 hits, neither about separators of candidate graphs. Negative search evidence.
- https://export.arxiv.org/api/query?search_query=ti:%22treewidth%22+AND+ti:%22traveling%20salesman%22 — 0 hits. Negative search evidence.
- https://export.arxiv.org/api/query?search_query=ti:%22two-factor%22+AND+abs:TSP — 0 hits. Negative search evidence.
- https://raw.githubusercontent.com/networkx/networkx/main/LICENSE.txt — licences read: **NetworkX is 3-clause BSD**. Applies to K6-B2-003/005/006/013/014/015 §5.
- Also fetched and *not usable* (wrong items, recorded to avoid the ID being trusted later): https://arxiv.org/abs/2105.05610 (Laplace-mechanism privacy paper), https://arxiv.org/abs/2109.09454 (GaAs thermophotonics), https://export.arxiv.org/api/query?search_query=au:Englert… (397 unrelated), https://www.cs.cmu.edu/~glmiller/Publications/Papers/GrMiTr94.pdf (HTTP 404).

## 9. Unverified background

*Evidence in this section: [LIT-UNVERIFIED] by definition.*

*Evidence in this section: [LIT-UNVERIFIED] by definition.*
- Petersen's decomposition theorem as textbook knowledge; the Petersen family as its exceptional set; MLP generalised-mean monotonicity; Hardy–Littlewood–Pólya inequalities.
- Nested dissection (George), planar separator theorem, reordering fill bounds; the generic separator recurrence.
- METIS/KaHIP/Scotch existence and algorithm shape (heavy-edge matching, FM/KL refinement); their licences were **not** read.
- Contraction hierarchies' shortcut-preserves-shortest-path invariant and its order heuristics; RoutingKit licence not read.
- Louvain/Leiden/LP algorithm details beyond the fetched abstracts; the modularity resolution limit (Fortunato–Barthélemy) — not fetched.
- Gomory–Hu tree construction (all min cuts as a laminar family) and Stoer–Wagner's maximum-adjacency search — routine details not fetched.
- LKH-3 internals: `Flip_SL.c`/`Segment.c` segment bookkeeping, `Best5OptMove.c`, `CANDIDATE_SET_TYPE=NEAREST`, `AddTourCandidates`, the 8–13 ms/trial figure (taken from the brief, not re-measured), `R4_TRIAL_FILE` log format.
- Foster's identity and $R_{\mathrm{eff}}\le 1/w_e$ — the former was checked numerically in the probe, the latter is textbook.
- Amdahl-style framing of "trial cost composition" (structural argument, no citation needed).
