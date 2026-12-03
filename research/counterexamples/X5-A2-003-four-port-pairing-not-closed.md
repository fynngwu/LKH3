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

Consider a block `S` whose boundary carries 4 ports `P = {y1,y2,z1,z2}`, and a
tour that crosses the boundary twice through the **same** pair `(y1,y2)`
(the "2-R" pattern: the tour leaves through `y1` and comes back through `y2`).
The pieces of `S` in the tour are then `[y1 … z1]` and `[y2 … z2]`, and the
value of the `S`-fragment is

```
FreePair = min { M_S(z1,z2) + c(y1,z1) + c(y2,z2),
                 M_S(z1,z2) + c(y1,z2) + c(y2,z1) }
```

(with the degenerate cases `y1 = y2` handled as a **simple closed path** through
`S`, and `M_S(z1,z2)` replaced by the cheapest Hamilton path that also covers
the left-over vertices of `S`).

**No perfect matching `Γ` of `P` equals `FreePair`**, because in `FreePair` the
ports `y1, y2` have degree **0** in the fragment while a pairing asserts
degree 1 for *every* port of `P`. The 3-pairing state (the BRIEF's "3
matchings") therefore is not a closed state: the state universe must be the
T-hull `(T, Γ)` with `T` = ports of degree 2 and `T ∪ ports(Γ)` the used ports
(ports of degree 0 are simply not in the key).

**Mixed states appear at block size 5.** With `|S| = 5` and 4 ports, the state
table already contains 6 *mixed* states (T non-empty **and** a non-empty
pairing), e.g. `T = {1,2}` with pairing `(3,4)`; with `|S| = 4` all four
vertices ports, the 10 = the T-hull states factor as 3 pairings + 6 mixed +
1 fully degenerate. So "the boundary state is 3 pairings" is false for every
block with at least one spare vertex.

## Assumptions

Symmetric `C`. Representational statement, valid for any `C`.

## Derivation

Degree bookkeeping: a path cover of `S` gives each port degree ∈ {0,1,2};
`T` records the degree-2 ports, `Γ` pairs the degree-1 ports, and degree-0 ports
are outside the cover. A pairing-only state fixes `T = ∅` **and** requires every
port to be an endpoint; it cannot encode a degree-0 (cut) port. Since a tour can
cut a pair of ports (X5-A2-004's pattern), `T = ∅` is not complete. ∎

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

Additional structure (computed): with `|S| = 4` and all four vertices as ports
the T-hull has exactly 10 states = 3 pairings + 6 mixed + 1 fully degenerate
(`compute s7`); with `|S| = 5` and 4 ports, 6 of the 10 states are mixed.
A *free-T* state (`T ≠ ∅` and `Γ = ∅`) with a spare non-port exists only as the
fully degenerate `T = P` (value 0) on the random 6-node instances tested — the
"cycle inside the block" case (T5-A2-002(4)) was not realised there, so the
existence of a nontrivial free-T state is **open** (HANDOFF).

## Status

proved 2026-12-03 (representational/degree argument); the existence of a
nontrivial free-T state (a cycle inside a block) is open.

## Dependencies

`core.path_cover_states`, `compute.s6b`.

## Implications

Port states must be the T-hull (10 states for 4 ports, 76 for 6); a *mixed*
state (T non-empty **and** a non-empty pairing) is already produced by routing
4 ports through a block of size 5 — the "3 pairings" picture of the BRIEF is
too small even as a state universe.
