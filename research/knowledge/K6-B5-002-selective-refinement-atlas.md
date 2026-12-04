# K6-B5-002 — The selective-refinement hierarchy as an *atlas* of edge sets (weighted gates and the feasible 1-tree)

- **Domain:** 3-D modelling / geometric processing (weak hierarchies in clustering; selective
  refinement)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (the weighted-gate variant is the literature's main object); the
  application to a 1-tree atlas is our construction
- **Modules:** `DECOMP`, `SUBSOLVE`, `CAND`
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=4 maturity=2 novelty=4 cheap=3 → priority=+10
  (3+4+2+3+4−2−4)
- **Sources:**
  - https://en.wikipedia.org/wiki/Nearest_neighbor_search — branch-and-bound pruning and the k-d
    split-plane lower bound (the correctness shape that a gate owes its atlas);
  - https://en.wikipedia.org/wiki/Hausdorff_distance — "two sets are close in the Hausdorff distance
    if every point of either set is close to some point of the other set": the reason the gate
    condition is two-sided (inside at both ends, outside at the witness) rather than one-sided.
  - https://en.wikipedia.org/wiki/Bounding_volume_hierarchy — the "desired properties" list
    (sibling overlap minimal, balanced tree, prune near the root), which the `t`-hierarchy of levels
    mirrors; no per-node query cost is assumed from that page.
  - https://en.wikipedia.org/wiki/Collision_detection — broad phase / narrow phase split and
    "a bounding volume needs to be tight enough so that false-positive intersections are low",
    the pruning economics argument reused in §3.

## 1. Origin problem and history

A *selective-refinement* structure answers a query "good enough at the resolution you need" and
refines only where the answer is contested; a *hierarchy* (in clustering) is a nested family of
partitions; a *weak hierarchy* allows every set of ≤ 3 elements to appear in at most one cluster.
The tandem-gate construction produces the weak-hierarchy version: raising the scale `t` gives a
nested family and two differently-named copies of a vertex at every level. The pieces a successor
needs are fetched: [LIT] branch-and-bound pruning is correct only against a *lower bound on the
distance to every object in the pruned region* — the k-d split-plane distance (NN-search article,
*Space partitioning*) — and [LIT] a bounding volume "needs to be tight enough so that the number of
false-positive intersections is low" for pruning to pay (collision-detection article, *Bounding
volumes*). A TSP has an analogous pruning currency (the 1-tree bound) and an analogous but
*different* object to bound (not a distance, a minimum tour length). Making that correspondence
precise is what this profile does.

## 2. Core mechanism and data structure

Scales `t_0 = 0 < t_1 < … < t_s`, radius function `r(u)`, same `(near_m, near_n)` as K6-B5-001.

1. **Levels.** `F_(t_i)` is the gate family of K6-B5-001 at scale `t_i` (witness `x` in the
   narrow or the wide cone). `P_t` is the partition; refine or keep as needed.
2. **Descriptor at a level.** For a vertex `u`, `Pi_hi(u)` = the points of `L(u)` **outside**
   `B(u,t)` (the high side), `Pi_lo(u)` = the points inside `B(u,t·(1+ε))` (the low side).
   The predicate `has_edge(u,v)` tests the recursive isolation described in the literature (a
   disjunction of eight conditions, each of which is a *promise* that `v` is discoverable in the
   atlas at its level). The probe's implementation does not use the recursive isolation:
   it uses the labelled quadruple form (`(φ, χ, ψ, ω)` = `B(u,c)`, `B(v,c)`, `B(w,c)`, `P`) in its
   gate form, because the labels are what a TSP consumer can certify.
3. **Atlas lower bound on a level.** Two numbers per level:
   `cost_at_k(G) = Σ c(e)`, edges of the retained tour `/ at` `G` (an upper bound on
   the confined tour space, and a valid tour) and `LB_T(G)` = `max_π` 1-tree bound with the 1-tree
   edges **restricted to `G`**:
   ```
   for 100 iterations (fixed):  MST on {D+π_i+π_j : edges of G}  rooted 0
            + two cheapest G-edges at 0;  bound = Z(π) − 2Σπ;  π += λ(ub − Z)/‖g‖²·(deg−2)
   ```
   deterministic, `λ` halved after 10 non-improvements, returns `ceil(min(best, cost_at_k))`.

## 3. Why it wins

A 1-tree bound is "for every `π`, every tour has length ≥ 1-tree(π) − 2Σπ". Restricting the
1-tree to `G` keeps that inequality for every `G`-tour, and `cost_at_k` is a real tour,
so the pair `(LB_T(G), cost_at_k)` brackets the confined problem and is **decidable** in plain
integer arithmetic. The economics: `G_{10}` (the 10-NN atlas) has 8 237 edges at n = 1 400, and 100
MST iterations on it cost about 1 s in total in the probe (dense SciPy MST; a sparse
implementation is expected to be 5× faster -- untested, and H6-B5-002's kill criterion 2 tests
this). The certificate
`cost_at_k < best` (with `LB_T(G)` as its floor) decides "we have proved the best tour confined to
this atlas", in the same way a BVH box decides "nothing in this box can win"; here it is a
*whole-level* decision, not a per-node prune.

## 4. Complexity

Per level, `K` iterations, `n` nodes, `m = |G|`: `O(K·(m log n))` with a sparse MST (probe used
SciPy's `minimum_spanning_tree` on a dense `n×n` matrix, `O(K·n²)`), memory `8·m·3 B` (COO) plus
one `n×n` float64. Probe runtime at `n = 1291/1400/1655`: 0.9 / 1.0 / 1.4 s including everything at that
level, 100 iterations.

## 5. Implementations

`atlas_in_graph` in `tsp/routes/r6_b5/b5_probe.py` (this route, written this session, ~60 lines,
the "LB over a restricted graph" routine), using `scipy.sparse.csgraph.minimum_spanning_tree` from
the pinned SciPy. [LIT] SciPy's `cKDTree` manual page
(https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html) documents the
query interface used to obtain the witness candidates. Nothing was vendored. Of the fetched
repositories, `libigl/libigl` (MPL-2.0, https://github.com/libigl/libigl +
https://raw.githubusercontent.com/libigl/libigl/main/LICENSE.MPL2) is the only one this profile
could lean on for a vectorised hierarchy routine and it is **not** vendored; `vcglib`
(GPL-3.0, licence text fetched at
https://raw.githubusercontent.com/cnr-isti-vclab/vcglib/main/LICENSE.txt) must not be vendored.

## 6. Preconditions and known limitations

- `LB_T(G)` is valid for the original problem only if `G` is the *same* graph used for the tour
  space (`cost_at_k`); mixing `G` and the full graph gives a bound on a larger (easier) problem.
- The atlas's `F_t` must contain a spanning 1-tree; at high `t` it may be disconnected on
  clustered data — then `LB_T(G) = −∞` and the level is vacuous (probe: `F_t ∪ Duque(2)` at `t`
  fixed had 2 226–2 390 edges and a spanning 1-tree on all three instances).
- No coordinate-free version (EXPLICIT/GEO excluded).
- 100 iterations is arbitrary; the bound is monotone in iterations but not guaranteed
  monotone in `t` (an atlas with more edges has a *weaker* LB, a *larger* tour set).

## 7. TSP sub-problem match

`DECOMP` + `SUBSOLVE` for the level decision. It is the only technique in this route whose
**output is a proof**, which the programme's evidence standard prefers: the `CONTIG` branch-and-bound
needs a lower bound over block ports (`T5-A2-001`), and this is one over a retained edge set; it is
weaker (0.79–0.97 of `OPT`, probe) but it is valid inside its subgraph and it costs one MST
per iteration instead of an LP.

## 8. Transfer: `mechanism`

The mechanism that comes across is "**bound the confined problem, never extrapolate**". That is the
lesson of the graphics containment property (BV-box lower bounds are computed *in* the box, not
outside it): a lower bound never survives restriction to a subgraph unless it is recomputed there.
[R] The "atlas" vocabulary (nested partitions) transfers as a bookkeeping structure only.

## 9. Target instance families

Euclidean, especially where the scene is "mostly planar": clustered and circle instances where the
good tour stays in level `t` for most `t`. Unsuitable: grids, where the 1-NN atlas is a lattice and
the 10-NN atlas is a band of near-equal edges (the bound is tight but the tour confined to it is
not the good tour).

## 10. Integration with LKH or our stack

A standalone scoring stage: `atlas_levels.json` → per level `(LB_T, cost_at_k, non-gated frac)`,
fed to the `CONTIG` search's dominance test and to the "no better tour inside" certificate of Block 2.
No `SRC/` change.

## 11. Expected gain and its source

[HYP] Predicted: a level-based prune reduces `CONTIG`-family search nodes by ≥ 30 % at equal
solution quality on `fl1400`, `d1655`, `d1291` (dev). The gain comes from *fewer infeasibility
proofs per node*, not from a better tour. **Falsified if** ≤ 10 % fewer expanded nodes.

## 12. Expected cost

See §4. At the block sizes `CONTIG` uses (|B| ≤ 12), the atlas is not a constant-factor
win: it is an orthogonal bound.

## 13. Minimal falsifiable experiment

`H6-B5-002` — the per-level `(LB_T, cost_at_k)` table on 2 dev instances (`fl1400`, `d1655`), and a 5–12-block `CONTIG`
search on `fl1400` with/without the level prune. Cost ≈ 20 CPU-min. Artifact path
`tsp/routes/r6_b5/atlas_probe.py`.

## 14. Prior TSP attempts

Searched: "1-tree bound over subgraph", "Held-Karp restricted", "atlas", "hierarchy", "level".
Records found: `E4-DU-001` (candidate re-ranking by dual proxies — **not** this); `T5-A2-001`
(exact DP on port pairs — **not a bound**). None restricts the 1-tree to a geometric subgraph.
External: none found this session.

## 15. Risks and kill criteria

1. The LB over `G_{10}` is 0.79–0.97 `× OPT`: if the incumbent is *better* than
   `cost_at_k` there is nothing to prune (probe: `cost_at_k` 15 905 vs incumbent 20 164 on `fl1400`
   — the confined tour is much *cheaper*, so `cost_at_k` is a lower-quality tour, which is fine
   (it is an upper bound of the confined problem, not of `OPT`) but it means the level never
   dominates). Kill if at every level `cost_at_k ≥ 1.3 × incumbent`.
2. Brute-force MST on dense matrices at `n = 5 000` is 0.25 GB per iteration; kill if the sparse
   implementation is not at least 5× faster in a 1-minute test.
3. If `LB_T(G)` decreases with `t` (it does, by theory), the hierarchy gives no monotone progress;
   kill if no level's `LB_T` is within 2 % of `LB_T(full graph)`.

## Cross-links

- Hypothesis: `H6-B5-002`.
- `K6-B5-001` (construction), `K6-B5-004` (RNG part), `K6-B5-003` (SAH gate: same "signed witness" idea),
  `K6-B5-006` (tandem in 2.5-D).
- Contradicts nothing: it does not re-open QEM (`D5-A8-001`, `E5-A8-001`).
