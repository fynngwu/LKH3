# O-MA-001 — Exactness thresholds, metric scope and coupled exchanges

- **ID:** O-MA-001 (retained)
- **Type:** Open Problem
- **Route:** M-A
- **Owner:** MA Round 3; originally math-graph
- **Date:** 2026-12-02
- **Status:** open
- **Strength:** speculative
- **Provenance:** [REDISCOVERED] (reformulated from the programme's small-n question; no novelty claim)
- **Review:** unreviewed
- **Dependencies:** [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md), [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md), [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md), [L-MA-004](../lemmas/L-MA-004-padding-locality.md), [L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md)

## Statement

1. For each `n`, what is the smallest at-most radius `k` whose locality is universally exact? The first failures of at-most-2/3/4 are `n=5/6/7`, respectively, and persist; at-most-5 is exact up to `n=7`. Determine, in particular, whether `N_{≤n−2}` is exact for every `n≥5` (first unchecked `n=8`).
2. What changes for Euclidean costs or for separately specified exactly-`k` and sequential families? L-MA-003 settles metric **existence** at the listed small-n thresholds, not geometric realizability or the normalized gap of every move family.
3. When are two cost-improving alternating pieces, each infeasible as a legal single move, jointly a tour **and omitted by a named family**? For unrestricted cyclic one-trail locality, L-MA-005 settles the first failure (`n=8`, two disconnected support pieces, both negative). Classify which disconnected `D` are nevertheless cone-forced by compatible legal one-trail moves. For simple-cycle or bounded-trail restrictions, do not infer the answer from the unrestricted case.

## Assumptions

Undirected simple, symmetric complete TSP; locality means no strictly cheaper neighbour. For exact normalised gaps use `c≥0, Σ c_e=1` and optional closed triangle inequalities; the homogeneous `Σc≤1` form has the same optimum on a nonempty far set. A positive metric additionally has `c_e>0`; Euclidean means true Euclidean distances, not just triangles. No restriction on dimension here.

## Motivation

Local test strength is the cone it generates, not how many tour moves it enumerates. Clarify whether obstructions are caused by missing coordinates, fractional constraints, or search predicates not captured by the cost-blind move family.

## Derivation

A fixed-tour claim reduces by relabelling to a canonical base, **not** to one far target. T-MA-001 restricts all relevant generators for a target to the tours keeping common edges and using no extras. Exactness is equivalent to a fractional exact cover for every far target; a disconnected support is not a certificate of nonmembership by itself. L-MA-003 establishes the small-n checks. In L-MA-005 the disconnected two-piece example has no compatible intermediate tour, so its strict metric witness is decisive. A cheaper tour whose difference is connected cannot be hidden from *unrestricted* one-trail locality, regardless of a proposed partition.

## Evidence

[Exhaustive compact small-n results](../../tsp/routes/ma_graph/exactlp.json), [exact checks and rerun command](../../tsp/routes/ma_graph/exactlp.py), [X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md), [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md). No result beyond these scopes was tried in this block except verification of the explicit L-MA-005 witness, not a sweep over eight-city targets.

## Counterexamples

X-MA-001 refutes small-n exactness for the strict simple-cycle reading; X-MA-002 distinguishes fractional and integral covers plus exactly-/at-most-3; L-MA-005 gives the two negative but individually infeasible pieces.

## Status

`open` (2026-12-02), scoped partial answers in L-MA-003/004/005. No unconditional solution at general `n,k`.

## Dependencies

D-MA-002 (families); T-MA-001 (cover reduction); L-MA-003 (finite radius threshold); L-MA-004 (persistence); L-MA-005 (trail connectivity and sharp failure).

## Implications

A theorem about a neighbourhood must name and quantify its allowed moves. Positive triangle feasibility and Euclidean point realisation answer different questions.

## Correction history

Earlier versions included the following withdrawn wording:

> (Q1) Threshold tables — SETTLED (L-MA-003).

> (Q2) Metric version — settled except Euclidean.

> Known: `n_{N_cyc} = 4 < n_{N_2}`, i.e.
> the strict cycle-exchange family is *not* monotone in `k` (L-MA-003 §2).

> Q1 is a finite LP per `(n,X)`; exactness proofs are Farkas certificates (L-MA-003). Q2: the
> triangle inequalities are homogeneous and add `6·C(n,3)` rows.

> (Q3) ≥ 3 negative pieces in one local optimum; does the number of hidden negative pieces grow
> with `n` (it must, by the padding construction)?

The replacement scope and signs are [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md): both strict simple-cycle and at-most-2 first fail at `n=5`; there are three distinct inequality rows per triple. Padding adds a fixed common path and does **not** increase the number of hidden pieces ([L-MA-004](../lemmas/L-MA-004-padding-locality.md)). Give an explicit family (unbounded trail, simple cycle, or bounded) before testing the prior superposition question ([L-MA-005](../lemmas/L-MA-005-cyclic-trail-threshold.md)). The first incoming version's `n=6` vs `n=8` predictions from counting all partition trails as vertex-disjoint were already refuted by X-MA-001 for strict cycles and are not evidence for the actual one-trail threshold.

## Open Questions

Enumerate compatible generators for each far `K_8` target at radius 6; certify overlaps exactly or provide a strict metric separator. For Q3, first classify the two-4-component `K_8` pairs by Hamiltonicity of their two component flips, retaining the agreement edges throughout.

## Review Notes

V: do not treat any historical threshold row or unreviewed conjecture as a verified premise.
