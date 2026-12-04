# B4 HANDOFF — numerical mathematics / multiscale (Round 6)

## State
Round-6 block 1 deliverables for B4 are on disk: 15 knowledge profiles, 3 hypotheses,
domain report, REPORT.md, index rows. No probe number is claimed (see REPORT §5). No
commit made (Lead commits at the block boundary). One live agent, `b4-multiscale2`.

## What the next agent should do, in order
1. **Re-run the probe, or kill it.** `OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.coarsezero --selftest`
   then `... --json <path>` (two n=9 instances, ≤ 2 min). If it completes, read
   `p0`, `worst`, `p` per family. If it is still empty-output, treat as broken tooling and
   re-implement the census top-down from `E5-A5-001`'s `tsp/routes/r5_a5/census.py`, which
   is known to work — do not cite any number until a second party reproduces it.
2. **H6-B4-001 concentration check (no LKH patch).** Take `R4_TRIAL_FILE` logs from an
   existing `vendor/builds/r4-src/LKH` run on `c1k`/`c5k`/`m5k`; bucket trials by the tour
   segment they touched; compute Dörfler concentration of the segment score vs uniform.
   Kill the hypothesis if flat. This is the cheapest decisive test in the route.
3. **H6-B4-002 T1.** Property-vs-law contrast (see REPORT §3). Needs only enumeration; use
   `local.neighbours_exhaustive(k=3)` from the 2-opt-optimal tours (never
   `local.three_opt_moves`, documented incomplete in `X5-A5-002`).
4. Only then T2 (LKH arms) and H6-B4-003 (needs LKH trial logs anyway).

## Open questions
- Is `g_coarse = 0` at 2-opt optima implied algebraically for *any* partition? (= T1).
- Does the port-table move escape S1? It does not (S1 is closed under fixed block sets);
  so T2 can only win inside S1 — state that before spending CPU on it.
- Does the cycle-length profile of `T Δ T'` predict repair cost better than edge count?
  (X5-A5-003's own successor; K6-B4-013 uses it as a descriptor.)
- Is "segment defect concentrates" a property of instances or of maturity?

## Careful points
- `E5-A5-001`'s zero is about **cluster-reorder with fixed internal orders**. Do not quote it
  against port move sets; do not quote it as a law either.
- The standing negative "time-budget scheduling of LKH trials" is a *clock* scheduler; the
  allocator here is a *region* allocator. Keep that distinction in every write-up.
- `T5-A2-002(3)` free-port defect is the known obstruction to exact prolongation.

## Files
`research/domains/B4-numerical-multiscale.md`; `research/knowledge/K6-B4-001..015-*.md`;
`research/hypotheses/H6-B4-001..003-*.md`; `research/routes/B4/{NOTES,REPORT,HANDOFF}.md`;
`tsp/routes/r6_b4/{__init__,coarsezero,probe_run}.py`.
