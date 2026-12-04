# K6-B11-018 — Persistent homology of the *tour* as a 1-cycle: winding numbers of candidate loops

- **Domain:** computational topology (cycles, winding numbers) applied to the tour itself
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** elementary (a winding number is a line integral/sum of angles); no library needed
- **Modules:** CLASSIFY, DECOMP
- **Scores:** gain=2 match=4 scope=3 overhead=1 difficulty=1 maturity=4 novelty=4 cheap=5 → priority = 2+4+4+5+4 −1 −1 = **+17**
- **Sources fetched this session:** the GUDHI material in K6-B11-002 established that H₁ of the Rips/α filtration is the object that "finds loops"; this record needs no further source because the impartial statistic it proposes — the **winding number of the tour about a point** — is a sum of signed angles, computable from coordinates with elementary trigonometry and is the standard way to test whether a closed curve encircles a point. `[DOMAIN]` for that standardness is asserted here on the basis of the definition, not of a fetched source; see §9.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] except where noted.*
Topological questions about closed curves are older than persistent homology: the winding number of a curve about a point is `(1/2π)∮ dθ` and is an integer that is invariant under deformation not crossing the point. Persistent homology re-packages such invariants as multi-scale features of a *filtration*. This record reverses the usual direction: it computes the invariant **of the tour** directly, which is cheap, exact on integer coordinates if done with `atan2` and rounded, and needs no library. It exists so that K6-B11-002's question ("does the tour wind around persistent loops?") has a *measurement* that does not depend on GUDHI, on a choice of Rips radius, or on a persistence threshold.

## 2. Core mechanism and data structure

*Evidence in this section: definitions are elementary; the statistic is ours.*

**Winding number of a closed polygonal tour `T` about a point `p`:**
`w(T, p) = (1/2π) Σ_i angle(p, T_i, T_{i+1})` summed over the tour's edges, where `angle` is the signed angle subtended at `p`. `w` is an integer for any `p` not on the tour; it is positive/negative depending on orientation and 0 iff the tour does not encircle `p`.

**Candidate loops** come from K6-B11-002 (persistent H₁ of the Rips/α complex). Each loop `γ` has an interior; any point `p_γ` in that interior gives `w(T, p_γ)`.

**The measurement:**
- `w = ±1` for most `p_γ`: the tour winds once around the hole — the expected behaviour on holey instances.
- `w = 0` for a `p_γ` inside a *genuine* hole: the tour avoids the hole entirely (goes around the outside) — possible and cheap to detect.
- `|w| ≥ 2`: the tour winds multiple times around the same point. **For a TSP tour this is a strong structural anomaly**: a tour that encircles a small region twice has a "spike" or a nested excursion; it is exactly the kind of global defect that 2-opt/Or-opt can resolve only with several simultaneous moves, which is E4-RE-002's "3–6 cycles" territory.

**Per-edge winding contribution** is a per-edge orientation sign; the *distribution* of contributions, not just their sum, localises where the winding happens.

## 3. Why it wins

*Evidence in this section: [HYP].*

Three reasons, in order of weight:

1. **Exactness and zero cost.** Winding is an integer computed in `O(n)` per point `p`. A claim about tour structure that is exact and integer cannot be an artefact of a hyperparameter, unlike any persistence threshold. If K6-B11-002's persistence-based version gives a noisy answer and the winding number gives a crisp one, the winding number is the better *measurement instrument*, and K6-B11-002 should be re-expressed in terms of it.
2. **It is a direct test of the BRIEF's question.** "Does the optimal tour wind around high-persistence loops?" becomes "is `w(T, p_γ)` equal for the reference tour and for weak tours, and does it predict the gap?" — a boolean/tabular answer, not a correlation.
3. **It generates a move, not just a statistic.** If `w(T, p_γ) ≠ w(T_ref, p_γ)` for some `p_γ`, the tour's *itinerary class* (how many times it encircles that point) differs from the reference's, and the repair must change the winding number. A move set that changes `w` by ±1 while preserving the tour structure is a *reversal of a sub-path that lies entirely in a half-plane from `p`* — i.e. a 2-opt. So the winding mismatch is a *target for 2-opt*, chosen globally rather than by local gain.

**Why over |E|?** `|E|` is per-tour and counts everything; `w(T, p)` is per-(tour, point) and says something |E| cannot: it is the degree of a map `S¹ → S¹`, invariant under all local moves that do not cross `p`. Two tours with the same |ΔE| can differ in winding. The comparison that matters is *winding mismatch predicts cost gap better than |ΔE| does* — the same regression form as X5-A5-003, which failed for the spectral energy. The reason this could succeed where the spectral energy failed: winding is a **topological invariant**, defined on the class of the curve, whereas the Dirichlet energy was a geometric norm dominated by the difference's high-frequency content (X5-A5-003's own explanation). A class invariant is exactly what a high-frequency difference vector does **not** carry.

## 4. Complexity

*Evidence in this section: elementary.*
`O(n)` per point `p`; for `L` loop centres, `O(n·L)`. With `L` = number of persistent loops (typically < 20), that is `O(20n)` — negligible. Memory `O(1)` beyond the coordinates. No complex, no library.

## 5. Implementations

*Evidence in this section: —*
None needed: ~30 lines of numpy using `np.arctan2` and a sum, then rounding to the nearest integer (with a check that the residual to an integer is below a tolerance — a self-check that must be asserted, because floating-point winding near a tour edge is ill-conditioned). The only external dependency is the loop centres, which come from GUDHI (K6-B11-002) or, for constructed holey instances, are known by construction.

## 6. Preconditions and known limitations

*Evidence in this section: [HYP].*
- Requires coordinates (EXPLICIT matrices excluded), and `p` must not lie on a tour edge (perturb `p` slightly and re-check; the winding number of an integer-tolerance computation must be stable under the perturbation, which is itself a filter for degenerate cases).
- Requires a choice of `p`: only points *inside a genuine hole* give a meaningful invariant. For a uniform instance every point has `w = ±1` trivially (the tour is a simple closed curve, so all interior points have the same winding); the measurement is informative only where there are holes, i.e. where the tour is *not* a simple enclosure of all points — which is the holey case.
- On an instance with no holes, `w(T, p) = ±1` for every interior `p` and 0 for exterior `p`, and this is a single boolean (inside vs outside) — no discrimination. **The record's claim is therefore restricted to holey instances**, which the harness suite currently lacks (S1 gap).

## 7. TSP sub-problem match

- `CLASSIFY`: winding profile of a tour against the instance's holes.
- `DECOMP`: a hole splits the tour into an inside path and an outside path.
- `LOCAL` (as a target selector): mismatch winding → 2-opt move that flips it.

## 8. Transfer: whole algorithm or mechanism only

`mechanism`, and a very transferable one: the invariant is computed on the tour, so there is no model of the point set to mis-specify.

## 9. Unverified background

*Not fetched; listed for a successor.*
- `[LIT-UNVERIFIED]` The winding number of a closed curve about a point not on it is an integer, constant on each connected component of the complement.
- `[LIT-UNVERIFIED]` Persistent H₁ features of a filtration are represented by cycles; a persistent loop encloses a region that no 2-simplex of the complex fills at the birth scale.
- `[LIT-UNVERIFIED]` For a simple closed polygon, the point-in-polygon test can be done by ray casting or by winding, and the two agree up to boundary conventions.

## 10. Integration with LKH or our stack

A measurement script alongside S1's features and S3's analysis: given a tour file and a set of loop centres, emit the winding profile. No LKH involvement, no solver change. For a solver use: a new candidate-tour filter ("reject moves that leave the winding profile unchanged when the profile is known to be wrong") — but that is a *selection* criterion, and selection criteria at 2-opt optima have a poor record here; treat it as a diagnostic first.

## 11. Expected gain and its source

*Evidence in this section: [HYP].* Direction: on holey instances, a winding-mismatch-targeted 2-opt improves the tour more per move than gain-greedy 2-opt. Magnitude **0.5–2 %** on holey families; **0 %** on all families in the current harness suite (by §6). Falsified if the winding profile of an LKH tour equals that of the reference tour on ≥ 3/3 holey instances (in which case the defect is never in the winding class and the line is dead for cost purposes).

## 12. Expected cost

*Evidence in this section: [HYP].* Negligible: `O(n·L)` per tour, microseconds to milliseconds.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP], pre-registered.*

| item | value |
|---|---|
| instances | a constructed holey family with `H` = 1, 3, 5 holes and n = 200, 1 000 (clusters of points on a ring around each hole); plus `c1k` as a control where no genuine hole is expected |
| statistic | follow each hole centre `p_h` (which is *known by construction*, so the persistence part is not needed for the first test) and compute `w(T, p_h)` for (a) an NN+2-opt+Or-opt tour, (b) a reference-quality tour (interpretation only) |
| first check (zero cost) | is `w` stable and integral for 100 random perturbations of `p_h`? If not, the instrument is broken. |
| success | (a) and (b) differ in at least one hole on ≥ 2/3 of the holey instances, and the mismatch predicts the cost gap better than `|ΔE|` under a paired regression (ΔR² > 0) |
| cost | ≤ 20 CPU-minutes |

Not run (route probe budget used by K6-B11-001).

## 14. Prior TSP attempts

*Evidence in this section: [LIT-UNVERIFIED].* Searched records for "winding", "encircle", "homology of the tour": none. The closest prior is X5-A5-003 (spectral energy of the difference vector), which is *the* candidate record to beat; the argument that winding is not the same object is in §3.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria.*
1. The harness suite has no holey instance where the winding invariant is non-trivial ⇒ restricted to constructed instances; S1 must add the family.
2. LKH tours already wind correctly on constructed holey instances ⇒ the defect is never topological; kill for cost purposes and keep as a diagnostic.
3. The measurement is ill-conditioned near the tour (winding unstable under perturbation of `p`) ⇒ fix by choosing `p` at maximum clearance, and if still unstable, abandon.
