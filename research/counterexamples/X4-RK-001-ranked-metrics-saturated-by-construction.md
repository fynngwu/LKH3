# X4-RK-001 — Learned candidate-ordering metrics on tour-edge labels are saturated by construction

- **Type:** Counterexample (methodological), with an explicit instance
- **Route:** RK
- **Owner:** rk
- **Date:** 2026-12-02
- **Status:** proved (explicit construction + measurement)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E-MC-001, E4-RK-001

## Statement

Let a node's candidate list be any set of edges incident to that node, let the
label be "edge of the reference tour", and let a scorer admit the k
lowest-scored edges. Since every node has exactly two incident tour edges, the
measurable quantity

  A(k) = admitted tour edges / (number of tour edges available at the node)

is bounded above by min(k, 2)/2 and equals 1 whenever k >= 2 **and** both tour
edges are in the list. Consequently "precision@k", "recall@k" and "tour-edge
retention at k" over such a list cannot distinguish a good score from a random
one once both tour edges are present: measured on pr1002 at k = 5, random scores
retain 99.7 % of tour edges and rank-based scores 98.8 %.

## Assumptions

Undirected tour (each node degree 2); list membership includes the node's tour
edges with high probability; k >= 2.

## Derivation

Degree-2 argument, as above: the numerator counts at most two edges per node, and
any score that puts both before the other k-2 candidates reaches the maximum.
There is no residual signal left for a model to learn.

## Evidence

`tsp/routes/r4_rk/src/rkadmit.py`; numbers in E4-RK-001; instance pr1002
(1002 nodes, 653 rank-0 tour edges in the candidate list) is the explicit
witness that a top-5 admission keeps at most 5 of those 653, i.e. a metric of
the form `admitted/653` cannot exceed 0.0077 for *any* score, while
`admitted/min(2,available)` is already 1.0.

## Status

proved (construction is a counting argument), witnessed numerically on 9 dev
instances, 2026-12-02.

## Implications

- Any RK/QV/PR route reporting ranking metrics on tour-edge labels must state
  the denominator and check it against the degree-2 ceiling first.
- NDCG/PR-AUC computed per instance over the full edge pool are **not** affected
  by this argument (their denominator is the whole pool, not a 2-element
  ceiling); they are affected by the different problem that the label is
  determined by far more than the features.

## Open Questions

Whether any label-side metric can predict end-to-end solver behaviour at all;
the RK route's own attempt to answer this is recorded in its REPORT.
