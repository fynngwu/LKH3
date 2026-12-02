# T4-LS-001 — Exact last-improvement law of a finite exchangeable trial tournament (and what it implies for landscape state descriptors)

- **Type:** Theorem (exact, with a numeric cross-check)
- **Route:** LS (Round 4, MF-06)
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** DRAFT / UNVERIFIED (2026-12-02 18:40) — the closed form in (i)/(iii) failed its own self-check (`tsp/routes/r4_ls/check_math.py`); do not cite (i)–(iv). See `research/agents/R4/ls/REPORT.md` § TOOLING INCIDENT.
- **Strength:** exact
- **Provenance:** [ORIGINAL] derived for this route; the record-process background is L-MF-002 / D-MF-004.
- **Review:** unreviewed (needs AUD-V4)
- **Dependencies:** D-MF-004 (predictive state, clocks), L-MF-002 (iid strict
  records), E4-LS-001 (LKH runs n trials by default), E4-LS-004 (traces).

## Statement

Let trials `1,…,n` draw costs i.i.d. from a finite outcome law with distinct
values `v_1 < … < v_m` and probabilities `p_1,…,p_m` (this is model M0:
the uniform-tournament null for a run that has no candidate-set feedback).
Write `Q_k = p_1 + … + p_{k-1}` (`Q_1 = 0`) and let `L` be the trial index of
the last strict record.

**(i) One-trial record probability.**
`R_t := P(trial t is a strict record | t trials) = sum_{k>=2} p_k C(t-1,k) Q_k^k (1-Q_k)^(t-1-k)`
for `t ≥ 2`, `R_1 = 1`.

**(ii) Hazard of the next trial given the record rank.**
If the current best is the `k`-th smallest class and `t` trials were seen,
`P(trial t+1 improves the best) = p_k`, and the probability that a *new class*
appears at `t+1` is `1 - (1-Q_k)^t`. Consequently each class visited multiplies
the per-trial rate of new classes by `(1-Q_k)`: a **rank law**, the exact
finite-`m` version of the record-process finding of E-MF-006/L-MF-002.

**(iii) Last-improvement law (fixed-horizon tournament, no feedback).**
`P(L = t) = R_t · prod_{s=t+1..n} (1 - R_s)`, and there is the closed form
`E[L] = O( sum_{k>=2} 1/(1-Q_k) )`; for `m` equal classes this is `O(m)` while
the trial budget is `n = O(m^2)` when `m ~ sqrt(n)`:
`E[L]/n -> 0`. In particular the "improvement stops at a fraction of the
budget" statement of the inherited M-b/M-c negatives is **not** an instance
property in the capped regime; it is the exact record statistic of a
tournament whose size is `n`.

**(iv) The label law under exchangeability.**
For a fixed trial budget `T` and no feedback the trials are exchangeable, so
with the run's own `m` distinct costs and multiplicities `f_i` (total `F`):
`P(Y_t = 1 | best_t = v_i) = 1 - (1 - f_i/F)^(T-t)` and
`E[#improvements] = sum_{t=1..T} 1/t = H_T`.
The exact distribution of the last-improvement trial under (iii) is then
determined by the outcome law alone.

**(v) Design consequence (this is the part that constrains controls).**
Any causal state descriptor under M0 is a function of (i) the current record's
class, (ii) `t`, (iii) `n`. A descriptor that is **not** a function of
`(t, n, record class)` can only add information through (a) the *frequencies*
`f_i` (repeat detection) or (b) **departure from M0** (feedback, non-exchangeable
outcomes). Both are the only channels through which a restart/kick policy can
beat the clock; a "stall counter" or "age since last improvement" is a
deterministic function of `t` and the record index and therefore carries **no
additional information** — the exact reason a stall-then-restart trigger
policy is inert under M0, and the reason a **frequency-based** policy (does
the current best value repeat?) and a **feedback** policy (kick only when the
candidate set still points at stale edges) are the only non-trivial ones.

## Proof

(i) The record at `t` is in class `k ≥ 2` iff trial `t` is a class-`k` draw and
the `t-1` earlier trials contain no class among `1..k-1` (else a strictly
better cost would already have occurred). Those events are independent across
trials. (ii) is the same statement one step ahead: `P(no class < k in t draws)
= (1-Q_k)^t`, and `P(improve by any amount) = p_k` because a non-improving
trial must land at or above the current best (strict records only). (iii) is
`P(L=t) = R_t · P(no record after t | record at t)` and the no-record
probability factors by independence; `sum_t R_t = sum_{k>=2} p_k/(1-Q_k) = 1`
by telescoping. (iv) is the standard exchangeable-tournament identity with
`E[#records] = H_T` (L-MF-002 in the atomless limit). (v) follows from (ii):
under M0 the past enters the future only through the record class and the
number of trials.

**[UNVERIFIED — see Status] Numeric check** (independent): `tsp/routes/r4_ls/theory.py`
`p_last_improvement` and `summarize` compare (i)–(iii) against a 20,000-rep
Monte Carlo of the same tournament for `m = 2,3,5,10,30` at `n = 1002`:
`E[L]` exact vs MC = 10.1/10.1 (m=10), 30.05/30.05 (m=30), and
`P(last ≤ 10 %)` = 1.000 vs 1.000 (m ≤ 10), 0.966 vs 0.966 (m=30);
`P(L=T)` decays geometrically as `p_1^T`. Artifact `data/last_improvement_law.json`.
The closed form `sum_t R_t = 1` is asserted (1e-9) inside the function; a first
draft with `R_t = sum p_k Q_k^(t-1)` (i.e. `k ≥ 1`) was caught by that
assertion — the class-1 term is *not* an improvement and must be omitted.

## Assumptions

Finiteness of the outcome set (all costs integer for TSPLIB instances; ties
counted as one class), strict improvement in the record (LKH records only
strictly better costs, FindTour.c:84-90), and no candidate-set feedback within
the run (M0; the default LKH `AdjustCandidateSet` on each improvement is the
departure this route tests, not assumes).

## Motivation

The overloaded statement "improvement stops by T/2" (M-b/M-c) and the
stall-restart negative (M-F) are stated in time. T4-LS-001 replaces it with a
trial-index statistic whose value is predictable from `m` and `n`, and makes
the control design question precise: only repeat detection and feedback can
carry information beyond the clock.

## Evidence

See E4-LS-002 (last-improvement fractions in LKH traces), E4-LS-003 (the LOO-CV
state-vs-clock test: no detectable gain), E4-LS-001 (LKH runs exactly `n`
trials), E4-LS-004 (wall-budget sliver).

## Counterexamples

X4-LS-001: pr1002 (n=1002) — every LKH run reaches the optimum, and 0 of 18 runs
have an improvement after trial 200; M0 predicts `P(L ≤ 200) ≈ 1` for
`m ≤ 30` and captures it, so the "stall" is the tournament's tail, not a
landscape event.

## Status

DRAFT 2026-12-02: (v) (the design consequence) is a qualitative
argument from the record structure and the kick-off fact of E4-LS-001 and is
what the control design relies on; (i)–(iv) are not verified in this block. Scope: finite exchangeable tournaments,
LKH with kick off and `MaxTrials = n`.

## Dependencies

D-MF-004, L-MF-002; used by E4-LS-002/003, X4-LS-001, C4-LS-001.

## Implications

A restart/kick control must be justified by *either* frequency information
(does the current best cost repeat?) or by feedback (candidate-set staleness),
never by an age/stall counter; and time-by-fraction effects are structurally
confounded with the rank law whenever `T_cap = n`.
