# A4 HANDOFF — next block

**State at handoff (2026-12-03):** L5-A4-001 proved; E5-A4-001 / X5-A4-001 /
ALG5-A4-001 written. Selftest `PASS (0 failures)`. Coverage pilot (n = 6..10, 2
seeds) completed and is **vacuous** because every LKH incumbent was exactly optimal.
Read [REPORT](REPORT.md) and [L5-A4-001](../../theorems/L5-A4-001-forced-edge-and-ban-certificates.md) first.

## 1. Do not re-run

* Coverage of the certificate on **mature** LKH incumbents at n ≤ 10 — answered
  (vacuous, X5-A4-001). The 82.5 % / 98.75 % numbers are `μ = 0` artifacts.
* Dörfler marking on **mature** incumbents — degenerate (ALG5-A4-001).
* Re-pricing to escape vacuity — structurally impossible (Pagh: max over π is
  `OPT + R(e)`; at the optimum that is `OPT`).

## 2. Next computation (single, decisive): coverage with a NON-OPTIMAL incumbent

**Question.** With `c(T) > OPT` (so `μ > 0`), does the certificate certify any edge,
and are the certified edges exactly the true-`R = 0` ones — or does it certify only
"every optimum" edges (useless on ties) or nothing at all?

**Protocol (exact, n = 6..10, no new theory needed).**

1. For each `(n, seed)` in n = 6..10 × 5 seeds, `D = enumerate.random_instance(n, seed, "euclid")`.
2. Enumerate all tours once (`coarsen.iter_tours`); compute `OPT`, `R(e)` for every
   edge, and `n_opt(e)`.
3. Choose the incumbent as the **exact-window local optimum** of a 2-opt descent from
   a random start (a realistic *non-optional* incumbent, gap 1–5), i.e.
   `enumerate.descent_targets` or a direct best-improvement 2-opt loop. Record
   `gap = c(T) − OPT`.
4. Run the existing `experiment.measure(D, T)`; it already reports all levels and the
   soundness check.
5. Report, **per `gap` bucket**, the coverage fractions and the *conditional*
   soundness ("certified lock ⇒ no improving tour without e" — must be 0 violations;
   "certified lock ⇒ e in every optimum" — expected NOT to hold at ties).
6. Report the **rank table** (`experiment.correlations`) on this pool: it is the only
   pool where the target `R` is not constant, i.e. the only place where the A4
   correlation question can be answered at all.

**Expected outcome to falsify:** at `gap = 1` the certificate still certifies
**none** of the `R = 0` edges that are not in every optimum, because the ceiling
`max_π = OPT + R(e)` gives `OPT` for those and `c(T) = OPT + 1 > OPT`. If that holds,
the certificate is vacuous at gap 1 too and the A4 line is closed for the round.

## 3. If §2 comes out vacuous at every gap ≤ 3

Then the A4 question "which region deserves more degrees of freedom" cannot be
answered by exclusion certificates, and the successor should test the only remaining
sound mechanism in this family: **the geometric splice floor** `L(∅) + δ`
(DR-FUSION-001 §3), which can exceed `c(T)` because δ is *added* to the bound rather
than derived from an exclusion. Concrete next case: the K8 fixture of DR-FUSION-001
`L(MA-005` (T = 108, splice costs ≥ 109) — re-derive its coverage the same way
(fraction of edges/segments where `L(∅)+δ > c(T)`), since it is the one place in the
repository where a positive margin is known to exist.

## 4. Code state

* `tsp/routes/r5_a4/certify.py` — 1-tree bound (Prim + root-slot exchanges),
  `edge_bounds_pi`, `forced_one_tree`, `separation_bound`, exact `Fraction` check
  (`exact_L`, `selfcheck_edge`), exhaustive oracles, LKH wrapper, `selftest()`.
* `tsp/routes/r5_a4/experiment.py` — `measure` (coverage + soundness + descriptors),
  `correlations`, `dorfler_experiment`, `tie_study`, `run_grid`.
* Runnable hooks: `certify --selftest`, `experiment --run --seeds K`,
  `experiment --tie`, `experiment --dorfler`.
* KNOWN LIMITS of the code: `alpha_nearness` uses exact-prices element hypothesis
  with the "max" contraction; `two_opt_gain` is a structural indicator only;
  `dorfler_experiment` treats block paths as disjoint (true for contiguous blocks).
  No TSPLIB instance is used because n ≤ 14 enumeration is infeasible (~3·10⁹ tours
  at n = 14); any TSPLIB run must use the ports DP, not enumeration.

## 5. Open escalation for the Lead

* n = 11–12 exact would need ~10⁸ tour enumerations (DP-based `OPT` + per-edge
  compression error over incumbent edges only: 55–66 DP runs). That is the Lead's
  compute queue, not this lab's.
