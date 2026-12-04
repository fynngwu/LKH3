# E6-B3-PROBE — Reduced-cost fixing and dominance at intermediate maturity (eil101, pr1002, u1k)

- **Type:** Empirical finding (probe)
- **Route:** B3
- **Date:** 2026-12-04
- **Status:** numerically-supported (probe; needs independent re-run on a clean checkout)
- **Regenerate:**
  ```
  OMP_NUM_THREADS=1 B3_ROUNDS=1 B3_REPAIR=0 B3_DESIGN_ROOTS=4 \\
    .venv/bin/python -m tsp.routes.r6_b3.probe_intermediate
  # raw (git-ignored): tsp/routes/r6_b3/data/probe_summary.json
  ```
  Code: `tsp/routes/r6_b3/probe_intermediate.py`. No LKH run; no timing comparison;
  one process; ≤ 175 s total on a loaded host.

## Question

Round 5 (`E5-A4-001`) proved the 1-tree lock/ban certificate sound but vacuous at
`c(T) = OPT`. The programme's sharpest open OR question is whether a *cheap bound or fixing
rule is non-vacuous during the first 10–30 % of the budget* (an intermediate-quality
incumbent). This probe answers it for the only bound class we have cheaply: the 1-tree.

## Design

- Incumbents: LKH tours on disk (reference quality), NN tours (+28 %), 2-opt descents
  (+8–12 %). Per instance.
- Prices: a **tour-free** subgradient master over the root-0 1-tree (Round-5's setting, the
  favourable one for fixing).
- A-priori quantities (the solver never sees the final tour):
  1. reduced costs `r_e` (Pagh, root-0 limit tree, root-0 threshold θ);
  2. capped-extension value `max_{e∈T} L(T \\ {e})` (L5-A4-001: bounds every tour that
     contains all but one edge of T);
  3. design (coefficient) bound locks, maximised over roots;
  4. seed domination: for each e∈T, replace e by a nearest-neighbour shortcut and test
     whether the resulting edge set's minimum 1-tree is already ≤ c(T).
- The comparison with `c(T)` is made after the fact and is reported, not used.

## Result

| instance | tour | c(T)/UB − 1 | μ/c(T) % | #{e∈T: r_e>0} | dominated | capped-extension max |
|---|---|---|---|---|---|---|
| eil101 | LKH | 0 | 11.29 | 2 | 101/101 | −7.4 % |
| eil101 | 2-opt ×3 | +8.3…+12.2 | 17.8–21.0 | 2 | n/n | −17.0…−20.3 % |
| eil101 | NN | +27.7 | 30.51 | 2 | 101/101 | −27.8 % |
| pr1002 | LKH | 0 | 12.82 | 2 | 1002/1002 | −12.6 % |
| pr1002 | NN | +27.8 | 31.79 | 2 | 1002/1002 | −31.6 % |
| u1k | LKH | 0 | 9.72 | 2 | 1000/1000 | −9.6 % |
| u1k | 2-opt k=1 | +8.6 | 16.84 | 2 | 1000/1000 | −16.7 % |
| u1k | NN | +28.3 | 29.63 | 2 | 1000/1000 | −29.5 % |

(Design-bound locks: 0 in every row. `μ/c(T)` is the root-0 Lagrangian gap.)

## Interpretation

1. **Negative for fixing.** No test locks a single tour edge, at reference quality or 28 %
   above it. The 1-tree gap (~10–13 % of c at this price quality) is an order of magnitude
   larger than the slack any such decision would need.
2. **Dominance is complete.** The *weakest* shortcut version of seed domination fires on
   n of n edges; stronger dominated-set members (T′-optimality, optimality-certificate
   languages) can only add edges, so a stronger dominance test cannot lock anything either.
   This is the bound-side statement matching the fixing-side one: on Euclidean 1-trees the
   incumbent is *systematically* dominated at every edge, which is exactly Round 5's
   "certificate is vacuous" in a form that does not depend on the optimality of T.
3. **The toehold is constant.** Exactly 2 tour edges have positive reduced cost, on all
   rows, at every quality. It is a sound "not provably optimal" marker (via
   `Σ_{e∈T} r_e = c(T) − Q`), not a locator — H6-B3-001 re-registers the locator test
   against this measurement.

## Threats to validity

- Prices come from a deliberately weak master (Round-5 setting); a better dual (LKH's
  α-ascent) has the same or larger `Q`, which can only *shorten* the gap by a percent or
  two — far from closing it. Not measured here.
- Dense `n×n` arrays cap n at 5000; n=10k needs a candidate-graph computation (K6-B3-006).
- `dual.one_tree` behaved inconsistently during this session (see the domain report's bug
  record); the probe wraps it, but an auditor must re-run on a clean checkout.
- Reference tours are used as the quality yardstick only; no algorithm evaluated here reads
  them.

## Relations

Extends E5-A4-001 to `c(T) > OPT`; sharpens its conclusion from "vacuous at OPT" to
"vacuous whenever the bound is a 1-tree at this quality". Feeds H6-B3-001 (locator),
H6-B3-002 (pool, which needs certificates that exist), and closes K6-B3-004's fixing.
