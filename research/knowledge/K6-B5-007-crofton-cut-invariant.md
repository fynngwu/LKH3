# K6-B5-007 — Integral geometry as a cut invariant: Crofton/Poincaré read on closed tours

- **Domain:** geometric processing / integral geometry (Crofton formula; Poincaré's formula
  for intersecting curves)
- **Route:** B5
- **Owner:** b5-graphics
- **Date:** 2026-12-04
- **Status:** deep-dive (the "closed-tour normalisation" argument is this route's derivation; the
  integral-geometry identities are [LIT])
- **Maturity:** textbook (integral geometry)
- **Modules:** `CLASSIFY` (as a label), `DECOMP`
- **Scores:** gain=1 match=2 scope=2 overhead=1 difficulty=1 maturity=4 novelty=3 cheap=5 → priority=+11
  (1+2+2+4+3−1−1)
- **Sources:**
  - https://en.wikipedia.org/wiki/Crofton_formula — `length(γ) = ¼ ∬ n_γ(φ,p) dφ dp`, additivity of
    both sides over concatenation, and PROOF SKETCH: "both sides are additive … it suffices to
    prove the formula for a single line segment … the integral must be a constant times the length".
  - https://en.wikipedia.org/wiki/Hausdorff_distance — the distance between point sets, the metric
    that a set-based "tour as a curve" would live in.
  - https://en.wikipedia.org/wiki/Curvature — curve vs surface curvature; the reason a planar tour
    with no preferred direction has structure that survives only in the 1-D/2-D integrals.

## 1. Origin problem and history

Integral geometry turns a *function of a curve* into an *integral over all lines*: Crofton's
formula gives length as the mean number of intersections with a random line. Poincaré's formula
says two rectifiable curves `C, D` in the plane satisfy
`∫_{E²} |C ∩ T(D)| dT = 4|C||D|`. The question this profile answers is whether a tour's *winding/nesting* structure (how many
times it winds around a region) carries information its edge list does not. The answer is
decisive:
**no, not through these integrals, and for an exact reason.**

## 2. Core mechanism and data structure

For a tour `τ` (a closed polygonal curve through the `n` points) define `W(q) =` winding
number of `τ` about `q`. Fact 1: `deg(τ) = 1` for all simple tours (every Hamiltonian cycle of
a point set is simple in the plane unless it self-crosses; an optimal Euclidean tour is simple),
so `W(q) ∈ {0, 1}` and `∫ W dA = area(enclosed)`. Fact 2 (Cauchy's surface-area formula, listed on
the fetched page's applications): `perimeter ≥ π · width_avg`, i.e. the perimeter is *at least*
`2 · diameter` and equality is the degenerate segment — so a tour's winding integral varies in a
narrow band and is not a discriminating statistic.

## 3. Why it wins (it does not — and why that is useful)

The Crofton identity is **additive over concatenation** [LIT, proof sketch]: the left side of
`length = ¼∬ n dφdp` is a sum over the tour's edges. So any classifier built on `∬ n dφ dp` is a
linear functional of edge lengths; and `n_τ(φ,p)` counts crossings, which for a simple closed
curve is `2 · 1{p between the two support lines}`, so the integral reduces to width statistics
of the point set — already in the S1 feature toolbox. Poincaré's formula likewise reduces to
`|C||D|`, a product of lengths. **Corollary:** no "winding/nesting" descriptor can beat the
edge-length features in a classifier whose features are edge-set functionals. What *does* remain
is the **set** of tours (Poincaré counts how many shifted copies intersect: the translation-family
of a tour), which is a way to talk about *near* tours; but "near" in `E²` is not "near" in cost.

## 4. Complexity

`O(n·s)` for `s` sampled lines; the Crofton integral is estimable from `n` edge lengths, i.e.
`O(n)`.

## 5. Implementations

`O(n)` with the edge lengths; no library (CGAL's geometry packages — not fetched — would host the
exact version).

## 6. Preconditions and known limitations

Requires a planar embedding; TSPLIB EXPLICIT and GEO have no trustworthy embedding. Non-metric
instances break the "simple tour" argument.

## 7. TSP sub-problem match

`CLASSIFY` only, and it reduces to length. Cannot express the adjacency-driven quantities
(`L5-A3-001`, `E5-AUX-001`) that the loss depends on.

## 8. Transfer: `analogy-only`

The identities transfer (they are exact); their *content* for TSP is a restatement of length
features. Transfer as a proof technique: yes (the additivity argument is a template for showing
that a proposed cut/integral statistic is linear in edges).

## 9. Target instance families

Euclidean; no discriminating power on any family.

## 10. Integration with LKH or our stack

None. This is a **screened-out** line with a proof, recorded so no successor re-proposes winding
number or Poincaré statistics as a feature.

## 11. Expected gain and its source

[HYP] None. Predicted: any classifier using these features has the same accuracy as using the
edge-length histogram; falsified by an improvement of ≥ 2 AUC on dev instances.

## 12. Expected cost

Negligible.

## 13. Minimal falsifiable experiment

Predicted null. The cheapest decisive test is the derivation in §1–§3 (a proof, not an
experiment): any Crofton statistic is `Σ_e w(e)`, so it cannot distinguish two edge sets of
equal total length.

## 14. Prior TSP attempts

`X5-A5-003` (spectral energy worse than edge count) is the same negative for a different linear
statistic. The winding/Poincaré reading is not in the records.

## 15. Risks and kill criteria

1. If the programme ever needs a *geometry* label for instance families, use the edge-length
   distribution (S1), not the winding integral.
2. If the application is not planar (3-D tour through space), Crofton still applies and the
   reduction to length still holds; do not spend on a "3-D winding" idea.
3. Any proposal with these as a *filter* is a static re-rank (`E4-RK-001`) in disguise; kill.

## Cross-links

- `X5-A5-003` (negative precedent); `L5-A3-001`; `E5-AUX-001`.
