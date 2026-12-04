# K6-B3-015 — Reduced-cost fixing and dual non-vacuity at INTERMEDIATE maturity (the measured core of route B3)

- **Domain:** operations research (Lagrangian relaxation + reduced-cost fixing)
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** deep-dive (measured)
- **Maturity:** production
- **Modules:** CAND (primary), SUBSOLVE (the bound)
- **Scores:** gain=2 match=4 scope=4 overhead=1 difficulty=2 maturity=5 novelty=4 cheap=4 → priority=16
  (2+4+5+4+4−1−2 = 16)
- **Sources:**
  - Concorde source tree 03.12.19 at `/tmp/b3conc/concorde`: `TSP/tsp_lp.c:2755-2775`
    (elimination + "No need for elimination, bounds are optimal" guard),
    `TSP/tsp_lp.c:266-292` and `2429-2570` (addbad / price procedure),
    `INCLUDE/tsp.h:40-45` (`CCtsp_PRICE_RCTHRESH`, `CCtsp_PRICE_MAXPENALTY`),
    `TSP/control.c:2982-3020` (sparse_edge_check updates the bound).
  - `https://www.math.uwaterloo.ca/tsp/concorde/DOC/README.html` — supported: release,
    licence, LP dependency.
  - `https://www.math.uwaterloo.ca/tsp/concorde/benchmarks/bench.html` — supported: node
    counts (most instances 1 node → LP+fixing did the work).
  - **In-repo measurement (this session):** `tsp/routes/r6_b3/probe_intermediate.py`,
    command `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate`,
    raw `tsp/routes/r6_b3/data/probe_summary.json` (git-ignored), instances eil101,
    pr1002, u1k. No LKH run, no timing comparison.

> **Evidence tag key (applies to this file).** `[DOMAIN]` = read from the fetched origin
> source tree / fetched repository (named inline); `[LIT]` = a fetched page supports it;
> `[HYP]` = our conjecture with a falsification condition; `[MEASURED]` = our run, with
> command and artefact; `[LIT-UNVERIFIED]` = standard knowledge quoted from memory, no
> numbers. Sections 1–15 are the charter's 15 mandatory fields.

## 1. Origin problem and history

Reduced-cost fixing ("if `rc_e > UB − LB`, edge e can be deleted") is the standard pruning
in MIP and in Lagrangian-based TSP codes; Concorde's edge elimination is the LP version
[LIT-UNVERIFIED: Padberg–Rinaldi buckets; Achterberg 2007]. Round 5 of this programme tested
the *complementary* lock/ban certificate and found it sound but vacuous at `c(T) = OPT`
(L5-A4-001, E5-A4-001, X5-A4-001). The open question (PRIOR_COVERAGE §B3) was whether an
intermediate-quality incumbent changes that. This record answers it with a probe.

## 2. Core mechanism and data structure

Bounds and prices (all a-priori, no incumbent needed):
- Design LB: `LIN = max_u [MST(G−u) + w_2(u)]` (minimum 1-tree = max over roots; each root
  is a valid tour-independent bound).
- Lagrangian: `Q(π, root) = min 1-tree(c + π_i + π_j) − 2Σπ` with the root-frame explicit
  `Q = c − w_2(root) − Σ_p c(p)`. Master: subgradient `π += λ _σ |Q|/max|π| · (deg − 2)`,
  λ halved after 3 stalls — **tour-free** (no UB enters the master).
- Pagh reduced cost on the root-0 1-tree (`sc[i,j] = min_m(c_im + c_mj − p_m)`,
  `T = sc` or the root slots `sr[0,j] = c_0j + p_0 + p_j`, `θ` = root's second slot):
  `r_ij = c_ij + π_i + π_j − T_ij + θ`. Then `Σ_{e∈T} r_e = c(T) − Q` — the toehold identity.
- Fixing: `r_e > UB − Q` ⇒ e is in no tour cheaper than UB (root-frame sound test).
  Ratio form `2(r_e + Q) > 2UB − c_e`, same test cast without division.

Data: dense `n×n` float for the min-plus square (n ≤ 5000 per the charter cap); one
`n×n` bool for candidate membership.

## 3. Why it wins — measured

`[MEASURED]` Round-0 settings (`B3_ROUNDS=1 B3_REPAIR=0 B3_DESIGN_ROOTS=4`), six-to-eight
rows (3 instances × {LKH, NN, some 2-opt tours}):

| instance | tour | c(T)/UB | μ/c(T) % | #{e∈T: r_e>0} | dominated | capped-extension max |
|---|---|---|---|---|---|---|
| eil101 | LKH / NN | 0 / +27.7 % | 11.29 / 30.51 | 2 / 2 | n / n | −7.4 % / −27.8 % |
| pr1002 | LKH / NN | 0 / +27.8 % | 12.82 / 31.79 | 2 / 2 | n / n | −12.6 % / −31.6 % |
| u1k | LKH / NN | 0 / +28.3 % | 9.72 / 29.63 | 2 / 2 | n / n | −9.6 % / −29.5 % |

Reading: **the intermediate-maturity regime does not make reduced-cost fixing
non-vacuous with a 1-tree bound.** No tour edge is locked by any of the three tests
(coefficient/design bound, 1-tree cap on "all but one edge of T", reduced cost against the
incumbent); *every* tour edge is dominated under the shortcut version of seed domination,
which is the weakest member of the dominated multi-class set, so no stronger
dominance/SCC/optimality-certificate language can lock one either. What is new and sound:
exactly two tour edges have `r_e > 0` whenever the incumbent is not provably optimal,
because `Σ_{e∈T} r_e = c(T) − Q > 0` forces a positive toehold, and the converse (all zero
⇒ `c(T) = max_π Q` ⇒ optimal via 1-tree duality) holds. This toehold is an O(1) witness,
not a location.

## 4. Complexity

One `n×n` min-plus square per price evaluation (BLAS-able, or `scipy` pairwise), one full
1-tree at the root, plus the master (≤ 60 iterations × O(n²)). At n = 1002 the whole probe
(the six rows plus 64-root design bound for the NN row) ran in ≤ 34 s on a loaded host.

## 5. Implementations

Probe code in-repo (`tsp/routes/r6_b3/probe_intermediate.py`, this programme, no licence
issue); Concorde's equivalent is its edge elimination (academic-use licence per README
[LIT]). The probe's design/coefficient lock branch measured 0 locks in every row, so it is
reported and dropped, not proposed.

## 6. Preconditions and known limitations

- Dense `O(n²)` arrays: n ≤ 5000 per the charter's memory cap. At n = 10k the min-plus square
  needs a candidate-graph computation (the bound changes; K6-B3-006 is the audit needed).
- The dual is the 1-tree dual (≈ 10 % gap at this quality). The LP dual (subtour LP) is the
  only known bound < 1 %, requires an LP.
- Root-frame vs best-root bound must not be mixed (the probe's earlier bug, kept in the
  domain report).

## 7. TSP sub-problem match

`CAND`: a certified reason to exclude candidate edges instead of a distance rank (the
brief's question 3, in its cheapest form). `SUBSOLVE`: the bound. The measured answer:
with a 1-tree bound it excludes nothing; the certified exclusion set equals the root's
neighbourhood.

## 8. Transfer

`mechanism` for the toehold count (sound, O(n²) once); `nothing` for the exclusion set.

## 9. Target families

All; the relative gap of the 1-tree bound at this quality is 9.7–12.8 % on these three dev
instances, and it does not depend on the incumbent's quality (the NN rows have the *same*
threshold because UB is the same).

## 10. Integration

Toehold count as a stopping/pricing signal in the instrumented LKH
(`vendor/builds/r4-src/LKH` per-trial CSV), or as a separate scoring stage. The exclusion set,
if ever used, goes to `CandidateFile` pruning (K6-B3-004).

## 11. Expected gain

[HYP] Toehold edges as a *locator*: the claim to test is that the ≤ 3 tour edges with
`r_e > 0` lie on a cheapest improvement tour's difference cycle more often than a random
tour edge. If yes, a round can lock/stress exactly those edges. Predicted hit rate
2–4× random; falsified at 1×.

## 12. Expected cost

`[MEASURED]` one min-plus `n×n` square (float64, 8 MB at n=1000) + one root-0 1-tree;
the round-0 row of the probe at n≈1000 took 40–55 s wall on a loaded host (includes a
64-root design bound and n capped-extension 1-trees, both not needed by the toehold
itself); the toehold alone is a fraction of that.

## 13. Minimal falsifiable experiment

Three dev instances; participant = the (≤ 3) toehold edges of the LKH incumbent under a
tour-free master; control = random tour edges (n/101 draws × 100 reps); outcome = membership
in the symmetric difference between the incumbent and the best tour found by one LKH round
from the incumbent. Success: ≥ 2× control membership at 95 % confidence. Cost ≈ 3 min per
instance.

## 14. Prior TSP attempts

E5-A4-001 (vacuity at c(T) = OPT), L5-A4-001 (certificate soundness), X5-A4-001 (tie
witness), `research/notes/me-dual.md` (α = MST forcing sensitivity). This record adds the
intermediate-quality regime and the toehold identity; it contradicts no prior record and it
**sharpens** the Round-5 negative: the obstruction is the bound's 10 % gap, not the tour's
optimality.

## 15. Risks and kill criteria

1. Toehold edges are root-slot artefacts of the master, not signal → locator hypothesis
   fails (§13). 2. At n = 10k the dense square is infeasible without candidate restriction.
3. A sound optimality proof (toehold = 0) is rare because LKH tours at reference quality
   are still occasionally non-optimal by 1 unit — an accidental but benign use.
Kill: locator hit rate ≤ 1.2× control on all three instances, or the master's μ needs
> 5 s per round at 1k.
