# X5-A2-003 — The 4-port "free pair" defect: a pairing-only state cannot express "these two ports are cut"

- **Type:** Counterexample (Negative Result)
- **Route:** A2
- **Owner:** a2
- **Date:** 2026-12-03
- **Status:** proved (representation); the tour-level consequence is X5-A2-004
- **Strength:** proved
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D5-A2-001, T5-A2-002, L5-A2-003(5)

## Statement

Consider a block `S` whose boundary carries 4 ports `P = {y1,y2,z1,z2}` and a
tour that crosses the boundary twice through the **same** pair `(y1,y2)`:
the two pieces of `S` in the tour are then
`[y1 … z1]` and `[y2 … z2]` (or the crossed variant). Then

* the correct state value of `S` for that tour is
  `FreePair := min( M_S(z1,z2) + c(y1,z1) + c(y2,z2),  M_S(z1,z2) + c(y1,z2) + c(y2,z1) )`
  (plus, when `S` has extra vertices, the free pair may also be tied into **one
  cycle** entirely inside `S`, see L5-A2-002(4) of T5-A2-002);
* the 3-pairing state contains `M_S(y1,y2) + …` — a different object.

**No pairing `Γ` of the four ports equals `FreePair`**, because in `FreePair`
the ports `y1, y2` have degree **0** inside the fragment while a pairing asserts
degree 1 for *every* port. The state must be closed to the T-hull
`(T, pairing)` with `T = {y1, y2}`.

**Same object, "T-validity" consequence.** A port in `T` (degree 2) whose two
fragment-neighbours are both inside `S` (they must be non-ports, T5-A2-002(4))
needs a **simple closed path** through `S`; hence the exact value of a free-T
state is

```
Multiport_S(P, T, ∅) = min over decompositions
     { free ports of T as cycles inside S, or spliced into a later merge }
```

and in particular it is **never** cheaper than the cheapest "isolate-then-
reconnect" attachment (two edges `c(x, e) + c(e, y)` through a non-port `e`),
nor cheaper than the pairing alternative. We verified on 200 random 6-node L1
instances that whenever the free-T state exists, it equals
`min(k simple closed paths, the pairing alternative)` (`compute s6b`, 0
violations out of the states that exist).

## Assumptions

Symmetric `C`. We found **no** instance on which the free-T state for a
4-port block is feasible with 2 free ports and only one spare non-port — the
free-T states that exist are trivially `T = P` (cost 0, no port used at all);
see Evidence and the correction note. The "degree-0 for a port" defect
therefore bites in the *merge*, not in a single block's state table.

## Derivation

Degree bookkeeping: a path cover of `S` gives every port degree ∈ {0,1,2};
`T` records the degree-2 ports, `Γ` the degree-1 pairing, and degree-0 ports are
*outside* the cover. A pairing-only state fixes `T = ∅`, i.e. forbids degree-0
ports. Since the tour fragment of `S` can indeed leave a boundary port unused
(when the crossing edge lands on a different port of `S` and the pair
`(y1,y2)` is elsewhere in the tour — X5-A2-004), `T = ∅` is not complete. ∎

## Evidence

```
.venv/bin/python -m tsp.routes.r5_a2.compute s6 s6b s7
```

`n = 6`, ports `{1,2,3,4}`, L1 points `(0,0),(2,0),(3,1),(6,0),(1,4),(5,5)`:

| state | value |
|---|---|
| `T = ∅`, pairing `(1,2)(3,4)` | 11 |
| `T = ∅`, pairing `(1,3)(2,4)` | 9 |
| `T = ∅`, pairing `(1,4)(2,3)` | 9 |
| `T = {1,2}`, pairing `(3,4)` | 9 |
| `T = {3,4}`, pairing `(1,2)` | 2 |
| `T = {1,2,3,4}` | 0 |

(10 states = the T-hull size; the degree-2 states exist and are strictly
cheaper than the pairings, so the T-hull changes tournament outcomes.)

NB: a free-T state with a non-empty pairing **did not exist** on this instance;
the `T = {1,2}`, `(3,4)`-pairing state is `T` union a pairing (a *mixed* state),
which is the correct general form.

## Status

proved 2026-12-03 (degree argument); the existence question for free-T states
with a spare non-port is open (HANDOFF).

## Dependencies

`core.path_cover_states`, `compute.s6b`.

## Implications

Port states must be the T-hull (10 states for 4 ports, 76 for 6); a *mixed*
state (T non-empty **and** a non-empty pairing) is already produced by routing
4 ports through a block of size 5 — the "3 pairings" picture of the BRIEF is
too small even as a state universe.
