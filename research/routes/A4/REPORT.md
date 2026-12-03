# A4 REPORT — Forced-edge / ban certificates from a Held–Karp 1-tree bound, and why they are vacuous on mature incumbents

**Route:** A4 (Round 5, ACC programme). **Date:** 2026-12-03.
**Records:** [L5-A4-001](../theorems/L5-A4-001-forced-edge-and-ban-certificates.md),
[E5-A4-001](../empirical-findings/E5-A4-001-coverage-and-vacuity-of-the-1tree-lock-ban-certificate.md),
[X5-A4-001](../counterexamples/X5-A4-001-vacuous-lock-certificate-at-mature-incumbent.md),
[ALG5-A4-001](../algorithms/ALG5-A4-001-block-refinement-marking-rule.md).
**Code:** `tsp/routes/r5_a4/certify.py` (bound, certificates, exact check, selftest),
`tsp/routes/r5_a4/experiment.py` (coverage, correlations, Dörfler study).

## 0. Headline

1. **The certificate is proved and sound.** With `L(∅) ≤ OPT ≤ c(T)` and `μ = c(T) − L(∅)`,
   a **full-graph** lower bound proves: `L(E(T)\{e}) ≥ c(T)` ⇒ every tour with cost
   `< c(T)` contains `e`; `L(E(T) ∪ {e}) ≥ c(T)` ⇒ every tour with cost `< c(T)` omits `e`.
   Every certificate in the grid passed the exhaustive soundness test (0 violations).
2. **It is vacuous where it matters.** LKH-3 reaches the exact optimum on 10/10
   instances at n = 6..10 (5 seeds each), so `μ = 0` and the certificate says exactly
   "e is/isn't in the incumbent's minimum 1-tree". The pilot grid reports
   `sure_lock` 66/80 = 82.5 %, `sure_ban` 79/80 = 98.75 %, and **100 % of certified
   edges have true `R(e) = 0`** — but that is *because* `c(T) = OPT`, so no
   improving tour exists at all. Reported honestly as a null result, not skipped.
3. **The tie discipline is exactly what saves the theorem.** Measured witness
   (n = 4, `c01 = c23 = 2`, others 3, two optimal tours): the non-strict lock
   `L_without ≥ c(T)` holds for `(0,3)` and `(1,2)`, which only one optimal tour
   contains; the strict `+1` margin refuses them — but also refuses `(0,1)`, which is
   in *all* optima. The certificate can never distinguish "all optima" from "some".
4. **The set/path extension cannot certify a lock, only a dead end.** `L(E(T)\A) ≥ c(T)`
   proves *every* tour extending `A` costs ≥ `c(T)`; it does not prove an improving
   tour contains `A`. On a non-optimal n = 6 incumbent (c(T) = 3910, OPT = 2622),
   an improving tour still contained **12 of 12** inspected path segments of size
   1–2 — i.e. the segments one would most like to exclude are exactly where
   improvements live. The measured hypothesis `L(E(T)\A) ≥ c(T)` was false for all
   of them, so the certificate has no segment to kill; the structural obstruction
   (dead-end != lock) is in L5-A4-001 §(7) and NOTES §3.
5. **The best any price vector can do is `OPT + R(e)`** (Pagh's degree-2 identity;
   verified to 3.2e-12 in the selftest). At `T = OPT` that ceiling is `OPT` for every
   `R(e) = 0` edge, so `sep_lock = sep_ban = 0/80`: **no re-pricing can ever help**.
   This is the precise form of Round-4's "tight dual on mature tours".
6. **Marking rule, measured:** on a mature incumbent the Dörfler question is
   degenerate (zero error field, every rule identical). On a non-optimal control
   (half-median tour) the Dörfler set at *fixed or smaller* budget reaches a
   strictly lower residual: n = 8, one block → excess 751 vs `top`'s four blocks →
   2015; n = 10, two blocks → 1465 vs five blocks → 2536. Two instances — reported as
   a measured ordering, not a solver improvement.

## 1. What was asked, what was delivered

| BRIEF item | delivered |
|---|---|
| (1) precise forced-edge + ban certificate, quantifier, rounding, full-graph reason | L5-A4-001 §Statement, §Derivation (1)(2), §Rounding (6), §(5) |
| (2) set / path-segment extension, exclusion direction non-monotone | L5-A4-001 §(7); E5-A4-001 set/path paragraph; NOTES §3 |
| (3) coverage n = 6..10 with soundness check vs true `R(e)` | E5-A4-001 §Results; `experiment --run` |
| (4) rank correlation of indicators vs true loss | E5-A4-001: **`nan`** on the mature grid (target constant); protocol for a non-constant pool in HANDOFF |
| (5) Dörfler-style marking, measured | ALG5-A4-001 §Evidence (mature = degenerate; non-optimal = real ordering) |
| (X5) vacuous-certificate witness | X5-A4-001 (tie witness + measured vacuity + mechanism) |

## 2. The bound, precisely (what is implemented)

`certify.py` computes, for every edge `e` of the incumbent:

* `L0 = min_{v} [min w-cost v-rooted 1-tree] − 2Σπ`, `w = c + π_i + π_j`;
* `L_without(e) = min_{v} [min w-cost v-rooted 1-tree of K_n − e] − 2Σπ`;
* `L_with(e)  = w(e) + min_{v} [min w-cost v-rooted 1-tree of K_n − e with e forced as a root slot]`
  — equivalently the min 1-tree containing `e`.

Prices: deterministic subgradient ascent (1500 iters, no early stop on any tour
cost, geometric steps, λ-halving). **Rounding:** `π` is float64; every decision
uses a strict integer margin (`L + 1 ≤ c(T)`) and is then re-proved in exact
`fractions.Fraction` arithmetic from scratch (`selfcheck_edge`: exact Kruskal
interior trees, exact `2Σπ` offset). The exact check and the float path agree on
every edge of every instance tested (n = 6..8 × ascent and random prices, 0
mismatches). **Full graph:** the ambient graph is never restricted; only `L0` prices
depend on the incumbent (through the step scale), never on the edge set.

## 3. Selftest (ran it)

`.venv/bin/python -m tsp.routes.r5_a4.certify --selftest` → **PASS (0 failures)**,
8 checks, including:
enumeration `R(F)` vs `coarsen.compression_error`; Prim 1-tree vs brute-force
Prüfer enumeration; 1-tree-avoiding-`e` vs brute-force over avoiding trees;
exact-rational vs float on all 15 edges; separation value ≤ min tour through `e`;
**Pagh identity to 3.2e-12**; certificate soundness over n = 6..8 × 3 seeds
(19 locks, 12 bans); root ascent never exceeds `OPT` at n = 6..9.

The selftest is checked against *independent* quantities (tour enumeration from
`coarsen`, Prüfer enumeration, exact rationals), never against itself. It caught
three real bugs during development (root-slot mis-assignment, a wrong exact
offset, a stall-counter reset); see NOTES §5 — an alarm worth carrying forward.

## 4. Honest status of the coverage experiment

* The grid (`--run`, n = 6..10, 2 seeds) **ran to completion**: 10 instances, 80
  incumbent edges, 0 soundness violations, all incumbents optimal.
* **Coverage is vacuous** (§0.2). The only decision-relevant regime is `c(T) > OPT`,
  which the LKH incumbents did not provide at these sizes. A non-optimal control
  (`--dorfler`, `--space`) exercises the machinery but is not a systematic coverage
  measurement; HANDOFF gives the exact protocol to close this gap.
* The correlation table is reported as `nan` with a stated reason, not with
  invented numbers.
* No claim of solver improvement is made anywhere.

## 5. Negative list additions

* "Forced-edge/ban certificates localise the error on a mature tour" — **false**
  (vacuous, X5-A4-001).
* "Dörfler marking can be evaluated on mature incumbents" — **false** (degenerate
  error field, ALG5-A4-001).
* "Excluding a path segment is monotone / gives a lock" — **false in the lock
  direction** (L5-A4-001 §(7)).

## 6. Reproduce everything

```
cd /home/wufy/projects/LKH3
.venv/bin/python -m tsp.routes.r5_a4.certify --selftest          # PASS, 8 checks
.venv/bin/python -m tsp.routes.r5_a4.experiment --run --seeds 2  # coverage grid
.venv/bin/python -m tsp.routes.r5_a4.experiment --tie            # X5-A4-001 witness
.venv/bin/python -m tsp.routes.r5_a4.experiment --dorfler        # ALG5-A4-001 study
```
