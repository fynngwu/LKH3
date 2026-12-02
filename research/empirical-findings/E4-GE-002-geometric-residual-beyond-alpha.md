# E4-GE-002 — Beyond distance rank and α: only RNG-lune emptiness carries stable conditional signal

- **Type:** Empirical Finding
- **Route:** GE
- **Owner:** ge (Round 4)
- **Date:** 2026-12-02
- **Status:** numerically-supported (EMPIRICAL); one hypothesis FALSIFIED (`vis_gap`)
- **Strength:** numerical
- **Provenance:** [ORIGINAL] measurement; features listed in `research/features/F4-GE-*`.
- **Review:** unreviewed
- **Dependencies:** [D4-GE-001](../definitions/D4-GE-001-lune-indicators.md),
  [L4-GE-001](../lemmas/L4-GE-001-local-optimality-domination.md) (no sound rank
  filter), [E4-GE-001](E4-GE-001-lune-ordering-not-delaunay.md),
  LKH `GenerateCandidates.c` (α), `CreateQuadrantCandidateSet.c` (kNN/Q steps).

## Statement

Setup: per instance, the candidate net $G_{10}$ (10-NN, undirected) $\cup$ Delaunay
gives 5.4k–14.9k candidate pairs; positives = reference-tour edges inside it
(recall 99.8–100 %; the only miss in the suite is a generated clustered instance,
edge of geometric length 24 060 vs nearest-neighbour distance 2 009, an island
connection — see D4-GE-002's scope note). Controls are the remaining candidates.
Measure **conditional residual**: within each α-decile of the candidate set,
$\mathrm{rate}_{\rm hi}-\mathrm{rate}_{\rm lo}$ = P(tour | upper half of the
feature) − P(tour | lower half), averaged over deciles with support.

1. **The largest stable conditional signal is the RNG ($\beta=2$) lune-empty
   indicator.** Median over 9 dev instances **+0.258**; range +0.059 (grid g1k)
   to +0.368 (fl1400); positive on 9/9.
2. **The $\beta=1$ lune indicator** (Gabriel-outside) gives median +0.138
   (range +0.012…+0.219), also positive on 9/9 but smaller.
3. **The circumradius ratio** `circ_r` (= max over the 10-NN of
   $|px|/|pq|$ around an endpoint, a measure of whether $pq$ is a *long*
   nearest-neighbour edge) gives median +0.068 (9/9 positive).
4. **FALSIFIED — the convex-hull visible-polygon vacuum** (`vis_gap`, distance
   from the edge to the nearest visible hull vertex): median +0.004; sign flips
   across instances; FALSIFIED as a predictor. (`vis_occ`, its saturated
   indicator, is 1 for >96 % of candidate pairs — also useless.)
5. **FALSIFIED as a positive signal — the Delaunay in-circle ratio**
   `L_geo_over_d1` (edge length relative to the circumradius of the triangle with
   the *nearest* neighbour): median **−0.060**, negative on 9/9. Once α or
   distance rank is held fixed, "edge longer than the NN circumradius" predicts
   *non-tour*, not tour.
6. **Marginal AUCs are dominated by length/rank and must not be quoted as
   geometric discoveries**: unconditional AUCs are `knn_rank_min` 0.94–0.95
   (inverted), `dt_len_ratio` 0.93, `anti_alpha` 0.93–0.95, `circ_r` 0.92–0.95,
   lune indicators 0.86–0.90. The deliberate pre-registered P1 (in-circle ratio
   AUC > 0.6) is thus true but *uninformative*; see the Report's R1.

## Assumptions

Labels from reference tours: pr1002, d1291 (TSPLIB optimum tours); nrw1379,
fl1400, d1655, pr2392 (LKH-3.0.6 `RUNS=1 SEED=1 TIME_LIMIT=20`, lengths
56 643 / 20 164 / 62 128 / 378 032 vs published optima 56 638 / 20 127 / 62 128 /
378 032); u1k, c1k, g1k (generated dev instances, LKH tours identical over 3
seeds). **None of the seven is a certified optimum**; the two TSPLIB tours are.
Geometry in float; labels in integer TSPLIB weights. 9 instances, one reference
tour each — no seed replication, no test-split use (dev only).

## Motivation

The charter's question is which local geometric invariants separate optimal from
near-optimal tour edges **beyond** distance rank and Delaunay membership, and
whether one can become a cheap scoring term. Features that only re-express rank
cannot help a solver that already ranks by α. The conditional residual is the
honest measurement.

## Derivation

For a feature $f$ and the tour indicator $Y$:
$\Delta(f)=\mathbb E_{d}\big[\Pr(Y=1\mid f>\mathrm{med}_d)-\Pr(Y=1\mid f\le
\mathrm{med}_d)\big]$ over α-deciles $d$ with $\ge10$ pairs on each half. A
feature with no information beyond α has $\Delta=0$; a feature that is a
function of α has $\Delta=0$ by construction. Monotone-in-β nesting means
$\mathrm{lune}2$ emptiness implies $\mathrm{lune}1$ emptiness (D4-GE-001), so (1)
$\ge$ (2) is not forced but is expected; it holds on 8/9 instances.

## Evidence

Code: `tsp/routes/r4_ge/{geomlib,features,make_dataset,analyse,stratify}.py`.
Raw: `tsp/routes/r4_ge/data/ds_<instance>.npz` (git-ignored).
Commands:

```sh
.venv/bin/python tsp/routes/r4_ge/make_dataset.py --instance <I> --tour <ref tour> --out tsp/routes/r4_ge/data/ds_<I>.npz
PYTHONPATH=. .venv/bin/python tsp/routes/r4_ge/stratify.py tsp/routes/r4_ge/data/ds_*.npz
PYTHONPATH=. .venv/bin/python tsp/routes/r4_ge/analyse.py  tsp/routes/r4_ge/data/ds_*.npz --top 0
```

α-decile residual table (all 9 instances) and rank-band AUCs: REPORT.md R3
(authoritative raw dump). Rank-band AUC for `lune2` in bands rank 2–4 and 4–8
(each band compared only among equal-rank edges): .69/.63, .93/.82, .66/.61,
.69/.66, .76/.72, .71/.61, .71/.67, .70/.60, .57/.65 — mean ≈ 0.68 in band 2–4.

**α is non-monotone in the far band**: among candidate edges with
`knn_rank_min` ≥ 8, the AUC of α is 0.15–0.43 (inverted) on 7/9 instances. So
the information in "which edge is a tour edge" changes type from near roll to
far tail; any learned score must be allowed to be non-monotone in α.

## Counterexamples

g1k (grid) is the outlier where all conditional signals except `circ_r` collapse;
that is consistent with the lattice geometry (many equal-distance neighbours),
not with a coding error (feature values were cross-checked against brute force).

## Status

2026-12-02: numeric, dev-only, single-lab; REPLICATION required (RK route same
instruments) before any solver decision uses it.

## Dependencies

D4-GE-001, L4-GE-001, E4-GE-001.

## Implications

- The RNG-empty indicator is the only candidate *scoring term* with a stable
  effect size here (≈ +0.26 conditional tour rate); it costs O(1) per edge with
  the 10-NN lists (the lens is contained in the radius-$2d$ ball, so the 10-NN
  cover it empirically; no exactness claim).
- A solver change that re-orders LKH candidates by such a term is only
  defensible *inside* the last two slots (low-α region where tour rate is high);
  putting RNG-empty edges *first* would re-order the high-α tail, where the
  relation is inverted for α. See the handoff's proposed experiment.
- No geometric predicate in this family is **sound** (E4-GE-002 pairs with
  L4-GE-001); the only sound statements inherited are the pairwise-uncrossing
  ones (T-MB-005).

## Open Questions

Multi-seed reference replication on the two solved dev instances (pr1002,
d1291) using LKH's own second-best tours is impossible (elites are
edge-identical, charter §2), so a replication must use *perturbed* instances
(e.g. jittered copies) — requested from the Lead.

## Review Notes

Pending V.
