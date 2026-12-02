# F4-PR-002 — The turn deficit δ = |xy| + |yz| − |xz|

- **Feature ID:** F4-PR-002
- **Route:** R4-PR. **Date:** 2026-12-02. **Status:** measured; **recommended** as
  the loss-side statistic of a tour (T4-PR-002), not as an edge feature.
- **Definition.** For three consecutive vertices `x, y, z` of a tour:
  `δ = a + c − g` with `a = |xy|`, `c = |yz|`, `g = |xz|`. Exact closed form
  `δ = 4ac cos²(R/2)/(a+c+g)` where `R` is the turn angle (L4-PR-001 §1).
  Domain functional: `D(T) = (2L − Σ_i |v_{i−1} v_{i+1}|)/L` (T4-PR-002 §1).
- **Computation.** `O(n)` per tour, no geometry beyond distances: 3 square roots
  per vertex (or one `acos` per vertex). ~10 ns/vertex in C — well inside the
  ≤ 50 ns per decision budget.
- **Evidence (exact, n = 8..14).** `D` of the exact optimum: n-gon 0.085, grid
  0.506, uniform 0.390, Gaussian mixture 0.296, 4-cluster 0.109 (E4-PR-002).
  `δ ~ (ac/(2(a+c)))R²` at small turns, so nearly straight turns are nearly free
  (L4-PR-001 §2).
- **Why it is interesting.** It is the only *provable*, `O(n)`, scale-free
  tour-intrinsic quantity found in this block; it separates families more
  strongly than concentration `C` (factor 6 vs 3.7) and it is exactly the part of
  a 2-opt/3-opt move that a length difference does not show.
- **Where it fails.** As a *candidate* feature it re-ranked 0 of 532/1002/150/280
  tour edges at 5-NN granularity (E4-PR-003): the 5-neighbour neighbourhood is
  too small for turn structure to matter.
- **Do not use** any constant-times-`R` version of it: three such claims are
  withdrawn in L4-PR-001's Correction history.
