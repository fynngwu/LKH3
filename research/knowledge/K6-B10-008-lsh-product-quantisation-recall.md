# K6-B10-008 — LSH / product quantisation for candidate-edge recall (the compressed-index alternative to HNSW)

- **Domain:** information retrieval (LSH families, PQ / IVF-PQ)
- **Route:** B10
- **Owner:** b10-mlselect
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CAND
- **Scores:** gain=1 match=4 scope=4 overhead=3 difficulty=2 maturity=5 novelty=1 cheap=4 → priority=10
  (gain 1 + match 4 + maturity 5 + cheap 4 + novelty 1 = 15; − overhead 3 − difficulty 2 = 10)
- **Sources:**
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/faiss/IndexIVFPQ.h` — `IndexIVFPQ`
    "Inverted file with Product Quantizer encoding. Each residual vector is encoded as a product
    quantizer code"; parameters: `nlist` (inverted lists), `M` (sub-quantisers), `nbits_per_idx`;
    `use_precomputed_table` ("size nlist * pq.M * pq.ksub"); polysemous filtering
    (`polysemous_ht`, "Hamming thresh for polysemous filtering").
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/README.md` — "Some of the methods,
    like those based on binary vectors and compact quantization codes, solely use a compressed
    representation of the vectors and do not require to keep the original vectors. This generally
    comes at the cost of a less precise search"; "HNSW and NSG add an indexing structure on top of
    the raw vectors".
  - `https://raw.githubusercontent.com/facebookresearch/faiss/main/LICENSE` — MIT.
  - `https://raw.githubusercontent.com/nmslib/nmslib/master/README.md` — NMSLIB is "possibly the first
    library with a principled support for non-metric space searching"; Apache 2.0.

## 1. Origin problem and history

Billion-scale retrieval cannot keep float vectors in memory: PQ compresses each vector into `M`
bytes, IVF partitions the space with `k`-means so that only `nprobe` cells are scanned, and LSH
hashes to buckets so neighbours collide with higher probability. All three trade recall for memory
and speed. They are the reason IR can search a billion items in milliseconds.

## 2. Core mechanism and data structure

- **PQ**: split the `d`-dim vector into `M` sub-vectors of `d/M` dims; learn a codebook of `2^nbits`
  centroids per sub-vector; store `M` centroid ids. Distance ≈ sum of table lookups
  (`use_precomputed_table`, `nlist × M × ksub` floats).
- **IVF**: `nlist` coarse centroids; query scans the `nprobe` nearest lists only.
- **LSH** (family, `[LIT-UNVERIFIED]`): `h(x) = sign(r·x)`; banding `b` rows × `r` bands gives
  `P(collide) = 1 − (1 − s^r)^b` for cosine similarity `s`.

## 3. Why it wins

Memory: `M` bytes per vector vs `4d`. Speed: a table lookup per sub-quantiser instead of `d`
multiply-adds, and `nprobe/nlist` of the corpus touched. The invariant: for L2, PQ's distance error is
bounded by the within-cell radius the codebook can resolve; IVF bounds the scanned fraction by the
Voronoi cell mass.

## 4. Complexity

Query: `O(nprobe × (M·ksub lookups + list length))`. Build: `k`-means `O(n × nlist × iters)`.
Memory: `M` bytes/point + `nlist × M × ksub × 4` bytes of tables.

## 5. Implementations

FAISS (MIT, fetched): `IndexIVFPQ`, `IndexPQ`, binary index families. NMSLIB (Apache 2.0). Both are
heavy for a 2-D point set; `scipy`'s grid/KD-tree is the baseline anyway.

## 6. Preconditions and known limitations

1. `d = 2`: quantisation saves almost nothing (2 floats vs 1 byte plus table lookups), and IVF on 2-D
   is just a grid — which we already have.
2. PQ recall is *approximate by design*; a candidate list that misses a tour edge by one bucket is
   an error that no amount of downstream search repairs.
3. LSH with `r`-bit banding needs many hash tables for high recall → memory ≥ raw vectors.

## 7. TSP sub-problem match

`CAND` — same slot as HNSW (`K6-B10-002`).

## 8. Transfer: whole algorithm or mechanism only

`analogy-only` for PQ and IVF on 2-D points. The concept that *does* transfer is "scan a small
fraction of the space at a *measured* recall cost" — which is what LKH's quadrant/k-D-tree schemes
already do exactly.

## 9. Target instance families

Only worth considering if candidate generation ever moves to very high-dimensional *feature* spaces
(e.g. instance-embedding k-NN, `K6-B10-009`), not point coordinates.

## 10. Integration with LKH or our stack

None directly. If adopted for instance retrieval, `faiss`'s Python bindings + `nlist ≈ √n` is the
config.

## 11. Expected gain and its source

`[HYP]` 0 ppm in tour quality at 2-D; positive only as a speedup of an *exact-ish* structure, which a
grid/KD-tree already gives.

## 12. Expected cost

Memory `M` bytes/point; build `k`-means.

## 13. Minimal falsifiable experiment

No dedicated probe: run through `K6-B10-002`'s protocol, and only if HNSW recall shows a *time*
advantage worth chasing at 2-D (it will not). If that happens: same instance set, `nprobe ∈ {1, 8, 32}`,
recall@10 vs KD-tree.

## 14. Prior TSP attempts

Searched "LSH", "product quantis", "IVF": no TSP-side attempt in `research/`. The reference
(candidate lists) in LKH is exact-by-construction; LKH's `CANDIDATE_SET_TYPE = QUADRANT` is a spatial
partition with exhaustive in-quadrant scan — effectively a coarse IVF with `nprobe` = all.

## 15. Risks and kill criteria

1. 2-D: no memory or time advantage → kill.
2. Approximate recall on candidate edges is a *correctness* claim, not just a quality one → kill.
3. Adds a heavy C++ dependency (FAISS) for no gain → kill.
