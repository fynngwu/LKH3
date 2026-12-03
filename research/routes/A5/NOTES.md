# A5 NOTES — working derivations, hand computations, dead ends

Round 5, 2026-12-03.  Everything here is the scratch reasoning behind
`REPORT.md`; the records carry the numbers.

## N1. Definitions settled before computing (and why they took work)

The census needs four coordinator-free objects.  Settling them cost most of the
block's time; recording the outcome so a successor does not repeat it.

- **macro(T)** — cyclic cluster-label sequence of `T`, canonical over rotation
  and reversal.  This is the object the coarse move preserves: reordering
  clusters changes the label *sequence*, and nothing else.
- **micro(T)** — the set of inside edges of `T` (both ends in one cluster).  The
  fine move can change it; the coarse move cannot.

**The tempting claim, and why it is false.**  It is natural to expect
`(macro, micro)` to determine `T`.  **It does not.**  Exhaustively at n = 8 with
clusters `{0,1,2},{3,4},{5,6,7}`: 2520 tours map to 222 distinct pairs, and every
one of the 222 pairs contains 4 to 72 tours — *no* pair determines its tour.  Even allowing oriented micro (a directed
inside-edge set) the map is not injective.  The obstruction: knowing the macro
sequence tells you *which* cluster runs where, and the inside edges tell you the
internal orders, but for a cluster appearing in several runs you cannot tell
*which run* an internal edge belongs to.  So there is no product-space
reconstruction, and any argument built on "(macro, micro) coordinates" is void.
`census.py` therefore uses macro alone (a total function of T, exactly the
coarse-invariant) and micro alone (exactly the fine-invariant).  **This is why
the module has no `tour_from_parts`: I deleted it rather than ship a
partially-correct inverse.**

## N2. Two hand computations

**Hand check, n = 6, `c3x2_e1`** (Euclidean, seed 11, clusters `{0,1},{2,3},{4,5}`).
Tour `T = [0,2,3,1,5,4]`, `c(T) = 2347`.

- 2-opt, all `n(n-3)/2 = 9` moves: best gain `+1` (the move `(0,2)` in position
  terms).  **So `T` is a 2-opt optimum.**
- 3-opt, distance-exactly-3 tour set (49 tours at n = 7 but here n = 6 → 20
  tours): the tour obtained by exchanging `{(0,2),(0,4),(1,3)}` for
  `{(0,1),(1,4),(3,5)}` has gain **−7** and is a single cycle.  So `T` is
  *not* 3-opt optimal, `δ` from `OPT = 2340` is 7, repaired exactly by this move.
- Coarse, clusters `{0,1},{2,3},{4,5}`: the cluster sequence of `T` is
  `K0 K1 K1 K0 K2 K2` (labels).  Reordering the three clusters and reversing
  each gives 3!·2³ = 48 candidate tours; every one is ≥ `c(T)`.  **`g_coarse = 0`.**
- Fine: reorder inside `{0,1}` (2 orders), `{2,3}` (2), `{4,5}` (2): best gain
  `0`.  **`g_fine = 0`.**

This single instance already exhibits the final pattern: *2-opt-optimal,
3-opt-improvable, coarse-vacuous.*  The rest of the block was checking it is not
an accident.

**Hand check, why the coarse move must be empty somewhere.**  If clusters are
far apart (`sep ≫ diameter`), the cost of a tour is
`(internal cost) + (sum of inter-cluster leg lengths)`, and to first order the
legs are determined by the *cluster* order alone.  Then reordering clusters
changes only the inter-cluster term and leaves every internal order optimal *if*
the incumbent already chose each cluster's internal order to suit the legs.  So
the coarse move has something to do only when the incumbent's internal orders are
wrong — which 2-opt descent fixes.  This is the *heuristic* story for E5-A5-001;
it is **not a proof**, and it predicts the effect should weaken as clusters
interleave.  That prediction is HANDOFF item 1 and is the one thing that could
overturn the negative.

## N3. Dead end: the spectral formalisation

I tried to make BRIEF item 3 produce a testable prediction before running it,
because a quantity that cannot be refuted is not worth computing.

- Tried `E = xᵀLx` with `x` the vertex-incidence difference and `L` the
  3-NN graph Laplacian.  The hope: `E` separates "differences spread over the
  graph" (cheap to repair, low frequency) from "differences concentrated"
  (expensive, high frequency).
- Checked the relation on `c3x3_e1`: `corr(E, δ) = 0.087` against
  `corr(edge count, δ) = 0.130`.  Ran all 10 instances (X5-A5-003):
  mean |r| = 0.151 vs 0.517, sign wrong in 7/10.
- **Conclusion: no testable prediction; recorded as the negative result.**  The
  mechanism (low-frequency selectivity penalises the *right* answer) also
  explains why any Laplacian-of-difference energy will fail the same way.

## N4. Dead end: the cost-matched null

BRIEF item 2 says "a matched random sample of tours with the same cost".  At
`n <= 10` clustered, the optimum is essentially unique *at its cost*: null set
sizes are 1, 1, 2, 2, 1, 2, 2, 1 across the 9 printed optima.  **A singleton
null gives p = 1 for every statistic.**  I kept the computation (it is an honest
result and is recorded) but replaced it with two better-conditioned nulls:

1. class-matched (same cluster-label sequence) — sizes 4–216;
2. global exact binomial over the instance's whole tour space — this is the one
   with power (pooled p = 1.1e-12).

Lesson for the successor: at these sizes, condition on *bands*, not on exact
equality — or use the global null and report `p0` (the base rate) explicitly.

## N5. The LK-stability test: what it does and does not mean

`census.lk_stable` is an alternating-sequence search (add, remove, add, …) of
depth ≤ 4 with a seeded width-8 truncation.  Two facts worth carrying:

1. **It never fires on the instances measured.**  All 17 2-opt optima are
   "LK-stable" by this test — *including* `T = [0,2,3,1,5,4]` which is
   improvably-3-opt (gain −7).  A brute-force enumeration of all alternating
   sequences of depth ≤ 4 from that tour found **0** improving closed sequences.
   So the improving 3-opt move there is genuinely **non-sequential**: it cannot
   be built by LK's add/remove alternation at all.  That is a real structural
   fact, not a bug, and it is a second independent reason the residual is not
   "multi-scale" — it is not even LK-reachable.
2. Consequence for the incumbent classes: in this family **LK-stable = 2-opt
   optimal**.  The three incumbent classes of BRIEF item 1 collapse to two.  Do
   not report them as three independent classes without noting this.

## N6. The shared-tool defect (how I found it, and how far it reaches)

Found while writing `best_3opt`: `tsp.mathtools.local.three_opt` returned the
*identity tour* for `kind = 1`, which made me check coverage.

Measured (identity tour, distinct edge sets, vs exhaustive distance-3 set):

| n | emitted | true | missing |
|---|---|---|---|
| 6 | 18 | 20 | 2 |
| 7 | 42 | 49 | 7 |
| 8 | 80 | 96 | 16 |
| 9 | 135 | 165 | 30 |

Also: 392 descriptors at n = 8 produce only 101 distinct tours (heavy
over-count), and `kind=1` is the identity.  The cause is that the generator only
re-concatenates the three *contiguous blocks*; it misses reconnections where a
block is entered at an interior point (the "type-4"/pre-sequential forms).

**Impact:** I then tested whether this causes missed *improvements*: over 102
2-opt optima from 78 clustered instances (n = 7,8), comparing
`min(local.improving_moves(...,("3opt",)))` with the exhaustive `best_3opt`,
**0 misses**.  So in the tested range the defect is a coverage defect with no
observable false negative.  I record both facts (X5-A5-002) because either one
alone would mislead: the tool is broken, and the breakage has not yet bitten.

## N7. What I would have done with more time

- Run the interleaved-cluster census (HANDOFF item 1) — it is a one-line change
  and it is the single result that could flip the Q3 answer.  I ran out of block
  time while verifying the selftest and the nulls; this is the top handoff item.
- Exhaustive n = 10 coarse-only sweep (HANDOFF item 2) — recorded as the open
  question of X5-A5-001; needs ~1 h/core.
- Investigate whether `gcoarse = 0` at every 2-opt optimum is *algebraically*
  forced (which would promote E5-A5-001 from observation to Lemma).  The
  near-miss shows the move sets are not syntactically nested, so it would need a
  real argument.  That is the highest-value open theorem of this route.
