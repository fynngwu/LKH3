# Round 4 interim report — block 1 (2026-12-02 17:45 → 18:35)

Ten routes dispatched; this reports what is *established*, what is *falsified*,
and where the remaining headroom is. Every number below has an artifact path.
Nothing here is yet an EV-verified benchmark; EV's interleaved grid is the
authority and was still running at close.

## 1. The measurement layer (EV)

- Suites frozen by instance (dev 9, val 14, test 18) in
  `research/solver-discovery/evaluation/suites.json`, with a budget policy and a
  "beat the best baseline, not the default baseline" rule.
- Reference data verified; baseline family measured with the instrumented build:
  `ref` (ALPHA), `ref_quad` (QUADRANT), `ref_delaunay` (DELAUNAY), `ref_nn`
  (NEAREST_NEIGHBOUR as a cheap-construction control).
- EV corrected the Lead's claim about the DNF cliff: LKH's `TIME_LIMIT` counts
  from process start (`LKHmain.c:20`); what is un-interruptible is the ascent
  (`LKHmain.c:46`) and any single orbit (`FindTour.c:52` gates only the *next*
  trial). The cliff is therefore "budget < preprocessing + one full orbit".
- Driver, verifier and DNF taxonomy (`DNF_preprocessing`, killed, no-event) are
  in `tsp/routes/r4_ev/`.

## 2. What block 1 established

### 2.1 The candidate-construction cliff is the dominant cost at short budgets

| n | ascent + candidates (ALPHA) | candidates only (QUADRANT) |
|---:|---:|---:|
| 1002 | 0.87 s | 0.01 s |
| 1291 | 1.10 s | 0.01 s |
| 1400 | 1.47 s | 0.01 s |
| 2392 | 3.5–4.1 s | 0.02 s |
| 5000 | **23.5–24.9 s** | 0.06 s |

At n=5000 and a 15 s budget the default pipeline produces **no tour**; the cheap
construction produces 236 trials and a valid tour (5 079 884).

### 2.2 At equal budget the cheap construction wins exactly where the ascent cannot pay

fl1400, 2 s, 2 seeds, anytime cost: ALPHA 20 424 (14 731 ppm) vs QUADRANT
20 128 (50 ppm) vs DELAUNAY 20 297 (8 446 ppm). d1291, 10 s: 50 868 vs 50 822
ppm 1 329 → 423.

### 2.3 The break-even model (why, not just that)

At n=2392, α-ordering *halves per-trial cost* (8–13 ms vs 14–23 ms) without
increasing trial count. Break-even trial count = ascent cost / per-trial saving
≈ 440 trials ≈ 4 s at n=2392. Below ≈7–8 s total budget the cheap construction
wins; above it α wins. This is a measurable, instance-specific rule and it is
the first quantitative theory of "when are duals worth their cost".

### 2.4 Two ceilings that close research directions

- **Admission saturation (k ≥ 5).** Plain k-nearest-neighbour candidates already
  attain 94–100 % of the achievable per-vertex ceiling and keep 96–100 % of
  optimal-tour edges on five coordinate instances; per-node rank of a tour edge
  is median 1 (E4-AUX-001, independently reproducing E4-RK-001). Learned
  admission rules have no room. Only compressed sets (k = 1–2) retain slack
  (pr1002 ceiling 0.715 at k=2).
- **Ordering is inert.** A deliberately non-geometric candidate order changed a
  100-trial pr2392 run by 42 (same order of magnitude as seed noise). Cause:
  `ResetCandidateSet.c:22-33` re-sorts by (Alpha, Cost) every trial, and
  LinKernighan's breadth bound examines most of a 5-edge list anyway.

### 2.5 One proven impossibility, one surviving feature (GE)

- **PROVEN** (X4-GE-001): no β ∈ [1,2] single-edge lune filter is sound; a
  unique 8-point Euclidean optimum has a lune-blocked edge (cost 2448 verified).
- **EMPIRICAL** (E4-GE-002): the RNG-lune-empty indicator (β=2) adds +0.258
  conditional tour-rate within α-deciles, positive on 9/9 dev instances, AUC
  0.57–0.93 — signal, but ~10² ns/edge, i.e. not deployable under the 50 ns bar.
- **FALSIFIED**: visibility/vacuum and in-circle-ratio as positive signals; the
  "α tail is mis-scored" hypothesis (retracted: tour edges sit at α rank ≤ 1 on
  independently-solved instances).

### 2.6 Learning loop works, deployment does not (RK)

HistGB/ XGBoost rankers reach AUC 0.964 (LOIO) vs LKH's own rank order 0.856
with ascent-free features; SHAP: `lens_empty` and `clock_ratio` dominate, with a
`rank_min × lens_empty` interaction. Distilled linear score has τ = 0.714 vs the
ranker — but 971 µs/edge in Python, ~10² ns even in C. Also recorded: within-
instance rank normalisation is mandatory (without it XGBoost returns a constant),
and `rank:ndcg` degenerates on all-positive groups.

## 3. Falsified / withdrawn in block 1

| claim | verdict | artifact |
|---|---|---|
| learned candidate admission helps at k ≥ 5 | FALSIFIED (saturated) | E4-RK-001, E4-AUX-001 |
| reordering LKH's candidate array changes search materially | FALSIFIED at seed-noise level | Lead probe, notes/lead-round4-candidates.md |
| single-edge lune filters are sound | FALSIFIED with counterexample | X4-GE-001 |
| in-circle ratio / visibility predict tour edges | FALSIFIED | GE REPORT R3 |
| the α-ordered candidate tail is mis-scored | RETRACTED (artefact of LKH-generated references) | GE REPORT |
| "numpy is corrupted" (GE alarm) | RETRACTED by its author; two real traps recorded (print() sign loss, argsort ties at −0.0) | GE REPORT |

## 4. Where the remaining headroom is

1. **Per-trial cost.** At n≈2.4k, 90 % of a 60 s budget is ~5 000 full
   Lin–Kernighan descents at 8–13 ms. Every trial re-descends from a kicked tour
   instead of repairing the 4 changed edges. Perturbation-local repair with
   persistent don't-look bits is the largest untested lever (5× cheaper trials ⇒
   5× effective budget). **Not yet assigned.**
2. **Large-n preprocessing.** Killing the ascent is worth 0.5–1.5 % gap at short
   budgets; making cheap candidates *better* (not merely cheaper) is the only
   way this becomes mathematics rather than a parameter: the compressed-set
   (k = 1–2) regime is the one place a score can still beat distance ranking.
3. **Hard instances.** fl1400 (clustered) is where α+LKH plateaus 1.9 % above
   optimum at 10 s while cheap candidates reach it — clustered/circle instances
   are where a mechanism can show a real gain.

## 5. Honest status against the Round-4 objective

- Objective (b) "shorter time to equal quality": **met in a restricted regime**
  (n ≥ 3k, budgets ≤ 30 s, and any budget below preprocessing), by removing the
  ascent. This is currently a *parameter* result; the accompanying break-even
  model is the research content.
- Objective (a) "better quality at equal budget": **met on clustered instances
  at short budgets** (fl1400: 14 731 → 50 ppm at 2 s). Not yet shown on the
  full dev suite, and not yet reproduced by EV under interleaving.
- Objective (c) "aggregate across sizes/geometries": blocked on (1) and (2).

No LKH3-beating *new mechanism* exists yet. The candidates for one are the
per-trial repair (untested), compressed-set scoring (open, well-posed), and
recombination under a bound (SD, running).

## 6. Block-1 late additions (18:35 → 19:00)

**Ascent budget sweep (Lead, 45 runs, `R4_ASCENT_FRAC`, 10 s, 3 instances × 3
seeds).** Plateau for any cap in [0.15, 1.0] of the budget; capping at 0.3 is
never worse and reaches the optimum on 3/3 pr2392 seeds instead of 2/3; a cliff
below 0.1 on clustered geometry (+14 000 ppm, 8× slower trials). Effect ≤ 58 ppm
at 10 s — real but below the 100 ppm bar at these n; grows with n since the
ascent cost grows ~n².

**DU — dual proxies closed.** Restricted α (8-NN subgraph) is the *worst* recall
of LKH's own list (.849 vs distance .941); α is a leaf weight of a weight-
preserving tree (`α + pathmax = r^π`); a sound local price surrogate cannot be
α-shaped (prices cancel on cycles). Also: LKH's α threshold never binds (100 % of
pairs pass), so the list is pure MAX_CANDIDATES; and LKH's evaluated α is a
*connected sub-path* maximum via Dad pointers, not the textbook pair path max.

**LS — state features closed.** Pre-registered falsifier fired: state features
add ΔAUC = +0.025 [−0.088, +0.120] over elapsed time, worse on 4/6 instances.
Correction to the inherited picture: last improvement is heavy-tailed (median
0.08–0.38, max 0.94), not "by T/2".

**PR — probability laws survive, and yield the best open mechanism.**
Exact ensembles (150 instances, n=8–14, complete enumeration): P(opt|rank) =
0.873 at rank 0 → 0.026 at rank 4; optimal-tour rank-0 share 0.553–0.658 across
processes (same band as E-MC-001); 5-NN misses 12.4 % of optimal edges on
clustered vs 0 % on uniform. Proved: `2L = Σ|v_{i−1}v_{i+1}| + 2Σδ` and the chord
law `δ = 4ac cos²(R/2)/(a+c+g)`, so small turns are nearly free (δ ∼ R²).
**Mechanism to test:** a *path* filter — forbid `i–j–k` when
`|v_i v_k| + δ > Λ` — O(1), exact, and it acts on long legs at sharp turns,
where the data says the loss lives. This escapes both closed doors: it is not a
single-edge filter (X4-GE-001) and not candidate admission (E4-AUX-001).

**Corrected next bets (replacing §4's first item).** LKH *already* implements
perturbation-local activation (`LinKernighan.c:84-87`: nodes whose two edges are
both in the best tour are not re-activated) — my proposed "persistent don't-look
bits" mechanism is largely present. Profiling (`gprof`, n=2392, 12 s) shows the
remaining time is the ascent (MinimumSpanningTree 31 %) and the 5-opt move
generator (Best5OptMove 25 %), not bookkeeping. So the live bets are:
1. PR's quadratic turn price as an O(1) path filter inside the k-opt traversal.
2. Instance-adaptive ascent budget (needs a cheap clustering/tightness predictor).
3. RE's plateau/segment structure and SD's bounded recombination.

## 7. QV closes MF-05, and a second retracted instrument alarm

**QV (block 1).** Future value is *not* a usable ranking signal:
- Identity `g + Q = c(s) − c*(a)` (T4-QV-001): a trial's realised gain is exactly
  the gap between the current tour and the best reachable one. Over the moves a
  2-opt solver chooses between, Spearman(Q,g) = −0.94…−1.00 (12/12 n=7), and
  max-gain choice equals min-root choice in 20/20 multi-attractor instances.
- The genuine residual (value not realised within H steps) decays 7–14× per step
  (sep(1)=0.17–0.295, sep(2)=0.011–0.040, sep(3)=0.0002–0.003).
- Complete 3-opt best-improvement descent has **one attractor (the optimum) in
  29/29 exhaustive n=6,7 landscapes** (and all sampled n=8), so multi-attractor
  landscapes — the premise of "basin quality" controls — exist only under the
  weaker complete 2-opt descent.

**Instrument alarm (retracted, not propagated).** QV reported that the runtime is
"not stock CPython/numpy" (mask autocast, np.where/argmax degeneracy, dict/set key
corruption). The Lead reproduced none of it on this host:

    numpy 2.5.5, python 3.12.3
    argmax([3,1,2,1]) = 0        np.where(a==1) = [1, 3]
    b[mask] = [0, 9]             x@x = [[7,10],[15,22]]
    {1.0:'a', 1:'b'} = {1.0:'b'} (correct: 1.0 == 1)   set/reverse normal

This is the second such alarm this round (GE raised and retracted one). Per
AGENTS.md §3 an integrity alarm must be reproduced by a second party before it is
propagated; it was not. The *practical* rule that has actually caught bugs this
round is different and should be kept: never index a tour array by vertex id —
map positions first (the Lead's own kNN error), and re-derive every number by a
second independent path (GE, DU, QV and RE all did this and each caught a real
bug in their own first attempt).

## 8. EV block close — the baseline family, and a protocol defect that was inflating cells

**Reference data (PROVEN).** 111/111 instances parse; 22/22 reference tours are
feasible permutations, 21 equal the published optimum, `d18512` is +6
(documented); **89** instances have no tour (111 − 22 — the earlier "92" was
arithmetic); 8 generated instances reproduce from their seeds; verifier is
independent (own parser and distances) with 0 mismatches against the harness on
31 820 pairs and 4/4 injected corruptions caught.

**Protocol defect (found by EV, fix recommended for the frozen rulebook).** LKH
rewrites `OUTPUT_TOUR_FILE` on every improvement (`LKHmain.c:131`,
`FindTour.c:93`), so a wall-kill at `B + 0.3B` can leave a tour that is *better
than anything produced by B*, and a later cell can overwrite the file. EV's rule:
a cost counts only if the verified tour existed by `B` **and** an event reaching
it was timestamped ≤ `B` ("tour evidence"). This must go into
`algorithm_eval_protocol.md` §B; it is the kind of defect that silently favours
whichever solver runs last.

**Baseline family, frozen binary `a9a2d03c…` (identical for all arms; only
`CANDIDATE_SET_TYPE` varies; 2 seeds, rotating order, load 2.6–4.8).**

| arm | cells won (of 14) |
|---|---:|
| `ref` (ALPHA, the default) | **0** |
| `quad` | 4 |
| `delaunay` | 4 |
| `nn` | 1 |
| ties | 5 |

Cells with **no tour at all** (budget < preprocessing + one orbit): `u_r4_dev1`
@2 s, `pr2392` @2 s, `d1655` @2 s, and `c_r4_dev1`/`g_r4_dev1` @2 s. QUADRANT is
13 212 ppm better than `ref` on fl1400 @2 s and 1 934 ppm better @10 s — and the
gap persists at 10 s, i.e. part of it is **search quality**, not only skipped
preprocessing.

**Consequence for the round's claim.** "The default α pipeline is never the best
arm on any dev cell at the primary budgets" is now an EV-measured, replicated
statement (17/18 cell winners agree with the earlier instrumented run). It is
still a *parameter* result, and the programme must treat `quad` as a baseline
family member, not as a mechanism.

**Integrity note.** A concurrent agent wrote into EV's run directory while its
report was being written (`runs.jsonl` modified after 19:07); `bench.py` needs a
lock, and the 3-seed extension is deferred. Instrumented-build digests changed
three times during the round (`cb9f62d1` → `7e01bde4` → `a80e755d`); any table
citing the instrumented build must freeze its digest, which EV now does.
