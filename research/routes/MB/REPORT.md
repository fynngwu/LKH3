# M-B (math-geom) — REPORT, gen-3 partial block (2026-12-01 22:25)

## Integrity notice — retracted
I raised an "interpreter is broken" alert at 21:43. **It was my error** (Lead
verified; root cause documented: I substituted the wrong sign into my own
exact-arithmetic lemma and re-checked it against itself instead of against an
independent quantity). See `INTEGRITY-WARNING.md` (now a retraction + lesson).
Nothing in D-MB-001/T-MB-001 depended on the disputed numbers.

## Records written
* **D-MB-001** — definitions: tours (all-optima convention), proper crossing,
  2-opt, Gabriel lens, **β-lune** (exact integer inequality, `ast_1`/`ast_2`),
  β-skeletons, radial bound |ax| ≤ (3β/2)|ab| for lune members (proved, and
  the earlier β√2 claim removed).
* **T-MB-001** — uncrossing:
  * **(a′)** every optimal tour is crossing-free: the four-triangle
    law-of-cosines identity forces a strict improvement by one of the two
    reconnections. Proved.
  * **(a″)** the only non-strict case is the antipodal (mid-point) crossing,
    cost-neutral; "all optima crossing-free" proved modulo a terminating swap
    rule (stated as a sketch for the iterated claim only).
  * **(b)** non-crossing ⇏ 2-opt optimality; the sharp local statement (splice
    inequalities) recorded.
  * **(c)** explicit 8-point non-crossing but 2-opt-improvable tour —
    **verified** by `artifacts/verify_t_mb_001c.py` with exact integer
    crossing tests and exact `Fraction` bracketing (3413.137 → 2819.551).
  * **(d)** rounded integer TSPLIB distances can destroy uncrossing —
    **conjecture** (no instance yet).

## Analytic results ready (STEP 2)
**Sharp lens lemma, β\* = √2** — proof assembled (splice lemma in the lune
metric + the `C_ρ` four-point family; sup over ρ attained at ρ=3/4) but NOT
written as a record yet; the strict inequality at β=√2 needs the same
independent-quantity verification that (c) just got.

## Next
T-MB-002 (β\*=√2) → T-MB-003 (convex position) → L-MB-004 (order-k Delaunay)
→ STEP 4 exhaustive n≤12 → STEP 5 filter table.
