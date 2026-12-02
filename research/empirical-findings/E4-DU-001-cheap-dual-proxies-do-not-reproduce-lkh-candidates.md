# E4-DU-001 — No cheap dual proxy reproduces LKH's candidate list; distance does better

- **Type:** Empirical Finding
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** numerically-supported (EMPIRICAL). Two claims FALSIFIED, one
  REPLICATED-IN-THE-STRONG-SENSE (consistency with E4-RK-001).
- **Strength:** numerical
- **Provenance:** [ORIGINAL] measurement, Round-4 dev suite, LKH 3.0.6 with a
  default-off instrumentation patch (`R4DU_DUMP`; diff exported to
  `research/solver-discovery/experiments/patches/`).
- **Review:** unreviewed (needs EV re-run before any solver claim)
- **Dependencies:** [L4-DU-001](../lemmas/L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  [T4-DU-001](../theorems/T4-DU-001-alpha-ordering-family.md),
  [D4-DU-001](../definitions/D4-DU-001-price-systems-and-alpha-ordering.md);
  LKH `vendor/lkh3-official/SRC/GenerateCandidates.c:56-141`,
  `CreateCandidateSet.c:136-149`.

## Statement

**The reference.** For each dev instance, LKH's *actual* candidate lists (k=8,
default parameters, `MAX_TRIALS=0` so only preprocessing runs) are read back from
its own `CANDIDATE_FILE` (`WriteCandidates.c`), together with its full n(n−1) α
table (`GenerateCandidates` expressions) and the base 1-tree
(`R4DU_DUMP`).  No reference tour, no optimum value.

**Question (a) of the Lead's assignment** ("is α's ordering value concentrated in
the top-k, and can α only for a cheap geometric filter be enough?"): the answer
below is *no, and for a structural reason*, and the measurement forced a
stronger question — whether any dual ordering at all reproduces LKH's list:

1. **The α filter is not binding.** `MaxAlpha = |Excess·Cost|` with the default
   `Excess = −1` (`ReadParameters.c:497`) equals the printed lower bound in
   scaled units: on all 7 measured instances **100 %** of pairs pass
   `α ≤ MaxAlpha` (eil51 828, pr1002 25 621, fl1400 1 395, d1291 3 888).  The
   candidate set is therefore decided purely by the per-node insertion order and
   by `MAX_CANDIDATES`; no global α threshold is ever active at default
   parameters.  (Ascent's internal `AscentCandidates` filter is a separate,
   looser one.)
2. **LKH's list is ≈ the k nearest pairs, ordered by α inside the ball.**  The
   fraction of LKH's k=8 list entries that lie inside the symmetric 8-NN ball is
   0.74–0.98 (median 0.93).  The per-node 8 nearest neighbours occupy, in the
   median node, 6–7 of the 8 slots.
3. **Top-8 membership agreement against LKH's list** (pool = symmetric 8-NN;
   precision/recall, mean over the 7 dev instances with paired bootstrap 95 % CI
   over instances):

| proxy | recall mean [CI] | precision mean [CI] |
|---|---:|---:|
| **distance to the 8th NN (length rank, no dual)** | **0.941** [0.930, 0.953] | 0.820 [0.764, 0.864] |
| α at π = 0, same full-graph MST machinery | 0.944 [0.935, 0.952] | 0.821 [0.768, 0.864] |
| textbook α at LKH's own π (full-graph MST path max) | 0.890 [0.875, 0.904] | 0.772 [0.726, 0.809] |
| α on the 8-NN subgraph at LKH's π | 0.849 [0.820, 0.877] | 0.766 [0.719, 0.804] |
| anti-1-tree assignment dual (`y = π`; `Φ ≥ 0` verified exactly on 7/7 instances) | 0.890 [0.866, 0.911] | 0.770 [0.728, 0.805] |

   Distance rank (free) and α@π=0 are statistically indistinguishable and both
   **beat** every dual-based proxy: full α at LKH's π is below the distance rule
   on 7/7 instances (paired recall difference −0.051; per-instance differences
   −0.052, −0.028, −0.049, −0.063, −0.039, −0.054, −0.076).  The restricted
   α-on-subgraph is the *worst* and its gain over the distance rule it extends
   is at most one 8-NN slot (recall −0.092).
4. **Pooled ordering agreement is ~0 or negative.**  Kendall τ-b of LKH's α vs
   distance on the 8-NN pool: 0.04 (eil51), 0.27 (pr1002), −0.23 (fl1400),
   0.17 (d1291); the textbook α at LKH's π: 0.00, 0.00, 0.08, 0.02.  Spearman
   ρ(α, c) on the pool is −0.30 on fl1400.  By L4-DU-001 this is *forced*: α is a
   relative (tree-leaf) quantity, so a globally monotone distance score is not a
   worse but a *better* predictor of what LKH keeps.

**Consequence.** At LKH's own prices, a restricted α computation on a cheap
candidate subgraph **cannot** reproduce LKH's list better than plain distance, and
it costs strictly more.  The only way it could win is through the *ordering
inside the ball and at the boundary* (which the recall numbers bound at ≤ 6 %
of entries) — that is a downstream search question, not a candidate-construction
question.

## Assumptions

Dev instances only: pr1002, d1291, nrw1379, fl1400, d1655, pr2392 (TSPLIB) and
eil51 (smoke test).  k = 8 (default).  π, the base 1-tree and the α table are
LKH's own, dumped at the end of `CreateCandidateSet`; the candidate file is
LKH's own (so "the reference" is exactly what the binary hands to the search).
The pool is the symmetric 8-NN graph; a rule evaluated on it is credited only
for edges LKH actually kept inside the pool.  Timings are single-threaded numpy
on a shared host and are reported as *relative* costs, not budget claims.

## Motivation

`research/notes/lead-round4-candidates.md` (Findings 2–3) shows that the α ascent
is the whole preprocessing cliff and that QUADRANT (no ascent) wins cells at
2–10 s.  The Lead asked whether α can be obtained *at quadrant cost*.  Before any
mechanism, one has to know how much of α a cheap proxy can reproduce at all.

## Numbers and artifacts

`tsp/routes/r4_du/exp_proxy.py` (single instance),
`tsp/routes/r4_du/exp_proxy_sweep.py` (suite + log
`tsp/routes/r4_du/data/proxy_sweep.log`), results
`tsp/routes/r4_du/data/proxy_results_dev.json`, dumps
`tsp/routes/r4_du/data/raw/dump_<inst>_k8/`.  Per-instance table:

| inst | n | % of LKH entries in 8-NN | distance R | α@π=0 R | α@π_LKH R | 8-NN-subgraph α R | anti-1-tree R |
|---|---:|---:|---:|---:|---:|---:|---:|
| pr1002 | 1002 | 0.93 | 0.913 | 0.922 | 0.861 | 0.800 | 0.869 |
| d1291 | 1291 | 0.74 | 0.945 | 0.954 | 0.917 | 0.900 | 0.930 |
| nrw1379 | 1379 | 0.95 | 0.956 | 0.957 | 0.907 | 0.888 | 0.914 |
| fl1400 | 1400 | 0.95 | 0.966 | 0.952 | 0.903 | 0.863 | 0.892 |
| d1655 | 1655 | 0.88 | 0.936 | 0.940 | 0.897 | 0.879 | 0.908 |
| pr2392 | 2392 | 0.93 | 0.934 | 0.938 | 0.880 | 0.818 | 0.885 |
| eil51 (smoke) | 51 | 0.98 | 0.939 | 0.947 | 0.863 | 0.797 | 0.828 |

## Counterinterpretations checked

- *"The textbook α differs from LKH's only on the special-node star."*  False:
  see E4-DU-002.  The agreement above is therefore *against LKH's own* α, which
  is the right reference for "reproduce what the solver uses".
- *"Distance wins only because the pool contains distance's own favourites."*
  The pool is the same for every rule and excludes nothing LKH kept outside it
  (those entries are reported separately as `frac_ref_in_U`).
- *"The dual is worthless."*  Not shown: the dual's value, if any, is in the
  *search* decisions taken on top of a nearly identical list (LKH's
  `AdjustCandidateSet` and the trial schedule), which this measurement does not
  test.

## Status

EMPIRICAL, unreviewed, dev only.  A solver claim needs an equal-budget
interleaved run (submitted to the Lead's queue; see REPORT §Proposal).

## Open Questions

1. Does the ≤ 6 % boundary disagreement between distance rank and LKH's list
   change the **anytime gap** at equal wall clock?  (Queue request in the
   Report; needs `vendor/builds/r4-src` + `R4_TRIAL_FILE`.)
2. Is there an instance family where the distance ball is *wrong* (e.g. cells
   where α's global dual finds a cut the ball misses)?  d1291 (circle) has the
   largest out-of-ball fraction (26 %) and the smallest β; a targeted
   non-Euclidean or EXPLICIT instance is the natural probe.
