# D-MD-004 — Barrier distance between basins (superseded by D-MD-005)

- **Type:** Definition
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** **withdrawn** — the slot is kept (IDs are permanent) and the object is
  carried by **D-MD-005**, which defines the barrier height correctly.
- **Strength:** n/a (withdrawn)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, D-MD-003; superseded-by D-MD-005

## Statement

**What this ID originally was.** The M-D handoff reserved D-MD-004 for a "barrier
distance `beta(a,b)`" and drafted it as *"the minimum number of double-bridge kicks +
descent steps (or the minimum number of kicks) needed to move from basin `a` to basin
`b`; equivalently graph distance in `H_n`"*.

**Why it is withdrawn.** That draft is **not a barrier**: it counts *rounds*, and is
therefore blind to cost. It is a distance in the attractor transition graph `H_n`
(D-MD-003) and is already fully defined there — a second definition of the same object
under a misleading name is worse than none. The external reviewer (EXT1-05) flagged
exactly this confusion: *"Do not confuse transition-graph distance with cost-barrier
height."* Moreover the draft's `beta` would have produced a *constant* at these `n`:
E-MD-002 F2 measures `d_kick = 1` for 75.9 % of attractor pairs and mean 1.00–1.31 per
instance, i.e. the object carries no variation to study.

**Replacement.** D-MD-005 (`beta(a,b)` = minimum, over walks in `G_n` from `Bas(a)` to
`b`, of the walk's maximum tour cost, minus `max(c(a), c(b))`) is the cost-barrier
object the ID was meant to hold. Its measurement is E-MD-002.

## Assumptions

n/a (withdrawn). The replacement D-MD-005 states its own.

## Motivation

Keeping the ID resolvable prevents a reader (or a later session) from re-inventing the
withdrawn draft from the handoff text, which is still on disk in
`research/routes/MD/REPORT.md` §1 and `HANDOFF.md`.

## Derivation

n/a. The argument for withdrawal is in Statement.

## Evidence

E-MD-002 F2/F3 (kick distance is constant; correlation with barrier undefined on 59 of
60 multi-attractor instances) is the measurement that made the inadequacy concrete.

## Counterexamples

The draft is refuted as a *barrier* by: two attractors adjacent in `H_n` (`d_kick = 1`)
whose cost barrier is 0.13 (`uniform_n9_s14`), and two attractors in the same collinear
instance with `beta = 0` and `d_kick = 2` (`collinear_n9_s0`) — distance and height
order the pairs in opposite directions.

## Status

Withdrawn 2026-12-02; superseded by D-MD-005. Not to be cited as a definition.

## Dependencies

D-MD-001, D-MD-002, D-MD-003; superseded by D-MD-005.

## Implications

* No downstream record may cite D-MD-004; D-MD-005 is the only barrier definition.
* Prose in `research/routes/MD/REPORT.md` §1 (draft D-MD-004) and
  `research/routes/MD/HANDOFF.md` is **stale** on this point and is corrected by this
  record.

## Open Questions

None (withdrawn). Barrier questions are tracked under D-MD-005 / E-MD-002.

## Review Notes

*(awaiting V review)*
