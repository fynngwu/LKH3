# R7A6 NOTES — running log

## 2026-12-07 — session 1 (stopped early by the Lead's concurrency cap)

Read, in order: `research/routes/R7A6/BRIEF.md`, `research/ROUND7_CHARTER.md`
(§3.1 identity, §4 interface, §5 ownership, §6 rules),
`research/theorems/T5-A6-001-common-part-contraction-correspondence.md`,
`research/counterexamples/X5-A6-001-common-part-excludes-optimum.md`,
`research/empirical-findings/E5-A6-002-dependency-graph-census.md`,
`tsp/routes/r7_common/tourlib.py`.

Foundation check before writing code:
`taskset -c 7 OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r7_common.tourlib --selftest`
→ `tourlib selftest: 0 failure(s)`.

Design notes taken from the closed results (not re-litigated):
T5-A6-001 gives no treewidth upper bound; any statement of the form
"no separator of size ≤ k" that is not exhaustive must be paired with the
implication *separator S of size s ⇒ a minor of G is (s+2)-connected ⇒
tw(G) ≥ s+1*, which is the only way an absence becomes a proved bound.
X5-A6-001 is the reason `boundary_dp` must use **boundary** ports (a separator
whose removal leaves panels with ALL external contacts on the separator): then
no tour is excluded and a difference from the tour's own pairing is a genuinely
better tour inside class = all tours, not an artefact of a restricted class.

Work done:
* wrote `tsp/routes/r7_a6/separators.py`: graph helpers
  (`knn_adjacency`, `tour_adjacency`, `graph_adjacency`), `exact_optimum`
  (Held-Karp, cost side verified against itself via `Instance.tour_length`
  after reconstruction), `minimal_separators` (publishers'/Berry E-style
  enumeration inside the closed neighbourhood) and `extremal_separators`
  (independent naive maximal-pair fixpoint).
* verification actually obtained: on 80 random graphs (n ∈ [6,12), p ∈
  [0.2,0.75), k = 1..3) `{minimal_separators(adj, s, k) : s}` ⊆
  `extremal_separators(adj, k)` with 0 violations, and every returned set was
  checked minimal by brute force (`S − v` no longer separates). This is a
  soundness check only, not the completeness claim.
* NOT done: `separator_profile`, `boundary_dp`, `--selftest`, the exact-optimum
  n = 8..14 table, the LKH-tour separator census, records, report. The tour
  reconstruction of `exact_optimum` still raises `broken parent chain` at n = 6
  (cost DP is right; the parent walk is wrong) — see `HANDOFF.md`.

Failed / abandoned in this session (do not repeat): several half-written drafts
of the separator enumerator were appended to the module and rolled back; the
final version was written once the state invariant (`b` recomputed from scratch
after every marker) was fixed in writing. Bit-packed flat DP indexing for
Held-Karp was replaced by a 2-D array for clarity.
