# A8 BRIEF — Cross-domain tool transfer (literature → hand-computable core case)

**Rule:** no paper summaries. For each source you must extract **one
hand-computable core case**, re-implement it, and construct the corresponding
combinatorial-optimisation object.

**Targets (in this order)**
1. Garland & Heckbert, *Surface Simplification Using Quadric Error Metrics*
   (1997): derive the 4×4 quadric, the error of collapsing `(v1,v2)`, and — the
   important part — why it is *additive and accumulable*. Then state exactly
   which of those two properties survives for a TSP path block. Hand case: a
   plane, a corner, and a boundary edge, each collapsed; show the quadric error
   is 0 / positive / boundary-penalised. Translate: is there a combinatorial
   analogue where "the cost of forcing this merge" is a sum of per-constraint
   terms? Cross-check against the Lead's verified fact that per-edge `R` cannot
   be summed (rectangle family) — that is *evidence against* an exact QEM
   analogue, and A8 must say why the analogy breaks (QEM collapses a *continuous*
   vertex with a quadratic potential; a TSP merge commits a *combinatorial*
   adjacency).
2. Hoppe, *Progressive Meshes* (1996): the collapse/split record with the
   vertex-split inverse. Hand case: a 5-vertex strip; write the collapse
   sequence and the exact inverse. Translate to tour blocks (see A3's lemma) and
   identify what a tour cannot do that a mesh can (no geometry to interpolate).
3. Walshaw, *A Multilevel Approach to the TSP* (2002): which coarsening is used
   (tour-data reduction / cluster contraction), what is preserved, and what the
   measured gains were at the time. Extract the *cheapest* falsifiable mechanism
   it implies for us.
4. Cook & Seymour, *Tour Merging via Branch-Decomposition* (2003): the exact
   statement of what is solved (parent-union optimisation) and its complexity
   parameter. Hand case: two 5-city tours with one common edge; draw the
   branch-decomposition and compute the merge by hand.
5. Static condensation / Schur complement (FEM): derive the 2×2 block
   elimination formula; state the precise reason it cannot be copied to TSP
   (linearity, superposition). Then find the *correct* discrete analogue: the
   min-plus elimination, and check on the interface-matrix merge whether it is
   the exact discrete Schur complement — this is a concrete, checkable claim.
6. One item from: renormalisation group (decimation of a spin chain and its
   exact block-spin flow), min-plus algebra (tropical rank, min-plus
   eigenvector), graph coarsening/heavy-edge matching, model order reduction.
   For whichever you choose, the hand case must be computed.

**Deliverables:** `D5-A8-*` / `L5-A8-*` for the discrete-Schur-complement claim
(if it checks out), `E5-A8-*` for the QEM-analogy failure analysis,
`research/routes/A8/SOURCES.md` with, per source, the four mandatory answers
(what object, why it works, which hypothesis is necessary, whether a TSP
counterpart exists) plus the computed core case. Anything you find that another
route can use immediately must be written into `research/routes/A8/TRANSFER.md`
as a one-paragraph handoff with the exact next computation.
