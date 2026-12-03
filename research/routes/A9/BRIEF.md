# A9 BRIEF — Minimal ACC prototype (only after wave 1 tools exist)

**Rule: build the smallest mechanism that can be wrong in a checkable way, then
add one module at a time and ablate it.**

**The pipeline to prototype (v0, exact, small n only)**
1. take an incumbent `T` (from exact descent, not from a reference optimum);
2. choose a partition of `T` into path blocks (several policies: fixed length,
   lowest-loss greedy, error-threshold);
3. build the compressed instance: blocks → supernodes with two ports, exact
   coarse solve by the subset DP (`solve_ports`, `k ≤ 15`);
4. restore (identity) and verify feasibility + cost independently;
5. unfreeze the worst blocks (indicator from A4/A3), re-solve the coarse problem
   restricted to the unfrozen region, iterate;
6. optional: joint exchange (A6) on the unfrozen region.

**What must be measured (exact, n = 10..20 via Held–Karp ground truth)**
- compression rate (vertices eliminated) and the *achieved* total cost;
- the compression loss actually paid (coarse optimum − unrestricted optimum,
  computed exactly for n ≤ 14 by Held–Karp DP);
- how much of the loss the unfreezing loop recovers, as a function of budget;
- ablations: fixed-length vs error-driven partition; with/without C2 (loss
  accounting); with/without adaptive unfreezing; static hierarchy vs dynamic.
Each configuration must beat its *matched control with the same number of coarse
solves*. A module with no contribution gets deleted, and the deletion is written
into the report.

**Non-negotiable**
- Reference optima are used only to *score*, never to steer.
- Equal-count comparisons (number of exact coarse solves), not equal wall time,
  until the Lead schedules a timing run.
- Every reported number must be reproducible by one command.

**First concrete deliverable (block 1):** a runnable prototype
`tsp/routes/r5_a9/acc_v0.py` on n = 10..14 with a results table, plus a clear
statement of which part of ACC is doing the work and which is inert. Write
`ALG5-A9-001` only if the mechanism survives its own ablation; otherwise write a
Negative Result record naming the failing assumption.
