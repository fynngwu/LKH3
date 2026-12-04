# B9 — Handoff (Round 6 → Round 7 / block 2)

## Correction log

- **2026-12-04 — AUD-V-6-001 (H6-B9-002).** The audit found the probe does not identify "constant-offset artefact": it varies instance family, start state and n at once, never runs the zero-gain arm at scale, applies no offset, and its "ordering survives if P₀ ≤ 0.35" rule fires by equality (0.35 and 0.15 at n=1000) — degenerate. Corrected in place: H6-B9-002 Statement/Mechanism/Prediction/Falsification/minimal experiment rewritten as a **re-measurement proposal** (r5_a7 generator, zero-gain arm, tie-break control, equalised cap binding fraction, (P₀, p_better) reported as a pair), with a `## Correction history` quoting the old sentences; domain report §1 Arg 3, §5 and nomination 3 corrected (the improving tail p_better 0.35/0.15 is now reported alongside P₀); K6-B9-005 and K6-B9-016 wording limited to what the probe shows; REPORT.md updated. **The probe's cells are unchanged** (0/20 returns at n=1000 with a 13/20 and 17/20 cost-increase tail and 7/20, 3/20 improvements; 4/4 n=8 cells at P₀ = 1.00). Nothing else in the block is affected.

## State

- The route is **complete for block 1**: domain report, 16 K6 records, 3 H6 records, one probe (VALID), index rows appended. Nothing committed (Lead commits at the block boundary).
- Read first if you continue: this file → `REPORT.md` → `NOTES.md` (probe defect log) → `HANDOFF-probe` below.
- The route's position, stated once: **the field contributes budget organisation (variance, resampling, ensemble regime labelling) and null models; it does not contribute state variables.** Anything from B9 that proposes a state variable is the `C-MF-003` failure mode and must be refused before it is tested.

## Files

| file | what |
|---|---|
| `research/domains/B9-statistical-physics.md` | domain report (160 lines) |
| `research/knowledge/K6-B9-001-population-annealing-resampling.md` | deep-dive, nominated line |
| `research/knowledge/K6-B9-002-replica-exchange-tempering.md` | profiled (analogy-only) |
| `research/knowledge/K6-B9-003-cross-entropy-edge-distribution-sampler.md` | deep-dive |
| `research/knowledge/K6-B9-004-disconnectivity-graph-basin-hierarchy.md` | deep-dive |
| `research/knowledge/K6-B9-005-record-null-models-for-new-predictors.md` | deep-dive, gate |
| `research/knowledge/K6-B9-006-basin-hopping-record-restart-law.md` | deep-dive, ILS control |
| `research/knowledge/K6-B9-007` … `K6-B9-009`, `011`, `012`, `014`, `015`, `016` | profiled |
| `research/knowledge/K6-B9-010-eps-selective-tempering.md`, `K6-B9-013-metropolis-hat-sequential-selection.md` | screened-out |
| `research/hypotheses/H6-B9-00{1,2,3}-*.md` | PA budget, exit kernel at scale, null gate |
| `tsp/routes/r6_b9/probe_d_w_times.py` | the probe (do not re-derive; read its defect log first) |
| `tsp/routes/r6_b9/data/probe_d_w.json` | VALID artifact (3rd run) |

## Next actions, in order

1. **H6-B9-003 (null gate), ≤ 5 CPU-min, offline.** Re-score 2–3 Round-6 statistics (DG branch label from K6-B9-004, spectral elbow from K6-B9-012, PA family size from K6-B9-001) against T-MF-001's bag replay and a tie-preserving permutation on the existing u1k/c1k/pr2392 logs. Admission: p_replay < 0.01 **and** AUC_cond(held-out, controlling t) > 0.55. Report the count admitted (predicted 0 or 1).
2. **H6-B9-002 (exit kernel at n ≥ 2000), one bounded run — respecified by AUD-V-6-001.** Required design: (a) the `r5_a7` generator, not the probe's; (b) a `zero_gain` arm at every n; (c) a tie-broken descent control; (d) the cap's binding fraction equalised across arms (an uncapped calibration arm); (e) report (P₀, p_better) as a pair with exact binomial CIs. The old plan (re-run `probe_d_w_times.py` at n=2392 with a single double-bridge arm) is **withdrawn** because it cannot compare two exits. If a like-for-like run is needed, start from the below and add the missing arms: cells at n = 2392 with the same generator but **the harness's own point files** — `tsp/instances/generated/u5k.tsp` (seed 12) or `c5k.tsp` (seed 14) are the smallest harness points at n ≥ 2000, but a 60-move numpy descent at n=5000 will be slow; alternatively use `data/raw/tsplib/pr2392.tsp` and read its exact `EUC_2D` nint distances instead of re-rounding. Add the tie-broken descent as the negative control. Success: P₀(db) ≤ 0.35 and P₀(zero_gain) < 3·P₀(db).
3. **H6-B9-001 (PA at fixed budget), 40 CPU-min,** only after 1. Needs the pull-back hook: verify that the LKH trial exposes a new-unique-optimum event (`vendor/lkh3-official/SRC/`, `Run`/`BestTour`/`Backbone` paths). If it does not without changing trial semantics, the prototype is void (kill criterion 3).

## Probe: read before re-running

The probe had **two invalid runs** before a valid one, both at the bottom of the stack:

1. `build_d` set the diagonal to +inf then rounded `inf*scale` to 0 → every diagonal 0; tour cost = 0.
2. The k-neighbour descent maintained a vertex→position array but updated it only after Or-opt moves, so 2-opt deltas after the first accepted 2-opt move used stale positions; "descent" raised cost (c(T0) = 2 at n=1000).

Fix that made it valid: `set_pos(tour)` after *every* accepted move; a post-hoc check that the descent terminates with 0 negative candidate gains and best Or-opt delta 0; `tour_cost` recomputed from the tour (not accumulated). **Any successor probe must carry the same two checks** — they are what caught both defects.

## Open questions this route could not close

- Is the n=8 P₀ = 1.00 of the probe universal for random n ≤ 9, or a property of its generator? (E5-A7-002 found 7 non-degenerate of 36 groups, so it is generator-dependent; this route did not reproduce its generator.)
- Does P₀(db) at n ≥ 2000 stay ≈ 0 or recover? The probe's n=1000 cells suggest ≈ 0; the pre-registered branch is untested.
- Is there any regime where `C-MF-002`'s N_eff > 1.5 (where tempering/PA have room)? K6-B9-014's experiment proposes B = 2 s; untested.
- Does the LKH trial expose a new-unique-optimum event without a source change? Unverified in this block (no LKH runs).

## Caveats for whoever cites this route

- The only [MEASURED] number is the probe's; everything else is [LIT], [DOMAIN], [HYP] or [LIT-UNVERIFIED].
- MT-EAX (arXiv 2608.12772) carries "Plan not to publish the article"; its erosion/starvation claims are preprint claims.
- The DG paper's code is stated public but no URL/licence was verified; do not vendor.
- CEoptim is GPL (>= 2.0) — not vendored, not linked; cited only.
- No LKH run, no timing benchmark, no reference tour input was used by this route.
