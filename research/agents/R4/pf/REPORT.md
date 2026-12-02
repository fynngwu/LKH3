# Route PF — path-level geometric filters inside the k-opt traversal

Route: PF (R4). Parent: Lead. Base: Round-4 tree at start of block.
Opened: 2026-12-02 18:55 Asia/Shanghai.

## Mission

Mechanism inherited from route PR, the direction that escaped both closed doors
(X4-GE-001: single-edge filters unsound; E4-AUX-001: candidate admission
saturated at k>=5).  For a path i–j–k in a tour, with a=|v_i v_j|, c=|v_j v_k|,
g=|v_i v_k|:

  L4-PR-001  δ = a + c − g = 4ac cos²(R/2)/(a+c+g)  ⇒ δ ≈ (ac/(2(a+c)))·R²
  T4-PR-002  2L = Σ|v_{i−1} v_{i+1}| + 2Σδ             (exact tour identity)

Filter idea: when extending a k-opt candidate pair (t1,t2) with a continuation
(t2,t3), reject the extension when the resulting local substitution pays twice
for a sharp turn on a long leg.  O(1) per test, a *path* filter not an edge
filter.

## Sections

(status appended as the block runs; see also HANDOFF.md)
