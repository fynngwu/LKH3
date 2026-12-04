# <H6-ROUTE-NNN> — <Hypothesis in one sentence>

- **Type:** transfer hypothesis
- **Route:** <B1…B12>
- **Owner:** <agent name>
- **Date:** <YYYY-MM-DD>
- **Status:** proposed | testing | supported | refuted | abandoned
- **Derived from:** <K6-IDs>
- **Target module(s):** <module vocabulary, §3 of the charter>
- **Regime:** <instance family, n range, distance type, budget>
- **Priority:** <from the charter formula, with the arithmetic>

## Statement
<One falsifiable sentence. Not "X may help"; "X reduces Y by ≥ Z on family F at
budget B, measured against control C".>

## Mechanism
<Why it should work, in terms of the TSP's own structure — which decisions become
cheaper, which redundancy is removed, which search region is reached. State the
invariant or potential function if there is one.>

## Prediction (pre-registered)
<Metric, direction, magnitude bracket, and the comparison unit (per-instance
paired, seeds). Written before the experiment; do not edit after.>

## Falsification condition
<The observation that kills it. Must be reachable by the minimal experiment.>

## Known blockers from Rounds 1–5
<The records that make this hypothesis doubtful, quoted by ID, and the argument
why this hypothesis is not the same line. If it *is* the same line, mark the
hypothesis `abandoned` with a one-line reason and keep the file.>

## Minimal experiment
| item | value |
|---|---|
| instances | <IDs, dev split only> |
| control | <identical configuration with the mechanism disabled> |
| budget | <wall seconds / trials / node limit> |
| seeds | <n> |
| success threshold | <pre-registered> |
| cost estimate | <CPU-minutes, memory> |
| artifact path | `tsp/routes/r6_<route>/…` |

## Expected payoff if true
<What it buys: ppm, trials-per-second, a new regime, or a structural insight that
unblocks another hypothesis.>

## Kill criteria
<Three observations that would make us stop spending on this.>

## Dependencies and links
<Other H6 records it competes with or composes with; S1 features it needs; S2
matrix rows it populates.>
