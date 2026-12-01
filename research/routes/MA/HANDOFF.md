# HANDOFF — MA (Graph theory & combinatorics of TSP tours)

**Status:** continue
**Generation:** successor of the pre-continuation agent → `ma-correction` (2026-12-02, EXT1-01/02 round, **STOPPED EARLY after ~25 min by Lead order**) → next holder
**Last updated:** 2026-12-02
**Context trigger:** session stopped mid-round by the Lead; Step 1 (correction records) only 1 of 8 done, Steps 2–3 not started.

## Current mathematical problem

The M-A route was **substantially wrong** and is in a correction round (external review
EXT-01, confirmed by the Lead). The old picture ("for n≤7 a CE-local tour is optimal
because two alternating cycles need ≥8 vertices; the n=8 obstruction is two vertex-disjoint
4-cycles") is **void**: `T△T'` has vertex degrees in {0,2,4}, the alternating closed-trail
decomposition is not unique, and a 3-opt-neighbour optimum can be invisible to the strict
simple-cycle neighbourhood. **The real object** is now:

> For each (n,k) and each reading of the move family (strict simple-cycle `N_cyc`,
> single-trail exchange, `k`-opt distance), what is the LP threshold `δ*(n,k)` — the largest
> `δ` such that a tour can be locally optimal and `c(T) − c(T*) ≥ δ`? `δ* > 0` ⇒ failure exists.

## Established definitions and results (CAREFULLY: only these are trustworthy)

- **D-MA-001 (corrected, still to be *written up*; the file on disk is WRONG).** Put
  `m(v) = |E(T) ∩ E(T') at v|`. Then `deg_D(v) = 4 − 2m(v) ∈ {0,2,4}`; `D` is Eulerian;
  `D` is 2-regular exactly at vertices with `m(v)=1`. Each vertex of degree 4 has its
  incumbent edges one in `T` and one in `T'`; the ×2 switch at a degree-4 vertex is a
  **transition system**. `#{trails decompositions} = 2^{z(D)}`, `z(D) = #{v : deg_D(v)=4}` (**verified** in `altcycle.py`).
  **Invariant:** `z(D) + r(D)` is fixed and every T-edge alteration is compensated by
  a non-T edge, so `|T \ T'| = |D|/2 = ... = k`.
- **D-MA-002 (corrected):** `N_2 ⊆ N_k`; `N_3 ⊄ N_cyc`  (witness: X-MA-001).
- **X-MA-001 (WRITTEN, verified).** n=5 metric instance: `T` 2-opt-local & CE-local (strict),
  `c(T)=60 > c(T*)=50`; `deg_D=(2,2,4,2,2)`; two trail decompositions; metric but **NOT
  Euclidean** (Schoenberg negative eigenvalues).

## Known counterexamples and failed methods

- **X-MA-001** (above) — kills L-MA-002(i) and (iii) at n=5, the inclusion `N_3 ⊆ N_cyc`, and
  the uniqueness/vertex-disjointness clauses of old D-MA-001.
- **lpthresh.py `certificate()` is BROKEN** (fails `--selftest`): it solves a homogeneous
  Farkas system that does not encode the `c ≥ 0, Σe c_e ≤ 1` normalisation. The correct
  general certificate shape appears to be `c(T) − c(T*) ≤ Σe c_e` (both sides bound by the
  same normalisation), which is **valid but weak**; it must be sharpened with the neighbour
  multipliers to give the true `δ*(n,k)`.

## Main mathematical obstacle

Proving `δ* = 0` requires a *non-trivial* non-negative rational combination `λ` of the
neighbour-tour incidence vectors `v_T − v_{T'}` with a matching normalisation bound — not the
trivial `λ = 0` certificate that `lpthresh.py` returns. **This is the blocker for L-MA-003.**

## Next concrete steps (ordered, small, each persists a file)

1. **Fix `certificate()`** so it emits `λ ≥ 0` such that `d + Aλ ≤ t·1` with `t` the LP value,
   and verify with `Fraction` and in exact integer arithmetic. (Half-done: `d + Aλ ≤ 1·1` is
   always feasible; the interesting part is forcing the *tight* `t` and then re-deriving
   `δ*` from the primal.) Write `L-MA-003` when `δ*` table is exact.
2. **Write** the seven missing correction records (`D-MA-001`, `D-MA-002`, `L-MA-002`,
   `DR-MA-001`, `C-MA-001`, `C-MA-002`, `O-MA-001`) with `## Correction history` quoting the
   wrong sentence. Copy the exact wrong quotes from the pre-correction files still on disk.
3. **Euclidean question** (open, needs its own search): *metric* ≠ *Euclidean*; the n=5
   witness is **not** Euclidean. Re-search with MDS-based random search + exact verification
   for the smallest n with a 3-opt-local non-optimal Euclidean instance, and 4-opt.
4. **Step 3 (superposition)** — see below.

## Exact position / gaps

Old L-MA-002 proof's fatal step: "the components are vertex-disjoint, so `c ≥ 2 ⇒ n ≥ 8`".
`D` is a single *trail* at n=5 with degree-4 vertices, so "2-cycles ⇒ ≥8 vertices" is false;
and a 3-opt move is a *6-cycle*, not a 4-cycle, at n=5. **Both clauses of L-MA-002 refuted.**

## Must-read files and knowledge IDs

`research/counterexamples/X-MA-001-*.md`; `tsp/routes/ma_graph/altcycle.py` (correct,
reuse it); `tsp/routes/ma_graph/lpthresh.py` (reuse the LP, **fix the certificate**);
`research/audits/artifacts-v2/ext1-five-point.{py,json}` (Lead's independent copy).

## Running experiments / resume

None running; no partial compute state. Everything reproducible with
`taskset -c 8 .venv/bin/python tsp/routes/ma_graph/altcycle.py --selftest` (green).

## Resource/coordination notes

Pinned `taskset -c 8`; ≤2 processes; ~3 GB. Write scope: `tsp/routes/ma_graph/**`,
`research/notes/ma-*`, `research/routes/MA/**`, `*-MA-*` KB records.

## Recommendation to successor

**Do Step 1 first** (cheap, fully specified, the parent is waiting on exactly these
records); the science content is already settled and lives in X-MA-001 + this file. Only
then touch the LP. Do not attempt any long computation before the correction records exist.
