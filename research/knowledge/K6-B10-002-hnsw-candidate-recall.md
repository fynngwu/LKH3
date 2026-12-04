# K6-B10-002 — HNSW (hierarchical navigable small world) proximity-graph index for candidate recall

- **Domain:** information retrieval / approximate nearest-neighbour search
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production
- **Modules:** CAND
- **Scores:** gain=3 match=5 scope=4 overhead=3 difficulty=2 maturity=5 novelty=2 cheap=4 → priority=14
  (gain 3 + match 5 + maturity 5 + cheap 4 + novelty 2 = 19; − overhead 3 − difficulty 2 = 14)
- **Sources:**
  - `https://arxiv.org/abs/1603.09320` — abstract: multi-layer proximity graph, randomly selected
    maximum layer with exponentially decaying probability, "logarithmic complexity scaling",
    neighbour-selection heuristic "increases performance at high recall and in case of highly
    clustered data".
  - `https://raw.githubusercontent.com/nmslib/hnswlib/master/README.md` — parameters `M`
    (max outgoing connections), `ef_construction`, `ef` (search), the claim that `M` affects memory
    "~M", supported distances `l2`/`ip`/`cosine`, header-only C++11.
  - `https://raw.githubusercontent.com/nmslib/hnswlib/master/LICENSE` — Apache License 2.0.
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/faiss/impl/HNSW.h` —
    `SearchParametersHNSW{efSearch=16}`, `HNSW{efConstruction=40, efSearch=16}`,
    `HNSWStats{ndis, nhops}` (distance computations and hops are measured per search — the recall
    accounting hook we would use).
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/faiss/IndexHNSW.h` and
    `.../faiss/README.md` — index variants `IndexHNSWFlat`, `IndexHNSWPQ`, `IndexHNSWSQ`; the README
    says HNSW "add[s] an indexing structure on top of the raw vectors"; source header states the
    MIT licence.
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/LICENSE` — MIT License.
  - `https://raw.githubusercontent.com/nmslib/nmslib/master/README.md` — NMSLIB Apache 2.0,
    "standalone implementation of our fastest method HNSW also exists as a header-only library".

## 1. Origin problem and history

Vector search at scale: given a query vector, return its nearest neighbours without scanning the
corpus. Tree-based structures degrade in high dimension (the curse of dimensionality in search, not
in learning); proximity graphs do not. HNSW (Malkov & Yashunin; first version 2016, TPAMI version
2018 per the hnswlib README) replaced the flat navigable-small-world graph with a *hierarchy* of
graphs whose links are separated by characteristic distance scale, and added a neighbour-selection
heuristic for clustered data. It is now the default ANN index in FAISS, hnswlib, NMSLIB and most
vector databases.

## 2. Core mechanism and data structure

- Each point gets a maximum level `l` drawn from a geometric distribution (exponentially decaying
  probability, per abstract), so layer `l` contains roughly `1/p^(l+1)` of points.
- Each point keeps at most `M` neighbours on levels `> 0` and `2M` on level 0 (hnswlib README: `M`
  is "the maximum number of outgoing connections"; FAISS `HNSW.h` comment: "2*M links on level 0
  and M links on levels > 0").
- **Insert**: greedy descent from the top layer to level `l+1`, then a search with beam width
  `efConstruction` at each layer ≤ `l`, connecting to the best `M` candidates and re-pruning the
  neighbours of those candidates (`shrink_neighbor_list` in FAISS `HNSW.h`).
- **Query (k-NN)**: greedy descent to level 0, then a best-first beam search of width `ef` at level
  0 with a dynamic candidate set of size `ef` and a result heap of size `k` (FAISS
  `search_from_candidates`). FAISS defaults: `efConstruction = 40`, `efSearch = 16`.
- Two comparison conventions exist: `CMax` (smaller is better, L2/Hamming) and `CMin` (larger is
  better, similarity) — FAISS `HNSW.h` "The two comparator flavors".

## 3. Why it wins

The hierarchy turns a flat graph search into a *scale-separated* descent: upper layers make long
hops between far regions, lower layers refine locally, so the number of distance computations per
query grows like `O(log n)` rather than `O(n)` in practice (abstract: "logarithmic complexity
scaling"). The neighbour-diversity heuristic is what makes it robust on clustered data: a node keeps
neighbours in *different directions* rather than the `M` nearest, which keeps the graph connected
across cluster gaps.

## 4. Complexity

- Search: abstraction says logarithmic scaling. `[LIT]` (abstract). Effectively
  `O(ef × log n)` distance computations; FAISS exposes the actual count as `HNSWStats.ndis`.
- Memory: `n × M × sizeof(int32)` bytes for links on level 0 (2M), roughly "~M" per the hnswlib
  README. At `n = 50 000`, `M = 16`, that is ~50 000 × 32 × 4 B ≈ 6.4 MB — negligible on this host.
- Build: one insert is a sequence of beam searches; `O(n × efConstruction × log n)` distances.

## 5. Implementations

| package | licence (read) | language | usable here |
|---|---|---|---|
| hnswlib | Apache-2.0 (LICENSE fetched) | header-only C++11 + Python bindings | yes, `pip install hnswlib` |
| FAISS | MIT (LICENSE fetched) | C++ + Python; `IndexHNSWFlat`, `PQ`, `SQ`, `RaBitQ` variants | yes, but a heavier dependency |
| NMSLIB | Apache-2.0 (README fetched) | C++ + Python, non-metric spaces | only needed for exotic distances |

For Euclidean TSP points, `hnswlib` with `space='l2'` is the minimal dependency.

## 6. Preconditions and known limitations

1. **Dimension**: HNSW's advantage is in the tens-to-hundreds of dimensions. TSP points are
   `d = 2`; in 2-D the graph is degenerate (the HNSW search becomes nearly a local walk) and
   `ef` must be raised to recover exactness. This is the precondition that fails first on TSP.
2. **Determinism**: levels are drawn randomly (FAISS has since added a deterministic builder, per
   the `HNSW.h` comment on `hnsw_add_vertices_deterministic`, but the hnswlib Python API still takes
   `random_seed`). For reproducible candidate files, a fixed seed is mandatory.
3. **Recall is empirical**: there is no guarantee; it must be measured against exact search on the
   same points (we have exact KD-tree k-NN at `n = 50k`, per the charter's memory cap — the
   measurement is feasible only with chunked queries, no `n × n` matrix).
4. **Insert-only**: deletions are marked (`mark_deleted`); irrelevant for a static point set.

## 7. TSP sub-problem match

`CAND`: produce for each node the `k` candidate edges. What it would compute: exactly what a
KD-tree k-NN query computes, at possibly lower query cost, with possibly lower recall.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`. The hierarchy is *not* the useful part on 2-D points (a KD-tree is exact and already
`O(k log n)`); what transfers is the **neighbour-diversity heuristic** — keep candidates in distinct
directions, not the `k` nearest — which is a candidate-set *construction* idea, not a search-index
idea. That needs a separate record and a separate experiment; it is **not** ranked in this route's
top stop because it touches the CAND module, which `K6-B10-001` shows is not where the headroom is.

## 9. Target instance families

Uniform, clustered, grid: all at `n = 50 000`, where KD-tree k-NN is already fast and the only open
question is recall at a fixed query budget. Clustered data is the case HNSW's heuristic was designed
for (abstract).

## 10. Integration with LKH or our stack

Standalone stage in `tsp/routes/r6_b10/`: build an index on the coordinates, query `k = 10`
chunked, write a `candidate file` (LKH's row format `node1 node2 gain ...`), compare the edge set
against KD-tree output before any LKH run. No `SRC/` patch.

## 11. Expected gain and its source

`[HYP]` Gain from the index itself: predicted 0 ppm in tour quality at equal wall budget on 2-D
points, because exact KD-tree k-NN is already cheap at `n = 50k` (~30 ms with `workers=1` would be
0.05 % of 60 s). Falsified as an *index* if the recall also fails: then the whole point of even
testing is dead. The only surviving candidate is the diversity heuristic at `k` small (5–10).

## 12. Expected cost

Build ~O(n log n)–O(n M); query `n × elog n` distances. Well under 1 % of a 60 s budget at `n =
50k`; ~6 MB of links.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instances | u5k, u1k, g1k and a synthetic n=50k generator from S1 (`tsp/features/synth.py`) |
| control | exact KD-tree k-NN (`scipy.spatial.cKDTree`, `workers=1`), same `k` |
| measure | (i) recall@10 of the index vs exact, (ii) wall time per query batch, (iii) `HNSWStats.ndis` |
| threshold | index is worth using only if it is ≥ 1.5× faster than KD-tree at recall@10 = 1.0 on all three |
| cost | ≤ 5 CPU-minutes, memory ≤ 200 MB (chunked, no n×n matrix) |
| artifact | `tsp/routes/r6_b10/data/hnsw_recall.json` |

## 14. Prior TSP attempts

Searched `research/` for "HNSW", "LSH", "approximate nearest", "ANN": matches only in
`research/domains/B1`/`PRIOR_COVERAGE` describing ANN as an *open* B10 line; B1 owns the geometric
data-structure view. No measured TSP attempt in this repository. The classical TSP-side structures
(neighbour lists, Delaunay, quadrant neighbourhoods) are all *exact*; the idea of *trading* recall for
candidate-generation speed has not been asked here.

## 15. Risks and kill criteria

1. `d = 2` makes the index pointless — measured recall identical, time worse → kill the index line.
2. The candidate edge set that matters is defined by *tour structure*, not Euclidean proximity
   (cf. `E4-RK-001`'s rank-stratified row set) → an ANN index optimises the wrong recall.
3. Determinism: random levels make candidate files irreproducible unless seeded — a hidden cost for
   the eval protocol.
