# H6-B9-002 — The E5-A7-002 exit-operator ordering does not extrapolate to n ≥ 2000 and must be re-measured there with its own generator, a zero-gain arm and a tie-break control

> **Round-2 correction (AUD-V-6-001, 2026-12-04).** The original Statement inferred from this route's probe that E5-A7-002's 0.553 vs 0.124 was "a small-n constant-offset artefact". The audit found the probe does not identify that: it varies three factors at once (instance family, start state and n), never runs the zero-gain arm at scale, never applies a constant offset, and its "ordering survives" rule fires by equality. See `## Correction history`. The 0/20-at-n=1000 measurement is unchanged and still [MEASURED]; only its interpretation is.

- **Type:** transfer hypothesis (a re-measurement proposal; not a re-read of an existing measurement)
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** proposed (the *claim* below is open; the probe is a single factor of it, not its test)
- **Derived from:** K6-B9-005 (null protocol), K6-B9-004 (DG targeting), K6-B9-006 (record-restart law), K6-B9-011 (EO)
- **Target module(s):** PERTURB, MEMORY
- **Regime:** the r5_a7 generator of `tsp/routes/r5_a7/` (constant-offset class *and* its non-degenerate complement), nint distances, n ∈ {8, 9, 1000, 2000}, budgeted 2-opt + Or-opt descent ≤ 60 moves, γ ∈ {1, 3}
- **Priority:** gain=2 match=5 maturity=3 cheap=4 novelty=2 overhead=1 difficulty=2 → 2+5+3+4+2−1−2 = **13**

## Statement
E5-A7-002's ordering — P(same) 0.553 for `zero_gain` vs 0.124 for `double_bridge` at γ = 1 — was measured on `r5_a7`'s 7 non-degenerate groups at n ≤ 9. It has never been measured at n ≥ 2000, and under a single descent budget its two arms are not comparable in cost units from n=1000 down to a random 8-point cloud. The claim to test: **at n ≥ 2000, on the r5_a7 generator, with a zero-gain arm and a tie-break control, the sign of the pairing (P₀(zero_gain) vs P₀(double_bridge)) and the joint behaviour of (P₀, p_better) are not stable across n and instance class**, so no block-2 decision may rest on the n ≤ 9 values until the n ≥ 2000 measurement exists. This record proposes that measurement; it does not assert its outcome.

## Mechanism
The claim is scoped to a **granularity experiment** (AUD-V-6-001 §3: same instance, same start, same operator, m cost levels swept from ~10 to ~n, with the kick arm and the zero-gain arm both present at n ≥ 2000). The mechanisms that experiment can separate, none of them identified by the probe as run:
1. **Cost-unit mismatch.** At n=8 a nint tour length is O(10²–10³) and the smallest non-identity gain is 1; at n=1000 it is O(10⁴–10⁵). A kick's damage and a 60-move descent's repair are both measured in the same units, but the *ratio* damage/repair is not scale-free. Under one fixed cap the double bridge arm at n=1000 is still descending when the cap binds ([MEASURED] mean_moves 53.6 of 60 for u1k), so its P₀ measures the cap, not the operator.
2. **Start-state mismatch.** A single NN construction followed by a descent gives one start per instance; at n=8 that start is the global optimum on this route's generator ([MEASURED] P₀ = 1.00 on 4/4 n=8 cells), while E5-A7-002 drew 200 seeds per cell *from non-degenerate groups only*. The probe's n=8 cells are therefore in E5-A7-002's degenerate class, not a replication of its non-degenerate ones.
3. **Tie class.** The probe never applies a constant offset, so it cannot attribute anything to offsets; its n=8 P₀ = 1.00 is consistent with a wide exact-cost tie class at small n (the same thing E5-A7-002 item 4 reports as 29/36 degenerate groups), but that is a replication of E5-A7-002's own degeneracy observation, not a finding about E5-A7-002's non-degenerate values.

What *is* measured and retained: at n=1000, over 20 paired seeds, a single double bridge followed by a ≤ 60-move descent returned to T0 with P₀ = 0/20 on u1k and 0/20 on c1k, and was cost-increasing in 13/20 (u1k) and 17/20 (c1k); the remaining seeds (7/20 u1k, 3/20 c1k) **improved** under the cap. The improving branch is not noise in a return-probability sense — it is the signature of a cap-bound descent — and it is why the contract below reports both P₀ and p_better.

## Prediction (pre-registered; outcome not asserted)
Metric, per (instance, operator, γ, n): P₀, p_better, p_worse, max w, mean moves. **Contract (after AUD-V-6-001): report the pair (P₀, p_better), never P₀ alone, and state the descent cap and its binding fraction.**
Direction: unknown at n ≥ 2000; the record predicts only that the *single-factor comparison at fixed cap* is not the object E5-A7-002 measured, so a like-for-like transfer must equalise the cap's binding fraction (calibrate the cap so that mean_moves < cap on the slower arm, or report the uncapped result).
Magnitude bracket: not predicted; the relevant bracket is on the *decision*: if P₀ + p_better ≥ 0.5 on the double-bridge arm at n=2000, the arm is no longer "an escape that pays" in E5-A7-002's sense and the comparison is void.
Comparison unit: per-instance paired seeds; 20 seeds ⇒ resolution 1/20 (report exact binomial CI).

## Falsification condition
The hypothesis is falsified (i.e. the n ≤ 9 ordering *does* transfer) if, at n ≥ 2000 on the r5_a7 non-degenerate class with the zero-gain arm and a cap whose binding fraction is equalised across arms, P₀(zero_gain) − P₀(double_bridge) > 0 with a paired CI excluding 0 and the same sign and order of magnitude as at n ≤ 9. It is *not* falsified by the probe's n=1000 cells, which run neither the zero-gain arm nor the r5_a7 class. A degenerate outcome (both arms P₀ + p_better ≥ 0.5, or both ≤ 0.05) is recorded as "not comparable", not as support for either direction.

## Known blockers from Rounds 1–5
- **E5-A7-002** is the measurement being re-measured; its item 4 already says 29/36 groups are degenerate (P₀ = 1.000 for all five operators) and the ordering lives in the other 7.
- **T5-A7-001 / X-MD-002**: exact equal-cost barriers at n ≤ 9 fix the small-n picture; they say nothing at n ≥ 1000 and must not be extrapolated (this was the error the audit corrected).
- **This route's own probe defects** (`research/routes/B9/NOTES.md`): two void runs (diagonal 0; stale position array). Any successor reuses the VALID artifact only, and carries both sanity checks.
- **AUD-V-6-001**: the probe changes instance family, start state and n simultaneously; the zero-gain arm is absent at scale; the "ordering survives" rule (P₀ ≤ 0.35) fires by equality (0.35 ≤ 0.35, 0.15 ≤ 0.35) and is therefore degenerate.

## Minimal experiment
| item | value |
|---|---|
| instances | `r5_a7` generator; **granularity sweep**: one fixed instance, one fixed start, one fixed operator, cost granularity m ∈ {~10, ~10², ~10³, ~n} (rounded vs exact distances at matched n), each cell run for *both* the kick arm and the zero-gain arm; the 7 non-degenerate groups at n ≤ 9 as the replication control and the 29 P₀ = 1.000 groups as the degenerate control |
| control | (a) the zero-gain arm at the same n and cap; (b) a tie-broken descent (random among equal-gain moves) at the same cap; (c) the cap equalised by binding fraction |
| budget | 20 seeds × 5 operators × 2 γ per (n, class); cap 60 moves, with an uncapped arm for calibration |
| seeds | 20 |
| success threshold | see Falsification; report (P₀, p_better) pairs and the binding fraction for every arm |
| cost estimate | n ≤ 9 exact: seconds; n = 1000: the probe's 24.8 s arithmetic × 5 operators ≈ 2 min; n = 2000 ≈ 4–5 min single process |
| artifact path | `tsp/routes/r6_b9/dw_r5a7/` (new); the VALID n=1000 cells stay at `tsp/routes/r6_b9/data/probe_d_w.json` |

## Expected payoff if true
Either outcome is useful. If the ordering transfers, E5-A7-002 keeps its role as the PERTURB control (H6-B6-002, H6-B6-003, H6-B7-003 keep citing 0.124), and the only correction is that the comparability contract is written down. If it does not transfer, those three hypotheses need a new control arm, which is the practical value of the record — and the fix is a measurement, not a re-reading.

## Kill criteria
1. The r5_a7 generator cannot be lifted to n ≥ 1000 without changing its class (e.g. its offsets are defined on n ≤ 9 only) → the experiment is impossible as specified; propose the closest admissible generator and re-register rather than substitute silently.
2. Every arm at n ≥ 2000 has both P₀ and p_better ≈ 0 (the cap binds everywhere) → the comparison is void; report "no admissible comparison at this cap" and stop.
3. A like-for-like comparison requires an uncapped descent that exceeds 2 CPU-hours at n=2000 in Python → escalate to a C local search; do not approximate with a smaller cap.

## Correction history
**2026-12-04 — AUD-V-6-001 correction (this route).** The original record inferred, from this route's probe, that a Round-5 measurement was an artefact. The offending sentences, quoted:

> "## Statement — On generated nint instances at n ≥ 2000, with the descent of E5-A7-002 (best-improvement 2-opt + Or-opt, ≤ 60 moves) and a single exit operator of matched move count γ, the return probability P(w = 0) of the double bridge is ≤ 0.35, and the ordering P₀(zero_gain) ≥ 3·P₀(double_bridge) observed at n ≤ 9 does not hold. Equivalently: E5-A7-002's P(same) = 0.553 vs 0.124 is a small-n constant-offset artefact and may not be used as a control at solver scale."

> "## Mechanism — At n ≤ 9 with nint rounding, the cost spread between distinct tours is comparable to the rounding unit, so after a kick every 2-opt path back to the start has zero gain and the descent stops at the first tie — the return probability is governed by the *tie structure*, not by the operator's escape power. This route's probe reproduces exactly that: at n=8 on its generator P₀ = 1.00 for double bridge, zero_gain and both γ=3 variants on 4/4 cells, while at n=1000 it is 0/20 for a single double bridge on both u1k and c1k. The scaling variable is the number of integer cost levels spanned by the kick (≈ thousands at n=1000, ≈ 10 at n=8)."

Why they are wrong: (i) the probe varies instance family, start state and n together, so "constant-offset artefact" is not identified by it, and nothing in the probe adds a constant offset; (ii) the zero-gain arm is never run at scale, so no two-exit comparison exists at n=1000; (iii) the probe's own artifact records an improving tail (p_better 0.35 at u1k, 0.15 at c1k) that the mechanism sentence dropped — under the stated "ordering survives if P₀ ≤ 0.35" rule, 0.35 ≤ 0.35 and 0.15 ≤ 0.35 fire *by equality*, i.e. the rule is degenerate; (iv) the probe is a different experiment from E5-A7-002 (its own generator, one start per instance), and a random 8-point cloud from one NN start is E5-A7-002's degenerate class (item 4, P₀ = 1.000), so it neither contradicts nor supports the transfer. Replacement: the Statement, Mechanism, Prediction, Falsification, minimal experiment and kill criteria above, which state the open question and the measurement that would decide it. The 0/20-at-n=1000 cells, the n=8 P₀ = 1.00 cells and the p_better values are unchanged.
