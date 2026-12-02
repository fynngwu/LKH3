# F4-GE-007 — LKH α-value as the incumbent ranking feature (control)

- **Name:** `anti_alpha` (code: `geomlib.alpha_pairs`, symmetric max of the two node β-values)
- **Expression:** for pair (i,j) let β_i(i,j) = min over x ∈ X\{i,j} with `h_i t ≥ d_ij` of
  `d_ix` (LKH `GenerateCandidates.c`), symmetric α = max(β_i, β_j)/d_ij in [1,∞).
- **Meaning:** 1 + the excess over 1 of the smallest α ≥ 1 candidate condition — i.e.
  (almost) LKH's own candidate score.
- **Computation:** O(mn) for m pairs (vectorised), the same as LKH's own step.
- **Conditions:** Euclidean distances; the value is for the *candidate-list* order it is
  compared with.
- **Complexity:** O(mn) for m pairs (vectorised), the same as LKH's own step.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** the best *unconditional* separator (AUC 0.93–0.95), but
  **non-monotone in the far band**: rank ≥ 8 edges have α-AUC 0.15–0.43 (inverted) on 7/9
  instances. Conditional residual of α itself is 0 by construction (it is the stratifier).
- **Real solver contribution:** the incumbent; any new score must beat it *conditionally*.
- **Evidence grade:** EMPIRICAL (E4-GE-002).
