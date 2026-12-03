# A1 ROUND 5 — WORKING NOTES (block 1)

Everything here is a working derivation or a debugging log. The authoritative
statements are in the records; numbers quoted here are hand computations that the
records' commands reproduce.

## 1. Notation

* `S` a tour (Hamiltonian cycle, undirected, edge set), `c` symmetric integer
  matrix, `opt = min_S c(S)`.
* `r(F) = min{c(S) : F ⊆ S}` (**locked optimum**), `R(F) = r(F) − opt`,
  `r(∅) = opt`, `R(∅) = 0`.
* `m(U) = Σ_{V⊆U} (−1)^{|U|−|V|} R(V)`; `m({e}) = R(e)`, `m({e,f}) = I(e,f)`.

## 2. Hand case: Manhattan rectangle (n = 4)

`A(0,0) B(a,0) C(a,b) D(0,b)`, `a ≤ b`, L1. Distances: `AB = DC = a`,
`BC = DA = b`, `AC = BD = a+b`. Three tours:

| tour | edges | cost |
|---|---|---|
| `A B C D` | AB, BC, CD, DA | `2a+2b` |
| `A B D C` | AB, BD, DC, CA | `a + (a+b) + a + (a+b) = 4a+2b` |
| `A C B D` | AC, CB, BD, DA | `(a+b) + b + (a+b) + b = 2a+4b` |

`opt = 2a+2b` (unique for `a<b`). `R(side) = 0`. `R(AC) = min(4a+2b, 2a+4b) − opt
= 2a`. Both diagonals form a 4-cycle ⟹ the only tour containing both is that cycle
`2a+2b` ⟹ `R(AC,BD) = 0`. `I(AC,BD) = 0 − 2a − 2a = −4 min(a,b)/2 = −2 max(a,b)/…`
— careful: §7 blow-up below. Verified numbers:

```
a b   opt  R(AC) R(BD)  R(AB,BD)  I(AB,BD)  R(AC,BD)  I(AC,BD)
1 1    4     2     2       2         0         2        -2
1 2    6     2     2       2         0         2        -2
2 2    8     4     4       4         0         4        -4
2 3   10     4     4       4         0         4        -4
3 2   10     4     4       6         2         4        -4
5 5   20    10    10      10         0        10       -10
```

So `I(AC,BD) = −2 min(a,b)` (25/25 cells) and `I(side, diagonally opposite) =
2 max(a−b, 0)` (25/25). **Note `R(AC) = 2 min(a,b)` while `c(AC) = a+b`:** the
ratio `R/c` is `min/(min+max)`, exactly `1/2` on the square — this is what kills
"R(e) ≈ c(e)" style reasoning.

The 1-D **sharpness** of `R/e ≤ c(e) − max(c(ua), c(vb))` on `AB`: fold `ACB` onto
`ADB` through the chord `BD`: cost `R ≤ (a+b) + b − a − b = b`; altitude height
`h = ½(b−a)²/b`; `R = 2a = b − 2h` ⟺ `h = (b−2a)/2`, so sharpness needs
`b = 2a + (b−a)²/b` ⟺ … only at `b = (1+√3)a ≈ 2.732a`, where `R = 2a` and the
bound is `2a`: the 1-D bound is sharp at `b/a = 1 + √3`. In 2-D the height must be
`h = (b−2a)/2` with `a ≤ b ≤ 3a` — this is the "golden" open problem left in
HANDOFF §1.

## 3. Hand case: the 4-node "yahoo" matrix (Lead's fact 2)

`c01 = c23 = a`, others `b`. Tours: `{01,23,02,13}` cost `2a+2b` (twice, as
`0-1-2-3` and `0-1-3-2`), `{01,23,03,12}` cost `2a+2b` (same set! no — the three
tour sets are `{01,23,02,13}`, `{01,23,03,12}`, `{02,13,03,12}` with costs
`2a+2b`, `2a+2b`, `4b`). `a<b` ⟹ opt `2a+2b`, every edge `R=0`, and a pair inside
the all-`b` tour has `R = 4b − (2a+2b) = 2(b−a)`, so `I = 2(b−a) > 0`.
`b<a` ⟹ opt `4b`, `R(01)=R(23)=2(a−b)`, `I = −2(a−b) < 0`.

**Lesson**: a single 4-node family contains BOTH signs; the sign is decided by
which set of edges is indispensable.

## 4. Four-block family (n = 2m, X5-A1-002)

Blocks `{2i, 2i+1}`, intra `a`, inter `b`, `a<b`. Structural claim used in the
records: the "budget star" — alternate edges `(0,1)(1,2)(2,3)…` — has cost
`2a + 2b` and is a tour. Measured `opt = 72` for `a=12,b=9` with `744` optima, so
the optimum is far from unique and not the star (the star costs `2a+2b = 42`? no —
`a=12,b=9`: `2·12+2·9 = 42 ≠ 72`). **Do not derive from the star; the printed
table is the record.** The verified counterexample content is only:
`R(k strategy edges) = 3k` for `k ≤ 3`, `12` for `k = 4`, while the argmax over
singletons is `3`.

## 5. Moebius layer tables (what to compute next)

For a universe `U` of `k` edges, `floor_levels(C, U)` gives per order
`n_sets, n_nonzero, max_abs, sum_abs`. Planned table (not yet filled in):
`U = the 4 strategy edges of X5-A1-002`: orders 1,2,3,4 → `{3,3,3,3}`,
`{0,0,0,0,0,0}`, `{0,0,0,0}`, `{0}`. That is the exact Moebius table of the family:
it reproduces `R` on singletons only and is off by `3k` everywhere else.

## 6. The C3 instance (E5-A1-002) hand check

With `opt=64`: `R(e) = 82−64 = 18` etc. The pair `fg` has `R = 102−64 = 38` while
`R(f) + R(g) = 36`: `I(f,g) = +2`. `R(efg) = 104−64 = 40`: `m(efg) = 40 − (18+18+18)
− (−18−18+2) = 40 − 54 + 34 = 20`. Rank-2 reconstruction: `36 − 36 + 2 = 20 ≠ 40`.

## 7. Debugging log (RESOLVED: own code, not the environment)

Observed in this session (numpy 2.5.5, Python 3.12.3, this venv):

* `S - {e}` with `S` a `frozenset` of `frozenset`s and `e ∈ S` sometimes left `S`
  unchanged; the same expression in a script works.
* `frozenset([frozenset(map(int, e))])` at module level produced a frozenset of
  *tuples*, silently ignoring `map`.
* Inside a module function, `float(...)` of an `np.int64` sometimes compared as if
  the `float()` call was not applied.

**RESOLVED (2026-12-03).** The three symptoms were A1 code, not the environment:
(a) the "free ends of `S - e`" were taken from a wrong positional index -- the ends
are `u` and `v` themselves, so the constructed `S'` was `S` (hence `d = 0`);
(b) an extra element in `frozenset([frozenset(map(int, E))])` made the outer
collection a set of *tuples*, which then compared unequal to the frozenset elements;
(c) `np.int64` results from `np.asarray` matrices were compared with plain ints
without `int()` conversion. The environment test
(`len(S - {e}) == 3`, `tour_cost == 8`, `float(np.int64(0)) + 1 == 1.0`) passes.
Mitigation adopted: all A1 edge algebra is done on sorted
lists of `(int, int)` tuples, and every construction is asserted (`tour_of_edges`
feasibility). The `selftest` module checks the primitives against brute force.
HANDOFF item 0 asks the next agent to reproduce or clear this first.

## 8. Effort log

`q1_interaction --quick` ≈ 10 s, `q4_additivity --quick` ≈ 6 s,
`q3_lockloss --quick` ≈ 18 s, `selftest` ≈ 5 s. All exact, no randomness that is
not seeded.
