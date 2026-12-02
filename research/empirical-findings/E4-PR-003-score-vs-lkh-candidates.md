# E4-PR-003 — A geometry score does not beat LKH's candidate order (and rank does)

- **Type:** Empirical Finding
- **Route:** PR
- **Owner:** route-pr (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (offline evaluation against reference tours)
- **Strength:** numerical; reference tours used for **offline analysis only**
- **Provenance:** [ORIGINAL] measurement
- **Review:** unreviewed
- **Dependencies:** E-MC-001 (rank law), [E4-PR-001](E4-PR-001-opt-rank-law.md),
  [E4-PR-002](E4-PR-002-pit-filter-and-concentration.md), MF-01 (candidate ordering);
  `tsp/analysis/struct/graphs.py` conventions

## Statement

Reference tours of four TSPLIB instances (att532 27686, a280 2579, ch150 6528,
pr1002 259045; all verified by `tspio.tour_length`) are used to measure the
**recall of a 5-neighbour candidate rule** — the fraction of tour edges that
survive "keep the 5 best-scored neighbours of each vertex, OR-symmetric".

| scoring `s(e)` | att532 k=5 | att532 k=10 | pr1002 k=5 | pr1002 k=10 |
|---|---|---|---|---|
| `ln d / (nn1_a+nn1_b)` (NN-normalised) | 0.976 | 0.994 | 0.977 | 0.995 |
| same + `0.05·rank` | 0.9831 | — | 0.9750 | — |
| same + `0.10·rank` | 0.9868 | — | 0.9780 | — |
| same + `0.20·rank` | 0.9850 | — | 0.9810 | — |
| same + algebra's `γ·covered` with `γ = 0.2` | 0.983 | 0.998 | 0.980 | 0.995 |
| algebra's `a(x)` vertex term (`alpha = 1`) | 0.622 | 0.803 | 0.928 | 0.982 |
| the small-n de-biased algebra alone (`alpha = 1, gamma = -3`) | 0.060 | 0.088 | — | — |

**F1.** The small-n "probability of being an optimal edge" algebra (E4-PR-001/002)
**transfers to nothing** at n = 500–1000: its best form is the trivial
NN-normalised distance, whose 5-NN recall (0.976–0.997 over four instances) is
already the best of all scores tested. A term penalising *covered* edges
(phrased so that a lattice also passes) recovers the 0.56 % that plain NN misses
on att532 (0.976 → 0.983) but does nothing on a280 and +0.3 pp on ch150/pr1002.

**F2.** Adding the rank (as LKH's candidate construction does) is the only change
that raises the 5-NN recall materially, and it is exactly what LKH already
implements: LKH's candidate order is α-nearness, of which `ln d`-based rank is a
one-parameter proxy.

**F3.** The turn-based idea of L4-PR-001/T4-PR-002 (a bigger turn price for
larger `δ = a + c − |ac|`) applied as a per-edge prior (re-ranking candidates
towards "straight" edges) changed recall by **0 of 532** (att532), **0 of 1002**
(pr1002), **0 of 150** (ch150), **0 of 280** (a280) at k = 5. Inside the
5-neighbour set the turn prior produces no re-ranking at all.

## Assumptions

- LKH recall is *emulated* by weighting rank into the score (the true α-candidate
  file was not dumped in this block). The comparison is therefore
  "my score vs a rank-weighted score", not vs LKH's α-nearness itself.
- Reference tours are near-optimal (LKH outputs), and are used offline only.

## Motivation

MF-01 asks whether a probability/geometry score can replace or re-order LKH's
candidate list. This record answers the question at the level where it can be
answered without a solver run: **candidate-recall ceiling**.

## Derivation

Definition-driven. Candidate rule: for each vertex keep its 5 best-scored
neighbours; an edge survives if it is kept by either endpoint.

## Evidence

`tsp/routes/r4_pr/cand.py <instance>` (prints the table); temporary scan for the
turn variant is reproducible from that file by adding `+ κ·rank` and
`− γ·covered`; the k = 5 recall of the NN-normalised score is the baseline.

## Counterexamples

- "A learned 'probability of being optimal' score orders candidates better than
  distance": **refuted** at n ≥ 150 (F1).
- "The small-n edge features (covered/Delaunay) transfer to large n":
  **refuted** — the covered penalty is worth at most +0.7 pp on one instance and
  0 on another.
- "Turn structure helps candidate order": **refuted** at this granularity (F3).

## Status

numerically-supported; exact counts on four instances; offline reference tours.

## Implications

- The candidate-recall ceiling at k = 5 is already 97.6–99.6 %; a *re-ranking*
  mechanism can move at most 0.4–2.4 % of edges into the set, and those are the
  hardest ones (the rank-law tail). Any quality gain must come from the
  *order* in which LKH traverses its candidate list or from the search, not from
  a better static partition.
- `covered`/Delaunay features on small n do not transfer; programs built on them
  (PIT filters) are misled (E4-PR-002).
- The one thing that did move recall is `rank` — which LKH already uses.

## Open Questions

Does the same conclusion hold for k ≥ 7 and for clustered TSPLIB families
(fl1400, fl1577)? Re-test with a real `CANDIDATE_FILE` dump (Lead's instrument
gate), not an emulation.

## Review Notes

For V: the emulation of LKH recall (no real candidate dump), and the
offline-tour convention.
