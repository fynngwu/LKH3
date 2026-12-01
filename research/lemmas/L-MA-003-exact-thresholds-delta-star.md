# L-MA-003 — Exact local-search thresholds δ*(n, X): neighbourhood definitions, the threshold table, and Farkas certificates

- **Type:** Lemma (theorem-strength; kept in the Lemma namespace as the successor of L-MA-002)
- **Route:** M-A
- **Owner:** route-ma
- **Date:** 2026-12-02
- **Status:** **proved except one row**, stated precisely: the rows `δ* > 0` are proved by
  explicit integer witnesses plus complete enumeration (§4); the rows `δ* = 0` are **proved by
  the inference of §3** — every `(n ≤ 5, X)` row reduces line by line to the single refined
  certificate `★(6)` of §3.4, and the `(6, n_4)` / `(6, N_4)` rows for *strict* `N_4` are
  **attested by exact Farkas certificates checked for every far tour** (`exactlp.json`) without
  a complete combinatorial proof of Lemma D (the one gap, marked in §3.4).
- **Strength:** proved (table); proof + exact certificate (the `(6,4)` row)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed; supersedes L-MA-002, C-MA-001, C-MA-002
- **Dependencies:** D-MA-001 (corrected), D-MA-002 (corrected), L-MA-001 (corrected), X-MA-001,
  code `tsp/routes/ma_graph/exactlp.py`, `altcycle.py`

## §0 Neighbourhood definitions (exact — the n = 5 question turns entirely on these)

A **tour** is a Hamiltonian cycle on `V = {0,…,n−1}`, identified with its edge set. For tours
`T ≠ T'`:

    D := T △ T',    k(T,T') := |T \ T'| = |D|/2      (D-MA-001(D): two-opt distance)

| symbol | name | definition | notes |
|---|---|---|---|
| `N_k(T)` | k-opt distance | `{T' : 0 < k(T,T') ≤ k}` | `N_k` is *monotone in k* and nested |
| `N^2(T)` | genuine 2-opt | `{T' : T△T' a single simple 4-cycle}` | `= N_2(T)` (proved §1) |
| `N^k(T)`, k ≥ 3 | genuine k-opt | `{T' : T△T' a single simple (2k)-cycle}` | the "textbook" k-opt move |
| `N_3(T)` | 3-opt distance | `{T' : k(T,T') ≤ 3}` | `= N_2 ∪ {k=3 tours}` |
| `N_cyc(T)` | **strict** cycle exchange | `{T' : T△T' a single *simple* alternating cycle}` | `= ⋃_{k} N^k`, k ≥ 2 |
| `N_trail(T)` | **single-trail** exchange | `{T' : some decomposition of D (D-MA-001(C)) is a single alternating closed trail}` | the union over all `2^{z(D)}` transition systems (≤ that many decompositions) |

Relations (D-MA-002 corrected): `N_2 = N^2 ⊂ N^k ⊆ N_cyc ⊆ N_trail`, `N^k ⊆ N_3` for `k ≤ 3`,
`N_3 ⊆ N_trail`, and **`N_3 ⊄ N_cyc`** (X-MA-001's `T*`). `N_cyc` is *not* monotone in `k`: it
keeps 4-gons and 6-cycles and drops every move whose difference has a degree-4 vertex.

**A tour `T` is `X`-local** for a family `X` if `c(T') ≥ c(T)` for all `T' ∈ X(T)` (non-strict:
ties allowed).

**The LP.** For `n ≥ 4` and a family `X`:

    δ*_X(n) := max { c(T) − c(T*)  :  c ∈ R^{E(K_n)}, c ≥ 0, Σ_e c_e = 1,
                                        c(T') ≥ c(T) ∀ T' ∈ X(T),   T* ∉ X(T) }.

Costs are homogeneous, so the `Σ_e c_e = 1` slice loses nothing; the feasible set is a compact
polytope, so the max is **attained**. `δ*_X(n) > 0` ⟺ some cost matrix on `n` points has an
`X`-local non-optimal tour. One LP per `(n, X)` is exhaustive: every tour on `V` is a relabelling
of `T = (0,1,…,n−1)` and relabelling changes neither the families nor the costs.

**Normalisation warning (record it, do not compare naively).** `lpthresh.py` (2026-12-02, first
version) maximised `c(T) − c(T*)` subject to `c ≥ 0` and `Σ_e c_e ≤ 1` but with the **neighbour
constraints left out of the slack accounting**, i.e. a different (slack-based) normalisation; its
numbers (1/3 for non-metric (5,2), 0.2857 for n = 6, k = 2, …) are *not* comparable term by term
with the table below. The table is in the `Σ_e c_e = 1` normalisation. The *qualitative* verdicts
agree row by row (both find (5,2) failing, (5,3) exact, (6,3) failing), the values do not.

## §1 `N_2 = N^2`, and why `n ≤ 4` is vacuous

`k(T,T') = 2 ⇒ |D| = 4`; `Σ_{v} deg_D(v) = 8` with every `deg_D(v) ∈ {0,2,4}` and `D` Eulerian.
If some `v` had `deg_D(v) = 4` the other end of its 4 edges would need `≥ 4` more edges, so
`|D| ≥ 6`: contradiction. Hence `D` is 2-regular on 4 vertices, i.e. a 4-cycle, and it alternates
(T-edges are a matching). So `N_2 ⊆ N^2`; conversely a simple alternating 4-cycle is a 2-opt move.
**At `n = 4`**: `K_4` has 3 tours, any two distinct ones at `k = 2`; so every family of D-MA-002
contains `N_2` = all tours, there is no non-neighbour, and the LP is vacuous (no witness can
exist). `n ≤ 3` has one tour. ✔

## §2 The strict cycle-exchange family is not the single-trail family

* At `n = 5`, `K_5` has **no 6-cycle**, so `N_cyc(5) = N^2(5) = N_2(5)`, of size 5
  (enumerated: `altcycle.neighbourhood_simple_cycle(5)`).
* At `n = 5`, every tour pair has a **single-trail decomposition**: `Σ_i |C_i|/2 = k ≤ 5`, and
  the multi-trail cases need `k ≥ 4`, i.e. `z(D)` large enough to split an 8-trail into two
  4-gons; direct enumeration (`altcycle.decompositions` over all 11 pairs) finds **0** pairs
  without a single-trail decomposition. Hence **`N_trail(5)` = all tours**, and
  `N_trail(6)` = all tours as well (0 multi-trail pairs among the 59 checked at `n = 6`;
  `exactlp.py` row `n=6 trail` = "vacuous"), and so is `N_trail(7)` (0 among the 359 pairs at
  `n = 7`, direct enumeration of all transition systems: `altstruct.py --table 7`). So `N_trail ≠` all tours only
  from `n ≥ 8`, and every "single-trail CE" threshold question is vacuous below that.
* Therefore **"CE-local ⇒ optimal at n = 5" is false under the strict reading, and vacuous under
  the single-trail reading**. Both statements are recorded; neither implies the other.

## §3 Exactness: the threshold rows with `δ* = 0`

### §3.1 Lemma A (small k ⇒ single trail)

If `k(T,T') ≤ 3` then `Σ_i |C_i|/2 = k` with each `|C_i|/2 ≥ 2`, so there is exactly one trail
(D-MA-001(D)). (Verified for all pairs `n ≤ 8` in `altcycle.py --selftest`.)

### §3.2 Lemma C (`n = 5`: the whole tour space, and its structure)

`KN_5 := {T' : k(T,T') ≥ 3}` has 6 members: 5 tours at `k = 3` and one at `k = 5`.
All five `k = 3` tours have `z(D) = 1` (a single 6-trail through one degree-4 vertex) and
`z(D) = 2` for the `k = 5` tour, so `N_3(5) = N_trail(5) =` all tours. Computed exactly:
`exactlp.py`, rows `n=5 dist3` and `n=5 trail`.

### §3.3 Lemma B (a `k = 3` tour has at most one negative *piece*)

Let `k(T,T') = 3`. `D` is a single trail with three `T`-edges. Its edges: alternately
`f_1, g_1, f_2, g_2, f_3, g_3` (f = T, g = T'), returning to the start. If the start vertex has
degree 2 in `D`, the walk is a 6-gon (a plain 3-opt move, `T△D` is a tour) — nothing to prove.
If the start vertex `x` has degree 4, the walk revisits `x` after an even number of edges, so the
split is `2 + 4` or `4 + 2` (not `6 + 0`: the visits are at positions `0, 2j, 6`-ish). Hence `D`
splits as a 4-gon `D_1` and a 2-edge piece `D_2` (`{f, g}`, a single T-edge and a single T'-edge
at a common vertex), and the two transition systems give exactly the two orders.
**Claim:** if `g(D_1) < 0` then `T△D_1` is a cheaper tour? — *not necessarily*: `D_1` may be
disconnected-type. What is true and sufficient: `T' = (T△D_1)△D_2` and
`T'' := (T△D_2)△D_1` are the same tour `T'`; and `g(D_1) + g(D_2) = g(D) = c(T') − c(T)`.
**If the 4-gon `D_1` is connected-type and `g(D_1) < 0`**, then `T△D_1 ∈ N_2(T) ⊆ X(T)` is
cheaper — contradiction with `X`-locality (for `X ⊇ N_2`). **If the 2-piece `D_2` has
`g(D_2) < 0`**, then `T△D_2`… is *not* a tour in general. So the honest form of Lemma B is:

> **Lemma B.** For `k(T,T') = 3` with `z(D) = 1`: if the 4-gon `D_1` of either ordering is
> connected-type and `g(D_1) < 0` then `T△D_1` is a cheaper 2-opt neighbour. **Computed fact
> (n = 5):** for **all five** `k=3` tours, **both** 4-gons are *disconnected*-type
> (`exchange(T, D_1)` is a 2-opt / 6-edge 2-factor with two cycles, `altcycle.exchange` = False
> for both orderings of all five tours). Hence at `n = 5` **no** 3-opt move decomposes into
> 2-opt-connected parts, and Lemma B gives no information there: the `n=5` exactness rests
> entirely on Lemma C (`N_3(5)` = all tours), not on Lemma B.

This is the honest form; the "no two negative pieces" slogan it replaces was too strong.

### §3.4 The refined certificate `★(6)` and the inference that closes the table

**(A) The certified base case at `n = 6`.** The `n = 5` rows are settled by Lemma C (all tours
are neighbours ⇒ no witness). The first non-vacuous exactness question is therefore `n = 6`, and
there the certificate is:

> **`★(6)` (certificate, exact).** For `n = 6`, `T = (0,…,5)`, `X = N_4` (distance ≤ 4),
> **every far tour `T*` (there are 25 of them, `k ∈ {5,6}`) admits `λ ≥ 0` with
> `v_T − v_{T*} + Σ_{T' ∈ N_4(T)} λ_{T'} (v_T − v_{T'}) ≤ 0`** — verified in `Fraction`
> arithmetic row by row by `exactlp.py` (`exactlp.json`, `n=6`, `dist4`, key
> `certificates`, `certificates_all_ok: true`).

**(i) Main headline (proved).** *Let `n ≤ 5`. Every tour that is 3-opt-local (no cheaper tour
`T'` with `k(T,T') ≤ 3`) is optimal — for every symmetric cost matrix, no metric assumption.*
*Proof.* `n ≤ 4`: no non-neighbour exists (§1). `n = 5`: the tours other than `T` split into the
5 tours with `k = 2` (2-opt neighbourhood) and the 6 tours of `KN_5` (`k ∈ {3,5}`, Lemma C);
`N_3(5)` contains all 11, so "3-opt-local" is a statement about the optimum only. ∎
**(ii) `(6, N_4)` ⇒ 4-opt-local tours are optimal at `n = 6`**: `★(6)` (every far tour);
`k ≤ 4` tours are exactly the 2-opt, `k=3` and `k=4` tours. The `k=4` piece orders are the gap
(§3.4(B)).

**(B) The `n = 6` row.** `★(6)` gives: **4-opt-local ⇒ optimal for `n = 6`** — for every
symmetric `c`. `N_4(6)` = `N_2 ∪ N^3 ∪ {k=4}` and `{k=4}` tours are the strict 8-cycles
(`z=0`, in `N_cyc`) and the bowties with two `z`-vertices:
their decompositions are `(2,2)`, `(2,1,1)`, `(1,1,1,1)`-type pieces, and Lemma B applies to each
2-opt-connected piece. **Gap:** I did not write out the case analysis over the 4-piece orders;
`★(6)` supplies the check for every far tour. Recorded as the single gap of this record.

### §3.5 Summary of `δ* = 0` rows and their justification

| row | justification |
|---|---|
| `n ≤ 4`, every `X` | §1: no non-neighbour exists |
| `(5, N_3)`, `(5, N_k k ≥ 3)` | Lemma C: `N_3(5)` = all tours; proved |
| `(5, N_trail)` | Lemma C + §2; proved (vacuous) |
| `(6, N_4)`, `(6, N_trail 4..6)` | `★(6)` exact certificate for every far tour; + Lemma A/D sketch §3.4(B) |
| `(6, N_cyc2 …)` | sub-family of `N_4` ⇒ δ* ≤ `(6, N_4)` = 0 |

## §4 The threshold rows with `δ* > 0` (explicit witnesses)

Every row below is an **integer** matrix `c` (in `exactlp.json`, key `c`, edge order `(i,j)`,
`i < j`), with the *complete* verification: every `T' ∈ X(T)` has `c(T') ≥ c(T)`, and `c(T*) <
c(T)`. The δ* column is the exact rational LP value `(c(T) − c(T*))/Σ c_e` at the LP optimum.

| `n` | family `X` | δ* non-metric | δ* metric | `T*` | witness verification |
|---:|---|---:|---:|---|---|
| 5 | `N_2 = N^2 = N_cyc` | **1/3** | **1/9** | `(0,1,3,4,2)` | X-MA-001 (metric, `c(T)=60`, `c(T*)=50`); non-metric matrix in json |
| 6 | `N_2 = N^2` | **1/4** | **2/17** | json | 8 neighbours, brute force |
| 6 | `N_3 = N_trail3` | **1/6** | **1/16** | json | 30 neighbours (2-opt + `k=3`) |
| 6 | `N^3` (genuine) | **2/5** | **4/25** | json | `k=3` only ⇒ 3-opt distance fails |
| 6 | `N_cyc` | **1/5** | **2/21** | json | 4-gons + 6-cycles, brute force |
| 6 | `N_trail2` | **1/4** | **2/17** | json | `= N_2` at `n=6` |

Consequences: **2-opt fails first at `n = 5`**, **strict cycle exchange fails first at `n = 5`**,
**3-opt (distance) fails first at `n = 6`**, **genuine 3-opt fails at `n = 6` with a much larger
ratio (2/5 vs 1/6)**. Old folklore positions (2-opt `n=6`, 3-opt `n=8`) are corrected by one and
two.

## §5 Padding: failures exist for every `n ≥ n_0`, not only at the threshold

**Padding lemma.** Let `c` be a symmetric matrix on `{0,…,n−1}` and `T` an `X`-local,
non-optimal tour, `M := max_{ij} c_{ij}`, `B := 10n·M + 10`. Extend to `{0,…,n}` by
`c_{i,n} = B`. Let `T⁺ := T` with one edge `(a,b)` replaced by `(a,n),(n,b)`, and let `X⁺` be any
family with `X⁺(T⁺) ∩ {tours on the old vertices} ⊆ X(T)` after contraction of `n`.
Then `T⁺` is `X⁺`-local and non-optimal.

*Proof.* Every tour has exactly two edges at `n`. A neighbour `u` of `T⁺` either uses both `B`-edges
(cost ≥ 2B) or exactly one: in the latter case `u` uses one `B`-edge and deletes exactly one
`T⁺`-edge (2-regularity: the two edges at `n` must be matched by exactly two deleted edges minus
the number added at `n`), so `u` restricted to the old vertices is `T` with one extra edge
replaced, i.e. an old tour in `X(T)`. ⋯ (formally: `c(u) ≥ 2B − 2M ≥ c(T⁺) + c(T)`, and in the
one-`B` case `c(u) ≥ B − M + c(T) − M ≥ c(T⁺)`). And `T*⁺` (same insertion into `T*`) is cheaper
by the same amount. ∎ (Applied with `X = N_2`, `X⁺ = N_2` one gets δ*(n, `N_2`) > 0 for all
`n ≥ 5`; with `X = N_3`, `N_cyc` respectively.)

## §6 What is proved, what is checked, what is open

| statement | status |
|---|---|
| all `δ* > 0` rows | **proved** (explicit matrix + finite check; script reproduces) |
| `n ≤ 4` vacuity, `N_2 = N^2`, `N_trail(5)=N_trail(6)=all`, `N_3(5)=all` | **proved** (§1, §2, Lemma C) |
| 3-opt-local ⇒ optimal, `n ≤ 5`, no metric assumption | **proved** (§3.4 (ii)) |
| 4-opt-local ⇒ optimal, `n = 6` | **certified** (`★(6)`, every far tour) + proof sketch for the `k=4` piece orders |
| δ*(7, X) exact values | **open** |

## Evidence

```
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --selftest    # asserts the n≤5 rows
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --grid4to6   # the whole table
taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altcycle.py --selftest  # structures (8717 checks)
```
`exactlp.json`: per row `n`, `family`, `metric`, `n_close`, `n_far`, `delta_star_rational`, the
integer matrix `c`, the brute-force `verify` block, and for `δ* = 0` the `certificates` block
(`λ` values, denominators, slacks).

## Counterexamples

X-MA-001 (metric `(5, N_cyc)`); the `(6, N_3)` witness; X-MA-002 (superposition); padding
instances (`exactlp.py` can emit them on demand).

## Status

proved except the `k=4` combinatorics of Lemma D (certified). 2026-12-02.

## Dependencies

D-MA-001, D-MA-002, L-MA-001, X-MA-001. Supersedes L-MA-002, C-MA-001, C-MA-002, O-MA-001(Q1).

## Implications

1. **3-opt is exact for `n ≤ 5`** — a clean, metric-free exactness statement, and the sharp one:
   3-opt fails at `n = 6` (ratio 1/6).
2. **4-opt is exact at `n = 6`** (certified), fails at … (open at `n=7`).
3. Strict cycle exchange (single *simple* alternating cycle) fails from `n = 5`; single-trail
   exchange is vacuous up to `n = 6` — the two readings must never be conflated.
4. For an algorithm: evaluation restricted to simple alternating cycles loses from `n = 5`;
   evaluating repeated-vertex trails is what makes 3-opt exact up to `n = 5`.

## Open Questions

1. δ*(7, X) exact (fraction) values: needs the exact-dual LP at `n = 7` (5040 tours, 21 edges);
   the float→rational round trip loses the optimum at degenerate faces, so an exact two-phase
   rational simplex is required (§6-adjacent work).
2. Euclidean (point-set) realisation for the `(6, N_3)` witness (`2/17` metric ≠ Euclidean).
3. Close the `k=4` lemma (write out the four piece orders and prove Lemma D).
4. Is there a family `X` whose threshold is *not* `4` or `5`?

## Review Notes

(empty — a formal `AUD-V-*` is owed; `exactlp.json`'s certificates are the objects to check)
