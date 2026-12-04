# B6 — route report (Round 6, CDM)

**Route:** B6, EDA / VLSI physical design. **Owner:** b6-eda. **Date:** 2026-12-04.
**Docs:** `research/domains/B6-EDA-VLSI-physical-design.md`, `research/knowledge/K6-B6-001…014`, `research/hypotheses/H6-B6-001…003`.

## 1. What was produced

| deliverable | files | count |
|---|---|---|
| domain report (150–300 lines) | `research/domains/B6-EDA-VLSI-physical-design.md` (193 lines) | 1 |
| technique profiles, all 15 sections | `research/knowledge/K6-B6-001…014` | 14 (4+ deep dives: 001, 002, 003, 006) |
| transfer hypotheses | `research/hypotheses/H6-B6-001…003` | 3 |
| probe | `tsp/routes/r6_b6/probe_interface_reach.py`, artifact `tsp/routes/r6_b6/data/probe_interface_reach.json` | 1 |
| index rows | `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` (appended) | 14 + 3 |

Deep dives (mechanism + invariant + complexity + precondition + minimal experiment): **K6-B6-001** (negotiated congestion, exact VPR formula read from source), **K6-B6-002** (rip-up radius / net ordering, with the even-vs-odd alternating-trail argument), **K6-B6-003** (history MEMORY, with the π-only control), **K6-B6-006** (PathFinder-from-above, with the measured negative). The remaining ten are complete but shorter.

## 2. The five negotiated-congestion components, answered

| component | TSP analogue | in LKH already? | where |
|---|---|---|---|
| (i) shared-resource usage count | vertex use = 2 always (vacuous); **NN 2-cycle count** is the real count: `Σa_v = |A| + |V| + 2·N2` | no | K6-B6-006 §2 |
| (ii) present penalty (`1 + pres_fac·(overuse+1)`, multiplicative, changes during a run) | on a tour `overuse = 0` everywhere ⇒ the factor is the constant `1 + pres_fac` at every vertex ⇒ **move-inert**; the only price LKH pays is α = D + π + π − β, additive and trial-constant — a **different object** | **no** (α exists in role only; corrected per AUD-V-6-001) | K6-B6-001 §2.4 and §"Correction history" |
| (iii) history penalty | per-vertex accumulation of (ii) **across trials**, only on violated vertices | **no** | K6-B6-003 (H6-B6-003) |
| (iv) rip-up of violating nets | rip an **odd** alternating trail, reroute through an even one | LKH's k-opt can; R2's windows cannot | K6-B6-001 §2.4, K6-B6-002 |
| (v) convergence-controlled schedule | rising penalty; LKH's ascent relaxes rather than hardens | partial (ascent schedule, `R4_ASCENT_FRAC`) | K6-B6-001 §2 |

**Measured negative on the whole "tour emerges from degree penalties" route.** Probe (single process, ~75 s, no LKH): on eil101 and pr1002, starting from tours that are already 2-opt/Or-opt local optima (both equal the reference optima), **0 of 2 000 (eil101) and 0 of 46 (pr1002) sampled neighbours reduce σa**; the reversed pair always has a decongestion move (91/117, 36/46). Reason is algebraic: a K-opt exchange is symmetric between its two tours, so exactly one side of every pair is contractible, and with `a_v ≥ 0` the contractible side is the longer one. The ascent approaches from the short side. **PathFinder-from-above does not transfer at maturity; the loop-count objective (H6-B6-001) is the only salvage.**

## 3. Top-3 nominations

| rank | technique → hypothesis | module | cheapest decisive experiment | cost | expected if true |
|---|---|---|---|---|---|
| 1 | History MEMORY → **H6-B6-003** | MEMORY | 3 arms (uniform / H-targeted / π-targeted) × 3 dev instances × 5 paired seeds × 20 s + 60 s | ≈ 60 CPU-min + preproc | 0.3–1.5 % on clustered; refuted if π-targeted ties |
| 2 | Bottleneck-radius kick → **H6-B6-002** | PERTURB | 200 paired kicks per instance, descent matched, control = double bridge (E5-A7-002: 0.124) | 20–40 CPU-min, no LKH | P(return) −0.05…−0.10 abs. |
| 3 | Loop-count negotiation → **H6-B6-001** | GLOBAL | construction only, 3 instances, compare with NN+2-opt | < 30 CPU-min | a new INIT; closes the line if false |

**Why #1 first:** it is the only mechanism in the EDA corpus with no LKH counterpart, it costs < 1 % per trial, the π-only control makes it self-falsifying, and B8's dynamic-activity line is the same experiment — running it once serves two routes.

## 4. Concrete findings for the block boundary

1. **PathFinder's degree language is empty on TSP** (capacity 2 is met by every tour). Any proposal phrased as "degree overflow" must be rejected on sight.
2. **The NN loop count is the only quantitative capacity analogue** that is not degenerate (`Σa_v = |A| + |V| + 2·N2`).
3. **R2's 0 ppm is structural, not parametric**: a fixed-outside window operator lies in the even-trail subgroup. Reopening R2 with better windows/radii without an odd-trail repair would fail again.
4. **LKH does not have PathFinder's present penalty.** α is additive and trial-constant; `pres_cost` is multiplicative and occupancy-driven. On a tour the present factor is move-inert (constant `1 + pres_fac` everywhere), so the only testable delta is the **history** term (corrected per AUD-V-6-001; see `K6-B6-001` §"Correction history").
5. **EDA maps onto the minsum form, not the minimax tour** — routers tie-break on max overflow, but LKH's descriptor (`W = ΣD − 2Σπ`) is minsum-compliant, and a single edge change invalidates the max-overflow side (`K6-B6-010` §6).
6. **Screened out with reasons** (do not spend CPU): analytical placement (K6-B6-004), legalisation/MCF (011), Abacus (012), terminal propagation (014, closed by R2/E4-RE-001), maze routing (007), buffer insertion (008), RMST as an operator (009), FM partitioning (005, B2's).

## 5. Evidence discipline

- All `[LIT]`/`[DOMAIN]` claims cite URLs fetched this session (list in the domain report §8) or repository files read this session.
- No PathFinder paper, ISPD contest paper or benchmark number is cited: no authoritative page for the 1995 PathFinder paper was reachable; every statement about PathFinder's implementation comes from VPR source. Unfetched references are segregated in domain report §9 as `[LIT-UNVERIFIED]`, with no numbers.
- All `[MEASURED]` numbers come from `tsp/routes/r6_b6/data/probe_interface_reach.json` and the command in §2 of the report / K6-B6-006 §13.
- No LKH runs, no timing comparisons, no n×n matrix above n = 1002 (probe cap respected: 1002² × 8 B ≈ 8 MB).

## 6. What could not be verified

1. **PathFinder 1995** — no reachable authoritative page; `h_f`/`p_f` notation is from memory, and the profile deliberately uses VPR's `acc_fac`/`pres_fac` instead.
2. **OpenROAD `grt` (FastRoute/TritonRoute) internals** — all `src/grt/...` raw paths returned 404 this session; only the repo README/licence were read.
3. **LKH's touching-π translation freedom** — the probe uses the classic `π_v = d(v,1) − d(v,2)` with L = 0. Under `π → π + L` the side of a pair can flip for large |L|. Risk 1 of K6-B6-006; a 100-draw re-check would settle it.
4. **Probe coverage** — 2 instances, 1 seed, mature (optimal) tours only. Intermediate maturity and clustered instances (fl1400) were not tested; pr2392 was not reached inside the time cap.
5. **AMBA AXI and other bus/I/O protocols** — fetched a page but used nothing; dropped (not a combinatorial mechanism).
6. **FLUTE/Abacus/van Ginneken/PathFinder parameter claims** — all `[LIT-UNVERIFIED]`, no numbers quoted.

## 7. Reproduce

```bash
OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b6/probe_interface_reach.py \
  --instances eil101,pr1002 --max-destroy 2000 --time-cap 55 \
  --out tsp/routes/r6_b6/data/probe_interface_reach.json
```

Output fields: `reference_tour_cost`, `local_optimum_cost`, `C2_true_descent_recovers_start`, `n_draws`, `n_contractible_damage`, `C1_decongestion_found_moves`, `direct_J_reductions_at_start`, `C3_flips_checked`, `C3_reversed_pair_has_decongestion_move`, `jv_start`.
