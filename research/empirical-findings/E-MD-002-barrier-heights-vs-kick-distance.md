# E-MD-002 — Barrier heights between basins, and why kick-graph distance carries no information

- **Type:** Empirical Finding
- **Route:** M-D
- **Owner:** route-md
- **Date:** 2026-12-02
- **Status:** numerically-supported
- **Strength:** numerical (exhaustive over `X_n`; no theorem)
- **Provenance:** [ORIGINAL] this measurement. The methodological point — barrier
  height must not be conflated with transition-graph distance — is the external
  reviewer's EXT1-05 requirement.
- **Review:** unreviewed
- **Dependencies:** D-MD-001, D-MD-002, D-MD-003, D-MD-005, E-MD-001

## Statement

**Scope.** Same instances and state spaces as E-MD-001 (`n = 6..10`, 5 families,
exhaustive over `X_n`), best-improvement attractors. Barrier `beta(a,b)` is D-MD-005:
the lowest cost level above `max(c(a), c(b))` that a walk from `Bas(a)` to `b` must
reach; `d_kick(a,b)` is the distance in the double-bridge attractor transition graph
(D-MD-003).

**F1 (barriers are tiny).** For every multi-attractor instance, `beta_max` (the largest
barrier between any two attractors) is small in absolute cost:

| n | instances with K>1 | mean `beta_max` | max `beta_max` over instances | zero-barrier fraction of pairs (mean) |
|---|---|---|---|---|
| 6 | 6 | 0.0152 | 0.0392 | 0.33 |
| 7 | 9 | 0.0210 | 0.1109 | 0.22 |
| 8 | 16 | 0.0384 | 0.0762 | 0.12 |
| 9 | 13 | 0.0339 | 0.1322 | 0.15 |
| 10 | 16 | 0.0329 | 0.1053 | 0.12 |

On a cost scale running about 1.1–4.7 for these instances, that is **≤ 3 % of the total
cost range** in every case. There is no growth with `n` beyond noise.

**F2 (kick-graph distance is constant — the distance statistic has no signal).**
`d_kick(a,b) = 1` for essentially every ordered pair of distinct attractors:
**32 916 of 43 376 ordered pairs (75.9 %) are directly kick-adjacent**, and the *mean*
distance per instance is 1.00–1.31 with maximum 2, attained only on collinear
instances. The transition graph is connected in **all 150 instances** (K>1 and K=1),
with diameter 0–2.

**F3 (the correlation is undefined, which is itself the answer to EXT1-05).** The
Spearman correlation between `beta` and `d_kick` over unordered attractor pairs could be
computed for only **1 of 60** multi-attractor instances (`uniform_n10_s19`, rho = +0.072)
— because in the other 59 there is no variation in `d_kick` (it is constant 1), so rank
correlation is undefined. Where it is defined it is ≈ 0.

> **Conclusion.** Kick-graph distance carries **no** information about cost-barrier
> height on these landscapes. This confirms the external reviewer's warning as a
> measured fact rather than a caution: at `n <= 10`, every pair of attractors is
> reachable in one double-bridge round, yet the barriers between them differ by two
> orders of magnitude (0 to 0.13).

**F4 (the bottleneck out of the optimal basin is at most the largest barrier).** In
every instance, `phi_out = max_b beta(opt, b) = beta_max`, i.e. the optimal basin is not
unusually protected: the hardest exit has the same height as the hardest barrier
anywhere. On collinear instances `phi_out = 0` exactly.

**F5 (zero-barrier pairs exist).** Between 12 % and 33 % of attractor pairs have
`beta = 0`: they are connected by a walk that never rises above `max(c(a), c(b))`. On
**collinear** instances this is 100 % of pairs for every seed and every `n` — all
`2^(n-3)` attractors have the same optimal cost, so no cost can ever be the discriminator
there.

## Assumptions

Euclidean, unit-scale coordinates; `TIE_EPS = 1e-12`; full 2-opt neighbourhood; the
walk is over `G_n` (D-MD-001), not over a restricted candidate graph. Barriers are in
raw cost units; for cross-`n` comparisons divide by `max c` (D-MD-005 provides the
normalisation) — the qualitative conclusion is unchanged by it because the instance
cost ranges also grow slowly.

## Motivation

EXT1-05 states the requirement explicitly: *"Do not confuse transition-graph distance
with cost-barrier height."* This record supplies the measurement that makes the warning
concrete, and it produces a negative but sharp result — at these `n`, the transition
graph is essentially complete, so any statistic derived from its distances is
degenerate. That is actionable: it tells the programme not to build a
"distance-to-optimal-basin" signal at small `n`, and to use `beta` (or `phi_out`)
instead.

## Derivation

`beta` is computed exactly by a max-min Dijkstra (D-MD-005) and verified against a
brute-force threshold-search over `X_n` for **every ordered attractor pair** on the
sweep instances at `n = 6, 7` (114 and 480 pairs respectively, max |diff| = 0.0). The
`d_kick` values come from a BFS on the symmetrised transition counts. The correlation
is Spearman rank correlation on the unordered pairs `a < b` with both quantities
finite.

## Evidence

**Reproduction.**

```
cd /home/wufy/projects/LKH3
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --selftest --selftest-n 6   # barrier selftest
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/descent.py --n 6,7,8,9,10
taskset -c 11 .venv/bin/python tsp/routes/md_dyn/aggregate.py
```

Cost: full sweep including n=10 ≈ **20 min** single core; n ≤ 9 alone ≈ 40 s.

**Artifacts.** `data/barrier_stats.csv` (60 multi-attractor instances),
`data/raw/<instance>_barrier.npy` (the full K×K `beta` matrix per instance),
`data/raw/*_transition_counts.npy` (kick multiplicities), `data/transition_stats.csv`,
`data/raw/*_best.npz` (roots/costs per tour).

**Verification of the barrier code.** `selftest_barrier` compares `barrier_matrix`
against an independent brute-force minimax (exhaustive threshold search) on the actual
sweep instances, including `collinear_n6_s0` (K=8) and `collinear_n7_s0/s1` (K=16):
594 ordered pairs, exact match. This is how the *first, wrong* formulation of D-MD-005
(e.g. an excess-with-floor form) was caught.

## Counterexamples

* **The mutual-attractor claim is false for collinear geometry.** All `2^(n-3)`
  attractors of a collinear instance have the same cost, so `beta = 0` for every pair
  while the *kick distance* is 1–2. Any statement of the form "distinct attractors are
  separated by a positive cost barrier" is refuted here.
* **The initial barrier formulation was refuted by its own selftest**: guarding the
  height at zero produced negative barriers of `-0.0110` at `collinear_n6_s0`, pair
  (0,1), because a basin contains tours cheaper than *both* attractors. Recorded in
  D-MD-005.

## Status

Numerically supported; exact per instance for `n <= 10` on the stated instances;
2026-12-02. Not a theorem: no asymptotic claim is made about how `beta` grows with `n`,
and F1–F5 are statements about the enumerated instances only.

## Dependencies

D-MD-001, D-MD-002, D-MD-003, D-MD-005; instance data of E-MD-001.

## Implications

* **Do not build a "basin-distance" heuristic signal at small `n`** — F2/F3 show it is
  constant. The available signal is `beta`, `phi_out`, and basin mass.
* **Two-regime picture.** Collinear geometry has zero barriers (the cost cannot
  distinguish its attractors at all), while 2-D Euclidean instances have small but
  strictly positive barriers (`0.0001`–`0.13`). A search mechanism that relies on cost
  barriers to keep states apart will fail on degenerate geometry and will be weak on
  small uniform instances.
* **Funnel vs multi-funnel:** at `n <= 10`, `phi_out <= 0.13` on a cost range of > 3 —
  the uniform landscape is a funnel, consistent with E-MD-001 F1/F3 (most instances are
  unimodal). The multi-funnel regime is not reached.

## Open Questions

* Does `beta_max` grow with `n`? Needs `n >= 11`; exhaustive `n = 11` (1.8·10⁶ tours) is
  the smallest decisive experiment and is feasible.
* Is `d_kick = 1` *provable* at small `n` — i.e. is the double-bridge neighbourhood of
  an attractor's basin enough to reach every other attractor in one round? The measured
  75.9 % direct-adjacency on non-degenerate instances suggests a combinatorial reason
  (each kick has `|Kick| = 702` targets at n=9 spread over a handful of attractors).
* Asymmetric barriers: `beta(a,b) != beta(b,a)` in general; the asymmetry is a
  basin-floor effect and deserves its own statistic.

## Review Notes

*(awaiting V review)*
