# Lead notebook — Round 3, reoptimised forcing (2026-12-02)

- Question: can we keep fixed-price increasing differences when each forced
  problem is allowed its own price? Can we at least rely on diminishing returns?
- Outcome on `K4`: neither. The two mixed differences have signs `−2` and `+2`
  on one strict metric; all queried bounds attain the corresponding *true*
  constrained tour cost. This is a structural effect (co-occurrence and
  incompatibility), not a dual relaxation error.
- Complete primal–dual certificate and review target: [X-AUX-001](../counterexamples/X-AUX-001-reoptimised-forcing-not-modular.md).
  Direct, integer reproduction: [script](artifacts-round3/forced_dual_k4.py) and
  [captured output](artifacts-round3/forced_dual_k4.json). CPU 18; no external
  solvers or random data. No caller evaluates search quality or reads references.
- Consequence for M-E/FUSION: maximum over *complete-query* price certificates is
  valid; do not sum gains from individually optimised force sets. A common dual
  price bank may strengthen a joint lower bound but does not inherit
  supermodularity. For small cases first establish how much a common field
  already captures; only then expend time on branch-specific ascent.

## Additional independent control for V and M-C

[T-AUX-001](../theorems/T-AUX-001-grid-chain-product-ensemble.md) is a complete
finite theorem submitted for review: an alternating-offset 4×4 grid chain
has a two-edge interface, six local cycles per block and therefore `6^r`
exact planar, undirected optima. A direct 32-vertex nearest-link enumeration
checks the two-block count 36 without using the product. Review the cut/cap
bijection and recompute the 4×4 count by another mechanism (e.g. include/exclude
unit edges with vertex degree and cycle tests, or fixed-endpoint subset DP).
