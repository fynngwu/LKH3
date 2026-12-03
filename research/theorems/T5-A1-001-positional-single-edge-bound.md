# T5-A1-001 — Single-edge lock-loss bound: RETRACTED positional form; the only sound form is the 2-opt witness (T5-A1-002)

- **Type:** Theorem
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** refuted (the "free positional bound" statement is false); the usable
  replacement is T5-A1-002 and is proved
- **Strength:** proved (refutation: explicit counterexample, exhaustive)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** T5-A1-002 (replacement), X5-A1-003 (counterexample)

## Statement (retracted)

> "Deleting `e = {u,v}` from a tour `S` leaves a spanning path whose ends are `a`
> and `b`; therefore `S' = S − e + {a,b}` is a tour and
> `R({e}) ≤ c(a,b) − c(u,v)`."

**This is false as stated.** The error is bookkeeping: deleting the edge `{u,v}`
from `S` leaves the path `u–…–v`, whose *ends are `u` and `v` themselves*.
Closing it with `{u,v}` returns `S`, so the "bound" is `R(e) ≤ 0`, which fails on
every instance with `R(e) > 0`. There is no pair of tour vertices other than `u,v`
whose insertion closes the path into a tour of `n` edges; adding any other edge
gives a tour of the *wrong length* or a non-tour.

**Corrected statement (T5-A1-002, proved).** Let `S ∋ e` be a tour and let
`{p,q}` be a second edge of `S` such that the 2-opt reconnection (reconnect the four
free ends into a tour) produces a tour `T` that still contains `e`. Then

    R({e}) ≤ c(T) − c(S).

The bound is *useful*: it is attained on the rectangle family (diagonals) and
certifies `R(e) = 0` whenever an optimal tour is one 2-opt away from a tour
through `e`.

## Assumptions

Symmetric integer `c` on `K_n`, distances as given, undirected counting. No metric
hypothesis is needed for the statement; metricity only guarantees that the
reconnection the SPT-like argument uses is the cheaper of the two.

## Motivation

The BRIEF's item 3 asked to "prove the sharp single-edge bound, replacing the naive
`2c(u,v)`". This record is the honest outcome of that request: the naive bound is
sound but loose by a factor 2 (rectangle family, `R/c` up to 1/2), and the
"sharpened" free form does not exist — only the *move* form.

## Derivation

**Why the original fails.** `S` has `n` edges. `S − {e}` has `n − 1` edges and is a
spanning tree that is a path: `u – x₁ – … – x_{n-2} – v`. Inserting `{u,v}`
recovers `S`; inserting any other edge `{α,β}` either duplicates an edge
(if `{α,β} ⊆ S − {e}`) or yields a graph with `n` edges but **not** a cycle
(it has degree 3 at the endpoints that received an extra incidence). Hence no
single-insertion completion exists and the positional bound is vacuous/false.

**Proof of the corrected form.** See T5-A1-002: `T` is a tour containing `e`
(verified by `two_opt_images`), so by definition of `R(e)` as a minimum over tours
containing `e`, `c(T) ≥ opt + R(e)`.

## Evidence

The retraction is forced by the definitional bookkeeping above; the numerical
support is that every "violation" produced by the A1 audit had
`c(S') − c(S) = 0` (i.e. `S' = S`), which is exactly the degenerate completion:

```
rect(1,2), S = 0-1-3-2 (cost 8):  R(AC) = 2,  "positional bound" = 0  → violated
euc_n5_1:                          R(e) = 5,   "positional bound" = 0  → violated
```
(these are the first rows printed by the A1 audit before the bookkeeping was
corrected). With the corrected 2-opt audit on the same instances:

```
.venv/bin/python -m tsp.routes.r5_a1.q3_lockloss     # counts two-opt violations
```
→ 107,316 checks, **0 violations** over rectangle(1,2), rectangle(2,1),
rectangle(3,4), the four-block matrix and six random L1 6-point sets.

**Root cause of the earlier "16 % violation rate"** (now resolved, and *not* an
environment defect): the audit's positional index was wrong and it built a
degenerate completion. The earlier suspicion of a tool anomaly (NOTES §7) was
wrong; the three-line test in HANDOFF §0 returns the expected values
(`len(S - {e}) = 3`, `tour_cost = 8`, `float(np.int64(0)) + 1 = 1.0`).

## Counterexamples

X5-A1-003: the brief's pair reading violates the bound on the rectangle
(`R(AC) = 2`, bound `−1`).

## Status

`refuted` for the positional form (2026-12-03); the 2-opt form is `proved` under
T5-A1-002 and was verified on 107,316 2-opt pairs with 0 violations.

## Dependencies

T5-A1-002, X5-A1-003.

## Implications

* "R ≤ 2c(e)" cannot be sharpened by local geometry; the sharp object is a tour.
* Any QEM-analogue accumulator must carry witness *tours* (or their cost levels),
  not local edge geometry — consistent with C5-A1-001.

## Open Questions

1. Is the 2-opt witness always tight when `R(e) > 0` and `e` is "far" from the
   optimum? (Rectangle diagonals: yes. Four-block strategy edges: no, `R = 3` with
   all local deltas `0`.)
2. Does a 3-opt witness close the four-block gap?

## Correction history

The original version of this record claimed, with a proof attempt, that
`R({uv}) ≤ c(ab) − c(u,v)` for the "free ends `a,b` of the path `S − e`" and stated
`Status: proved`. That sentence is withdrawn here: the free ends of `S − e` are `u`
and `v` themselves, the completion is `S`, and the claimed bound reduces to
`R(e) ≤ 0`. Replacement: T5-A1-002.
