# Route GE (Round 4) — Geometry & candidate-edge feature discovery

Opened: 2026-12-02 ~17:40 Asia/Shanghai. Agent: `ge`. Parent: `lead`.
Working dir: `/home/wufy/projects/LKH3`. Code: `tsp/routes/r4_ge/`. Raw: `tsp/routes/r4_ge/data/`.

## Question

Which local geometric invariants — beyond distance rank and Delaunay membership —
separate edges of optimal tours from edges of near-optimal tours, and can any of
them become a sound predicate or a cheap scoring term usable by a real solver?

## Plan (pre-registration)

0. Instruments: exact Held–Karp for n ≤ 16; LKH near-optimal tours for medium n
   (labelled); 22 TSPLIB reference tours for offline structure study only.
   Candidate machinery: k-nearest neighbours; Delaunay via scipy (check availability).
1. Per-edge feature matrix on dev instances: label 1 = tour edge, label 0 = matched
   non-tour control edges with comparable distance rank. Measure AUC, precision@k
   with k = LKH candidate-list size, conditional probabilities by rank stratum.
2. Falsifiable geometric conjectures, each with the minimal counterexample hunt
   (exact n ≤ 10 brute force where needed) and a statement of what survives.
3. Only for a feature family with large, stratified-stable effect: propose to Lead a
   minimal solver-facing test (reorder or bounded addition inside LKH candidate list).

## Pre-registered predictions

- **P1 (direction):** the Delaunay in-circle ratio (edge length / circumradius of
  the Delaunay-flipping quadrilateral, i.e. how far the edge is from being a
  *long* Delaunay edge) separates optimal from matched non-optimal edges with
  AUC > 0.6 — i.e. within the Delaunay/2-Opt candidate set the *relative* length
  still carries signal. Refutation: AUC CI includes 0.55 on ≥ half of instances.
- **P2 (sharpness):** there exists a rank-independent geometric predicate P (no
  learned parameters beyond a documented constant family) with
  P ⊆ 2-Opt candidate set that removes ≥ 30 % of LKH's candidate-list edges while
  losing < 1 % of optimal-tour edges. Refutation: smallest instance where it drops
  a verified optimal edge.

## Background jobs

(none yet)

## Log

- 17:40 literature/records read; dirs created.
