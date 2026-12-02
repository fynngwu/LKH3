# E-MC-007 — Optimum coverage: finite seed samples versus solver support

- **Type:** Empirical Finding
- **Route:** M-C
- **Owner:** struct-stats (historical); agent-7 (Round 3 correction)
- **Date:** 2026-12-02
- **Status:** open (historical grid coverage not reproduced by tracked evidence)
- **Strength:** speculative for grid coverage; active E5 summary separately documented
- **Provenance:** [ORIGINAL] historical measurement claim; Round 3 scope audit
- **Review:** unreviewed
- **Dependencies:** D-MC-002; E-MC-005; E-MC-008

## Statement

Distinguish the observed fraction of exact optima hit by a specific finite
seed list from the expected coverage of an iid sample from the solver law.
The historical numerical grid coverage claim is **unverified**: the cited
tracked data contain no grid n=9/16 LKH outputs or comparison rows.

## Assumptions

Define (A) uniform OPT, (B) solver law under an explicitly specified seed and
stopping protocol, (D) actual empirical multiset. Symmetric undirected tours.
Use iid draws from (B) only for the expected-coverage formula.

## Motivation

A missing observed tour or edge is not necessarily a zero-probability tour or
edge under the solver law, still less under the exact uniform law.

## Derivation

For $m$ optima and unconditional solver masses $q_T$, the expected coverage
from $k$ iid runs is $m^{-1}\sum_{T\in\mathrm{OPT}}(1-(1-q_T)^k)$.
It tends to the fraction of optimum atoms with $q_T>0$; no finite non-hit
implies $q_T=0$. A deterministic map per seed need not be injective across
seeds and does not imply an observed plateau from any one list.

## Evidence

The [active E5 artifact](../routes/MC/artifacts/E-MC-005-avsb.json) has only
uniform/clustered/`tie_rich` runs at n=6/8/10/12 (readback in
[E-MC-008](E-MC-008-round3-overlap-recheck.md)). The
[old E6 artifact](../routes/MC/artifacts/E-MC-006-m3.json) has exact grid
optimum moments but **no solver results**. No new LKH runs. The 3×3/4×4
multiplicities $8$ and $6$ are independently verified, but that does not
corroborate the historical solver hit numerators.

## Counterexamples

Even if $m=2$ both atoms positive, two iid draws may coincide, so
$\#\mathrm{distinct}<\min(k,|\operatorname{supp}B|)$ with positive probability.
With just one missed optimal tour, its edges may all be seen in other tours;
missed-tour count and missed-edge count are separate observables.

## Status

Open, Round 3 on 2026-12-02: grid solver measurement has no located tracked
support. The old collinear comparison does not bear on 2-D grids.

## Dependencies

[D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md);
[E-MC-005](E-MC-005-avsb-exact-vs-lkh.md);
[E-MC-008](E-MC-008-round3-overlap-recheck.md).

## Implications

For F2, mark an unseen edge as *unobserved*, not *impossible*. A possible
support ceiling is a mathematical conditional, not a measured plateau here.

## Open Questions

Find a traceable historical grid result or prospectively validate on a genuinely
2-D product ensemble (e.g. [T-AUX-001](../theorems/T-AUX-001-grid-chain-product-ensemble.md))
with fixed dev/validation split and exact bound supplied only to the analyst.

## Correction history

- **Prior correction, 2026-12-02.** “96 % of the (A)-support is never sampled”
  was a mislabeled collinear 20-seed measurement; keep it void as 2-D evidence.
  See [L-MC-003](../lemmas/L-MC-003-exact-collinear-ensemble.md) and
  [E-MC-008](E-MC-008-round3-overlap-recheck.md).
- **Round 3.** “8/8 = 100 %”, “5/6 = 83 %” and “the plateau is visible” lacked
  supporting grid-LKH rows in either tracked artifact. Keep the historical
  claims unverified, not contradicted solely by missing evidence. Retract
  “(D) has exactly min(k, |support of B|) atoms”; use the expected coverage
  formula in [D-MC-002](../definitions/D-MC-002-band-boltzmann-and-observed-laws.md).

## Review Notes

Pending V or independently archived original seed data.
