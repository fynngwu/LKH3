# D-MD-003 — Double-bridge kick set and the attractor transition graph

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** n/a (definition, **corrected 2026-12-02** after the predecessor's bug
  report; used by E-MD-002)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] the double bridge is the classical 4-opt
  perturbation of Martin, Otto & Felten (1991) / used as the ILS kick of
  Lourenço, Martin & Stützle (2003) — classical, source to locate. The exact
  single-alternating-cycle characterisation used here is Rivest's k-opt criterion
  (Rivest 1994, "A constructive proof for the graph-theoretic version of the
  k-opt theorem", manuscript — classical, source to locate). The attractor
  transition graph is the M-D construction.
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002

## Statement

**Double bridge (exact).** For tours `t, k` let `E(·)` be the undirected edge set.
Then

> `k` is a **double-bridge kick** of `t`  ⟺  `|E(t) Δ E(k)| = 8` **and**
> `E(t) Δ E(k)` is a **single** alternating 8-cycle.

Equivalently: `t` and `k` share exactly `n-4` edges, the 4 shared-edge-deletions and
4 additions form one cycle, and no edge of `t` is merely reversed in place.

*Kick set* `Kick(t) = {k : k is a double-bridge kick of t}`, as a set of canonical
tours (undirected objects).

**Why "single cycle" and not "at most 4 cycles".** Cutting 4 edges of `t` leaves 4
paths; a 4-opt reconnection replaces them by 4 new edges, so 4 old and 4 new edges
are involved and `|E(t) Δ E(k)| = 8`. Rivest's criterion says a `k`-opt move has at
most `k-1` alternating cycles, with equality iff the cycles are vertex-disjoint. Two
disjoint cycles over an 8-edge symmetric difference would have to be `2+2` (a 2-opt)
or `2+3`+... , i.e. a lower-order move — *not* a double bridge. Hence a genuine
double bridge has exactly one cycle.

**Attractor transition graph `H_n`.** Vertices are the attractors of the
best-improvement map (D-MD-002). For each `a`, enumerate `Kick(a)` (taken on the
canonical tour of `a`), descend each kick under the best-improvement map, and add a
directed edge `a -> b` whose **multiplicity** is the number of distinct kicks landing
in `b`. Then:
* `P = row-normalised counts` (a row-stochastic matrix);
* `self_loop_frac` = `trace(counts) / total kicks` = probability that a kick returns
  to the attractor it started from (kick-failure rate);
* `n_components` = number of components of the symmetrised, self-loop-free graph;
* `diameter` = largest component diameter (reported only when `n_components = 1`);
* `spectral_gap` = `1 - |lambda_2(P)|` where `lambda_2` is the second-largest
  eigenvalue modulus.

## Assumptions

`n <= 10` (exhaustive kick set over `X_n`; see Evidence). Symmetric costs; Euclidean
for the family results. The transition graph is defined on best-improvement
attractors; the first-improvement variant is not measured in E-MD-002.

## Motivation

The double bridge is the perturbation an ILS/iterated-search method applies between
local searches, so `H_n` is the natural coarse-grained dynamics of such a search: its
connectivity says whether perturbation can reach every attractor, its self-loop
fraction is the fraction of wasted kicks, and its spectral gap is the mixing rate on
the attractor scale.

## Derivation

The equivalence is the paragraph above; it is used as the *definition* because the
geometric "cut four edges and reconnect" description has several traps (see
Counterexamples), and because the single-alternating-cycle form is checkable in
linear time and exhaustive over `X_n`. `|Kick(t)|` is **not** a closed-form function
of `n`: measured exactly it is 15, 91, 292, 702, 1425 for `n = 6, 7, 8, 9, 10` for
fixed tours. The naive guesses are all wrong:

* `2*C(n,4)` (= 30, 70, 140, 252, 420) — double counts each kick against its
  reversal, since the two "non-identity reconnections" of a cut are the same
  undirected tour;
* `C(n,4)` (= 15, 35, 70, 126, 210) — right only at `n = 6`: one kick can be a
  4-opt reconnection of several nested 4-subsets, so the map from kicks to 4-subsets
  is not injective.

Therefore `|Kick|` must be computed by the exact test, never by a formula.

## Evidence

`tsp/routes/md_dyn/descent.py`: `is_double_bridge` (the exact test),
`kick_context` (chunked `|X_n|²` shared-edge matrix, peak RSS 38 MB at n = 9),
`double_bridge_kicks` (exact enumeration over `X_n`), `transition_graph`,
`graph_stats`.

Verification: `--selftest --selftest-n 6,7,8` compares `double_bridge_kicks` against a
brute-force scan of **all** of `X_n` using the single-8-cycle definition, for 3 random
tours each; all three PASS, with 15 / 91 / 292 kicks and reversal invariance,
no duplicates, and every kick sharing exactly `n-4` edges.
Measured kick counts: `data/raw/*_transition_counts.npy` (`kicks` column of
`data/transition_stats.csv`).

## Counterexamples

The definition replaces two wrong formulations, both implemented and both observed
failing on n = 6 (`research/notes/md-dyn.md`, 2026-12-02):

1. **Directed-edge counting.** Comparing *directed* edge sets makes a kick that
   traverses a path backwards look "entirely changed". This is exactly the
   predecessor's report: the selftest predicted each genuine kick *together with its
   reversal* (6 instead of 3 for the 4-cut of that tour at n=6). Fix: all edge counts
   are undirected.
2. **Order-only reconnection.** Re-ordering the 4 paths without ever reversing one
   cannot produce an interleaving; the enumerator emitted 1 tour out of 15 at n = 6.
   Fix: exact enumeration by the 8-edge single-cycle test.
3. **The premise `|Kick| = 2*C(n,4)`** propagated by the report is itself the same
   reversal double count, so the report's prescription would have made the selftest
   green *and wrong*. See the table in Derivation.

## Status

Definition corrected and implemented 2026-12-02; `--selftest` green at n = 6, 7, 8;
downstream numbers in E-MD-002 use this definition only.

## Dependencies

D-MD-001 (state space, moves), D-MD-002 (attractors, basins). External: double bridge
(Martin–Otto–Felten 1991), ILS (Lourenço et al. 2003), Rivest k-opt criterion (both
classical, source to locate).

## Implications

* Fixes what "perturbation" means for all M-D comparisons with ILS-style search.
* Because `|Kick(t)|` is instance-independent (a fixed count per `n`), the
  self-loop fraction measures *how wide the attractor's own basin is*, not how many
  kicks are available — a point the attractor-scale readings of E-MD-002 make
  explicit.
* Forbids using transition-graph **diameter** as a landscape descriptor at these `n`:
  the graph is nearly complete (diameter 0–2 for `K <= 128`), so it carries no
  information.

## Open Questions

* **Solved numerically, not proved:** `|Kick(t)|` is the *same for every tour* at
  fixed `n`. Checked exhaustively at n = 6 (all 60 tours give 15) and on 40 evenly
  spaced tours each at n = 7, 8, 9 (all give 91, 292, 702). This says the kick
  *number* carries no instance information — only the *outcomes* do — which is what
  makes `self_loop_frac` a meaningful statistic. A proof would go through the count
  of 4-subsets whose 4-opt cycle is simple, weighted by nesting multiplicity; it is
  open and is not needed by any M-D claim.
* Does `H_n` for first-improvement attractors have the same connectivity?

## Review Notes

*(awaiting V review)*
