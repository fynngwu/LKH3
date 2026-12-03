# E5-A7-003 — Every local optimum of these integer instances sits on one cost level, so "better optimum" is structurally unreachable at n ≤ 9

- **Type:** Empirical Finding
- **Route:** A7 (Round 5)
- **Owner:** a7
- **Date:** 2026-12-03
- **Status:** numerically-supported (exhaustive over all tours, finite suite)
- **Strength:** numerical
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** E5-A7-001, E5-A7-002, D-MD-002 (descent maps)

## Statement

For all 36 instances (`3 families × n ∈ {6,7,8,9} × 3 seeds`; and all 45
instances of the census table at n = 5..9), the set of local optima under
`families = (2-opt, Or-opt(len ≤ 3))` occupies **exactly one cost level**:

    |{c(T) : T is a local optimum}| = 1

Three independent checks agree:

1. `enumerate.all_local_optima(D)` returns every candidate local optimum by
   exhaustive scan of all `(n−1)!/2` tours; the distinct cost values number 1.
2. `enumerate.descent_targets(D)` descends from **every** tour and collects the
   attractors; e.g. `symmetric n=8 seed 0` gives 4 attractors but
   `sorted(targets) == [40150]` — one cost level, four tours.  Likewise
   `clustered n=7` → `[2617]`, `clustered n=8` → `[2735]`, `generic n=8` → `[2527]`.
3. The migration experiment starting from the cheapest local optimum records
   `start_is_opt == True` for **all 129 rows**.

Consequence: at these sizes the outcome partition of a migration experiment is
`{same optimum, different optimum of equal cost}`, and
`P(better) = P(worse) = 0` **by landscape structure**, not by operator design.
Any claim about migration "reaching a strictly better optimum" at n ≤ 9 on such
families is measuring an empty set.

## Assumptions

Rounded-Euclidean integer matrices from `tsp/routes/r5_a7/instances.py`
(coincident-cluster / remoteness-tilted grid / uniform), used exactly.
Local optimality = no improving 2-opt and no improving Or-opt-3 move.  Ties by
canonical edge set.  n ≤ 9, full enumeration.

## Motivation

BRIEF step 3 asks for P(return to same optimum), P(new optimum) and P(better
optimum).  Establishing that the third channel is empty is required before
interpreting any migration table — otherwise a 0.000 in that column reads as a
failed operator rather than a property of the landscape, which is the
"counterintuitive boolean" the charter warns about.

## Derivation

Not a proof.  The observed pattern is consistent with the integer-and-nearly-
degenerate geometry: repeated vertices inside clumps create tied distances at
the cost level, and the tied optima are the *symmetry orbit* of one optimum
(E5-A7-001 clause 1).  The `generic` monotone (unique) optimum is the classical
expected case.

## Evidence

```
PYTHONPATH=. .venv/bin/python -m tsp.routes.r5_a7.census --n 5,6,7,8,9 --seeds 3 --jobs 1
```

`#inst with >1 optimum` column of E5-A7-001: 0 for `generic` and `clustered` on
all 30 instances; 1, 2, 1, 3 for `symmetric` at n = 6,7,8,9.
`mean opt-set size`: 1.00 for `generic`/`clustered` at every n; 1.00, 3.33,
3.00, 2.00, 2.67 for `symmetric` at n = 5..9.

Independent attractor-level check:

```
PYTHONPATH=. .venv/bin/python -c "
from tsp.mathtools import enumerate as E
from tsp.routes.r5_a7 import instances as I
for fam in I.families():
    for n in (7,8):
        t = E.descent_targets(I.make(fam,n,0))
        print(fam, n, sorted(t), sum(len(v) for v in t.values()))"
```
prints one cost per (family, n) and 1 or 4 attractors.

## Counterexamples

The probe for a counterexample was targeted: instance families were *searched*
for multiple local-optimum cost levels at n = 5..9 (uniform, Gaussian clumps,
tight clumps, ring, annulus, rectangle, flat, symmetric-about-both-axes,
duplicate-point clusters and randomly tilted clumps) and none produced two
distinct local-optimum costs at n ≤ 9.  Random integer matrices did produce
multiple levels at n = 7,9,10 in exploratory runs, but those are non-metric and
are outside the BRIEF's declared families; they are the natural probe for a
successor (see HANDOFF).

## Status

Numerically supported for the declared families and n ≤ 9.

## Implications

- The migration experiment (E5-A7-002) can only be read as an *equal-cost*
  rearrangement experiment; its "better/worse" columns are placeholders.
- A useful migration study needs a family **with** multiple distinct local-optimum
  costs.  The cheapest construction that should deliver this is a cluster layout
  with a backbone-free far group, which was measured to give `loc > opt` counts
  (e.g. `loc 2,4,7` local optima with 1..6 optimal) — see HANDOFF.

## Open Questions

Build the far-group family at n = 10..14 and re-run the migration table so that
P(better) and P(worse) are non-trivial; then re-test whether zero-gain exits
can reach a strictly better optimum.

## Review Notes

Awaiting `AUD-V-5-*`.
