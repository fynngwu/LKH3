# DR-FUSION-000 — fusion plan and cross-route question bank (Lead, planning)

Status: planning (not a claim). This file registers the intended cross-route
syntheses so that fusion work is pre-registered rather than post-hoc.

## Candidate fusion objects

- **F1 certified edge filter** (M-B + M-E): combine geometric necessary conditions
  (angle/uncrossing/lune/convex-position/containment) with dual reduced-cost
  exclusion tests into per-edge certificates {forbidden, forced, undecided}.
  Deliverable: a theorem-shaped statement per instance class + measured excluded
  fraction and correctness on reference tours; algorithmic test by candidate-file
  injection (round-trip and random controls) and by a pruning solver.
- **F2 membership score** (M-C + M-B + M-E): p(edge in optimal/elite tour)
  modelled from geometry, distance rank, dual reduced cost; out-of-sample
  validation; then edge-ranking for candidate construction / move ordering.
- **F3 search control from landscape statistics** (M-D + M-F): basin/barrier and
  hazard-rate measurements -> restart/kick/perturbation schedule with a stated
  mechanism; test at equal budget vs default schedule and random schedule.
- **F4 invariant-preserving recombination** (M-A + M-C + AUX EAX): alternating-cycle
  structure and invariants of tour differences -> recombination operator that
  preserves/uses an invariant; compare with EAX-style edge assembly and random
  kicks under equal budget.
- **F5 embedding-based orderings** (M-G + M-B): spectral/transport orderings as
  candidate generators or initial-tour structures; falsifiable predictions about
  which edges they capture/lose.

## Question bank (Lead; assigned to routes as evidence appears)

1. Why does the LKH improvement tail flatten at B=60s on 5k instances despite
   2-3x more trials (R1 negative)? Is it memorylessness of improvements, basin
   barriers, or dual/candidate stagnation? (M-C/M-D/M-F; testable with traces.)
2. What fraction of edges can be *certifiably* excluded from optimal tours by
   dual or geometric arguments, and on which instance classes? (M-E/M-B)
3. For grid/equidistant instances: are LKH's quadrant/alpha candidates
   systematically incomplete, or is coverage saturated? (M-B/M-E; verified
   candidate dumps exist in old R6 tooling.)
4. How does the optimal-tour set structure (multiple optima) change edge
   probabilities, backbone statistics and invariants? (M-A/M-C; exact n<=12)
5. Do basin/barrier statistics predict which instances are hard for local search?
   (M-D/M-F + LKH traces)
6. Can 1-tree dual information bound the gain of a local move (certified pruning
   of 2-opt/3-opt moves)? (M-E; mathematically decisive if true.)
7. What is the information content of a tour relative to the ensemble, and does it
   predict future improvement better than cost? (M-F)
8. Are there geometric necessary conditions strong enough to replace kNN
   candidate sets without quality loss? (M-B + eval protocol)
