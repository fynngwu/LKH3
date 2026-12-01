# O-MA-001 — Exactness thresholds and local-search barriers (rewritten)

- **Type:** Open Problem
- **Route:** M-A
- **Owner:** route-ma (rewritten from `math-graph`'s 2026-12-01 version)
- **Date:** 2026-12-02 (original 2026-12-01)
- **Status:** open (partially **resolved** by L-MA-003 / X-MA-002: the threshold tables for
  `N_2`, `N_k`, `N_cyc`, `N_trail` are settled for the readings given; what remains open is
  the metric/Euclidean refinement and the superposition question with ≥ 2 pieces)
- **Strength:** proved (parts), speculative (parts)
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** D-MA-001 (corrected), D-MA-002 (corrected), L-MA-003, X-MA-001, X-MA-002, L-MA-004

## Statement

**(Q1) Threshold tables — SETTLED (L-MA-003).** For a move family `X ∈ {N_k (k-opt distance),
N^k_strict (genuine k-opt), N_cyc (strict simple cycle), N_trail (single alternating trail)}` and
`n`, define

    δ*_X(n) := max over c ≥ 0, Σ c_e ≤ 1, T'-local for every T' ∈ X(T), and T* ∉ X(T)
               of   c(T) − c(T*),

computed for the canonical `T = (0,1,…,n−1)` (every tour is a relabelling, so one LP per `(n,X)`
suffices). `δ*_X(n) > 0` ⟺ an `X`-local non-optimal tour exists at scale `n`. L-MA-003 proves the
tables, with exact Farkas certificates for the exact cases.

**(Q2) Metric version — settled except Euclidean.** Same question with the triangle inequalities
`c_ab ≤ c_ac + c_bc` added to the LP, plus the Euclidean realisation question: for which `(n,X)`
is there a **Euclidean** (point-set) instance? The `n=5` metric witness is **not** Euclidean
(Schoenberg eigenvalues negative, X-MA-001), and the LP with triangle inequalities is not small
enough to be solved in exact rational arithmetic at `n = 7, 8` in this session; whatever is known
is recorded in L-MA-003 §4 with its method.

**(Q3) Superposition — the real barrier question (X-MA-002, L-MA-004).** Given a tour `T` and a
tour `T*` with `k = |T\T*| = k_1 + k_2` and `T△T* = D_1 ⊔ D_2` (edge-disjoint, each `D_i` a single
alternating trail), can one have `g(D_1) < 0`, `g(D_2) < 0` while every **single connected**
exchange `T△D` with `D ⊆ D_1 ∪ D_2` is non-negative or non-tour-producing? Equivalently: how many
"negative pieces" can a local optimum hide?

**(Q4) General structure.** Is there a *monotone* exactness theorem of the form "`X`-local ⇒
optimal for `n ≤ n_X`" with `n_X` growing in the neighbourhood, and can `n_X` be characterised
combinatorially (e.g. by the smallest `k` with `2k > n`)? Known: `n_{N_cyc} = 4 < n_{N_2}`, i.e.
the strict cycle-exchange family is *not* monotone in `k` (L-MA-003 §2).

## Assumptions

Symmetric costs; `δ*` normalisation `c ≥ 0, Σ_e c_e ≤ 1` (homogeneity — cost matrices are cones);
ties allowed (non-strict locality); tours undirected. Metric clause: triangle inequality; Euclidean
clause: `c_ab = ‖p_a − p_b‖_2` for points `p_i ∈ R^d`, any `d`.

## Motivation

Replaces the old framing, which rested on the false belief that the smallest obstruction is two
vertex-disjoint 4-cycles at `n = 8` (see correction history). The threshold tables tell exactly
where sequential local search can be trapped, and Q3 is the honest local-search-barrier question
that survives the correction.

## Derivation

Q1 is a finite LP per `(n,X)`; exactness proofs are Farkas certificates (L-MA-003). Q2: the
triangle inequalities are homogeneous and add `6·C(n,3)` rows. Q3: see L-MA-004 for what is
provable; the key structural fact is D-MA-001(C) — with `z(D) = 2` the *same* `D` admits a
decomposition into two 4-gons and one into an 8-trail, so "two negative pieces" and "one negative
move" are different objects only because no *legal* single move corresponds to the 8-trail.

## Evidence

`tsp/routes/ma_graph/exactlp.py` (exact rational LP + Farkas certificates, `exactlp.json`);
`tsp/routes/ma_graph/superpose.py` (Q3, `superpose.json`); `X-MA-001`; `X-MA-002`.

## Status

open; Q1 settled by L-MA-003 (2026-12-02), Q3 attacked with an explicit smallest example in
X-MA-002.

## Correction history

**Wrong sentences, quoted verbatim (original 2026-12-01):**

> (a) 2-opt: L-MA-002 gives exactness for n <= 5, so the candidate threshold is n=6
>      (a failure would have T△T* a single 6-cycle);

> (b) 3-opt (|T\T'| <= 3): exactness for n <= 7, so the candidate threshold is n=8
>      (needs T△T* = two 4-cycles);

> (c) N_cyc (single alternating cycle of any length): exactness for n <= 7, candidate
>      threshold n=8 (C-MA-001);

> Counting argument (L-MA-002): a non-optimal local optimum T with optimal T* needs a
> non-single-cycle or too-long-cycle difference; the smallest configuration for a
> multi-cycle difference is two 4-cycles (8 vertices), and for a single k-opt-invisible cycle
> length 2k+2.

**Verdict.** Every one of these is the **vertex-disjointness step** in disguise: "two 4-cycles
need 8 vertices", "a 6-cycle needs 6 vertices", "a single k-opt-invisible cycle has length 2k+2"
all count *distinct vertices of a simple cycle*, but the difference of two tours is an Eulerian
graph of maximum degree 4 whose pieces are closed *trails* that revisit vertices, so the resource
count is the trail length `2k`, not `4` per piece. The true thresholds (L-MA-003) are
`n=5` for `N_2` and `N_cyc` (not 6, not 8), `n=6` for `N_3` (not 8), and the "multi-cycle vs
long-cycle" dichotomy is replaced by "strict simple cycle vs repeated-vertex trail".

## Open Questions

1. (Q2) Euclidean realisability per `(n, X)`; smallest `n` with a Euclidean 3-opt-local
   non-optimal instance (random search found one at `n=6`, needs a written record).
2. (Q3) ≥ 3 negative pieces in one local optimum; does the number of hidden negative pieces grow
   with `n` (it must, by the padding construction)?
3. (Q4) Is `n_X` always `4` for `N_cyc`/`N_2`-like families, i.e. is there any family whose
   exactness threshold exceeds `n = 5`? (`N_trail` seems to be such a family, L-MA-003.)

## Review Notes

(empty)
