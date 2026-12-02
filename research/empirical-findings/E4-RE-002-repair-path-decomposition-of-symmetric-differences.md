# E4-RE-002 — Repair-path decomposition: the OPT Δ LKH difference is a bundle of 3–6 small-gain cycles, one large cycle (same basin), or hundreds of edges at near-zero cost (degenerate plateau)

- **Type:** Empirical Finding
- **Route:** RE (Round 4)
- **Owner:** re
- **Date:** 2026-12-02
- **Status:** numerically-supported (preliminary; small sample)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MA-001 (degree formula / decomposition), L-MA-001 (gain additivity)

## Statement

For pairs of tours of dev instances, with `D = A Δ B` decomposed into vertex-disjoint simple
alternating cycles where `z = #(degree-4 vertices of D) = 0`, and into the canonical alternating
trails otherwise (per-degree-4 pairing convention 0 of `tsp/mathtools/altstruct.py`):

1. **Same instance, distinct LKH basins (d1291).** `10s_s2 → ref(opt)`: k-dist = 75,
   `z = 5`, 6 simple alternating cycles, gap = 135 units = `−102 −79 −29 −6 + 0 + 0`.
   No single cycle and no single trail carries the gap: at most 3 simultaneous exchanges are needed
   (100.2 % combined gain, i.e. no redundancy), the largest alone is 76 %. The 10 s tour is
   `FO_16`-stable AND `FB_16`-stable inside those windows — its defect is invisible to any window test.
2. **Same basin.** `3s_s2 → 60s_s2` (d1291): k-dist = 41, `z = 8`, **one** structure — a single
   alternating cycle of 38 vertices whose gain is 79 of the 87-unit gap (92 %), plus four 4-cycles
   of total gain 8. `3s_s2 → ref`: one 38-vertex cycle (gain 79) + two 4-cycles (gain 35 total).
3. **Degenerate plateau (fl1400, clustered).** All LKH tours plateau at 20 164–20 178 (opt 20 127,
   gap 1 838–2 534 ppm), yet pairwise differences are k = 298–478, `z = 55–186`, 37–47 trails,
   and the *best single trail's* gain is 5 units. The tours differ on a few hundred edges at
   near-zero cost — a "plateau manifold", not a repair path.
4. **Identical outcomes.** d1291 seeds reach the same optimum (k = 0) in 2/2 cases; fl1400 two seeds
   of the same budget can give k = 0 (identical tour).

## Assumptions / scope

Integer TSPLIB distances; equations (1)–(3) from dev instances d1291 (circle, n=1291) and fl1400
(clustered, n=1400); LKH tours with budgets 3–60 s, seeds 1–2. Not a systematic sweep: this is a
qualitative classification on ~15 pairs (`ensemble.py`).

## Motivation

Answers Q2/Q3 of the RE route: is the repair path a few moves or many; is the gap concentrated?

## Derivation

`diff_structure`/`cycle_gains` in `tsp/routes/r4_re/ensemble.py` (simple-cycle decomposition when
`z = 0`; components otherwise flagged), `altstruct.decompose_alternating_trails` for trail gains.
Gains are exact integers, so "92 % of the gap" is exact for that pair.

## Evidence

- `/tmp/q2.py` output recorded in `research/agents/R4/re/REPORT.md` (18:30 status log).
- `python tsp/routes/r4_re/ensemble.py`-style reproduction: d1291 tours in
  `tsp/routes/r4_re/data/tours/d1291/*/tour.tsp` + `data/raw/tsplib/tours/d1291.tour`.
- The `z = 3` case flagged a **pitfall**: with degree-4 vertices present the "number of alternating
  cycles" is convention-dependent (D-MA-001: `2^z` transition systems); the reported 6 = number of
  simple cycles when D is 2-regular. Any statistic must state the convention.

## Counterexamples

To "one dominant alternating cycle explains the optimum→LKH gap": (1) above (6 cycles, max 76 %).
To "the gap is spread over many edges": (2) (one 38-vertex cycle = 92 %).

## Status

numerically-supported 2026-12-02 (preliminary, ~15 pairs, one statistician-convention ambiguity
resolved by reporting `z`).

## Implications

- A repair mechanism that searches for *one* improving alternating cycle will find the (2)-type
  case but miss the (1)-type; a mechanism must allow 3–6 simultaneous exchanges over a region of
  30–80 edges.
- fl1400-type instances need a *degeneracy* mechanism (free moves), not a repair mechanism.
- Predictability from the local state alone is NOT measured here (Q3 open).
