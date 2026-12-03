# Research index — Round 5 (Adaptive Combinatorial Coarsening), 2026-12-03

Base `e9fbcac`. Supersedes nothing: Round 4's state file
(`RESEARCH_STATE_ROUND4.md`) and the Round-3 index remain valid for their scope.
Read `MATHEMATICS_PROGRAM.md`, `registry.md` and `RESEARCH_STATE_ROUND5.md`
first. Every number below is exact small-case computation, not a solver
benchmark; **no Round-5 result is an equal-budget LKH comparison**, and none is
claimed.

## 1. What changed

Rounds 1–4 asked *which decision rule* to improve inside LKH and found the
candidate, scheduling and state-feature channels closed. Round 5 asks a
different question: **what happens to a combinatorial problem when you remove
degrees of freedom, and can the loss be measured, composed, bounded and
undone?** The block produced:

1. one **exact instrument** that moves the ground-truth horizon of the whole
   programme from `n ≤ 10` to `n ≤ 16` with arbitrary lock sets;
2. one **structural clarification** that reorganises Q2 (two — in fact three —
   different "compressed spaces", each with its own exact solver);
3. a **negative answer to Q1 in its QEM form** with a precise reason, plus two
   *replacement* objects that are exact (blocker hypergraph; boundary-profile
   composition);
4. a **negative answer to Q3** (the residual of a local optimum is fine-scale
   only, exact, `p = 1.1e-12`);
5. a **negative answer to Q4 in the measured regime** (differences are a single
   alternating cycle, so contraction has no headroom), with a set-identity
   theorem explaining why contraction can never be a complete exchange;
6. a large, sound **A4 dual certificate** whose coverage is *vacuous at
   maturity*, with a proof of why no re-pricing can fix it;
7. one **integrity alarm** on a shared instrument, reproduced by two parties.

## 2. Notation reconciliation (binding for Round 6)

Two notations for "compressed space" appeared independently and they cross. Use
the canonical column on the right.

| A2's label | D5-AUX-001 / AUD-V-5-001 label | canonical name | exact solver |
|---|---|---|---|
| — | S1 | **`FIX`**: internal path of every block fixed (incumbent's); free = block order × direction | `coarsen.solve_ports`, `coarsen.locked_min_ports` |
| S1 | S2 | **`CONTIG`**: every block occupies one contiguous run, internal order free | interface matrices + subset DP carrying (entry port, exit port) **and the first block's entrance port** (`T5-A2-001`) |
| S2 | — | **`ORDER`**: block order fixed, contiguity *not* required | multi-port pairing state; **not closed** under merge (`T5-A2-002`, `X5-A2-003`) |

Nesting `FIX ⊆ CONTIG ⊆ ORDER`. The witness `38 (CONTIG) vs 46 (FIX)` on
`AUD-V-5-001`'s six-point instance separates the first two; `X5-A2-001` (an
`n = 8` L1 instance, loss 12 of 188) separates `CONTIG` from `ORDER` for metric
instances; `X5-A2-003` shows the `ORDER` state does not compose when only
pairings are kept — the closed state needs the T-hull `(T, pairing)` with
`2/10/76/764` states at 2/4/6/8 ports.

## 3. Inventory

New knowledge records: see `git show --stat` of the round commits. Route
directories `research/routes/A1..A10` each carry `BRIEF.md`, `REPORT.md`,
`NOTES.md`, `HANDOFF.md`; code under `tsp/routes/r5_a*/` with selftests; the
shared instrument `tsp/mathtools/coarsen.py`.

## 4. Results by route

| route | result and scope | records |
|---|---|---|
| **AUX (Lead)** | **Two compressed spaces** `FIX`/`CONTIG` with exact solvers and the separating witness; measured partition-dominates-loss table (`Σ1` mean loss 92.7 vs `Σ2` 71.6 at `k=3`, n=9); **compression-error interactions are bimodal on clustered geometry** (36 % bottleneck, 59 % super-additive, 6 % between) and spread on generic Euclidean; **`R` is monotone but neither sub- nor supermodular**; exact Moebius `m(efg)=+20` refutes rank-2 reconstruction with a measured contradiction (`20 < 38`); **grid-chain lock-safety product law** with exact `(4/5)^r` decay for frequency-scored locks vs survival 1 for the backbone | [D5-AUX-001](definitions/D5-AUX-001-two-compressed-spaces.md), [E5-AUX-001](empirical-findings/E5-AUX-001-compression-error-is-bimodal.md), [T5-AUX-001](theorems/T5-AUX-001-grid-chain-lock-safety-product.md) |
| **A1** | Compression-error algebra: **a pure third-order effect exists** on a metric 8-vertex instance (`R` of all three edges and of all three pairs `= 0`, `R(efg) = 7`, so `m(efg) = 7` with every lower coefficient zero); additivity fails with worst ratio 5.0; the BRIEF's "sharpened single-edge bound" **does not exist** — both the positional form and the "min over legal pairs" form are false (square: `R(AC) = 2`, bound `−1`), and the only correct statement is the 2-opt witness bound with an explicit feasibility check; `R(e) ≤ c(e)` remains a conjecture. Its "negative `I` is generic on metrics" sentence is **refuted** by the metric `n=7` instance below (`I(f,g) = +2 > 0`) and is retracted in place | [X5-A1-001](counterexamples/X5-A1-001-negative-interaction-metric.md), [X5-A1-004](counterexamples/X5-A1-004-order3-with-zero-pairs.md), [E5-A1-001](empirical-findings/E5-A1-001-additivity-failure-R-vs-singletons.md), [E5-A1-002](empirical-findings/E5-A1-002-third-order-moebius.md), [T5-A1-001](theorems/T5-A1-001-positional-single-edge-bound.md), [T5-A1-002](theorems/T5-A1-002-two-opt-witness-bound.md), [X5-A1-003](counterexamples/X5-A1-003-naive-pair-bound-false.md), [C5-A1-001](conjectures/C5-A1-001-lock-loss-blocking-hyperedge-algebra.md), [C5-A1-002](conjectures/C5-A1-002-single-edge-R-le-c.md) |
| **A3** | Reached the **two-space correction independently with its own code** (`L5-A3-001`, same 38-vs-46 witness) — an independent confirmation of `D5-AUX-001`, and it identifies why the first verification pass could not see it: the validator `coarse_optimum_bruteforce` lives in `S1`. **Exact gap frequency:** `S1 > S2` on 9/12 random `n = 6–8` instances, median gap 10, max 32, zero gap on all-size-≤2 partitions. **Locking is monotone only for fixed edge sets** (`F ⊆ G ⇒ L(G) ≥ L(F)`, equality iff some `F`-optimal tour already contains `G`, exhaustively verified) but **loss is not monotone in block count**: merging two blocks moved the `S2` optimum in 60/60 instances (median 43), and only 44/60 are solvable to optimality by *any* two-block partition. **Local loss estimators are provably blind** (`R({1,2}) = R({0,2}) = 0` while `R({(1,2),(0,2)}) = 2`), with a control where every predictor scores perfectly — so the predictability claim must exclude it. Strategies: greedy and Dörfler **rejected by their own failure cases**, longest-run only conditionally surviving | [L5-A3-001](lemmas/L5-A3-001-contiguity-path-lock-S1-S2.md), [L5-A3-002](lemmas/L5-A3-002-locking-monotonicity-equality.md), [E5-A3-001](empirical-findings/E5-A3-001-S1-S2-loss-gap.md), [E5-A3-002](empirical-findings/E5-A3-002-loss-not-locally-predictable.md), [X5-A3-001](counterexamples/X5-A3-001-loss-not-monotone-in-blocks.md), [X5-A3-002](counterexamples/X5-A3-002-local-loss-estimators-blind.md), [ALG5-A3-001](algorithms/ALG5-A3-001-longest-run-collapse-S2.md) |
| **A9** (partial) | Minimal-prototype block did **not** produce a trusted cost table: the session's interpreter returned self-contradicting results for identical code, so the route refused to publish numbers (correct behaviour) and left the exact recipe in `HANDOFF.md`. Two analytic findings stand: `CONTIG` needs **two** seam edges per boundary, and "an ACC re-ordering is contained in the 3-opt move set" is **false for `k >= 4`** (so a 3-opt control is a *weaker* control at `k >= 4`; status: inferred, pending clean measurement). No `ALG5-A9-001` minted | [X5-A9-001](counterexamples/X5-A9-001-acc-coarse-correction-has-no-move-space-of-its-own.md), `research/routes/A9/HANDOFF.md` |
| **A8** | **The QEM analogy fails on structure, not on additivity — and the order matters.** A sum of quadrics makes `R` a squared norm, so it can neither make two locks individually free yet jointly costly (norm is zero only on the zero vector) nor give `R(ef)=max(R(e),R(f))` at equal positives (best case `2r`); compute core case `n=7`: `R(e)=R(f)=18, R(ef)=18`, where a norm model needs ≥36. Measured over 5400 exact pairs: a quadratic-in-length model is exact **0.0–0.3 %** of the time (mean rel. error 1.75–2.63, `R² ≤ 0.45`), and the best single scalar law (`max`) reaches 65–73 % but still dies on `R(f,g)=38`. *Why* additivity fails: QEM's accumulation is a counting identity over surviving terms at one shared **re-addressable position**; a locked edge has no position, a block has two — its ports. **Schur transfer is partial and now precisely stated:** the min-plus elimination identity holds for the *transmission operator* (48/48; associativity 24/24; block-locality 0/4 changed) but the condensed object is **not** the interface matrix (50/54 cross entries differ, merge ≥ true on 54/54, excess ≤ +245) — it is a restriction, not an exact reduction. Progressive meshes have no tour analogue (`E5-A8-002`); multilevel coarsening is exact *containment* in the `FIX` objective, which explains A5's 17/17 zeros (`E5-A8-003`) | [D5-A8-001](definitions/D5-A8-001-qem-properties-separated.md), [D5-A8-002](definitions/D5-A8-002-discrete-schur-complement.md), [T5-A8-001](theorems/T5-A8-001-min-plus-merge-is-the-path-schur-complement.md), [L5-A8-001](lemmas/L5-A8-001-interface-defect-is-a-routing-quantity.md), [E5-A8-001](empirical-findings/E5-A8-001-qem-analogy-fails-at-the-quadratic-structure.md), [E5-A8-002](empirical-findings/E5-A8-002-progressive-mesh-split-has-no-tour-analogue.md), [E5-A8-003](empirical-findings/E5-A8-003-multilevel-coarsening-is-a-restricted-s1-objective.md) |
| **A10 (audit)** | 24-row claim ledger: 13 PASS, 6 FAIL, 3 PARTIAL, 1 NOT REPRODUCED against the Lead's opening material. Confirmed the contiguity lemma, `locked_min_ports` exactness (0/1200 adversarial), and all of `E5-AUX-001`'s exact values; refuted the "compressed space is a union of locked classes" claim and the `solve_ports` exactness claim (witness 38 vs 46), the 4-node scope, and the `T5-AUX-001` table (Monte-Carlo presented as exact) | [AUD-V-5-001](audits/AUD-V-5-001-round5-opening-cases.md) |
| **A2** | Exact **coarse solver for `CONTIG`**: interface matrices as block state + subset DP that must carry the first block's entrance port; verified 30/30 against brute force, `k ≤ 4`, `n = 5–8`. Merge algebra: associativity/commutativity/distributivity settled; error propagation of approximate interfaces bounded. Multi-port boundary state is **not closed** on pairings alone (2/10/76/764 T-hull states at 2/4/6/8 ports). Multi-entry optimal tour witness at `n = 8` | [T5-A2-001](theorems/T5-A2-001-s1-exact-block-dp-and-free-port-defect.md), [T5-A2-002](theorems/T5-A2-002-multiport-pairing-state-and-closure-defect.md), [L5-A2-001](lemmas/L5-A2-001-two-block-interface-merge.md), [L5-A2-002](lemmas/L5-A2-002-merge-algebra-associativity-commutativity-distributivity.md), [L5-A2-003](lemmas/L5-A2-003-error-propagation-in-merges.md), [X5-A2-001](counterexamples/X5-A2-001-multi-entry-optimal-tour.md)–[005](counterexamples/X5-A2-005-non-witness-matrix.md) |
| **A4** | **Forced-edge and ban certificates proved** for *any* valid full-graph bound `L`, with the correct strict/weak tie discipline and the warning that a non-strict certificate never implies "in every optimal tour". Measured: on mature incumbents (`μ = 0`) coverage is **vacuous by construction** — at `c(T)=OPT` no re-pricing can certify anything; soundness violations 0. Exclusion is anti-monotone, so it certifies dead ends, never locks. Marking rule measured only on a non-optimal control | [L5-A4-001](theorems/L5-A4-001-forced-edge-and-ban-certificates.md), [E5-A4-001](empirical-findings/E5-A4-001-coverage-and-vacuity-of-the-1tree-lock-ban-certificate.md), [X5-A4-001](counterexamples/X5-A4-001-vacuous-lock-certificate-at-mature-incumbent.md), [ALG5-A4-001](algorithms/ALG5-A4-001-block-refinement-marking-rule.md) |
| **A5** | **Q3 answer: NEGATIVE, exact.** 10 clustered instances, 428 580 tours enumerated. At **all 17** 2-opt optima the best "reorder clusters only" gain is **0** (`0/17` coarse-only witnesses exist — `X5-A5-001` is the searched-for object that does not exist), while 3-opt still improves `5/17`. Exact binomial null: coarse improvement is *depleted* at optima, `p = 1.14e-12` — the opposite of the multigrid prediction. Spectral energy on the 3-NN Laplacian predicts repair cost **worse** than edge count | [E5-A5-001](empirical-findings/E5-A5-001-coarse-reordering-never-improves-a-2opt-optimum.md), [E5-A5-003](empirical-findings/E5-A5-003-exact-nulls-for-the-coarse-residual-prediction.md), [C5-A5-001](conjectures/C5-A5-001-residual-of-2opt-optimum-is-fine-scale.md), [X5-A5-001](counterexamples/X5-A5-001-no-coarse-only-witness.md), [X5-A5-003](counterexamples/X5-A5-003-spectral-energy-worse-than-edge-count.md) |
| **A6** | **K8 fixture reproduced from the description alone**: `c(T)=108`, unique optimum 104 (`0-5-6-3-4-1-2-7`), 2509 one-trail neighbours with best 115, min outside `{T,S}` = 115 — so DR-FUSION-001's "≥ 109" is valid but **not tight**. The two circuits each have gain **+2**, so the fixture is a *connectivity* counterexample, not a cost-gain one. **Contraction correspondence**: `{tours ⊇ common part}` is in bijection with cyclic port-consistent orders of `k` objects, machine-checked as *set* equality — hence contraction alone cannot be a complete exchange (`X5-A6-001`, strict-metric `n=4`). **Census (90 instances, n=8–12): differences are a single alternating cycle (68/90), never more than 2; treewidth 0 in 82/90; no cut vertex in any.** No decomposition headroom in the measured regime | [E5-A6-001](empirical-findings/E5-A6-001-k8-fixture-independent-reproduction.md), [E5-A6-002](empirical-findings/E5-A6-002-dependency-graph-census.md), [T5-A6-001](theorems/T5-A6-001-common-part-contraction-correspondence.md), [X5-A6-001](counterexamples/X5-A6-001-common-part-excludes-optimum.md), [ALG5-A6-001](algorithms/ALG5-A6-001-parameterised-exact-search.md) |
| **A7** | **Q5 answer: NEGATIVE, with a mechanism.** Zero-gain structural change is a *worse* exit than a random kick at matched move count: at `γ = 1`, `P(return to the same optimum) = 0.553` for the zero-gain exit vs `0.124` for the double bridge (1329 vs 128 seeds, paired). Reason: a gain-0 exit cannot raise cost, so the following non-increasing descent walks back in. Exact zero-gain census over 5 move families, plus the witness `X5-A7-001` (two optimal tours 3 edges apart, **not** zero-gain connected under 2-opt, barrier exactly 8) and `T5-A7-001` (exact minimax barriers). Every local optimum of these instances sits on one cost level, so "reach a better optimum" is unreachable by construction in the tested family | [E5-A7-001](empirical-findings/E5-A7-001-zero-gain-graph-census.md), [E5-A7-002](empirical-findings/E5-A7-002-matched-move-count-migration.md), [E5-A7-003](empirical-findings/E5-A7-003-single-local-optimum-cost-level.md), [T5-A7-001](theorems/T5-A7-001-exact-minimax-barriers-between-optima.md), [X5-A7-001](counterexamples/X5-A7-001-equal-cost-not-zero-gain-connected.md) |
| **A7 (instrument)** | **Integrity alarm I**: `local.or_opt` returns the input tour for some descriptors (2 per `n` unconditionally; A7 reports 21 of 22 gain-0 descriptors on its own instance — not yet independently reproduced). Any descent that assumes gain 0 ⇒ tour changed is wrong, and a zero-gain census that does not filter `result == T` counts self-loops | notes/tool-mathtools.md |
| **A5 (instrument)** | **Integrity alarm H**: `local.three_opt` omits 10–18 % of the distance-3 neighbourhood (2/20, 7/49, 16/96, 30/165 at n=6..9). Reproduced by the Lead with an independent code path; the Lead's added measurement shows the miss is **not** improvement-neutral (~8–12 % of random L1 instances), so every earlier "best 3-opt improvement" is a *lower bound* | [X5-A5-002](counterexamples/X5-A5-002-three-opt-generator-omits-tours.md) |
| **Advisor C1** | Recommended replacing a scalar loss algebra with (a) the **threshold filtration** of lock sets and its **blocker hypergraph**, (b) **boundary-profile composition** with an exact identity and two-sided bounds. Caught two errors in the Lead's own records (the `fg` cost 102 not 100; the 4-node sign condition) and one dead end in our framing (the rectangle does *not* refute additivity — it is value additive) | [C1](../advisor/round5/C1/ANALYSIS.md) |

## 5. The five round questions, answered at this block's boundary

- **Q1 (a cheap, accumulable compression-loss measure).** **Negative in the QEM
  form, positive in a different form, and the reason is structural:** a quadric
  sum is a squared norm and cannot represent "free individually, costly jointly"
  or a bottleneck, which is what the measured data contain. The one positive
  transfer is that the *transmission* operator (not the interface matrix)
  satisfies the min-plus Schur elimination identity exactly. No scalar quadratic accumulates: `R` is
  monotone but neither sub- nor supermodular; a **pure third-order coefficient
  exists** (`R(efg) = 7` with all three pairs free and all singles free, so no
  pairwise model can ever represent it); interactions are bimodal; the
  rank-2 pseudo-Boolean truncation contradicts a measured order-2 value
  (`20 < 38`). What *is* exact: the **blocker hypergraph** (`R(F) = max` over
  stored minimal blockers, any sub-inventory giving a certified lower bound) and
  the **boundary-profile identity** `R(F) = min_s [D(s) + Σ_i d_i(s_i)]` with
  `Σℓ_i ≤ R ≤ D(ŝ)+Σd_i(ŝ_i)`. Also exact: additivity on independent blocks
  (`T5-AUX-001`), which shows independence is the *only* clean additive regime we
  can prove.
- **Q2 (a block representation that supports merging and restoration).**
  **Positive, with a precise correction.** The carrier is the interface matrix
  `M_S(i,j)` for `CONTIG` and the T-hull for `ORDER`; the scalar path is the
  `FIX` special case. The exactness statement is *space-specific*, and mixing
  the spaces is an error the round actually committed (witness 38 vs 46). The
  `ORDER` state is **not closed** on pairings alone — this is the mathematical
  boundary of the representation.
- **Q3 (multi-scale structure of the residual).** **Negative, exact.** At every
  2-opt optimum the coarse-reordering move set contains no improving move
  (`0/17`), while the residual is fine-scale; a global exact null shows coarse
  improvements are *depleted* at optima. The multigrid analogy has no content in
  this regime.
- **Q4 (contraction + interface + joint dual → low-dimensional exact search).**
  **Negative in the measured regime, positive as algebra.** The parametric
  search is exact and cheap (`k=8` 1.4 ms, `k=12` ~60 ms), and the
  correspondence is a set identity — but the census says real differences are one
  alternating cycle with no cut vertices, so there is nothing to decompose, and
  contraction provably cannot be a complete exchange (`X5-A6-001`).
- **Q5 (topological migration among near-equal-cost solutions).** Open at this
  block (A7 in flight); the exact zero-gain/barrier machinery and the
  matched-move-count protocol are written and are the next block's first
  experiment.

## 6. What failed, and why it matters

- **The "compressed space is a union of locked classes" claim** (mine) — false
  for blocks of size ≥ 3; the defect was invisible to every fixture in the round
  because all early fixtures used blocks of size 2. Fixed by splitting `FIX` and
  `CONTIG`. Lesson: a selftest drawn from the same belief as the code is not a
  test (`AGENTS.md` §3), and a *size-2-only* fixture is a silent identity.
- **`solve_ports` as "the contiguous optimum"** — it is the `FIX` optimum; the
  audit's 38-vs-46 witness is now in the docstring.
- **A Monte-Carlo estimate presented as an exact product law** — `T5-AUX-001`'s
  table; the exact law is `(4/5)^r`. Corrected, with a correction history.
- **The 1-tree lock/ban certificate at maturity** — sound but vacuous: at
  `c(T) = OPT` every edge is certified identically, and no re-pricing helps.
- **Coarse reordering as a move space** — empty at 2-opt optima, by exact
  enumeration. This closes the naive ACC design.
- **`local.three_opt`** — 10–18 % of the 3-opt neighbourhood missing; an
  integrity alarm, now reproduced twice and flagged in the tool.

## 7. Next block (ordered)

1. **A9's decisive experiment** (in flight): does ACC ever improve a tour that a
   matched count of fine descents does not? Expect and accept a Negative Result
   if not; `E5-A5-001` predicts it.
2. **A6's scale question**: count alternating cycles of `LKH_tour Δ OPT` at
   `n = 50..200`. If also single-cycle, Q4 is a clean negative at scale, and the
   joint-exchange line should be closed rather than re-parameterised.
3. **Blocker hypergraph measurement** (advisor action 1): on `n ≤ 10` exact
   data, compute the blocker rank distribution and hunt for two triples with
   identical singleton/pair tables and different triple values — the only
   clean refutation of *all* pairwise rules.
4. **Boundary-profile gluing lemma** (advisor action 3): prove the `CONTIG`
   composition as set equality (A2 did `k ≤ 4`, `n ≤ 8`) and find a
   same-degree/different-pairing collision that an exterior observes.
5. **Partition selection**, not loss algebra: `E5-AUX-001` shows the partition
   dominates the loss (0–4 vs 100–266 units), but `X5-A3-002` now proves the loss
   is **not locally predictable** and `X5-A3-001` shows it is **not monotone in
   the number of blocks** (60/60 instances moved when two blocks were merged), so
   neither a greedy nor a Dörfler rule can be justified by local data. This is the
   round's sharpest open problem: only a *global* certificate (MF5-03's
   common-profile condition) could decide a partition, and that requires the
   gluing lemma beyond `k = 4`.
6. **Fix `local.three_opt`** and re-check every earlier 3-opt claim; the drop-in
   correct generator already exists in `tsp/routes/r5_a5/census.py`.

## 8. Boundaries

Exact small-case mathematics and instruments only. No LKH/EAX comparison was
run, so nothing here says ACC beats or loses to LKH at equal budget, and nothing
should be quoted as such. Reference optima were used only as research
instruments (the K8 fixture) and never as solver input.
