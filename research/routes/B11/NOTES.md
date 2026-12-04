# B11 notebook — signal/image processing, computational topology, bioinformatics (Round 6)

Started 2026-12-04. Route reopened after a startup-death in Round 6 wave 1.

## Plan (files written incrementally, in this order)

1. `NOTES.md` (this file) — written first.
2. `research/domains/B11-signal-topology-bio.md`
3. knowledge records `K6-B11-001..014` in `research/knowledge/`
4. hypothesis records `H6-B11-001..003` in `research/hypotheses/`
5. `research/routes/B11/REPORT.md`, `HANDOFF.md`
6. Append rows to `research/knowledge/INDEX.md`, `research/hypotheses/INDEX.md`

## Standing rule for this route

Every structural predictor is scored against **edge count** (|E|) as the null
baseline, never against "nothing". The route's own history:

- E5-A5-001: coarse reordering never improves a 2-opt optimum, p=1.14e-12.
- X5-A5-003: Laplacian spectral energy predicts repair cost *worse* than |E|.
- X5-A3-002: local loss estimators are provably blind to global structure.

So each record must answer: **why would this scalar beat |E|?** Acceptable
answers are (a) |E| is provably constant / near-constant on the instance class
in question, so the statistic carries residual information |E| cannot; (b) the
statistic is not a scalar summary of the tour but a *generator* of moves
(alignment, rearrangement, sweep) whose value is measured by output quality at
fixed budget, not by correlation.

## Probe budget

At most one probe, <=2 min, single process, OMP_NUM_THREADS=1, <=3 dev
instances, n <= 5000, no n x n matrix above 5000. No LKH runs.

## Log

- [13:08] Starting. Read AGENTS.md, charter, prior coverage, state, brief, templates.
- [13:12] Probe run 1: eil101 done 34.8 s; pr1002 still running at cap. Found and fixed a bug (`cut_level_rel` always None; the kNN-graph single-linkage can pass a requested component count in a merge of size > 1). Probe line count = 2 runs, both single-process, <=150 s each, n <= 1002; run 2 killed at 150 s with 1 instance complete. No further runs.
- [13:20] K6-B11-001 (0-dim persistence, deep-dive), K6-B11-002 (1-dim, deep-dive), K6-B11-003 (alpha complex, profiled) written.
- Sources fetched so far: GUDHI site, LICENSE (MIT), README, cubical/rips/witness/representations/graphical-tools manuals, Rips intro header, alpha complex doc; edlib README+LICENSE (MIT); parasail README+LICENSE.md (Battelle BSD-style, licence NOASSERTION per GitHub API); kepler-mapper README+LICENSE (MIT); api.github.com metadata for parasail.
- [13:32] K6-B11-004 (tour alignment/Edlib, deep-dive), -005 (parasail, profiled), -006 (clustering criteria, profiled), -007 (Mapper/Reeb, screened-out) written. Fetched Biopython README+license, persim README, kepler-mapper README+license, Flye README.
- Next: tour-rearrangement deep dive (unverified background for the reversal literature; exact 2-opt-is-reversal argument is ours and should be tagged [HYP]/[DOMAIN] carefully), skeleton deep dive (unverified), then short ones.
- [13:45] K6-B11-008..019 written (12 more records; total 19: 21 minus 2 renumber). Deep dives: 001,002,004,008,009 (all 5 carry fetched sources; 008/009 carry fetched sources for part and an explicit "## 9 Unverified background" for the rest).
- Corrections to balance the Score arithmetic: K6-B11-001 priority recomputed 12 -> 15; K6-B11-008 renumbering none. (Done in-file.)
- Next: 020 (flye already used in 010), so 020 = scikit-tda/persim diagram distances as MERGE acceptance criterion (fetched README), 021 = GUDHI cubical/periodic image of the tour as a CLASSIFY index (fetched manual). Then hypotheses + report.
- [14:05] Probe #2 (alignment merge) run: eil101 6 pairs, 21 s; align never beat best-of-8 random blocks. Artefact `probe_alignment_merge.json`.
- [14:10] Hypotheses H6-B11-001..003, INDEX rows, domain report (161 lines), REPORT.md, HANDOFF.md written.
- Audit: priority arithmetic re-checked on all 21 records (only 013 needed its stated sum fixed: 3 -> 2 matched the printed terms). Sections: 15 per record. Tags present in every K6 record. No DOI/arXiv id quoted anywhere. Sources fetched: 21 URLs (2 of them 404s recorded as such).
- Not done: pr1002 in probe 1 (timeout), any instance beyond eil101 in probe 2, rearrangement literature (unfetched by design), medial-axis/CGAL/Eigen/parasail/GitHub-license classification.
