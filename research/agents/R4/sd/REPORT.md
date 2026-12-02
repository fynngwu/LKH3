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
