# HANDOFF — GE (geometry & candidate-edge feature discovery, Round 4)

**Status:** continue
**Generation:** ge (gen-1) → successor
**Last updated:** 2026-12-02 18:12 (+08:00)
**Context trigger:** ~30 % context on a long response; block question answered to
the depth the instruments allow.

## Correction (2026-12-02 18:16)
R6 (tail composition 0/0/0) supersedes the R5 mechanism described below; the
E4-GE-002 addendum carries the corrected conclusion.

## Current mathematical problem

Which local geometric invariants beyond distance rank and Delaunay membership
separate tour edges from non-tour edges **conditionally on α**, and can any of
them be a sound predicate or a cheap scoring term? Answer reached: no geometric
member of the tested family is sound (X4-GE-001, L4-GE-001); conditionally, only
RNG-lune emptiness has a stable effect (+0.26 tour rate, 9/9 instances), while
hull-visibility and in-circle-long-edge are falsified as positive signals.

## Established definitions and results

| ID | one-line | status |
|---|---|---|
| D4-GE-001 | double-disk lune `L_β`, nesting in β, distinction from D-MB-001's centre-moving family, `vac > d√(β²−1)` | proved (definition) |
| L4-GE-001 | no constant-rank / reach bound for optimal-tour edges; the intended $d_2$-domination lemma is **refuted** (17–28 % of tour edges lie outside the 2-NN reach; rank distribution table) | refuted + elementary survivors |
| X4-GE-001 | X-MC-001's unique 8-pt optimum (cost 2448) has an edge whose β∈[1,2] lune is non-empty; tour-edge β-blocked rates per instance table | proved |
| E4-GE-001 | lune occupancy is not a Delaunay proxy: 26–41 % (β=1) / 41–50 % (β=√2) / 42–60 % (β=2) of DT edges are lune-blocked; lune AUC not monotone in β (subset-aggregate effect) | EMPIRICAL |
| E4-GE-002 | α-decile conditional residuals on 9 dev instances: lune2 (RNG) median +0.258 (9/9), lune1 +0.138, circ_r +0.068; vis_gap +0.004 (FALSIFIED), L_geo_over_d1 −0.060 (9/9 negative). α tail is tour-edge free (0/0/0); α "inversion" in the far band is an artefact of LKH-generated reference tours — on pr1002/d1291 (independent optima) every tour edge has α rank ≤1 | EMPIRICAL incl. one artefact retraction |
| F4-GE-001..007 | feature catalogue: rng-lune, gabriel/√2 lune, circumradius ratio, visible-polygon vacuum, NN fan, kNN rank, α | mixed |

Files: `research/definitions/D4-GE-001-*`, `research/lemmas/L4-GE-001-*`,
`research/counterexamples/X4-GE-001-*`, `research/empirical-findings/E4-GE-001-*`,
`E4-GE-002-*`, `research/features/F4-GE-00[1-7]-*`.

## Unproven conjectures

- **No sound constant-k proximity family contains the optimum** (refuted for
  lune β≤2 and order-2 Delaunay; no candidate known). Smallest decisive test:
  search for an optimal-tour edge outside $k$-skeleton for growing $k$ on
  n ≤ 12 exact instances (needs Lead-approved exact solves).
- **The α-inversion in the far band is itself a lever**: only 0.1–4 % of
  rank ≥ 8 edges are tour edges, yet their α is *large*. A rule that *raises*
  such edges' priority is the untested counterpart of the tail tie-break.

## Exact position of current proof/derivation

X4-GE-001 and L4-GE-001 are complete (arithmetic + exhaustive/Held-Karp
optimality). E4-GE-002 is numeric and dev-only. Nothing needs a hard step.

## Known counterexamples and failed methods

- X4-GE-001 (lune not necessary). L4-GE-001 (rank filter unsound).
- Falsified features: `vis_gap` (visible-polygon vacuum), `vis_occ` (saturated),
  `L_geo_over_d1` as *positive* signal. Pre-registered P1 was trivially met via a
  length artefact — do not reuse "AUC > 0.6" as a claim of new information.

## Main mathematical obstacle

LKH already encodes the useful geometry in α; every geometric family I tried is
either (i) a monotone function of rank/α (no new information), or (ii) an
indicator whose conditionally-uninformative mass dominates its informative mass.
Breaking this needs either *pairwise* (not single-edge) predicates (the only ones
proved: T-MB-005 uncrossing, β≤√2 centre-moving splice for pairs) or a
*distributional* (per-instance calibrated) score rather than a fixed predicate.

## Next concrete mathematical questions

1. Paired predicates: does the admissible-pairing uncrossing test (T-MB-005)
   prune *moves* (not edges) with acceptable loss? Count, on dev traces, what
   fraction of LKH's improving moves are uncrossing-certified.
2. Calibrated score: fit `P(tour | α, lune2, radius, fan)` per instance with a
   3-parameter logistic, distil to a table, and measure top-2-slots recall vs α
   (offline, cheap, no solver queue needed).
3. Replication of E4-GE-002 on the RK route's independent feature pipeline.

## Must-read files and knowledge IDs

`research/agents/R4/ge/REPORT.md` (R0–R5 incl. the numpy hazard), E4-GE-002,
X4-GE-001, L4-GE-001, X-MC-001, D-MB-001 (terminology only), charter §2/§5/§6.

## Running experiments and how to resume

None running. Rebuild data:
`for I in pr1002 d1291 ...; .venv/bin/python tsp/routes/r4_ge/make_dataset.py --instance $I --tour <ref> --out tsp/routes/r4_ge/data/ds_$I.npz`
(≈ 3 s at n=1k, 60 s at n=2.4k; caches in `*_cache.npz`). Then
`PYTHONPATH=. .venv/bin/python tsp/routes/r4_ge/stratify.py tsp/routes/r4_ge/data/ds_*.npz`.
Reference tours: `tsp/routes/r4_ge/data/ref/` (LKH 20 s, labelled near-optimal).

## Resource / coordination notes

- **Instrument hazard:** `.venv` numpy 2.5.5 here rejects fancy-index values ≥
  `len(1-D array)` (silently partial stores), and a chunked kNN was corrupted
  (REPORT R0, repro `/tmp/nt2.py`). Use scalar/row-wise loops. M-B's Round-3
  "sandbox Python computes silently wrong results" warning is **corroborated**.
- Shared host load 1.3–6; runs were pinned to cores 5–13, no timing claims made.
- All LKH reference runs are ≤ 20 s each; total ≈ 3 min of CPU in this block.

## Recommendation to successor

Continue with question 2, but **not** as a tail tie-break: R6 shows the α tail
of the candidate net contains zero tour edges on all 9 dev instances, so the R5
mechanism is withdrawn. The live lever is head re-ordering / list compression.
Hand question 1 (paired predicates) to M-B/MF.
