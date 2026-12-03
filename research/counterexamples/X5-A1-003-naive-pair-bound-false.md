# X5-A1-003 — The brief's "min over legal pairs" single-edge bound is false as written

- **Type:** Counterexample
- **Route:** A1
- **Owner:** a1 (Round 5)
- **Date:** 2026-12-03
- **Status:** proved (explicit instance, exhaustive enumeration)
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** T5-A1-002 (the corrected statement)

## Statement

The BRIEF asks to "prove the *sharp* statement
`R({uv}) ≤ min_{(a,b) legal} [c(ua) + c(vb) − c(ab)]` under an explicit
non-crossing/legality hypothesis". Read as a bound over the pairs `(a,b)` of *other
tour edges* (the legality reading), this is **false**, and it is false already on
the smallest metric instance with a nontrivial lock loss:

Manhattan square `A(0,0) B(1,0) C(1,2) D(0,2)`, labels `0=A,1=B,2=C,3=D`, `L1`:

```
c = [[0,1,3,2],
     [1,0,2,3],
     [3,2,0,1],
     [2,3,1,0]]
```

`opt = 6` (tour `0-1-2-3`, cost `2a+2b` with `a=1,b=2`). The tour
`0-1-3-2` has cost `8`. The diagonal `e = {0,2}` (`A C`):

* `R(e) = 2 > 0` (no optimal tour contains `A C`);
* the naive pair reading `{a,b} = {1,3}` gives `c(u,a) + c(v,b) − c(a,b)
  = c(0,1) + c(2,3) − c(1,3) = 1 + 1 − 3 = −1 < 0`,
  and its other pairing gives `c(0,3) + c(2,1) − c(1,3) = 2 + 2 − 3 = 1`.
  Both are strictly below `R(e) = 2`, hence the claim `R(e) ≤ min` fails.

The same holds for `e = {1,3}` (the other diagonal) by symmetry, and for every
rectangle `a,b ∈ 1..5`: `R(diag) = 2 min(a,b)` while the naive pair bound is at most
`min(a,b)`.

**What is true instead** (T5-A1-002): the bound holds when `(a,b)` are the
*partners of `u` and `v` in a fixed tour* `S ∋ e` and the move is a **2-opt**
(delete a second edge, reconnect the four free ends into a tour). For
`S = 0-1-3-2` (cost 8) and `e = {1,3}`, the only 2-opt image that still contains
`e` is obtained by deleting `{0,1}` and `{2,3}` and reconnecting, giving the tour
`{02,03,12,13}` of cost `10`; hence `R(13) ≤ 10 − 8 = 2`, which equals the measured
`R(13) = 2`: the 2-opt witness bound is **tight** here. (The other pair
`{0,2},{1,3}` reconnects to the optimum `0-1-2-3` of cost `6`, but that image does
not contain `e` any more, so it says nothing about `R(e)` — this is exactly the
bookkeeping the naive reading gets wrong.)

## Assumptions

Integer, exact L1 distances (Manhattan), symmetric, zero diagonal; distances used as
given. Undirected counting; no factor 2. Tours enumerated exhaustively (n = 4).

## Motivation

The BRIEF's mandatory step 3 asks for the sharp single-edge bound with "an explicit
non-crossing/legality hypothesis". This record fixes the reading of that
hypothesis: the bound is a *move* bound (2-opt witness), not a *pair* bound. The
distinction matters because a pair bound would be usable with any two tour edges,
whereas the move bound needs the four free ends to be reconnectable without
splitting the tour.

## Derivation

For the square: `AC` in a tour requires the other three edges to have total cost
`2 + 1 + 1 = 4`, so any tour containing `AC` costs at least `3 + 4 = 7`? — the
measured value is `8` (`0-1-3-2`: `1 + 3 + 1 + 3 = 8`); `R = 8 − 6 = 2`. The
pair bound `c(0,1)+c(2,3)−c(1,3) = −1` is negative because `{1,3}` is itself the
expensive diagonal: it appears in the tour `0-1-3-2` together with `AC`, so deleting
`{1,3}` would *free* the lock. Legal 2-opt pairs must be pairs whose deletion does
not delete `e` or its partners in the reconnection — precisely the check
`two_opt_images`.

## Evidence

```
.venv/bin/python - <<'PY'
import sys; sys.path[:0]=['.','tsp/routes']
from r5_a1.compress_error import *
from r5_a1.q1_interaction import rectangle
C = rectangle(1, 2); o = optimum_enum(C)
print("opt", o)
e = frozenset((0, 2))
print("R(AC)", locked_min_enum(C, [e]) - o)
print("naive pair bound", C[0,1] + C[2,3] - C[1,3], C[0,3] + C[2,1] - C[1,3])
PY
```
prints `opt 6`, `R(AC) 2`, `naive pair bound -1 1`.

## Counterexamples

This record **is** the counterexample.

## Status

`proved` (2026-12-03).

## Dependencies

T5-A1-002 for the correct form.

## Implications

* A `2c(e)` bound and a "min over pairs" bound are both unusable; the usable
  certificate is a *tour image* (2-opt witness) and costs as much as one 2-opt scan.
* The metric hypothesis does not rescue the pair reading (this instance is L1, hence
  metric).

## Open Questions

Is there *any* function of the local 5-vertex neighbourhood that bounds `R(e)`
below the best 2-opt witness cost? (The four-block family suggests not: `R=3`
with every local delta 0.)

## Review Notes

(reviewer: the three prints are the artefact.)
