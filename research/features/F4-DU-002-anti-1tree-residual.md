# F4-DU-002 — Anti-1-tree residual `r_y(e) = c_e − y_i − y_j` and its per-move score

- **Feature ID:** F4-DU-002
- **Route:** R4-DU. **Date:** 2026-12-02. **Status:** theoretically exact,
  empirically redundant with F4-DU-001/α (E4-DU-001).
- **Definition.** With a price field `y` (any valid field of the free-cycle dual,
  L4-DU-002), the per-edge residual `r_y(i,j) = c_{ij} − y_i − y_j`; the
  per-move score of an exchange `Δ` is `Σ_{Δ⁺} r_y − Σ_{Δ⁻} r_y − 2 Σ_v d_v y_v`
  with `d_v` the degree change of the touched vertices (L4-DU-002 item 2).
- **Soundness.** Any exchange's exact cost change; and if `Y(y) ≥ 0` the residual
  of every edge in every tour is a valid bound component (`Σ_{e∈z} r_y = c(z) −
  2Σy ≥ 0`).  It is a *residual*, not α (prices cancel on cycles, L4-DU-002
  item 1).
- **Measured.** Taking `y = π` on the dev instances yields candidate rankings with
  recall 0.890 [0.866, 0.911] against LKH's list — no better than textbook α and
  worse than distance rank (0.941).
- **Where it *is* useful**: as the ranker/estimator inside a move evaluation
  (MF-04), with the O(k) bookkeeping, and as a cheap validity check of a field
  (`Σ r_y` over the incumbent tour ≥ 0).
- **Cost.** `O(k)` per evaluated move given `y`; building `y` is a global ascent
  (L4-DU-002 item 4), so it is not a way to avoid the preprocessing cliff.
