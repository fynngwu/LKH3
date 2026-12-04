# K6-B2-001 — Structure of the LKH-committed candidate graph: cycle space, fewer cut vertices than assumed, and the structural hardness predictor

- **Domain:** graph algorithms & network science (random-candidate-graph structure)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (no theory for `k`-NN union `k`-FN graphs; elementary peeling is textbook)
- **Modules:** CLASSIFY, CAND, BUDGET
- **Scores:** gain=2 match=3 scope=5 overhead=1 difficulty=2 maturity=2 novelty=4 cheap=5 → priority = 2+3+2+5+4 −1 −2 = **+13**
- **Sources:**
  - https://export.arxiv.org/api/query?search_query=ti:%22k-opt%22+AND+abs:%22local%20search%22+AND+cat:cs.DS — returned Bonnet–Iwata–Jansen–Kowalik (arXiv 1908.09325): modern TSP heuristics reach very good solutions using only the top-$O(1)$ most promising edges per vertex; bounded-degree $k$-opt $k \le 7$ quasi-linear. Supported the *premise* that LKH's move space lives on a bounded-degree graph.
  - https://arxiv.org/abs/1909.12755 — Zhong: $k$-Opt approximation ratio $O(\sqrt[k]{n})$, graph-TSP $k$-Opt $\Omega(\log n/\log\log n)$. Supported "quality is governed by the graph, not only by $n$".
  - https://export.arxiv.org/api/query?search_query=ti:%22Cut%20Sparsification%22+... — Chen–Shi–Trevisan (arXiv 2008.05648) on cut vs spectral sparsification separation; used for the sparsifier caveat in §6.
  - Local probe (this session): `tsp/routes/r6_b2/probe_committed_spectrum.py`, artifact `tsp/routes/r6_b2/data/raw/probe_committed_spectrum.json`; see `research/routes/B2/REPORT.md` §3 (b2).

## 1. Origin problem and history

*Evidence in this section: [LIT] (1908.09325) for the bounded-degree premise; [LIT-UNVERIFIED] for the LKH construction detail.*
Random geometric graphs (RGG) and their cousins — $k$-nearest-neighbour graphs, the union of `k`-NN and `k`-farthest-neighbour (`k`-FN) graphs — are the standard test bed for random-walk mixing, percolation and road-network-like structure. The question the field asks is "for which `k` is the graph connected, and what is its cycle rank, diameter and expansion?" A TSP solver answers that question empirically every time it builds candidates: for `k` small the candidate graph can be disconnected, which is why every serious solver *adds the incumbent tour's edges* and adds rotations. LKH's 5-opt in particular is defined on the edge set "two nearest candidates at each vertex in each direction, plus the tour edges" (unverified detail — §9). [LIT-UNVERIFIED for the exact LKH construction; premise that the move space is a bounded-degree graph from 1908.09325] [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [DOMAIN] for the peeling tests; the classifier assembly is ours.*
Two objects, both elementary, both re-implementable in ~100 lines.

**(a) The committed graph** $G_c = G_k^{\mathrm{NN}\cup\mathrm{FN}} \cup E(T)$, i.e. the `k` nearest and `k` farthest neighbours at every vertex (as an undirected edge set) plus the edges of the incumbent tour $T$. `k = 2` is the setting LKH's 5-opt uses in its default candidate type. [LIT-UNVERIFIED for LKH; the object is defined here]

**(b) The structure classifier.** Peel in this order; the first test that trips gives the class:

| test | cost | class | what a solver may conclude |
|---|---|---|---|
| union-find components > 1 | O(n+m) | `disconnected` | any algorithm requiring one cycle must add edges; tour-restricted moves do not need this graph at all |
| 2-core empty | O(n+m) | `tree` (0-cycle) | every exchange is an alternating path, not a cycle; k-opt must close through non-candidate edges |
| low-link DFS: no cut vertex, no bridge | O(n+m) | `2-connected` | every a-priori 2-opt move stays connected (see K6-B2-002) |
| cycle rank $m-n+1$ ≤ 1 / ≤ 8 / else | O(m) | `cycle_space_trivial` / `_small` / `_rich` | bounds the number of candidate tours around $T$ |
| bridges = 0 | O(n+m) | `no_bridge` | a bridge cut by a move disconnects the tour |

The **hardness predictor** is the tuple `(k, deletes_to_disconnect(G_c), bridges, cycle_rank)`: how many vertices must be deleted before the candidate graph falls apart. It is computable in $O(n+m)$ and needs no reference optimum. [DOMAIN for the pruning technique; HYP for the hardness use]

## 3. Why it wins

*Evidence in this section: [HYP] — the counting argument is a conjecture about transfer.*
The reason is a *counting* one, not a reputation. A local search that only moves inside $G_c$ has a move space whose size is governed by $m$, not by $n^2$. When $G_c$ is 2-connected the solver never has to check connectivity; when it is not, a pre-test (K6-B2-002) does that in $O(\alpha)$ per move. When the cycle rank is small the number of distinct tours reachable by single exchanges is small, and exact treatment is cheap — this is the same counting law Round 5 measured at $n\le12$ (`E5-A6-002`) extended to `n` in the thousands. [HYP]

## 4. Complexity

*Evidence in this section: [MEASURED] for the 12.6 s probe; the asymptotics are standard.*
Building $G_c$ from a complete matrix is $O(n^2)$ (two `argsort`s per row, $O(n\log n)$ each) and 200 MB at $n=5000$; from a $k$-d tree it is $O(n\log n)$. Classifier: union-find O(m α), peeling $O(n+m)$, low-link $O(n+m)$, bridge DFS $O(n+m)$. Measured on this host, from a raw matrix, three instances $n\in\{532,1002,1291\}$ including the $n\times n$ Laplacian eigenvalues and the pseudo-inverse: 12.6–14.6 s total (rerun variance) single-process. [MEASURED]

## 5. Implementations

*Evidence in this section: [DOMAIN].*
`tsp/routes/r6_b2/probe_committed_spectrum.py` (this repo, own code, no external dependency beyond numpy). For production sizes the $k$-NN part should come from the harness' own $k$-d tree code (`tsp/harness.py`, `generate_coords` neighbourhoods) rather than from the matrix. [DOMAIN: scipy `cKDTree` provides the same query in $O(n\log n)$; not fetched this session]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the dev rows; [LIT] for the sparsifier caveat.*
- The classifier is about the *edge set the solver actually uses*. Measured: with the tour edges removed, the `k=2` NN∪FN graph on all three Euclidean dev instances is **one component with a spanning tree and 0-cycle part**: `d1291` 1624 bridge-free cycle edges + 1290 tree edges, `pr1002` 1448 + 1001, `att532` 800 + 531. [MEASURED] The candidate edges alone therefore do not form a 2-connected graph; the tour supplies everything else, which is *why* LKH adds tour edges and why removing them is not an option.
- With the tour in, all three dev graphs are 2-connected and bridge-free — so the structural hardness signal at `k=2` is not a near-threshold indicator. The $k=1$ positive control (adversarial graph only) is **disconnected** (475 of 532 vertices in 163+ components) and its $\lambda_2 n$ is 4.3 against 11 735 at `k=2`: an order-of-magnitude gap, so any classifier variant that is between the two values is a genuine borderline case and not an estimator artefact. [MEASURED]
- Nothing here says a 2-connected $G_c$ makes the instance *easy*; it says the connectivity obstacles are absent. Sparsifiers and cut-preserving reweightings do not transfer the claim: a cut sparsifier preserves cuts only up to $(1\pm\epsilon)$, and cut and spectral sparsification are provably different guarantees (2008.05648). [LIT]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`CLASSIFY`: produces, per instance and per candidate-type setting, a tuple that (i) tells `BUDGET` whether to spend the budget on search or on rebuilding candidates, and (ii) tells a merge/exchange stage whether single-exchange tours stay connected. Also feeds `CAND` by reporting the *tour-dependence* of the graph: the same point set at different incumbents has different structure only through $E(T)$, and that difference is exactly the part that matters (measured). [MEASURED]

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [DOMAIN] for the RGG literature; the transfer statement is ours.*
`mechanism`. Nothing here solves a TSP. What survives is the peeling order and the diagnostics; what does not survive is the RGG literature's asymptotic regime ($n\to\infty$ with fixed `k`), which is a regime in which LKH is already out of budget.

## 9. Target instance families

*Evidence in this section: [HYP].*
All families; the classifier is the cheapest way to tell them apart. Uniform: `k=2` NN is often 2-connected. Clustered: bridges appear between clusters at small `k`. Grid: NN graph is 2-connected, low cycle rank. Hole-rich/boundary-rich: `k` to reach 2-connectivity grows with the number of holes. Distance type irrelevant (only the order of distances is used). [HYP]

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
Standalone stage before `Run_LKH`: read the `.tsp`, build $k$-NN/$k$-FN (scipy or harness tree), read nothing else, emit a JSON line `{instance, k, components, cut_vertex_free, bridges, cycle_rank, class}`. No LKH patch. Output path suggested: `tsp/routes/r6_b2/data/raw/structure.jsonl`. [HYP]

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Predicted benefit 0.1–1 % tour quality on the *hard* tail only, and a *selection* benefit of at most a few seconds of preprocessing on instances where LKH's candidate ascent is the bottleneck. Falsified if the structure class is constant across the harness suite (then it carries no information for BUDGET/SELECT). The gain is not in the tour; it is in deciding whether a later hypothesis (H6-B2-002, H6-B2-003) applies. [HYP]

## 12. Expected cost

*Evidence in this section: [MEASURED] at n<=1291; [HYP] at n=5000.*
$O(n^2)$ if built from the matrix (200 MB, ~1–2 s at $n=5000$ on this host's observed throughput); $O(n\log n)$ with a $k$-d tree, tens of MB, amortised once per instance. [MEASURED for the matrix route at $n\le1291$; HYP for $n=5000$]

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
Cost ≈ 2 CPU-minutes, no LKH. Instances: `d1291`, `pr1002`, `att532` (dev), `k ∈ {1,2,3,4}`. Control: the `k=1` adversarial-only row (must be classified `disconnected`; the classifier must separate it from `k=2`). Pre-registered threshold: the classifier reports at least three distinct classes over `k∈{1,…,4}` on ≥ 2 of 3 instances, AND `k_max` (smallest `k` with a bridge-free, cut-vertex-free tour-added graph) is not identical on all three. If both fail, the signal is constant and the record is downgraded to `screened-out`.
```
cd /home/wufy/projects/LKH3 && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r6_b2.probe_committed_spectrum
```

## 14. Prior TSP attempts

*Evidence in this section: [LIT] arXiv searches negative; [MEASURED] the contradiction row.*
Searched arXiv title/abstract for "treewidth × traveling salesman" (0 hits), "separator × traveling salesman" (only comb-separator quantum heuristics and Euclidean coloured-TSP PTAS — not about candidate graphs). Programme record: `E5-A6-002` measured the dependency-graph census at $n\le12$ (treewidth 0 in 82/90, no cut vertex in 90/90). **This record contradicts the extrapolation of that finding**: at $n\ge 532$ the *tour-added* candidate graph has cycle rank 1332–2915 and is 2-connected, so "no cut vertex" is *typical*, not *informative*, at scale. The Round-5 treewidth-0 law and this record answer different questions (dependency graph of a tour difference vs candidate graph of an instance). [MEASURED]

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. The classifier is constant on the harness suite ⇒ it cannot feed `SELECT`; stop.
2. The `k`-NN/$k$-FN graph from a $k$-d tree diverges from the matrix version at scale (duplicate distances, ties) ⇒ every measured row must be re-derived with ties broken identically; if the tie-break changes the class, the feature is unstable.
3. A downstream user reads "2-connected" as "the 5-opt space on $G_c$ is fine" — that is not claimed; the 5-opt space also uses tour edges in ways a graph's connectivity says nothing about.
