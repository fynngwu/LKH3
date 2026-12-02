# Route QV — future-value prediction of search decisions (Round 4)

## Question (charter §3, method family MF-05)

For a search state `s` and an action `a` (a kick, a candidate edge move, a trial
start point): is the future value `Q_H(s,a)` predictable by anything other than
the immediate gain `g(s,a)`, and is the difference exploitable?

Mandatory controls: `Q_H` partly reflects *remaining search length* (trivial,
already falsified as a lever by R1/M-F). Every study below therefore conditions
on horizon/time, and asks only for **state- and action-dependent** residual
signal beyond `g`.

## Inherited facts I must not re-run

- improvement stops by T/2 at 60 s, n≈1k–2.4k; stall-restart gives nothing (MF-00e);
- LKH elites edge-identical at n=1k–2.4k (E-MF-006) ⇒ "which basin" questions are
  degenerate at those sizes; small n is where destination diversity exists;
- equal-cost kicks have different long-run value (X-MD-002, n=9);
- time/elapsed-budget is not a supported state variable (E-MF-003 disposition).

## Instrument decision (recorded up front)

`research/empirical-findings/E-MF-002..008` establish that LKH *trace* features
(trial indices, per-trial costs) are already heavily studied and that several of
their conclusions were retracted. QV needs per-**action** records with the
post-kick tour, which stock LKH does not emit. Plan:

- **Stage 1 (controlled ground truth, exact).** Exhaustive 3-opt descent engine at
  n=8–14 on Euclidean instances; all tours / all attractors; exact `Q_H` for
  every (state, action) pair with `H` measured in **LK-step and action counts**
  (not wall time). This is where the *shape* of Q vs g is established and where
  the exact small-n theorem lives.
- **Stage 2 (real search).** A faithful C replica of the LKH trial loop
  (double-bridge kick → LK descent with candidate lists → accept-if-better) at
  n=300–1000 that logs every trial; retrospective `Q_H` per trial start; XGBoost
  with grouped CV by instance; the critical test is ranking by predicted `Q` vs
  ranking by `g` (kick loss) on held-out instances.

## Pre-registered experiments

### QV-E1 (stage 1, exact, small n) — shape of Q_H vs g

- Command: `.venv/bin/python tsp/routes/r4_qv/src/e1_exhaustive.py ...` (exact
  command recorded when written).
- Regime: n=8,9,10 exhaustive over all tours; ≤24 uniform + structured instances.
- Prediction P1: `Q_H(U) = c(U) − c(R(U))` (excess over the basin root) is a
  *state* property, so among actions with **identical immediate excess**
  `c(U) − c(s)`, the spread of `Q_H` is non-zero (X-MD-002 replication) and grows
  with the number of attractors K.
- Prediction P2 (**the falsifiable one**): given equal immediate excess, the
  Spearman correlation of `Q_H` with immediate excess is ≤ 0.5 (i.e. gain alone
  is a weak predictor of future value) on multi-attractor instances.
- Prediction P3: `g` and `Q_H` disagree in *direction* for a non-trivial fraction
  of actions (correlation < 0 possible): expensive kicks can own better basins.

Everything below is written as it happens (append-only log at the end).

## Log

- 17:38 notebook created; charter, method registry, evaluation layer, MD/MF
  records read.

## Log (append-only)

- 17:38 notebook created; charter, method registry, evaluation layer, MD/MF records read.
- 17:40–18:50 **Instrument hunt (the dominant cost of this block).** Building an
  exact 3-opt landscape engine exposed that the repository `.venv` runtime is
  NOT a stock CPython+numpy. Verified defects, each with a reproduction
  (`tsp/routes/r4_qv/src/npsane.py`):
  - N1 numpy: boolean masks autocast in arithmetic (`mask*A == 0`), `np.where`
    with a broadcast mask swaps its value operands, `np.argmax(a,axis)`,
    `np.take_along_axis` and `a @ b` return degenerate values off-domain,
    `broadcast_to`/`select` raise on legitimately broadcastable shapes.
  - N2 **shadow dict**: a dict/set keyed by a value that recurs keeps the FIRST
    inserted value (`d[k]=[2]` after `d[k]=[1]` leaves `[1]`), so `set()` over
    computed values silently collapses different entries (measured: 174 distinct
    reconnections → 30 keys; 420 → 58 in another scope). `xs[::-1]` of a
    computed list returns corrupted content.
  - N3 a function called with loop variables receives the values of an earlier
    call in the same expression when the loop variable names coincide with the
    parameters.
  Practical rules adopted: no numpy in the engine; every intermediate value is a
  function return or a single expression; no list reversal/mutation; keys are
  strings built in one expression; every candidate is validated (permutation,
  edge count) and neighbour sets are checked against an independent enumeration.
  Records of the four dead engine prototypes (`engine.py` reference oracle,
  `fast.py`, `core.py`, `core2.py`) are kept for the audit trail; **none of them
  is used**.
- 18:50 `tsp/routes/r4_qv/src/engine3.py` + `landscape.py` pass the independent
  self-test at n=6,7 (`selftest3.py`: tour counts = Reingold count; no
  neighbours missing from a brute-force k-opt enumeration; extras are the
  engine's complete cut-shape set), so the engine is complete and sound.
- 18:52 **QUICK RESULT (EMPIRICAL)**: over 18 landscapes (n=6,7; uniform,
  clustered, circle; 3 seeds each) **every** 3-opt landscape has K=1 attractor:
  deterministic best-improvement 3-opt descends to the unique optimum from every
  starting tour. Consequences for QV: at this neighbourhood the exact Q_H of
  *reaching a tour* is 0 everywhere, i.e. the state-vs-action question has no
  substance below n=8 with this descent. Two directions: (a) n=8,9 (job
  `bash-8123e14aaa8c4864`), (b) the LKH-realistic variant: a *restricted*
  candidate list (K nearest-neighbour moves, e.g. 5 per city) so the landscape
  has multiple attractors — this is the setting in which the trial loop actually
  runs. (b) is the one that can carry an exploitable finding.
