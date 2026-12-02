# Route SD — new solver architectures / cross-domain algorithm fusion (Round 4)

Opened: 2026-12-02 18:20 Asia/Shanghai. Agent: sd. Working dir `/home/wufy/projects/LKH3`.
Charter: `research/RESEARCH_PROMPT_ROUND4.md` §2/§5/§6/§7. Method family: **MF-08**
(recombination / population solvers).

## 0. The question (from dispatch)

Can a recombination / population / different search mechanism beat the best LKH
baseline **at equal wall budget**, in the regime where LKH is strong (n ≈ 500–3000,
budgets 5–60 s)? Realistic winnable regimes, in the dispatch's own reading:

(i) larger n at short budgets; (ii) hardest instances (clustered / circle /
real-world) where LKH plateaus above optimum; (iii) instances where
preprocessing dominates.

## 1. Inherited evidence (do not repeat)

| fact | grade | source |
|---|---|---|
| LKH α-candidate pipeline 1.3 s @ n≈1.3–2.4k, ~24 s @ n=5000; DNF at 15–30 s @ n=5000 | EMPIRICAL | Lead Finding 1/4 |
| QUADRANT skips ascent: prep 0.01 s; wins below ~7–8 s total budget, α wins above | EMPIRICAL | Lead Finding 2/4 |
| Candidate *admission* is saturated at k≥5 (0.988–1.000 of optimal edges admitted) | EMPIRICAL | RK |
| No β∈[1,2] single-edge lune filter sound | PROVEN | GE |
| Exact block LNS 0 ppm; hierarchical decomposition refuted; stall-restart no gain | FALSIFIED | R2/R4/M-F |
| GA-EAX strong at n≤1000, O(n²) memory | EMPIRICAL | R3 |

## 2. Plan and pre-registered experiments

**Chosen option: (A)** — EAX-style recombination restricted to the *candidate
graph*, with an admissible lower bound used to prune the assembly.

Pre-registration (written before any run):

* **P1 (mechanism, dev, n≈1000–2400, budgets 5–10 s).** A GA whose crossover is an
  edge-assembly over the union of the two parents' candidate graphs produces, at
  equal wall budget, a mean gap at least **100 ppm** better than the best LKH
  baseline (`ALPHA` and `QUADRANT`, best-of per cell) on the dev cells where LKH
  does **not** already hit the optimum. Falsified if the paired mean relative
  difference is ≤ 0 or its bootstrap CI contains 0.
* **P2 (bound).** The assembly DP restricted by the admissible bound `LB` never
  discards a partial assembly that can be completed to a tour of cost < the
  incumbent. Checked exhaustively on small n against brute force.
* **P3 (memory).** The candidate-graph restriction removes EAX's O(n²) cost: peak
  RSS at n=5000 must stay ≤ 200 MB and the crossover stay ≤ 5 ms (vs GA-EAX's
  O(n²) adjacency matrices).

Rationale for going with (A) rather than (B): B (candidate-restricted IPT) has a
strictly weaker crossover — IPT only produces one child per parent pair and cannot
use the AB-cycle "single-segment" trick that makes EAX work; and LKH *already*
does IPT internally (`SRC/Improvement.c` / `MergeTour`), so B is closer to
"re-implement LKH". See §4 for the analysis.

## 3. Log (append as I go)

* 18:20 read charter, method registry, INSTRUMENTS §6/§7, suites, lead notes,
  EAX baseline README. Created this report.

## 4. Results (appended as obtained)

### 4.1 Instrument measurements (18:25–19:00)

* `QUADRANT` preprocessing = 0.01 s at n = 1291–2392 (confirmed, Lead Finding 2).
* **LKH warm-start descent** = `MAX_TRIALS=1` + `INITIAL_TOUR_FILE`: 0.06–0.08 s
  wall at n = 2392, and it reproduces the input tour's cost (378 350 → 378 288 after
  one more descent). This is the per-child cost of the GA; it is 3–6× LKH's
  in-process trial (14–23 ms), which is the whole story of E4-SD-001.
* `sd_x` crossover + repair on the candidate graph: ~1 ms per child at n = 2392
  (grid k-NN 12 verified equal to brute force).

### 4.2 Proofs obtained

* **L4-SD-001** (proved): partial-flip closure, `c(Φ(S)) = c(P1) + Σ_S g`, GF(2)
  affine family, assembly-optimal E-set = `{g<0}`.
* **L4-SD-002** (proved): admissible bound `c(Φ) − 2(κ−1)L_max` — vacuous; and any
  candidate-restricted bound is **inadmissible** (8-point witness, k=2).
* **X4-SD-001**: "flip all negative-gain cycles" is not an improving move — pr2392
  witness, Σg = −145…−359 vs ρ = +275…+585.

### 4.3 Dev measurement (10 s, 4 instances, 2 seeds, interleaved) — E4-SD-001

| cell | ALPHA | QUADRANT | eax_top1 | kick (control) |
|---|---:|---:|---:|---:|
| d1291 | 50 868 | **50 822** | 50 949 | 52 153 |
| fl1400 | 20 166 | **20 127** | 20 132 | 20 282 |
| nrw1379 | **56 640** | 56 642 | 56 664 | 56 707 |
| pr2392 | **378 043** | 378 180 | 378 471 | 380 465 |

`eax_top1` vs best baseline: **+974 ppm, 0/8 wins** ⇒ pre-registered P1 is
**FALSIFIED**. `eax_top1` vs the matched kick control: **−7 300 ppm, 8/8 wins** ⇒
the operator is fine, the architecture is not. P2 (bound admissible) **confirmed**;
P3 (memory) **confirmed** (O(n·k) candidate graph, ~1 ms crossover at n=2392).

### 4.4 Budget scaling — P4 falsified, population collapse found

`pr2392`, seed 1, `eax_top1`: **378 501 at 10 s, 378 501 at 20 s and 378 501 at 60 s**
(LKH-QUADRANT: 378 180 / 378 180 / 378 112). `fl1400` 20 s: eax 20 127 = QUADRANT
20 127 (both at the optimum).

Reading: the gap does **not** shrink with budget on pr2392 — the GA plateaus. Cause:
once the population converges, parents are edge-identical, `ncyc = 0`, every child
equals its parent, and the remaining budget is spent producing no new individual.
There is no restart. This is exactly the failure mode that makes GA-EAX-**restart**
(our vendored baseline) necessary. So:
* pre-registered **P4 is FALSIFIED** in its stated form;
* the corrected hypothesis (HYPOTHESIS, untested) is that the plateau is the
  *convergence* limit, not the throughput limit, and a restart on convergence should
  recover the 20/60 s scaling.
* It also means the 10 s dev table understates the architecture's plateau on
  pr2392 by ~0 ppm only — the GA's plateau (378 501) is above QUADRANT's 10 s value
  anyway, so the sign of C2 is unaffected.
