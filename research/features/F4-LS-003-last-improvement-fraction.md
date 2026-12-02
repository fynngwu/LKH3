# F4-LS-003 — Last-improvement fraction `L / T_cap` (offline descriptor of a run)

- **Type:** Feature
- **Route:** LS
- **Date:** 2026-12-02
- **Status:** measured descriptor (offline; not a causal in-run feature)

## Definition

`L` = trial index of the last strict improvement of the best cost within a run;
`f = L / T_cap`. Computable offline from the trace, or causally as
"trials since the last improvement / T_cap" (which is F4-LS-001 minus a stall
counter and is *not* an independent signal, E4-LS-003).

## Measured distribution (E4-LS-002, full `T_cap = n`)

median 0.17 (pr2392), 0.38 (nrw1379), 0.36 (u1817), 0.08 (d1291); max 0.94;
4/16 runs improve after 0.5. The distribution is heavy-tailed, so "improvement
stops at T/2" is a rough summary, not a law, and "improvement is exhausted in
the first 5 %" is false for 3 of 4 families.

## Use

Offline diagnosis of a run (how much of a run's trials are provably not going to
improve the final best) and a natural candidate for a **stopping** control
(O4-LS-001), not for steering.
