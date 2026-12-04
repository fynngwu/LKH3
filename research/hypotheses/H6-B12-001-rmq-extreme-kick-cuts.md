# H6-B12-001 — RMQ-extreme kick cuts raise the post-kick damage recovered by block LNS from 3.4 % to ≥ 5 %

- **Type:** transfer hypothesis
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B12-008 (RMQ + 3-coordinate kick description), K6-B12-012 (streaming edge spectrum, same signal)
- **Target module(s):** PERTURB, BUDGET
- **Regime:** EUC_2D, n = 4.5k–5k, 60 s LKH tours, kicked (not from scratch); distance type integer/rounded
- **Priority:** charter formula `gain+match+maturity+cheap+novelty−overhead−difficulty`:
  gain=3, match=4, scope is not in the formula, maturity=2, cheap=4, novelty=4,
  overhead=1, difficulty=2 ⇒ `3+4+2+4+4−1−2 =` **14**

## Statement

On the two u5k kick-control tours of `research/notes/r2-block-lns.md`, choosing the four
double-bridge cut positions by range-minimum-query extremes (longest incident tour edge,
then largest candidate-rank gap) instead of at random raises the fraction of kicked-in
damage recovered by one m=14 `blocklns` pass from 3.41 % (kick 0) / 1.75 % (kick 1) to
**≥ 5 % mean over 20 kicks**, with no more than 10 % fewer recovered *absolute* length
(gain in tour length) than the control.

## Mechanism

A random double bridge picks four cuts uniformly, so the damage it injects is
**uncontrolled**: most cut edges were already near-minimal, so the produced tour is far
above the optimum basin and the LNS can only recover ~3 % of it. An RMQ over the tour's
edge-cost array (or equivalently a streaming heavy-hitter over the same array,
K6-B12-012) returns in O(1) the positions of the tour's *worst* edges. Cutting where the
instability already is yields a kick whose damage is *localised to the improvable
region* — the same observation that r2's control made post hoc ("improved windows' max
edge is 12–18× the non-improved mean") but applied *before* the kick. The invariant:
recovery fraction is a property of the damage distribution, and RMQ shifts that
distribution toward the improvable windows.

## Prediction (pre-registered)

Metric: (a) fraction of kick damage recovered by blocklns m=14, uniform cuts, passes to
dry; (b) absolute gain in tour length. Direction: (a) up, (b) not down by > 10 %.
Magnitude: (a) 3.4 % → ≥ 5 %; (b) ±10 %. Unit: per-kick, 20 kicks per policy, paired on
the same base tours (kick index `i` matched by RNG stream seed). Written before the
experiment; do not edit after.

## Falsification condition

Mean recovery fraction of the RMQ policy ≤ the random policy's 3.41 % (kick 0; 1.75 % on
kick 1) on the 20 paired kicks, or absolute gain falls by more than 10 %.

## Known blockers from Rounds 1–5

- `E5-A5-001` / `research/notes/r2-block-lns.md`: on *mature* tours, 9 571 exact windows
  found 0 improvable ⇒ an RMQ on a mature tour **finds nothing** (all edges near-equal in
  the worst case). This hypothesis therefore *only* applies after a kick, and its own
  precondition is that the kick leaves improvable damage.
- `E5-A7-002` (cost-preserving exits worse than kicks): keeps us from proposing a "better
  exit" instead; this is a kick *site* policy, not an exit policy.
- `H6-B6-002` (bottleneck-radius rip-up kick beats a double bridge): the same target
  channel — PERTURB quality. Difference: B6 proposes a *radius* rule; this proposes a
  *tour-position RMQ* rule, computable with no geometry. The two can be compared head-to-
  head; if B6 wins, adopt it and archive this.

## Minimal experiment

| item | value |
|---|---|
| instances | u5k 60 s tour (seed 1, verified 5,079,551) and one c5k 60 s tour if cheaply available |
| control | random double bridge, 20 kicks, same base tour, same kick-length distribution |
| budget | 0 LKH seconds — uses `blocklns` only (m=14, passes to dry) |
| seeds | 20 kick indices per policy, RNG stream fixed |
| success threshold | recovery ≥ 5 % mean AND absolute gain ≥ 0.9 × control |
| cost estimate | ≤ 10 CPU-min, memory < 100 MB (blocklns DP 24 MB at m=18, less at 14) |
| artifact path | `tsp/routes/r6_b12/` |

## Expected payoff if true

A better perturbation for every kick-driven pipeline (B6's kick line, r2's instrument);
if recovery rises 3.4 % → 5 %, the same number of kicks recovers ~50 % more length —
potentially hundreds of ppm on short-budget large-n runs where kicks do the work.

## Kill criteria

1. No positive gap on the two kick controls.
2. Grid instance `g1k` reverses the sign (RMQ ties ⇒ degenerate selection).
3. RMQ build cost > 1 % of trial time when integrated.

## Dependencies and links

- Competes with H6-B6-002 (kick mechanism choice) and H6-B6-003 (kick targeting by history).
- Feeds the PERTURB and MEMORY rows of the S2 matrix.
- Needs no S1 feature beyond n and tour.
