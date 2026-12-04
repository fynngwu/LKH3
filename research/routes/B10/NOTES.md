# B10 — working notebook (Round 6, ML / information retrieval / algorithm selection)

Live file. Written incrementally from the first line of the route (Round 6 lost one
route at startup; this file exists before any deliverable). A successor resumes here.

## Object of the route (what it is NOT)

- **NOT** candidate ranking inside LKH. `E4-RK-001` (admission saturated at k≥5, a
  uniformly random score admits 0.997–1.000 of the degree-2 ceiling) and
  `E4-AUX-001` (ordering at seed-noise level) are closed. Nothing in this route
  re-opens them.
- **IS** selection *across* a library of solvers/configurations (the `SELECT`
  module) plus the cost accounting of the selector itself (`BUDGET`).
- The distinction matters even though both are "learned scores": inside LKH the
  decision object is one edge per node, the ceiling is the degree-2 bound and it is
  reached at k=5. Across solvers the decision object is a discrete choice per
  (instance, budget) cell, the ceiling is `best-of-library` (a quantity we can
  compute from data), and nothing forces that ceiling to be near the single best
  fixed algorithm.

## Reading done (in order)

1. `AGENTS.md`, `research/ROUND6_CHARTER.md` (§0–§10), `research/domains/PRIOR_COVERAGE.md`
   §B10, `research/RESEARCH_STATE_ROUND6.md` (§4 item 4 is this route's job).
2. `research/routes/B10/BRIEF.md`, the three templates, `research/algorithm_eval_protocol.md`.
3. `research/routes/S1/NOTES.md` + `tsp/features/extract.py` (registry, cost classes A–D,
   44 `@_register` sites as of 13:10) — consumed, not re-implemented.
4. `research/empirical-findings/E4-RK-001-candidate-admission-saturation.md` (statement read;
   quoted only for "admission, not selection").

## The decision that shaped the route

The user's diagnostic question — *what is the ideal-selector upper bound over the
current library, and how much is reachable with ≤10 cheap features?* — can only be
answered from run data, so the first thing to do was **inventory `tsp/runs/`** rather
than survey the literature. The inventory (below) decided the report's shape: the
bound is computable on a small, honest slice, and *not* computable on the
{LKH, LKH-QUADRANT, LKH-DELAUNAY, EAX} trio the user named, for a structural reason
worth writing down (ex-post cell selection, absence of EAX at n>~11k).

## Run-data inventory (read this session, 13:00–13:20)

195 `meta.json` under `tsp/runs/`, in 7 families:

| family | path shape | cells | what it is |
|---|---|---|---|
| `lkh` | `lkh/<inst>/<budget>/seed<k>` | 3 | ad-hoc LKH smoke runs, 1 duplicate of `r1sched/p1_default` |
| `r1sched` | `r1sched/<tag>/<inst>/<budget>/seed1` | 91 | Round-1 scheduler grid: LKH configs, `seed1` only |
| `eax` | `eax/<inst>/<budget>/seed<k>`, `eax/param/...`, `eax/extras/...` | 53 | EAX runs, n ≤ ~1k–2.4k |
| `sd_dev_*` | `sd_dev_<config>/<inst>/<budget>/seed<k>` | 40 | Round-5 dev sweep: one LKH config each |

**This is a critical finding for the whole programme:** there is **no cell in which
any EAX run and any LKH run share an (instance, budget, seed)**. Every EAX
`cost_at_budget` in the tree is at n ≤ 2 392; the LKH grid at n ≥ 1 000 with ≥2 seeds
exists only as `p1_default` at 1 s.

## Plan (ordered)

1. (done) run-data inventory + comparability key definition.
2. (done) the only library slice with ≥2 seeds, ≥3 solvers, ≥3 distinct instances
   that is directly computable: `{p1_default, p1_quadrant, p2_delau_ip0,
   p2_alpha_ip0_mc10}` at n ∈ {1002, 2392, 3038}, budget 1 s, seed 1 — plus the
   `sd_dev_*` 10 s / 2-seed slice on 4 `d`/`fl`/`nrw`/`pr` instances
   `{alpha, quad, eax_mixed, eax_top1, kick}`.
3. Compute the ideal-selector bound under 4 selector classes (per-cell oracle,
   leave-one-instance-out greedy, single best fixed, feature-based) with the paired
   comparison the user asked for. Command + artifact recorded.
4. 12–16 K6 profiles, ≥5 deep dives, ≥half with fetched sources.
5. 3 H6 hypotheses; REPORT + HANDOFF; append INDEX rows.

## Log

- 13:08 route started. Read context files. `ls research/knowledge | grep B10` → no
  prior K6-B10 / H6-B10 IDs; namespace free from 001.
- 13:15 `tsp/runs` inventory above. Decided **not** to treat the user-named
  {LKH default, LKH QUADRANT/DELAUNAY, EAX} as the computable library: see above.
- 13:20 S1 has `tsp/features/extract.py` with cost classes A/B/C/D and 44 registrations,
  `TAXONOMY_ROUND6.md` and `F6-S1-*` not yet on disk. Ladder in the report therefore
  names feature *families* from the registry and defers per-feature timings to S1's
  `TABLE_ROUND6.md`.

- 13:35 probe run: `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b10.libsel_bound` →
  `tsp/routes/r6_b10/data/libsel_bound.json`. Headline numbers in REPORT.md §"The diagnostic answer".
  Key: single-best gap 195.9 ppm / LOIO 195.9 ppm (B1); 79.8 / 520.5 ppm (A1); winner flips with
  seed on 2 of 4 B1 instances; EAX–LKH cell overlap = 1 in the whole tree.
- 13:45 16 K6 records, 3 H6 hypotheses, domain report (247 lines), REPORT + HANDOFF written;
  INDEX rows appended (append-only). Not committed (Lead commits at block boundary).
- Successor: start at `HANDOFF.md` §Next actions step 1 — the library cells, not the model, are the
  bottleneck.

- 14:20 **Correction pass (AUD-V-6-001 / S2).** Five defects found: (1) "132 verified runs" was a row
  count, not cells — 195 meta.json → 132 verified → 56 cells (21 multi-entry); (2) `eax_lkh_overlap = 1`
  was a string-join artefact (EAX `u5000` vs LKH `u5k`; all EAX param variants collapsed into one entry)
  — real overlap **3 cells, 2 instances, single-seed**, old value withdrawn; (3) **0 cells** contain all
  of {default, QUADRANT, EAX} — the library does not exist, now stated plainly; (4) the "LKH-only spread
  445–1 468 ppm" mixed normalisers and included dominated `kick` — replaced by non-dominated spread
  371–4 350 ppm (B1) and per-entry seed range 0.00–1.14 %; (5) trial logs: 1 371 `trials.csv`, six
  columns only (`trial,time_s,cost,penalty,improved,prec`, `FindTour.c:86-96`) — instrument extension
  needed before any trial-content policy. Conclusion unchanged and stronger: gap 195.9 ppm vs floor
  987–2 649 ppm (ratio 0.07–0.20). Files corrected in place with `## Correction history`: domain report,
  K6-B10-001/003/004/011/015, H6-B10-001, REPORT, HANDOFF. Probe updated (`subsets`,
  `overlap_revised`) and re-run.
