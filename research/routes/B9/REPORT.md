# B9 — Route report (Round 6)

- **Route:** B9 — statistical physics, probability, complex systems
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Produced:** `research/domains/B9-statistical-physics.md` (160 lines); K6-B9-001 … K6-B9-016 (16 records, 6 deep-dive, 9 profiled, 1 screened-out, all 15 sections); H6-B9-001 … H6-B9-003; this report + `HANDOFF.md`; one probe.
- **Probe:** `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b9/probe_d_w_times.py all` — 24.8 s, single process, dev instances u1k/c1k plus n=8 generators. Artifact [probe_d_w.json](<../../../tsp/routes/r6_b9/data/probe_d_w.json>) (status VALID, 3rd run). It decided the ranking between H6-B9-001 and H6-B9-002 and produced the report's only [MEASURED] result.

## 1. What the route delivered

| deliverable | file(s) | notes |
|---|---|---|
| domain report | `research/domains/B9-statistical-physics.md` | 160 lines within the 150–300 band; §1 four arguments, §3 six deep dives, §7 five rejections, §8 14 fetched URLs, §9 twelve [LIT-UNVERIFIED] items |
| technique profiles | `research/knowledge/K6-B9-*` (16) | deep dives: PA-resampling, CE-sampler, DG-basin-hierarchy, record-null, basin-hopping-restart, landscape-smoothing |
| transfer hypotheses | `research/hypotheses/H6-B9-*` (3) | PA at fixed budget (14), measured exit kernel at scale (15), null gate (17) |
| index rows | appended to `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md` | append-only |
| probe | `tsp/routes/r6_b9/probe_d_w_times.py` + `data/probe_d_w.json` | 24.8 s |

## 2. The one measured result and what it changes

**Claim.** At n = 1000 (nint, symmetric, generated) a single double bridge followed by a ≤ 60-move 2-opt/Or-opt descent **never returned to the starting local optimum** (P₀ = 0/20 on u1k and 0/20 on c1k) and *increased* cost in 13/20 and 17/20 seeds; three bridges gave P₀ = 0/20 and cost increase in 20/20. On the same generator at n = 8, P₀ = 1.00 in 4/4 cells for double bridge, zero-gain and both γ=3 variants.

**Why it matters — corrected after AUD-V-6-001.** E5-A7-002's operator table (double bridge P(same) = 0.124, zero-gain 0.553) is the programme's only measured "which exit operator is better" comparison, and it is cited as the control by H6-B6-002, H6-B6-003 and H6-B7-003. The probe does **not** contradict it: the probe varies instance family, start state and n together, runs no zero-gain arm at n=1000, and applies no constant offset, so it is a different experiment from E5-A7-002; its n=8 cells fall in E5-A7-002's degenerate class (item 4, P(same) = 1.000). What the probe does show is that on one fixed 60-move cap the single-double-bridge kernel is **not scale-free** (P₀ = 0/20 at n=1000, returning with p_better 0.35 on u1k and 0.15 on c1k), so the E5-A7-002 values cannot be extrapolated to n ≥ 2000 without a like-for-like re-measurement: r5_a7 generator, zero-gain arm, tie-break control (H6-B9-002). The programme should treat 0.124/0.553 as an n ≤ 9 fact, not as a scaled control.

**What is not measured.** The pre-registered n ≥ 2000 branch (the probe ran out of its own time cap before pr2392); the nint distance in the probe uses a different generator from the harness (`tsp/instances/generated/` seeds 11/13 give u1k/c1k points; the probe regenerates points from the same seeds but its own normalisation, so the instances are *not* byte-identical to the harness's). Both are stated in H6-B9-002's experiment and must be fixed there.

## 3. How the route fits the negative history

| history item | how B9 fits it | where |
|---|---|---|
| `mf-inf` record-order law not established; age verdict not established | no new hazard law is proposed; the only use of records is the null protocol | K6-B9-005, H6-B9-003, report §3.4 |
| `C-MF-002` replica overlap (sample description) | ensemble statistics used only as a *regime label* (which budget has diversity), never as a ranker | K6-B9-014, H6-B9-001 Blockers |
| `C-MF-003` age not a state variable | state-variable proposals rejected at field level (report §7, "state vs allocation") | report §7 |
| `md-dyn` basins, K(n), barriers | exact barriers cited, never recomputed; the DG record is *sampled* and its read-out is a kick label | K6-B9-004 |
| T5-A7-001 / E5-A7-002 return probabilities | **not** re-read (AUD-V-6-001): the probe is a different experiment; the 0.553/0.124 numbers stay n ≤ 9 facts until a like-for-like n ≥ 2000 measurement | H6-B9-002 |
| E5-A5-001 coarse structure empty at 2-opt optima | used as the *prediction* that DG/CE features must be computed on plateau labels, not coarse costs | report §5, K6-B9-008 |
| EAX population, O(n²), no equal-quality win | every population record states its escape (variance, not search) and its memory (O(Rn), not O(n²)) | K6-B9-001 §3/§15, H6-B9-001 Blockers, K6-B9-001 report §2 |

## 4. Top-3 nominations

1. **H6-B9-003 — null gate (prio 17).** Cheapest decisive experiment in the route: ≤ 5 CPU-min offline, no LKH runs. It decides admission for the other two and for the external PERTURB hypotheses. Expected value: prevents a Round-7 repeat of M-F's history with a new feature name.
2. **H6-B9-001 — population annealing at fixed trial budget (prio 14).** The only proposal in this route that names a mechanism LKH lacks (variance control through resampling) and whose EAX rebuttal is explicit (crossover ≠ weighted kill; O(Rn) memory). 40 CPU-min to a decisive answer.
3. **H6-B9-002 — measured exit kernel at scale (prio 15).** Not a solver proposal but a *control repair* for three external hypotheses; the probe already shows the direction, and it costs one bounded run to make it decisive at n ≥ 2000.

## 5. Rejected (with reasons, one line each)

- **Ant colony as a constructor** — pheromone is a static α replacement; no measured mechanism distinguishes it; best reported TSP results are at 100k–200k nodes where LKH's candidate machinery dominates (report §7).
- **EPS / selective tempering (K6-B9-010)** — no fetched source; screened out as unverifiable.
- **Metropolis-hat selection (K6-B9-013)** — duplicates B10/S2's selection surface; no version library exists.
- **Threshold accepting / SA as an outer loop** — an acceptance rule, the weakest measured surface.
- **Spectral stagnation detector** — competes directly with `H6-B8-003`; S2 should merge them.

## 6. Could not be verified

- PA's claim that it is "comparably efficient to PT" is from the fetched abstract and §I; no TSP context exists and none was found.
- The DG sampling implementation is stated to be public in the fetched paper, but no repository URL or licence was found in the text read; no repository is cited.
- No Python CE package was verified (PyPI `ceoptim` returned 404); the R package CEoptim 1.3 is GPL (>= 2.0) per its DESCRIPTION.
- AUD-V-6-001 (2026-12-04) corrected H6-B9-002 and §1 Arg 3 of the domain report: the probe is not a test of E5-A7-002. The measured cells are unchanged; the inference is replaced by a re-measurement proposal.
- MT-EAX's "generation 200 erosion" and population starvation are from its abstract/PDF. That paper carries the comment "Plan not to publish the article"; its results are therefore cited as a *preprint's claims* [LIT] and no result of block 2 may rest on them alone. This caveat is repeated in H6-B9-001's blockers and in the HANDOFF.
EOF_PLACEHOLDER
