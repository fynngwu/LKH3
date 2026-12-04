# H6-B11-001 — On holey/cavity-rich instances, the *winding profile* of the tour about genuine holes separates good tours from bad ones and beats |ΔE| as a predictor of the cost gap

- **Type:** transfer hypothesis
- **Route:** B11
- **Owner:** b11-topology
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B11-002 (1-dim persistence), K6-B11-018 (winding number), K6-B11-021 (raster engine)
- **Target module(s):** CLASSIFY, DECOMP, LOCAL (target selection only)
- **Regime:** holey / cavity-rich instances (a family the harness suite does **not** contain — must be constructed), n = 200–5 000, EUC_2D integer coordinates
- **Priority:** gain=2 + match=3 + maturity=3 + cheap=5 + novelty=4 − overhead=1 − difficulty=2 = **+14**

## Statement

For an instance with `H` genuine holes (regions with no city and a robin-egg-empty interior), let `w_h(T)` be the winding number of tour `T` about a point `p_h` at maximum clearance inside hole `h`. Then (a) `w_h` is an integer and stable for every tour and every hole (an instrument check), and (b) the vector `(w_1, …, w_H)` takes at least two distinct values across tours whose costs differ by more than 1 %, on ≥ 2 of 3 holey instances, and the mismatch vector predicts `cost(T) − cost(T_ref)` with **strictly greater** paired-regression `R²` than `|A Δ B|` (edge count) on the same tours.

## Mechanism

The winding number is the degree of the map `T : S¹ → R² \ {p_h} → S¹`; it is invariant under every local move that does not cross `p_h`. Two tours with the same winding around every hole are *homotopic* in the punctured plane; two with different winding differ in *itinerary class*. The TSP cost gap between two good tours is dominated by fine structure (E5-A5-001: residual is never coarse), so the interesting question is whether itinerary class is ever the bottleneck. **The reason this can beat |ΔE|, unlike the Dirichlet energy of X5-A5-003:** the spectral energy is a geometric norm that penalises high-frequency differences, i.e. exactly the fine structure in which the real gap lives (X5-A5-003's own explanation of its failure). A winding number is a *class invariant*: it is blind to all fine detail and changes only when the tour's topology changes. So it is complementary to |ΔE| rather than a smoother version of it — and the honest expectation, recorded here, is that on fits where the classes agree it adds nothing, and the hypothesis is worth testing **only** because on holey instances "does the tour go round the hole once or twice" is a question no edge count can answer.

## Prediction (pre-registered)

- **Instrument check first (must pass):** for 100 random perturbations of `p_h` inside the maximal-clearance disk, `w_h` is identical and within `1e-6` of an integer, for every tour tested. Failure ⇒ the hypothesis is untestable, not false.
- Metric: paired regression `Δcost ~ α·|A Δ B| + β·mismatch(T)` vs `Δcost ~ α·|A Δ B|`; predictor to beat: `|ΔE|` (baseline), not "nothing".
- Direction: `β` significant with the correct sign, `ΔR² > 0`.
- Magnitude bracket: mismatch explains **5–20 %** of gap variance beyond |ΔE|; falsified if `ΔR² ≤ 0` or if `w` is constant across all tours tested.
- Comparison unit: per instance, ≥ 30 tours per instance (deterministic descents from random permutations plus LKH incumbents), ≥ 3 holey instances.
- Seeds: the deterministic descent is seed-free; the random permutations use seeds 0–29.

## Falsification condition

Any of: (i) the winding profile of an LKH/descent tour equals the profile of a reference-quality tour on all holes of all 3 holey instances (the defect is never topological); (ii) `ΔR² ≤ 0`; (iii) the instrument check fails (winding unstable near the tour). Each is reachable within the minimal experiment.

## Known blockers from Rounds 1–5

- `X5-A5-003`: "the graph-Dirichlet energy of the symmetric difference is a *worse* predictor of the repair cost than plain edge count". Argument why this is not the same line: that record tested a *geometric* scalar on a *difference vector*; this tests a *topological class invariant* of each tour separately, which is unchanged by any deformation avoiding the holes. The X5-A5-003 failure mechanism (high-frequency differences mis-scored) does not apply to an invariant that is blind to frequency.
- `E5-A5-001`: residual error at 2-opt optima is fine-scale, never coarse. If itinerary class were the residual, this record would contradict it — hence the hypothesis is about **whether the coarse-invariant class is ever wrong**, a strictly weaker and more falsifiable claim than "coarse corrections help".
- `E5-A6-002`, `E4-RE-002`: differences are 1–6 alternating cycles; a winding change requires crossing a hole, which in an alternating-cycle decomposition shows up as a cycle whose chain crosses the hole — checkable after the fact.
- Harness gap: no holey family exists (S1 taxonomy: uniform/clustered/grid/mixed). This is the practical blocker, and the first action is to construct the family.

## Minimal experiment

| item | value |
|---|---|
| instances | constructed holey family `h1_200`, `h3_1000`, `h5_1000` (clusters on a ring around each hole, seed 0), plus `c1k` as a negative control where no genuine hole is expected |
| control | `|ΔE|`-only regression (the programme's standing baseline) and a random hole centre placed outside any hole (should have constant winding) |
| budget | ≤ 20 CPU-minutes, memory ≤ 200 MB (no `n×n` above 5000) |
| seeds | descent is deterministic; 30 random starting permutations, seeds 0–29 |
| success threshold | instrument check passes; `ΔR² > 0` on ≥ 2/3 holey instances; `w` constant on the `c1k` control (consistency) |
| cost estimate | ~15 CPU-min, ≤ 8 MB per matrix at n = 1 000 |
| artifact path | `tsp/routes/r6_b11/data/raw/winding_probe.json` |

## Expected payoff if true

A new **instance family** for the harness (holey geometry is missing and matters for `DECOMP`), a cheap exact tour-level invariant usable as a diagnostic on near-optimal incumbents, and — if the mismatch is real — a target-selection rule for 2-opt that is global rather than gain-greedy. Blocks nothing else.

## Kill criteria

1. Instrument check fails on ≥ 1 hole ⇒ abandon the measurement (a tool problem, not a hypothesis problem).
2. No holey instance shows a winding difference between good tours ⇒ the topology of the tour is always trivial; keep the invariant as a diagnostic only.
3. `ΔR² ≤ 0` with `|ΔE|` in the model ⇒ another scalar-beside-edge-count failure; record as a negative and do not revisit.

## Dependencies and links

Depends on K6-B11-002 (hole detection) and K6-B11-021 (cheap engine). Competes with H6-B11-002 (alignment merge) for the recomputation budget; composes with it (a merge that changes winding class is exactly the structured move H6-B11-002 hunts for). Needs S1 to add the holey family. Populates S2's CLASSIFY and DECOMP rows.
