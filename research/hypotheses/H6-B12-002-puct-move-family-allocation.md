# H6-B12-002 — A UCB/PUCT allocator over move families at fixed per-family caps gains ≥ 50 ppm at 10 s versus LKH's fixed schedule at equal caps

- **Type:** transfer hypothesis
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B12-003 (PUCT over move families), K6-B12-011 (MTS master, fallback)
- **Target module(s):** BUDGET, GLOBAL
- **Regime:** dev split, n = 1k–4.5k, EUC/mixed, budget 10 s wall, default parameters otherwise
- **Priority:** `gain3+match4+maturity3+cheap4+novelty4 − overhead1 − difficulty3 =` **14**

## Statement

With LKH's move families (2-opt, 3-opt, or-opt, kicks) each given the same per-trial
node-test cap `M_f` in both arms, allocating trials across families by a UCB1 rule on
"gain per node test" gives a mean tour cost at 10 s wall that is **≥ 50 ppm lower than
round-robin allocation over the same capped families, on ≥ 6 of 10 dev instances,
5 seeds**.

## Mechanism

LKH's schedule is a fixed 5-opt pipeline with don't-look bits: the allocation between
2-opt, 3-opt, or-opt and kicks per trial is constant, and the number of *trials* is the
only adaptive quantity. Families differ in productivity per node test (or-opt finds
cheap re-orderings cheaply; 3-opt is expensive and needs geometry; kicks are only useful
on a converged tour). Postponing the choice to the measured gain per test converts a
fixed schedule into a sequential decision with a log-regret bound against the best fixed
family, which costs nothing on instances where the fixed schedule is already best
(regret → 0) and gains where it is not (grid: or-opt vs 2-opt; clustered: kicks).
The counterpart invariant — a *fixed cap* rather than LKH's "run until the family is
exhausted" — is what makes the control fair; without it, the allocation difference is
confounded with a change of LKH's semantics.

## Prediction (pre-registered)

Metric: ppm gap to the best known tour on the instance (reference instruments used only
for *interpretation* after the run, per `algorithm_eval_protocol.md` §A.3; the arm choice
never reads them), integrated at 10 s wall; secondary metric node tests per trial.
Direction: improvement on grid and clustered instances, ≤ noise on uniform. Magnitude:
+50…+300 ppm mean. Unit: paired per (instance, seed) against the capped round-robin arm.
Written before the experiment; do not edit.

## Falsification condition

Mean improvement < 50 ppm, or improvement positive on < 6/10 dev instances, or a
productivity collapse (node tests per trial drop > 30 % under the capped arms).

## Known blockers from Rounds 1–5

- `research/notes/r1-anytime-scheduling.md` P3 and `E5-A7-002`: cheaper trials and
  cost-preserving exits did **not** convert into tour quality at short budgets. This is
  the main reason to expect a negative. The hypothesis survives only if the allocator
  improves *quality per test*, not merely the number of tests.
- `research/notes/r1-anytime-scheduling.md`: stall-triggered restarts negative — the
  allocator must not degenerate into a restart policy; caps forbid it.
- Lead correction (`research/notes/lead-round6.md`): LKH already reuses the best-tour
  mask per trial; the allocator adds a *between-trial* decision, not an intra-trial one.
- K6-B12-003 §15: the no-signal risk — most trials on mature tours have zero gain, so the
  bandit may see no signal. **First gate** is the zero-reward fraction, measured from the
  capped round-robin arm's own logs before the comparison.

## Minimal experiment

| item | value |
|---|---|
| instances | g1k, c1k, u1k, pr2392, pcb3038, fnl4461 (dev) |
| control | same binary, same per-family caps, round-robin allocation |
| budget | 10 s wall × 2 arms × 6 instances × 5 seeds = 600 s CPU ≈ 10 min serial (preprocessing included per cell) |
| seeds | 5 (LKH SEED) |
| success threshold | ≥ +50 ppm mean and positive on ≥ 6/10 (the full dev split if the 6-instance screen passes) |
| cost estimate | 10 CPU-min wall serial; single process at a time (no parallel LKH — see K6-B12-006) |
| artifact path | `tsp/routes/r6_b12/` |

## Expected payoff if true

A budget mechanism that composes with every other move-family suggestion in Round 6
(B6 kicks, B8 activity) — it decides *which* deserves the trials. That is the
`BUDGET`/`GLOBAL` slot the programme has never filled with a measured rule.

## Kill criteria

1. Zero-reward fraction > 90 % of trials on the screen instances at 10 s.
2. Best fixed family (post hoc) is the same on every dev instance — then a selector,
   not an allocator, is the right object and this hypothesis reduces to S2's matrix.
3. Gains appear only under the caps, not under default LKH — means the effect is the cap,
   not the allocation.

## Dependencies and links

- Competes with K6-B12-011 (deterministic master); run this first, it is cheaper.
- Composes with H6-B6-002/H6-B6-003 (kick targeting) and H6-B8-001 (admission scores) —
  it allocates among them.
- Populates the BUDGET/GLOBAL rows of the S2 matrix.
