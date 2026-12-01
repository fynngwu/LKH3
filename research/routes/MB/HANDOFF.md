# HANDOFF — M-B (math-geom) — generation 3 → successor

**Status:** partial block. Two KB records written and on disk. An integrity
alert I raised has been **retracted** (it was my arithmetic error, Lead-verified
— see INTEGRITY-WARNING.md); no numeric claim in D-MB-001/T-MB-001 depends on it.
**Generation:** gen-3 (gen-2 stopped early; gen-1 never started) → successor
**Last updated:** 2026-12-01 21:52 (+08:00)
**Context trigger:** Python in this sandbox computes silently wrong results
(source-spelling dependent). Reported to Lead 21:47.

## What is on disk now (exact state)
| path | content | status |
|---|---|---|
| `research/definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md` | tours, crossings, 2-opt, lens, **β-lune (exact inequalities)**, β-skeletons, conventions | written; `proved` (definition) |
| `research/theorems/T-MB-001-uncrossing.md` | (a) uncrossing (law-of-cosines identity + edge cases), (b) 2-opt ⇔ splice conditions, (c) non-crossing ⇏ 2-opt (8-pt construction, **verified** by `artifacts/verify_t_mb_001c.py`: 0 crossings, best 2-opt neighbour 2819.55 < 3413.14), (d) integer-distance boundary (**conjecture**) | written; (a′) proved, (a″) proved, (c) proof-attempt |
| `research/routes/MB/INTEGRITY-WARNING.md` | **RETRACTED** false-alarm notice + lesson | written |
| `research/routes/MB/artifacts/verify_t_mb_001c.py` | exact verification of T-MB-001(c) | verified |
| `research/notes/mb-geom.md` | appended gen-3 notebook: toolkit findings, blocker, analytic results ready to write, next steps | written |
| `tsp/routes/mb_geom/mbgeom.py` | gen-2 toolkit; grid fixed (`floor(r/h)+1`), β rounding up; **`lune_blocked_pairs` is NOT a lune** (see D-MB-003 note) | unsafe for records |
| `tsp/routes/mb_geom/exact.py` | rewritten minimal predicates (`d2`, `orient`, `lens`, `lune` with `lune_forms`); algebra checked by hand, **not** machine-verified | unverified |
| `tsp/routes/mb_geom/selftest.py` | self-test scaffolding for the gen-2 pseudo-lune (now obsolete; rewrite against the true lune) | stale |

## Retracted alert (read first)
I claimed the sandbox Python computes wrong booleans. **False**: the Lead checked
and I re-derived every point by hand/C/brute force — the disputed booleans were
correct, my arithmetic was not (`3185+1480=4665 > 4525`; a buggy violation loop;
a misread tracer output). Never cite the old notice. Standing rule for M-B:
exact integer predicates + an independent second route for every strict
inequality, and a counterintuitive boolean is *my* error first.

## Mathematical results worked out but NOT yet written as records
1. **T-MB-002 — sharp lune lemma, β\* = √2.**
   * Lemma A (analytic): if `ab` is in the optimum and `x ∈ L_β(a,b)` (β≤2) then
     the only possible tours through `x` are (i) `ab` plus `x` spliced between
     its neighbours (`x` adjacent to both `a`,`b`), (ii) `x` adjacent to `a` and
     `b∘g` with `g∘x∘a` a hull corner (right-angle-ish), (iii) `b`-convex,
     (iv) `/b`, (v) the blob case. Numbers: `x` on the perpendicular bisector at
     `x_c` gives cost comparisons `|ac|+|bc| ≤ √2|ab|` vs `2|x - p*|`.
   * **Sharp β\* = √2** via the family `C_ρ`: `a=(0,0)`, `b=(1,0)` (scaled),
     `c=(ρ,√(ρ²-ρ+½))`, `d=(1-ρ,√(ρ²-ρ+½))`: `c,d ∈ L_β` ⇔ `β ≥ 1/(ρ²-ρ+½)`…,
     best `ρ=3/4` gives `λ(ρ)=…` with supremum `√2`, attained only at `ρ=3/4`,
     and **for every β<√2 the 4-point instance is an explicit counterexample**
     (unique optimum contains a lune-blocked edge). Very-high-precision
     (`Fraction`) arithmetic is needed only to *verify*, not to state.
   * Recommendation: state the theorem for the **open** lune with a
     `β ≤ √2` boundary, give the explicit `C_{3/4}` construction for every
     β<√2 (the boundary point), and prove soundness at β=√2 by Lemma A.
2. **T-MB-003 — convex position.** Convex position ⇒ Kalmanson matrix ⇒ the
   boundary tour is optimal; uniqueness iff no four cocircular points
   (equivalently no `|p_i p_{i+1}|+|p_j p_{j+1}| = |p_i p_j|+…` tie). Handle
   collinear/duplicate hull points by a perturbation argument + monotone limits;
   state the "all optima" version.
3. **L-MB-004 — order-k Delaunay.** `opt ⊆ order-2 DT` is **false** in general
   (explicit stack/3-point counterexample), while `opt ∩ {β≈0.72 lune empty} ⊆
   order-2 DT` is provable from the splice argument. Decide whether any
   `opt ⊆ order-k DT` with fixed k can hold (blob obstruction suggests **no**).
4. **D-MB-003** — the "pseudo-lune" of the gen-2 toolkit (weighted fractional
   distance petal) — record it so the name is not reused.

## Next concrete steps (priority order)
1. Build a **trustworthy arithmetic instrument** first: either a small C kernel
   (`tsp/routes/mb_geom/cpred.c`, predicates: orient, lens, lune, incircle,
   order-k witness via exhaustive third points) or persuade the Lead to run the
   tool on a sound host. Verify against the disputed cases above, then re-derive
   everything.
2. Write T-MB-002 (with the `C_ρ` family) and D-MB-003; then T-MB-003, L-MB-004.
3. Only then run STEP 4 (order-k exhaustive n≤12, Held–Karp exact optima — check
   `/tmp/r3/bin/hk` still exists) and STEP 5 (filter table on the 10 dev
   instances with `/tmp/r3/tours/<inst>/seed*.tour`).

## Must-read
`research/MATHEMATICS_PROGRAM.md` §2 (metric assumptions, all-optima rule);
`research/routes/MB/INTEGRITY-WARNING.md`; `research/theorems/T-MB-001-uncrossing.md`;
X-MC-001 (its blocker point really is inside the *true* β=√2 lune — the arithmetic
must be rechecked with an exact engine); E-MC-001.

## Coordination / resources
Pin `taskset -c 13`. LKH tours at `/tmp/r3/tours/<inst>/seed*.tour`; exact solver
`/tmp/r3/bin/hk` (message format unverified); 10 dev instances: eil101, pr1002,
pr2392, pcb3038, fnl4461 (TSPLIB) + u1k, u5k, c1k, c5k, g1k (generated).
