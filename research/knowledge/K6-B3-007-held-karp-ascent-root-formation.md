# K6-B3-007 — Held–Karp 1-tree ascent with root formation (subgradient over 1-trees, best-root max)

- **Domain:** operations research (Lagrangian relaxation)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** BUDGET, INIT
- **Scores:** gain=1 match=5 scope=4 overhead=2 difficulty=2 maturity=5 novelty=1 cheap=4 → priority=12
  (1+5+5+4+1−2−2 = 12; novelty is low: LKH *is* this.)
- **Sources:** none fetched. This profile is reconstructed from the repository's own source
  reading (`vendor/lkh3-official/SRC/Ascent.c`, `CreateCandidateSet.c`) — that is
  `[DOMAIN]` source inspection of a local file, not a fetched URL. The canonical
  references are listed in §5 as unverified.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Held–Karp's relaxation: the minimum 1-tree is a lower bound on any tour, and the maximum of
`min 1-tree(c + π_i + π_j) − 2Σπ` over prices is the best such bound. Subgradient ascent with
geometric step and period halving is the classical method (Held–Karp 1970–71;
Volgenant–Jonker's root and α refinements) [LIT-UNVERIFIED].

## 2. Core mechanism and data structure

[DOMAIN, `Ascent.c`] LKH's version: π ← π + T·(7·V + 3·LastV)/10 (a momentum step using
the previous degree vector), period and step halved whenever a period ends; the tree is
recomputed as `MST on n−1 nodes (Prim via candidate edges) + two cheapest root edges`;
the bound returned is `W = min 1-tree cost − 2Σπ`, maximised over the *root actually used*
which is implicitly the best-root via `GenerateCandidates` with `MaxAlpha = Optimum·P − W`
when the optimum is known. Candidate α values are `α(i,j) = (c + π)_ij − max edge on the
MST path` (L-ME-001: exactly the MST forcing sensitivity).

Leaf-removal root formation: if the 1-tree's root has degree 1 after MST + root edges, the
classical bound is "delete one leaf's edge and use the other" — in LKH the root is chosen so
that the two cheapest root edges exist. `[DOMAIN]` local source; the phrase "leaf-removal
root formation" is the literature name [LIT-UNVERIFIED].

## 3. Why it wins

Degrees-2 constraint relaxation; the subgradient is exactly the degree vector minus 2.
The Lagrangian is concave piecewise-linear, and the period-halving schedule is a robust
distance to the polytope for it. The *by-product* — the prices — is what LKH actually uses:
α-nearness as a candidate score.

## 4. Complexity

[DOMAIN] Each ascent iteration is O(n·k log n) with a k-candidate graph, O(n²) dense;
LKH's schedule uses `InitialPeriod = n/2`, `InitialStepSize` scaled by Precision. Measured
in the programme: 0.7–1.5 s at n ≈ 1–2.4k (lead-round4-candidates §Finding 2).

## 5. Implementations

LKH-3 (`vendor/lkh3-official`, Keld Helsgaun; licence not read this session — do not quote).
Other implementations exist (Concorde's `HELDKARP/`, not exercised). Textbooks:
Held & Karp (1970, 1971), Volgenant & Jonker (1982), Junger–Reinelt–Rinaldi (1995)
[LIT-UNVERIFIED].

## 6. Preconditions and known limitations

- Bound quality depends on prices; LKH's are good enough for candidate ordering (which is
  why the programme's candidate-admission line is closed at seed noise, `E4-RK-001`).
- For *fixing*, the measured vacuity (K6-B3-015) says the 1-tree gap of ~10 % is too big no
  matter the π: the fixing threshold is `UB − Q ≈ 0.10·c` while reduced costs on a good tour
  are ≤ ~1 % of c.
- Dense memory O(n²) unless a candidate graph is used.

## 7. TSP sub-problem match

`BUDGET` (how much of the budget goes to the ascent — Round 4 measured that the ascent is
*not repaid* at 2 s budgets: `QUADRANT` preprocessing 0.01 s beat `ALPHA` 0.7–1.5 s at equal
wall time) and `INIT` (candidate ordering). Nothing new to transfer.

## 8. Transfer

`whole` — it is LKH. The only transferable piece is the measurement of its cost/benefit
which already exists.

## 9. Target families

All; the ascent pays off proportionally more at longer budgets (quality) and less at short
budgets (preprocessing).

## 10. Integration

None proposed.

## 11. Expected gain

Zero as a mechanism; negative at short budgets (preprocessing), positive at long budgets
(better candidates). This is the programme's own measured finding, not a hypothesis.

## 12. Expected cost

As §4.

## 13. Minimal falsifiable experiment

Already run in Round 4 (`experiments/probe_candidates.py`); do not repeat.

## 14. Prior TSP attempts

`research/notes/me-dual.md` (LKH's printed bound = best-root 1-tree; α = MST forcing
sensitivity), `research/notes/lead-round4-candidates.md` (ascent cost and QUADRANT
alternative), E5-A4-001 (vacuity at maturity). This profile adds nothing new and exists to
close the "better duals" line explicitly.

## 15. Risks and kill criteria

Closed: any proposal to improve prices for candidate ordering (E4-RK-001) or for fixing
(E5-A4-001, K6-B3-015) is on the wrong side of a measured gap.
