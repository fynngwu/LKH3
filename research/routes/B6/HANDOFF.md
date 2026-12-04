# B6 — handoff (Round 6, CDM)

**State:** complete for block 1. No commits made (Lead commits at the block boundary). Nothing outside the write scope was touched: `research/domains/B6-*.md`, `research/knowledge/K6-B6-*.md`, `research/hypotheses/H6-B6-*.md`, `research/routes/B6/`, `tsp/routes/r6_b6/`, plus append-only rows in `research/knowledge/INDEX.md` and `research/hypotheses/INDEX.md`.

## 1. Files

| path | what it is |
|---|---|
| `research/domains/B6-EDA-VLSI-physical-design.md` | domain report (193 lines), §8 = full fetched-URL list, §9 = unverified background |
| `research/knowledge/K6-B6-001-negotiated-congestion-pathfinder.md` | deep dive: exact VPR cost/history/schedule; TSP translation (odd vs even trails) |
| `research/knowledge/K6-B6-002-ripup-radius-and-net-ordering.md` | deep dive: radius/order/targeting vs R2's 0 ppm |
| `research/knowledge/K6-B6-003-history-memory-for-perturbation-targeting.md` | deep dive: the MEMORY proposal, with π-only control |
| `research/knowledge/K6-B6-004-analytical-placement-rising-density-weight.md` | compressed: rising-λ continuation pattern (screened) |
| `research/knowledge/K6-B6-005-fiduccia-mattheyses-buckets.md` | FM/KL (B2 boundary) |
| `research/knowledge/K6-B6-006-pathfinder-from-above-interface-reach.md` | deep dive with the **measured negative** and the loop-count identity |
| `research/knowledge/K6-B6-007…014` | maze routing, buffer insertion, RMST surrogates, congestion maps, legalisation ×2, SA placement, terminal propagation |
| `research/hypotheses/H6-B6-001-loop-count-negotiation.md` | N2 negotiation as a construction |
| `research/hypotheses/H6-B6-002-radius-bottleneck-kick.md` | radius kick vs E5-A7-002 control |
| `research/hypotheses/H6-B6-003-history-table-perturbation-targeting.md` | history table vs π-only |
| `tsp/routes/r6_b6/probe_interface_reach.py` | the probe (re-runnable, deterministic given seed) |
| `tsp/routes/r6_b6/data/probe_interface_reach.json` | probe artifact (git-ignored under the data policy: `tsp/routes/*/data/`) |

## 2. Next actions, in priority order

1. **H6-B6-003 (history table).** Precursor: reproduce the double-bridge P(return) baseline at n ≥ 1 000 (E5-A7-002 measured only n ≤ 9). Then 3 arms × 3 instances × 5 seeds × 20 s + 60 s. Cost ≈ 60 CPU-min. Coordinate with B8 (same experiment, activity scores).
2. **H6-B6-002 (radius kick).** 200 paired kicks/instance, descent fixed at 2-opt + Or-opt (reuse `probe_interface_reach.py`'s descent functions). 20–40 CPU-min, no LKH.
3. **H6-B6-001 (loop count).** Construction only. If N2 does not fall 2× in 50 iterations, close the negotiated-congestion line for good.
4. **Re-check K6-B6-006 risk 1** (π translation): 100 draws with `π_v := π_v + L`, L = median π; if the reach fraction changes, retract the negative.

## 3. Open questions

- Does the **loop-count identity** `Σa_v = |A| + |V| + 2·N2` survive LKH's touching-π convention (sign/translation)? The identity is combinatorial and should; the *side* claim is translation-dependent.
- Is the **odd/even alternating-trail partition of K-opt moves** already named in the literature? It is used here as the operative distinction between R2 and EDA rerouting; a predecessor would change the novelty claim of K6-B6-002 from "new" to "rediscovered".
- Would a **radius-**r destroy defined on the *tour order* of forced-edge chains (K6-B6-002 §2.4) be cheap to compute inside LKH (`SRC/` patch) — it needs α at the cut positions, which `FindTour` has via `BetterTour` candidates.
- B2 owns partition selection; if they adopt a *block* destroy, check whether their operator is also even-trail-only. If so, B6 and B2 are testing the same repair defect under two names.

## 4. Warnings for the next agent

- **Do not** propose degree-overflow negotiation: it is vacuous (every tour has degree 2) and it was measured dead as an objective (0/2 046 draws, K6-B6-006 §13).
- **Do not** re-propose window/segment LNS with better parameters; the defect is the even-trail subgroup (K6-B6-002 §2.4).
- The probe's `decongestion_descent` is O(n²) per round in Python — do not run it at n ≥ 2 000 without a candidate-subsample or a C port.
- `tsp/routes/r6_b6/data/` is git-ignored; any number cited in a record must carry the command that regenerates it (done in K6-B6-006 §13 and REPORT.md §7).

## 5. Post-audit corrections (AUD-V-6-001, 2026-12-04)

The audit upheld the vacuity result and the history-term conclusion but found one overstated identity. Changed in place:

| file | change |
|---|---|
| `research/knowledge/K6-B6-001-negotiated-congestion-pathfinder.md` | §2.4 bullet rewritten: α vs present price stated as **different objects** with four reasons (form: additive vs multiplicative; argument: constant vs occupancy-driven; TSP occupancy constant 2 ⇒ factor is the uniform constant `1 + pres_fac`; unit/consumer: per-edge vs per-vertex). §3 reading sentence corrected and now notes the `+1` makes the factor `1 + pres_fac`, not 1. §14 wording changed from "penalty iteration on degrees" to "static Lagrangian degree pricing". New `## Correction history` section with the offending sentences quoted verbatim. |
| `research/domains/B6-EDA-VLSI-physical-design.md` §3.1 | formula now shows `overuse = occ − capacity` and **`pres_cost = 1 + pres_fac·(overuse + 1)` applied when `overuse ≥ 0`**; table row (ii) restated; explicit correction paragraph added. |
| `research/knowledge/K6-B6-006-pathfinder-from-above-interface-reach.md` §2 Step 1 | one sentence added: a_v is a dual signal, not an occupancy price. |
| `research/routes/B6/REPORT.md` §2 table row (ii) and §4 item 4 | same correction; item 4 now says LKH does **not** have the present penalty. |

**Unchanged:** the probe command and artifact, 0/2 000 (eil101) and 0/46 (pr1002) σa-decreasing draws, the C3 control (91/117, 36/46), the odd/even-trail argument, R2's 0 ppm reason, the top-3 nominations and their priority scores.
