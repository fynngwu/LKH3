# HANDOFF — route SD (new solver architectures / cross-domain fusion), Round 4

Written 2026-12-02 19:25 Asia/Shanghai by `sd`. Charter format.

## 1. Current question (answered)

Can a recombination / population mechanism beat the **best** LKH baseline at equal
wall budget in the regime where LKH is strong (n ≈ 500–3000, 5–60 s)?
**Answer: no, not with a population built on LKH local optima.** The operator is
sound and clearly better than random kicks, but the architecture that has to pay a
per-child descent inside the wall budget cannot compete. Evidence: E4-SD-001.

## 2. Confirmed facts (new, this route)

| # | fact | grade |
|---|---|---|
| 1 | Partial flip of any E-set keeps degree 2; `c(Φ(S)) = c(P1) + Σ_S g` exactly; E-sets form a GF(2) affine family; the assembly-optimal E-set is `{g<0}` | **PROVEN** (L4-SD-001) |
| 2 | The only distance-free admissible lower bound on the repaired tour is `c(Φ) − 2(κ−1)L_max`, which prunes nothing (measured on pr2392: −65 000 vs a 100–400 signal) | **PROVEN** + measured (L4-SD-002a) |
| 3 | A candidate-graph-restricted bound is **inadmissible** (subset-min ≥ true min); 8-point witness with k=2 where no candidate-restricted merge exists | **PROVEN** (L4-SD-002b) |
| 4 | "Flip all negative-gain cycles ⇒ improving offspring" is false: pr2392, Σg = −145…−359 but repair overhead ρ = +275…+585, so the child is 350–700 worse than its parent | **X4-SD-001** (measured witness) |
| 5 | ρ is *negative* for random parents (n=8–12, 7 079 cases: mean ρ = −8.2, flip+repair beats the parent in 99.99 %) and *positive* for LK-fixed parents. Recombination's value is a property of parent quality, not of the operator | EMPIRICAL |
| 6 | Dev 10 s, mean of 2 seeds: `eax_top1` is **+974 ppm vs the best baseline, 0/8 cells**, but **−7 300 ppm vs the matched kick control, 8/8 cells** | EMPIRICAL (dev only) |
| 7 | Per-child cost 0.036 s (n=1400) / 0.074 s (n=2392) vs LKH's in-process trial 8–13 / 14–23 ms ⇒ ≤135 children in 10 s at n=2392 vs ~500 LKH trials | EMPIRICAL |
| 8 | Two independent 10 s LKH runs on pr2392 can be **cost-identical** (378 180/378 180) yet differ in 19 AB cycles — so "no material to recombine" is not the binding constraint here; the cost is | EMPIRICAL |

## 3. Completed derivations

- L4-SD-001: closure, affine cost law, XOR group law, assembly optimum (complete
  proofs, elementary, nothing imported beyond D4-SD-001 Fact D1 / L-MA-001(b)).
- L4-SD-002: merge-delta bound and its vacuity; non-admissibility of candidate
  restriction (monotonicity + witness).
- D4-SD-001: the object names (`Φ(S)`, `κ(S)`, `ρ(S,R)`, `δ_min`).

## 4. Tried algorithms (all implemented, all measured)

| variant | verdict |
|---|---|
| E-set = all negative gains (`neg`) | assembly-optimal, offspring-suboptimal (X4-SD-001) |
| E-set = top-K most negative (`top1`, `top3`, `top6`) | **best**; `top1` gives ρ ≈ +20…+120, children usually ≈ parents |
| E-set = random contiguous segment / XOR of two segments (`single`, `double`) | worse than `top1`, EAX-faithful |
| E-set = exact subset search with the bound (`bnb`) | equal to `neg` (ncyc > 20 → fallback); bound prunes nothing |
| repair = minimum-Δ candidate cross merge | used everywhere; the *parallel* reconnection is a split, not a merge |
| population seed = 1-trial descents from 4 initial-tour algorithms | diverse but weak (379 287–380 003 on pr2392); this is where the GA's strength came from |
| `--mode kick` (matched control) | 10 269 ppm worse than the best baseline; recombination is worth ~9 300 ppm against it |

## 5. Data paths

- `tsp/routes/r4_sd/data/dev10s.json`, `dev10s.log` — dev probe (4 instances × 10 s
  × 2 seeds × 5 configs), 40 cells, all tours verified by `tsp/harness.py`.
- `tsp/routes/r4_sd/data/dev_probe.json` — smoke cell.
- `tsp/routes/r4_sd/data/cand_bound_witness.txt` — L4-SD-002(b) witness.
- Code: `src/sd_x.c` (engine, sha256 `b232e6b7…`), `sd_ga.py` (driver), `dev_run.py`.

## 6. Falsified conjectures (with the reason)

1. **"A cheap admissible bound makes candidate-restricted assembly practical."**
   Falsified twice: the admissible bound is vacuous; the tight one is inadmissible.
2. **"Recombination of LKH elites will transfer structure between basins."**
   Falsified: the transferable gain on an elite pair is 380 ppm while the repair
   overhead is 1 300–1 800 ppm. The RK admission-saturation result and this are the
   same phenomenon from two sides.
3. **"Population diversity is the missing ingredient."** Partly falsified: two 10 s
   LKH runs differ in 19 AB cycles, so material exists; converting it into an
   improving offspring is what fails.
4. **"The gap closes with budget."** Falsified: 378 501 at 10/20/60 s on pr2392 —
   the population collapses, `ncyc → 0`, and budget is wasted (REPORT §4.4).

## 7. Open difficulties

- No in-process local search in this route's code ⇒ every offspring pays a process
  start (the whole deficit is here, not in the crossover).
- `INITIAL_TOUR_FILE` is a *guide* for `ChooseInitialTour` (Case B), not a hard
  start: for plain TSP it reproduces the given tour because `Fixed()` is never
  satisfied, which is why the warm start is faithful — but it silently depends on
  that LKH code path (`ChooseInitialTour.c:126-146`). Anyone reusing the trick on a
  penalised problem (CVRP/PDP) must re-verify it.
- The GA's `INITIAL_TOUR_ALGORITHM = NEAREST_NEIGHBOUR` spelling is invalid; LKH
  wants `NEAREST-NEIGHBOR` (a failed LKH run silently yields no tour file → guard
  added in `sd_ga.py`).

## 8. Next questions (ranked)

1. **Fuse, don't compete**: put the crossover engine inside a *single* LKH process
   (a `R4_EAX` patch: population in memory, offspring repaired then passed to
   `LinKernighan()` directly). Predicted child cost ≈ 15–20 ms instead of 74 ms;
   the feasibility inequality then reads `N* ≤ 500`, which is exactly LKH's own
   trial count. This is the only version of the idea that can be tested fairly, and
   it is a Lead-level decision (touches the instrumented build).
2. **Regime (i)**: at n ≥ 4 000 with 15–30 s, ALPHA DNFs (Lead Finding 1) and
   QUADRANT has 15 s of trials; a population method pays its population cost once.
   Not testable from this route (memory + queue time).
3. Check whether `top1` crossover on **two good parents** ever beats the better
   parent *after* one descent, stratified by parent quality — this would give the
   `ρ(S) ≤ −Σ g` region as a function of parent gap, i.e. a usable precondition.
4. Kill the O(n²) question for the Lead: GA-EAX's memory is its distance matrix
   (`environment.cpp`), not its crossover; the vendored baseline could be patched to
   compute distances on the fly, which would let EV compare GA-EAX at n > 10k. Cheap,
   but it is a baseline improvement, not a research result.

## 9. Benchmarks: recommendation

**Do not queue `sd_ga` as a candidate** — it loses 0/8 dev cells to the best
baseline and the reason is structural (E4-SD-001 C3). Two queue items are worth
spending on, in this order:

1. *(verification, ~6 min)* Re-run `dev_run.py`'s exact 40 cells under EV's
   interleaved protocol if the Lead wants E4-SD-001 as published evidence rather
   than a dev note. Manifest: binaries above, seeds {1,2}, budgets {10}, configs
   {alpha, quad, eax_top1, kick}, command in E4-SD-001 §Setup.
2. *(done, no queue needed — see REPORT §4.4)* P4 was tested locally and is
   **FALSIFIED**: eax_top1 = 378 501 at 10, 20 **and** 60 s on pr2392 (QUADRANT
   378 180/378 180/378 112) and ties the optimum on fl1400 at 20 s. The plateau is a
   **population-collapse** effect (converged parents ⇒ ncyc = 0 ⇒ child = parent ⇒
   wasted budget, no restart), not a throughput effect. A restart-on-convergence
   variant is the only remaining positive test, and it is worth one queue cell
   (pr2392, 60 s, 2 seeds, vs QUADRANT) — nothing more.

## 10. Confidence

- L4-SD-001, L4-SD-002: high (elementary proofs, runtime-asserted, independently
  re-implemented in Python).
- X4-SD-001: high (measured, reproducible to the unit).
- E4-SD-001 dev table: medium (2 seeds, shared host, load 4.5–5.2, single run pass;
  the ppm gaps are 2–10× the bar, so the sign is not in doubt, but the exact ppm
  needs the queue).
- Prediction P4 (§9.2): low confidence — HYPOTHESIS, untested.
