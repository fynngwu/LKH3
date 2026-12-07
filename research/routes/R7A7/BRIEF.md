# R7A7 — Nogoods, propagation, sound pruning and reuse

Read `research/ROUND7_CHARTER.md` (§1, §6). Foundation:
`tsp/routes/r7_common/tourlib.py`. Path: `tsp/routes/r7_a7/`.

## Inherited
`K6-B8-002`/`K6-B8-003`: a conflict is an edge set that no tour below θ contains;
the strongest cheap **sound** nogood is the template clause (3 endpoint pairings,
checked exactly), and it fired 0/2 160 times at a mature incumbent at small n.
`X-ME-001`: α > 0 is not an exclusion certificate; only forcing gain Δ is.

## Question
Can clauses learned from *failed* recombinations/arrangements be reused to prune
candidate edges soundly at a useful rate, at n = 100…1000, **without**
excluding an edge of any tour under the current upper bound?

## Deliverable (code)
`tsp/routes/r7_a7/nogood.py` with `--selftest`:

```python
template_clauses(inst, tour, theta) -> list[tuple]  # sound clauses at threshold theta
learn(inst, tours, theta) -> dict                   # clause pool + firing statistics
propagate(inst, clauses, ub) -> dict                # edges deleted, soundness certificate
```
Selftest, and this is the whole point: on n ≤ 12 with **exhaustive** enumeration
of all tours below a threshold, every deleted edge must lie in **no** tour below
the bound (0 unsound deletions). Then a *positive* control: a deliberately
unsound clause family must be caught by the same test.

## First experiment (≤ 25 CPU-min)
eil101, u1k, c1k + 20 random n = 10…12 instances (exhaustive ground truth).
Report: clauses learned per 1 000 failed arrangements, edges pruned, soundness
violations (must be 0), time per decision, and the fraction of the *optimum's*
edges that survive. If the pruning rate is 0 at maturity (as Round 6 found at
small n), say so and give the maturity curve (θ = 1.0, 1.01, 1.05 × incumbent).

## Records
`E7-A7-001` (soundness + pruning rate by maturity) or `X7-A7-001` if it is
vacuous at scale, with the θ curve as evidence.

## Kill criterion
Any unsound deletion on the exhaustive set stops the route: write the witness
instance into the record and `HANDOFF.md`.
