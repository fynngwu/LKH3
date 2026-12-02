# HANDOFF — Route R4-DU (duality, α-nearness, joint bounds)

- **Route:** R4-DU. **Owner:** du lab. **Date:** 2026-12-02 18:25 Asia/Shanghai.
- **Status:** block 1 complete (math + measurement), no solver benchmark run yet
  by me; a queue request is ready for the Lead (below).
- **Read first:** `research/notes/lead-round4-candidates.md` (the Lead's finding
  that the α ascent *is* the preprocessing cliff, and that QUADRANT wins cells
  at 2–10 s), then this file, then E4-DU-001.

## The question I was given and the answer I can defend

**Q (Lead):** "can the α/dual information be obtained at quadrant cost?"
**A: No — and the reason is structural, not an implementation gap.**

1. LKH's candidate set is decided by `MAX_CANDIDATES` alone, not by α: the
   α-threshold `MaxAlpha = |Excess·Cost|` (`CreateCandidateSet.c:136`, `Excess`
   defaults to −1, `ReadParameters.c:497`) admits **100 %** of pairs on all 7
   measured dev instances (`α ≤ MaxAlpha` never binds).  The α ascent's only
   role in candidate construction is the *ordering produced by which pairs the
   per-node list keeps*.
2. That ordering is dominated by **distance**: LKH's k=8 list is 74–98 %
   (median 93 %) inside the symmetric 8-NN ball, and a pure distance rank
   reproduces the list's top-8 membership with **recall 0.941** — better than
   full textbook α at LKH's own π (0.890), better than α@π=0 (0.944, tie),
   better than α on the 8-NN subgraph (0.849), better than a matching-based
   y-dual (0.890).  α's global ordering is *anti-correlated* with distance on
   clustered instances (Spearman −0.30 on fl1400) by T4-DU-001/L4-DU-001: α is
   a relative (tree-leaf) quantity.
3. Therefore "restricted α over an `O(nk)` subgraph" is a **strictly worse and
   more expensive** rule than the distance/quadrant rule it would replace — the
   Lead's (a) is FALSIFIED.  The Lead's (b) ("sound local α surrogate in
   `O(k²)`) is also FALSIFIED as stated (L4-DU-002 item 6): a price field that
   is sound carries **no edge content** (prices cancel identically on cycles,
   L4-DU-002 item 1), so it cannot be α-shaped; and α needs a tree
   (T4-DU-001 item 3).

## Confirmed facts (with grades)

| # | fact | grade | record |
|---|---|---|---|
| F1 | `α(e) + pathmax(e) = r^π(e)`; α is a tree leaf, so no distance-monotone rule can reproduce its ordering; α is gauge-invariant under `π ← π+λ1` | PROVEN | L4-DU-001 |
| F2 | With `S` an MST at `π=0`: `0 ≤ α(e) ≤ c_e`, but α still inverts vs `c` across different path maxima (explicit metric) | PROVEN + explicit witness | T4-DU-001 (item 1, corrected), X4-DU-001 (a'') |
| F3 | A length-monotone surrogate selects exactly a **ball** `{c ≤ t}`; π-perturbed α is not a ball | PROVEN | T4-DU-001 items 4–5 |
| F4 | `MaxAlpha = −Excess·cost` admits 100 % of pairs; LKH's k=8 list is largely its pre-inserted annular sweep + dad edges | MEASURED | E4-DU-001, E4-DU-002 |
| F5 | Distance rank reproduces LKH's list better than any dual proxy I built (recall .941 vs .890/.849/.890) | EMPIRICAL (dev, 7 instances) | E4-DU-001 |
| F6 | LKH's printed α is **not** `r − max_tree_path(r)` at its own π: only 98/2450 eil51 entries agree; α(i,j) and α(j,i) differ by a constant, i.e. the code uses a *connected sub-path* maximum for `To=FirstNode` | MEASURED | E4-DU-002 |
| F7 | Prices cancel identically on cycles: a sound y-field has no per-edge content; any exchange is scored exactly in `O(k)` per move once a field exists | PROVEN | L4-DU-002 items 1–2 |
| F8 | Per-field, the y-bound can exceed the best rooted 1-tree bound (94 vs 92 on a 5-vertex metric) | MEASURED (exact) | L4-DU-002 item 3 |
| F9 | LKH's own 1-tree/`Lower bound` is not the minimum 1-tree of its dumped Dad table (Σr^π = 636.60 vs printed 422.44 on eil51) | MEASURED | REPORT |

## Falsified conjectures / dead directions (do not redo)

- **"Restricted α (ascent over the k-NN subgraph) preserves the candidate
  ordering"** — FALSIFIED (E4-DU-001): it matches LKH's list worse than plain
  distance and costs 25–50× a distance rank; its α values are also *not*
  comparable to full-instance α (T4-DU-001: a subgraph dual bounds a different
  program).
- **"A sound local α surrogate maintainable in O(k²) per move exists"** —
  FALSIFIED as stated (L4-DU-002 items 1, 6); the surviving true statement is
  "any exchange is exactly scored in O(k) given a valid field".
- **"Fitting α from distance features recovers the dual"** — impossible
  (T4-DU-001 item 4: a monotone surrogate is a ball).
- **My own withdrawn claim** that a dense Prim reproduces `Minimum1TreeCost` —
  see REPORT correction; do not rebuild that.

## Instruments built (reuse, do not rewrite)

- `tsp/routes/r4_du/dual_core.py` — exact chosen-root 1-tree, exact α via sparse
  `PathMax`, subgraph α, LKH-style ascent re-implementation (slow; a faithful
  copy is not achievable without LKH's call sequence — see REPORT).
- `vendor/builds/r4du-src` — instrumented LKH (`R4DU_DUMP=<file>` writes the base
  1-tree + the n(n−1) α table right after `CreateCandidateSet`).  Plain `make`
  in `SRC/` after edits (do NOT `make clean`: concurrent `-flto` links hang).
- `tsp/routes/r4_du/dump_alpha.py` — run the instrumented build on an instance,
  file layout `tsp/routes/r4_du/data/raw/dump_<inst>_k8/{alpha.txt,cand.txt,meta.json}`.
- `tsp/routes/r4_du/exp_proxy.py`, `exp_proxy_sweep.py` — proxy-vs-LKH agreement
  (uses `cand.txt` as ground truth); `data/proxy_results_dev.json` +
  `data/proxy_sweep.log`.
- `tsp/routes/r4_du/selftest.py` — brute-force validation of the α machinery
  (n ≤ 6, 24 random metrics).  `check_alpha_inversion.py`,
  `check_antitree.py` — the exact witnesses.
- `tsp/routes/r4_du/ref_alpha.py` — slow scalar reference implementation.

## Exact proof position

- L4-DU-001 L4-DU-002 and T4-DU-001 are complete as written **after their
  correction histories** (both first drafts overstated a monotonicity or a
  dominance; the corrections are in the records).  They need V review; the
  elementary parts (MST cycle property, price cancellation on cycles) are
  certain, the interpretive parts (what a "sound local surrogate" can mean) are
  definitional.

## Proposed fastest path to the Lead (implementation, not yet benchmarked)

At the primary budget grid, the only *mechanism* DU can offer that is new math
and matches LKH's candidate list by construction is:

**"Cost-ordered incremental candidate list"** (`ALG` proposal):
1. Build the k-NN list per node **sorted by distance** with no ascent
   (this is QUADRANT-like, 0.01 s at n≈1400, and E4-DU-001 shows it recovers
   ≥ 93 % of LKH's α list's membership anyway).
2. Keep LKH's apex/trial structure unchanged; the only change is the *initial
   ordering* inside each node's candidate array (`GenerateCandidates`'s insert
   order) — no new dual.
3. Ablation is one parameter (`R4_CAND_ORDER = DIST|ALPHA`), disabled build
   identical to reference.
4. Pre-registered prediction (charter §5.6): ≥ 100 ppm mean gap improvement at
   equal wall budget on dev at 2 s and 10 s, on the cells where ALPHA currently
   DNFs or trails QUADRANT (d1291, fl1400), because the ascent's 1.3–1.5 s is
   returned to trials; the Q is whether distance ordering loses quality where
   α ordering matters (predicted loss ≤ 50 ppm, from the ≤ 6 % membership
   difference).
Manifest for the Lead's queue: instances d1291, fl1400, pr1002, pr2392 (dev),
budgets 2 s and 10 s, seeds 1–3, cells = {reference ALPHA, QUADRANT (existing
Lead probe), DIST-order}, binary `vendor/builds/r4-src` + my patch, run with
`R4_TRIAL_FILE`.

**Honest caveat**: the Lead's own two-phase result (Finding 3) already gets most
of this by *scheduling*; my mechanism would only win if the distance ordering is
*not* worse than the α ordering at the search level.  E4-DU-001 bounds the list
difference at ≤ 6 % of entries, so the expected effect is small — but it is the
only way to remove the cliff *without* an ascent, and it is exactly the
"mathematical" alternative the Lead asked for.  A cheaper *hybrid* is also
possible: DIST-order for the first trials, then a α-list for later trials
(the two-phase idea applied *inside* one run) — needs a rebuild and is the
natural next step if DIST-order is neutral.

## Next questions

1. Does the ≤ 6 % list difference change anytime gap at equal wall clock?
   (queue request above).
2. Why does d1291 (circle geometry) lose 26 % of LKH's list to the 8-NN ball?  If
   α's list finds ring-adjacent pairs the ball misses, that is the one place
   where a dual could earn its cost — worth a targeted probe on `d1655`/`d1292`
   style instances.

## Confidence

- F1–F3: high (elementary, with witnesses).
- F4–F6: medium-high (single instrument, unreviewed; EV must re-run before
  publication).
- F7–F8: high (identities + exact enumeration).
- The implementation proposal: low-medium — it is a small, well-defined change
  whose effect E4-DU-001 bounds as small.

## Addendum 18:40 — probe result and artifacts

- Probe (`tsp/routes/r4_du/probe_du_cells.py`, single seed, home-manifest subset):
  DIST-order vs ALPHA vs QUADRANT on d1291/fl1400 × 2 s/10 s.  Ordering is
  **neutral within noise** (d1291 2 s 50936 vs 50943, 10 s 50936 vs 50801;
  fl1400 2 s 20167 vs 20190, 10 s 20165 vs 20175).  Do not spend Round-4 budget
  on the ordering question; the lever is `R4_ASCENT_FRAC` (Lead's).
- `vendor/builds/r4-du` now exists: copy of r4-src + my α dump, patch exported as
  `research/solver-discovery/experiments/patches/0003-r4-du-alpha-dump.diff`.
  The Lead's build already has `R4_CAND_ORDER`/`R4_ASCENT_FRAC`/`R4_TRIAL_FILE`,
  so the distance-order arm needs **no code**, only `make_dist_order.py` output.
- Candidate order files: `tsp/routes/r4_du/data/raw/dump_<inst>_k8/order_dist.txt`
  (6 dev instances + eil51), format `R4_CAND_ORDER` expects.
