# E-MC-005 — Archived exact optimum versus finite LKH sample (n ≤ 12)

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** numerically-supported (archived observations only; old support inference withdrawn)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] historical measurement; Round 3 artifact readback, no solver rerun
- **Review:** unreviewed
- **Dependencies:** D-MC-001/D-MC-002; E-MC-007; E-MC-008

## Statement

The [active comparison artifact](../routes/MC/artifacts/E-MC-005-avsb.json)
contains 36 rows: 12 each uniform, clustered, and corrected `tie_rich`, at
$n\in\{6,8,10,12\}$ and three instance seeds per size. It reports 20 solver
outputs per row, all observed tours optimal and all $m$ exact optima hit in all
36 rows; 29 rows have $m=1$. No row reports an optimal-support edge missed by
the finite sample; the maximal recorded row-mean absolute marginal difference
is $0.0285714\ldots$. These are readbacks of the archived summaries, not a
claim about the unobserved LKH law or a newly verified solver measurement.

## Assumptions

Reported protocol: same explicitly supplied integer nearest-Euclidean matrix,
canonical undirected cycles for the exact enumeration; LKH `SEED=1..20`, one
process per seed, `MAX_CANDIDATES=10`, `TIME_LIMIT=3`, `TRACE_LEVEL=0`. Fixed
selected seeds are not automatically iid population draws.

## Motivation

Separate exact optimum sets from finite LKH sample weights and unknown support.

## Derivation

(A) is uniform over enumerated OPT. Count empirical observed tours and empirical
edge probabilities in (D). Neither no missed tours nor entirely optimal observed
outputs prove population uniformity or population support containment for (B).

## Evidence

[E-MC-008](E-MC-008-round3-overlap-recheck.md) independently recounts archived
metadata. Original driver: [mc_avsb.py](../../tsp/analysis/struct/mc_avsb.py);
its legacy default `att532` is retired, and the archived runner/tour canonicalization
has not been independently audited. No new LKH runs in Round 3.

## Counterexamples

The earlier `att532` rows are void as 2-D evidence. The quoted 3×3/4×4 LKH
results do not appear in the active artifact and are unverified; see
[E-MC-007](E-MC-007-support-undersampling.md).

## Status

Numerically-supported archived finite-seed results only, 2026-12-02 Round 3.

## Dependencies

[D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md)
for law distinctions. [E-MC-008](E-MC-008-round3-overlap-recheck.md) supports
scope of readback, not validity of original solver exports.

## Implications

Report what was sampled, not what the entire solver can or cannot reach.

## Open Questions

Validate normalization by undirected edge sets in the original driver and
seek traceable independent artifacts before using any grid LKH numbers.

## Correction history

- **Prior and Round 3, 2026-12-02.** “13/32, 16/128, 19/512” and “93–97 % of the
  (A)-support is never sampled” used the first column of a synthetic grid, not
  a 2-D lattice. The [12 quarantined solver rows](../routes/MC/artifacts/void/E-MC-005-avsb.COLLINEAR-BUG.json)
  and derived missed-edge claims must not be quoted as lattice results. See
  [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md) and
  [E-MC-008](E-MC-008-round3-overlap-recheck.md).
- **Round 3.** Replace “(B) ⊆ OPT(I) in every row”, “one distinct tour per run”,
  and the asserted “8/8 ... 5/6” active grid comparison by finite (D) readbacks
  and an explicit missing-evidence caveat. No archived LKH n=9/16 grid rows
  are in the cited artifact. See [E-MC-007](E-MC-007-support-undersampling.md)
  and [D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md).

## Review Notes

Pending V; no solver conclusion extrapolated.
