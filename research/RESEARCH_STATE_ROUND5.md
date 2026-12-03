# RESEARCH_STATE_ROUND5 — Adaptive Combinatorial Coarsening (ACC)

Updated by the Lead. Read before starting and at every handoff. A successor must
resume from this file + the Round-4 index + its own route HANDOFF.

## 0. State line

Status: **Round 5 opened 2026-12-03 12:00** (Asia/Shanghai). Theme: *Adaptive
Combinatorial Coarsening* — compress the degrees of freedom of a combinatorial
optimisation problem while retaining the decisions that matter, with reversible,
error-driven, cross-scale operators. TSP is the experimental field.

Inherited position (do not re-litigate):
1. Rounds 1–4 did **not** beat LKH-3.0.6 at equal budget (0-for-4).
2. Exact window/segment local optimisation on mature LKH tours has near-zero
   yield (R2: 0 ppm).
3. Candidate admission is saturated at k ≥ 5; candidate ordering inside LKH is
   at seed-noise level. Learning candidates is closed (E4-RK-001, E4-AUX-001).
4. OPT Δ LKH-LS is a bundle of 3–6 small cycles, or one large cycle in the same
   basin, or a near-zero-cost plateau of hundreds of edges (E4-RE-002).
5. Joint dual bounds are mathematically sound (T-ME-003, DR-FUSION-001) but have
   **no** measured computational payoff yet.
6. LKH already has patching, non-sequential moves, candidate sets, tour merging
   (IPT/GPX2); EAX already assembles several alternating cycles.

## 1. What Round 5 must produce

Mathematical structure first, algorithms second. The five target questions
(charter §9 of the round prompt):

- Q1 a cheap, accumulable measure of the loss caused by *compressing* variables;
- Q2 a block representation that keeps the connection information needed to
  merge and restore;
- Q3 whether the residual error of a local optimum has an identifiable
  multi-scale structure;
- Q4 whether contraction + interface state + joint dual bounds turn a complex
  exchange into a low-dimensional exact search;
- Q5 whether topological migration among near-equal-cost solutions finds new
  search exits.

A negative answer with a proof/reproduction is an acceptable round product.

## 2. Environment (unchanged from Round 4)

- Host: 24 cores, 15 GB RAM shared (1–3 GB free), load 1.5–8. Heavy runs are
  serial and interleaved; small-case exact enumeration (`n ≤ 10`) is cheap and
  may run in parallel.
- Python: repository `.venv` (`.venv/bin/python`); numpy/networkx/pytest present.
- Binaries: `vendor/lkh3-official/LKH` (reference), `vendor/builds/r4-src/LKH`
  (instrumented).
- **New instrument (Lead, this round):** `tsp/mathtools/coarsen.py` — exact
  compression error `R(F)`, Moebius interaction coefficients, path-block
  interface matrices, min-plus merge, and an exact ports DP for compressed
  tours. Selftest: `.venv/bin/python -m tsp.mathtools.coarsen`.

## 3. Reserved namespaces (Round 5)

| route | record prefixes | write scope |
|---|---|---|
| A1 | D5-A1 / L5-A1 / T5-A1 / C5-A1 / X5-A1 / E5-A1 | `research/routes/A1/`, `tsp/routes/r5_a1/` |
| A2 | …-A2 … | `research/routes/A2/`, `tsp/routes/r5_a2/` |
| A3 | …-A3 … | `research/routes/A3/`, `tsp/routes/r5_a3/` |
| A4 | …-A4 … | `research/routes/A4/`, `tsp/routes/r5_a4/` |
| A5 | …-A5 … | `research/routes/A5/`, `tsp/routes/r5_a5/` |
| A6 | …-A6 … | `research/routes/A6/`, `tsp/routes/r5_a6/` |
| A7 | …-A7 … | `research/routes/A7/`, `tsp/routes/r5_a7/` |
| A8 | …-A8 … | `research/routes/A8/` |
| A9 | …-A9 … | `research/routes/A9/`, `tsp/routes/r5_a9/` |
| A10 | AUD-V-5-* | `research/audits/`, `research/routes/A10/` |
| AUX (Lead) | D5-AUX / L5-AUX / E5-AUX / T5-AUX | `research/routes/AUX/`, `tsp/mathtools/` |

Record types: Definition / Observation / Conjecture / Lemma / Theorem /
Counterexample / Empirical Finding / Algorithm / Negative Result, in
`research/{definitions,lemmas,theorems,conjectures,counterexamples,
empirical-findings,algorithms}/` following `research/templates/KNOWLEDGE_RECORD.md`.
Never promote your own conjecture to Theorem; only `AUD-V-5-*` review can.

## 4. Ground truth verified before dispatch (Lead, 2026-12-03)

Run `.venv/bin/python -m tsp.mathtools.coarsen`:

- Manhattan rectangle A(0,0) B(a,0) C(a,b) D(0,b): `opt = 2a+2b`, every side has
  `R = 0`, and **`R(AC) = R(BD) = 2·min(a,b)`** exactly for `a,b ∈ 1..5`
  (not `2c`: `c(diag) = a+b`, so `R/c = 2min(a,b)/(a+b) ≤ 1`). Square `a=b=1`
  gives `R(diag) = 2`, matching the round brief.
- Symmetric 4-node matrix `c01 = c23 = a`, other edges `b`: three tours cost
  `2a+2b, 2a+2b, 4b`. For **`b > a`** every single edge has `R = 0` and a pair of
  `b`-edges inside the all-`b` tour has `R(e,f) = 2(b−a)`; the joint failure needs
  `b > a` strictly. For `b < a` the `a`-edges are the expensive ones
  (`R = 2(a−b)`), so the "all singletons free" phrasing is only valid under the
  sign condition. **[CORRECTED 2026-12-03 after advisor C1.]**
- Manhattan rectangle, second fact: `R(AB, AC) = 2a = R(AB) + R(AC)` for
  `0 < a < b`, i.e. the rectangle is *value additive*, so it does **not** refute
  additivity; additivity is refuted by the 4-node family and by a measured
  `R(f,g) = 38` against `R(f) = R(g) = 18` on the n=7 instance in
  [E5-AUX-001](empirical-findings/E5-AUX-001-compression-error-is-bimodal.md).
- One exact instance where pairs do not determine triples (n=7, L1): singles
  `18,18,18`; pairs `18,18,38`; triple `40`; Moebius `m(ef)=m(eg)=−18`,
  `m(fg)=+2`, `m(efg)=+20`; the rank-2 truncation gives 20 < 38, contradicting a
  measured order-2 value.
- Path-block merge on the 1-D fixture `x = (0,2,3,6)`, `A={0,1}`, `B={2,3}`:
  min-plus merge equals the independent contiguous brute force on all four
  port pairs (`M(0,3)=6, M(0,2)=9, M(1,3)=8, M(1,2)=11`).
- Ports DP equals brute force over block orders × directions on 40 random L1
  instances, `n = 6..8`, random partitions into blocks of size 2–3.

## 5. Standing negative list (do not re-run)

Everything in `RESEARCH_STATE_ROUND4.md` §4, plus: random candidate
augmentation; learned candidate admission/ranking at k ≥ 5; time-budget
scheduling of LKH trials; stall-triggered restarts; exact segment/window local
search; hierarchical decomposition boundary cycles.

## 6. Open escalations

- Active subagent cap: 8, all on provider `cc-switch-open-code-go`,
  model `deepseek-v4.1-flash`.
- Reference tours/optima are research instruments only; never inputs to an
  evaluated solver (`algorithm_eval_protocol.md`).

## 7. Round-5 log (Lead)

- 12:00 opened. `tsp/mathtools/coarsen.py` written; hand cases of A1/A2/A3
  verified before any route was dispatched (§4 above).

## 8. Block-1 close (2026-12-03 13:10)

Ten routes dispatched in two waves (A1–A7 + A10, then A8/A9). Results indexed in
`INDEX-ROUND5.md`; method families in `METHOD_REGISTRY_ROUND5.md`.

Closed with evidence: MF5-01 (scalar loss algebra, falsified), MF5-05 (coarse
reordering, exact negative), MF5-06 (dual certificates at maturity, vacuous),
MF5-07 (compressed joint exchange, no headroom at `n ≤ 12`). Still open: MF5-02
(blocker rank), MF5-03 (boundary-profile gluing beyond `k=4`), MF5-04 (`ORDER`
state closure), MF5-08 (partition *selection* is the only lever that pays),
MF5-09 (plateau migration, unmeasured).

Three Lead-published claims were refuted during the block and corrected with
correction histories: the "compressed space is a union of locked classes"
statement, the `T5-AUX-001` survival table (Monte Carlo presented as exact), and
the 4-node family's "every single edge has `R = 0`". A tenth instrument defect
(`local.three_opt`, 10–18 % coverage loss) was found by A5, reproduced by the
Lead, and propagated as integrity alarm H.

Advisor consultation C1 used (1 of 5). Its two structural proposals (blocker
hypergraph; boundary-profile identity) are the highest-value open items and are
the first work of the next block, together with A9's ACC ablation and A6's
one-scale-up alternating-cycle count.
