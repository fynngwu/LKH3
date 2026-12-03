# L5-A4-001 — Forced-edge and ban certificates from a full-graph Held–Karp 1-tree bound

- **Type:** Theorem
- **Route:** A4
- **Owner:** a4 (Round-5 route lab A4)
- **Date:** 2026-12-03
- **Status:** proved (exclusion direction for sets and paths is **false**; see §4)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] The lock/ban thresholds are elementary; the 1-tree
  machinery and the forced-1-tree formula are L-ME-002 / DR-FUSION-001 §2. No
  literature-wide novelty claim (Held–Karp, Volgenant–Jonker, Pagh are prior art).
- **Review:** unreviewed (needs an `AUD-V-5-*` audit)
- **Dependencies:** DR-FUSION-001 §2, L-ME-002, D-ME-002, `tsp/routes/r5_a4/certify.py`

## Statement

Complete undirected graph `K_n`, symmetric integer costs `c`, a **feasible
incumbent tour** `T` (need not be optimal), `c(T)` its length. Let `E(T)` be its edge set
and let `L(F)` be **any** real-valued function with, for every edge set `F ⊆ E(K_n)`,

&nbsp;&nbsp;&nbsp;&nbsp;**(B1) validity** `L(F) ≤ min{ c(S) : S a Hamiltonian cycle of K_n, F ⊆ E(S) }`,
with `L(F) = +∞` when no tour contains `F` (infeasibility is certified).

Put `μ := c(T) − L(∅)`.  Since `L(∅) ≤ OPT ≤ c(T)`, `μ ≥ 0`.
For `e ∈ E(T)` write `X_e := E(T) \ {e}` and `Y_e := E(T) ∪ {e}`.

1. **Lock certificate.** If `L(X_e) ≥ c(T)` then every tour `S` with `c(S) < c(T)`
   contains `e`. Quantifier: *for all* tours `S` on `K_n`, *if* `c(S) < c(T)` *then*
   `e ∈ E(S)`. Consequently, for the goal "find something strictly better than
   `T`", the edge is safe to lock. `L(X_e) ≥ c(T)` is equivalent to `μ_{X_e} = 0`.
2. **Ban certificate.** If `L(Y_e) ≥ c(T)` then every tour `S` with `c(S) < c(T)`
   omits `e`; `e` may be excluded for the same goal. Equivalent to `μ_{Y_e} = 0`.
3. **Ties.** `L(X_e) > c(T)` (strict) gives the same conclusion for "≤ c(T)" and
   for "at or below the incumbent". At `L(X_e) = c(T)` the set
   `{S : e ∉ E(S), c(S) ≤ c(T)}` may be nonempty, and if `T` is optimal it *is*
   nonempty (any other optimal tour omitting `e`). **Never claim "e is in every
   optimal tour" from a non-strict certificate**; that statement is FALSE (X5-A4-001).
4. **Lock and ban are disjoint for an improving-only domain** only when
   `c(T) > OPT`. When `c(T) = OPT` both can be certified for the same edge
   (everything is zero-evidence at the optimum): the lock then says "e is in every
   *better* tour" — an empty statement — and the ban says the same. Coverage at
   maturity (`μ = 0`) is therefore *vacuous*, not informative.
5. **The bound must be on the full graph.** `L` restricted to a candidate set `H`
   satisfies (B1) with `min{ c(S) : S ⊆ H }` on the right-hand side, which does not
   bound tours outside `H`; replacing `K_n` by `H` in (B1) makes the proof of (1)/(2)
   collapse at the first step (`S` need not be inside `H`). Neither certificate needs
   `T` optimal, and neither needs to know `OPT`.

The concrete bound used in every computation is the **Held–Karp 1-tree bound at
fixed prices** `π`: `L(F) = min over roots v of (min w-cost of a v-rooted 1-tree
containing F) − 2Σπ`, `w_ij = c_ij + π_i + π_j`, and by Pagh's degree-2 identity the
best value over `π` of the *forced* problem equals `OPT + R(e)` exactly, where
`R(e) = min{c(S) : e ∈ S} − OPT` (`certify.selftest`, check 6, max gap 3.2e-12).

## Assumptions

- Costs are exact integers used as given (no metric assumption anywhere in the
  proof: validity (B1) is the only premise).
- `T` is a Hamiltonian cycle of the same vertex set and the same cost function —
  the incumbent must be a verified tour, not a candidate-restricted tour.
- Edges counted once (undirected); tours are unrooted cycles; no orientation.
- Everything is about **the full graph**. If the ambient graph is `K_n` and the
  incumbent from any source, the certificates hold.

## Motivation

Q3 of the round asks which region deserves degrees of freedom. The lock/ban
certificate is the strictest possible local answer that is still provable: it
removes an edge decision entirely and cannot lose an improvement strictly below
`c(T)`. The real question is whether the bound is tight enough to remove anything
on a mature tour — answered (negatively) in E5-A4-001.

## Derivation

**(1).** Let `S` be any tour with `c(S) < c(T)`. If `e ∉ E(S)` then `E(T)\{e} ⊆ E(S)`,
so by (B1), `L(X_e) ≤ c(S) < c(T)`, contradicting `L(X_e) ≥ c(T)`. ∎

**(2).** If `e ∈ E(S)` then `E(T) ∪ {e} ⊆ E(S)`, so `L(Y_e) ≤ c(S) < c(T)`, contradicting
`L(Y_e) ≥ c(T)`. ∎

**(3).** At equality `L(X_e) = c(T)` a tour `S` omitting `e` may have `c(S) = c(T)`; the
proof of (1) only excludes `c(S) < c(T)`. Explicit witness in X5-A4-001.

**(4).** If `c(T) = OPT`, `{S : c(S) < c(T)} = ∅` and both statements are vacuously
true for every edge with `L(X_e) ≥ c(T)` or `L(Y_e) ≥ c(T)`.

**(5).** Take a candidate set `H` and its bound `L_H`. A tour `S ⊄ H` with
`c(S) < c(T)` can omit `e` or use `e` while `L_H(X_e) ≥ c(T)`; (B1) with `K_n` on the
right is what fails. The counterexample X-AUX-001 (support is not global) is the
existing witness for the same phenomenon. The implementation therefore never
restricts the ambient graph (`certify.py` header; `one_tree_at` always runs on the
complete `K_n`).

**(6) Rounding.** All reported decisions are made with a **strict integer margin**:

&nbsp;&nbsp;&nbsp;&nbsp;`lock` iff `L(X_e) + 1 ≤ c(T)`, `ban` iff `L(Y_e) + 1 ≤ c(T)`.

`π` is float64 and `L` is a float; `+1` absorbs any (tiny) floating error and
converts "≥ c(T)" into "strictly better than c(T)", which is the only statement
that survives ties. Every decision is then re-proved in exact `fractions.Fraction`
arithmetic by `certify.selfcheck_edge` (Kruskal interior trees, exact offset
`2Σπ`), and the two agree on every edge of every instance tested (selftest check 3;
n = 6, 7, 8 × ascent and random prices × all edges: 0 mismatches).

**(7) No monotonicity in exclusion — the set extension.** For a set
`A ⊆ E(T)` the analogue of (1) is

&nbsp;&nbsp;&nbsp;&nbsp;`L(E(T) \ A) ≥ c(T)` ⇒ `min{ c(S) : A ⊆ E(S) } ≥ c(T)`

i.e. **every tour extending `A` costs at least `c(T)`**: locking `A` cannot reach
anything below the incumbent. It does **not** say "some improving tour contains
`A`" and it does not say "every improving tour contains `A`" (that would need
`L(E(T)\A) ≥ c(T)` for all `A` separately and it is false in general). The
direction is: exclusion hypotheses bound the extension space from **below**, so
they can *certify a dead end* (a repair bound), never a lock for the search
problem. Contrast with inclusion hypotheses (`F` forced), which are monotone
`F ⊆ F' ⇒ L(F) ≤ L(F')` and therefore sound. `L` is **anti-monotone** in the excluded
set: with `A ⊆ A'` and `X = E(T)\A`, `X' = E(T)\A'` we have `X' ⊆ X`, so the class
of 1-trees avoiding `X'` contains that avoiding `X` and `L(X') ≤ L(X)`. Excluding a
longer segment therefore *lowers* the dead-end threshold: a dead end for `A'` does
not follow from one for `A`, and vice versa. (The same exchange of quantifiers is
what makes inclusion monotone, as in L-ME-002 / T-ME-003.)

**Measured** (non-optimal n = 6 incumbent, `c(T) = 3910`, `OPT = 2622`): of the 12
contiguous path segments of size 1–2, **12/12** are contained in some strictly
cheaper tour — so a lock on any of them would be false, and the false direction of
the set statement is refuted on every inspected segment. The per-segment dead-end
test `L(E(T)\A) ≥ c(T)` is not yet a CLI sweep (next step, HANDOFF §2).

## Evidence

Commands (all in `tsp/routes/r5_a4/`):

```
.venv/bin/python -m tsp.routes.r5_a4.certify --selftest     # PASS, 8 checks
.venv/bin/python -m tsp.routes.r5_a4.experiment --run       # coverage + correlation
.venv/bin/python -m tsp.routes.r5_a4.experiment --tie       # tie witness (X5-A4-001)
.venv/bin/python -m tsp.routes.r5_a4.experiment --dorfler   # marking study (ALG5-A4-001)

```

Selftest table (output verbatim, 2026-12-03):

| # | check | result |
|---|---|---|
| 1 | enumeration `R(F)` == `coarsen.compression_error`, n=6, 4 sets | ok |
| 2 | Prim 1-tree == brute Prüfer 1-tree (n=6, 2 price vectors) | ok |
| 3 | Prim 1-tree avoiding e == brute force over avoiding trees | ok |
| 4 | exact-rational `L_without`/`L_with` == float, all 15 edges n=6 | ok |
| 5 | per-edge separation bound ≤ min tour through e (n=6..7) | ok |
| 6 | Pagh identity `max_π f(e) = OPT + R(e)`, max gap 3.18e-12 | ok |
| 7 | lock/ban soundness on n=6..8 × 3 seeds (19 locks, 12 bans) | ok |
| 8 | root ascent never exceeds OPT, n=6..9 | ok |

Coverage and the "is any of this non-vacuous" answer: E5-A4-001.

## Counterexamples

- **X5-A4-001** — at equality `L(X_e) = c(T)` an optimal tour omitting `e` exists;
  the strict certificate is needed, and at a mature incumbent every strict
  certificate disappears (`μ = 0`).
- **Support-restricted bounds**: X-AUX-001, DR-FUSION-001 §Counterexamples (the
  `3×4` rectangle and the MB rounded reversal) — restriction to a candidate set
  breaks (B1).
- The set analogue of (1) fails in the direction "lock the whole segment": a
  segment `A ⊂ E(T)` with `L(E(T)\A) ≥ c(T)` still leaves improving tours that
  contain *part of* `A` (NOTES §3). Searching `A`-locks is sound; searching
  `E(T)\A` deletions is only a repair bound.

## Status

Proved 2026-12-03. Scope: any valid full-graph lower bound and any feasible
incumbent; the experiments use the Held–Karp fixed-price 1-tree min. The **value**
of the certificate is a separate, measured, largely negative question
(E5-A4-001). Needs `AUD-V-5-*` review.

## Dependencies

DR-FUSION-001 §2 (rooted 1-tree, forced-edge formula, full-graph requirement);
L-ME-002 (forced-1-tree update); D-ME-002 (fixed root and price); Pagh's degree-2
identity (used only for the E5 measurement, not for the proof).

## Implications

- Lock/ban are **sound and exact** statements about the edge domain; they never lose
  a strict improvement.
- At a mature incumbent (`μ = 0`) they are **vacuous**: the only edges they certify
  are the ones in *every* minimum 1-tree, which by Pagh is a subset of the edges
  present in every optimum — and usually every incumbent edge has `R(e) = 0`, so
  "certified" and "true" coincide without any information being added.
- The certificate cannot be used to prune *segments* in the lock direction; it can
  only be used as a **repair bound** (dead-end certificate). This kills the
  "adaptive refinement by exclusion" idea in its naive form.

## Open Questions

1. Is there a *normalisation* of the 1-tree bound (e.g. degree-2 separation LP,
   a cut-generation step) under which a non-vacuous fraction of incumbent edges is
   certifiable at `μ > 0`? E5-A4-001 gives an upper bound on what any 1-tree bound
   can achieve: at most the edges in every optimum, and the measurement shows how
   far real coverage is from that ceiling.
2. Does the certificate survive when `T` is not optimal but only very good
   (`gap = 1–3`)? The grid contains such rows (`gap > 0`) — see E5-A4-001.
3. Can the ban certificate be averaged over several prices to get a mixed bound
   that is not just the max? Not sound: maxima are not additive; only the single
   certified value is.

## Review Notes

(unreviewed)
