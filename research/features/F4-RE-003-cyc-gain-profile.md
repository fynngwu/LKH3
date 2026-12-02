# F4-RE-003 — alternating-cycle gain profile of a tour pair

- **Feature id:** F4-RE-003
- **Route / owner:** RE / re
- **Meaning:** for `D = A Δ B` with `z` degree-4 vertices: the sorted list of per-piece gains and
  the size profile (vertices per piece), under a stated transition-system convention.
- **Evidence:** E4-RE-002 — three regimes: (i) 3–6 small-gain cycles (distinct basins, d1291
  10 s → opt: k = 75, gap 135 = −102−79−29−6); (ii) one large cycle (same basin, 3 s → 60 s: one
  38-vertex alternating structure with 92 % of the gap); (iii) hundreds of edges at ~0 cost
  (fl1400: k = 298–478, best trail gain 5).
- **Use:** decide, from a *pair of the solver's own tours* (allowed), whether a repair step should be
  a single large k-opt exchange or a plateau walk. Offline only for now.
