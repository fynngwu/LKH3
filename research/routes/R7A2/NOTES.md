# R7A2 notebook (route A2, Round 7)

Appended as work proceeds. Earliest entries first.

- 10:25 Read BRIEF, charter, PRIOR_COVERAGE B4, `tourlib.py`. Ran
  `.venv/bin/python -m tsp.routes.r7_common.tourlib --selftest` -> **0 failures**.
- 10:26 Host load ~14.75 at 24 cores; single-core cells with `taskset -c 3` will be
  noisy, pins are stated in every table.

- 10:30–10:34 Implemented `tsp/routes/r7_a2/multiscale.py`: own `_contiguous_cut`,
  `hierarchy`, `contraction_stats`, `vcycle` (init = multilevel construction,
  coarse = contracted sub-metric solve, fine = per-fragment widen + 2-opt), plus
  `--bench` box.  Hand-computed 40-node stats pass; hierarchy partition/identity
  checks pass.
- 10:33 **Lead (user-level cap):** subagent concurrency capped at 3 — STOP new
  experiments, write HANDOFF, finish.  **No benchmark was run; no record minted.**
- 10:34 Final selftest status: 1 failure ("2-opt terminates at a 2-opt optimum",
  the check's own enumeration loop; instrumented max residual gain after the
  first descent is 0).  Instrumented V-cycle line on r7_clustered_150_s2:
  6235484 -> 550911 (fine-only 816375, 2-opt alone 466574, from-optimum
  coarse+fine 444838 with continues_tour=True) — shape consistent with the
  frozen-class prediction, **not a result**.
- Removed the "slide window back one" cutter heuristic: it violated the
  partition.  Removed the buggy duplicate `two_opt_descent`; `two_opt_fast` is
  the single 2-opt implementation for every arm.
- Budget used: < 5 CPU-min, single core, load 7–15 on a 24-core host.
