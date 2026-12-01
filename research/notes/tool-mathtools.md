# tool-mathtools — notes for the shared toolkit (`tsp/mathtools/`)

Route TOOL (permanent owner of the shared mathematics toolkit), session 2026-12-01/02.
Companion to `research/routes/TOOL/HANDOFF.md` (state) and
`tsp/mathtools/README.md` (API contract). This note records **defects found and
fixed** so the next holder does not re-introduce them.

---

## 0. The green command

```
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest          # full
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --quick  # ~10 s
taskset -c 15 .venv/bin/python -m tsp.mathtools.selftest --only exact,altstruct
```

Exit code 0 iff every check passed. Sections for modules not yet shipped print
`skip` rather than silently passing.

---

## 1. Defects in `exact.py` inherited from the mathtools-drop1 build (all fixed)

The drop-1 handoff said `exact.py` was "written but untested". It was in fact
**broken for every instance with exact ties**, which is exactly the case the
multi-optimum machinery exists for. Four distinct bugs, all in reconstruction:

1. **Singleton mask overwritten (the "broken parent chain" bug).**
   The DP base case is `f[b+1][1<<b] = D[0][b+1]`, with a single-bit `mask`.
   The main loop also visited that `mask`, and computed `rest = mask ^ (1<<e) = 0`,
   found no predecessor, and (with the `bp > 0` guard) either left a stale
   parent or overwrote the base case. Fix: `if mask & (mask - 1) == 0: continue`
   — singleton states are base cases and must never be recomputed.
2. **Parent stored as a vertex instead of a predecessor state.**
   `par[k][mask] = bp` (the predecessor *vertex*) is ambiguous: the same vertex
   can appear in different states. Reconstruction must recover the predecessor's
   `mask`. In Python, `par[k][mask] = (rest << 8) | bp`; in C, an `int8_t` parent
   plus the mask walk. The walk now validates `(pv >> 8) == prev_mask` and raises
   instead of returning a wrong tour.
3. **`if bp > 0` guard.** Rejected a legitimate predecessor vertex 0; must be
   `>= 0`.
4. **`all_tours_count(n)` off by a factor of 2** (`range(2, n)` → `range(1, n)`).

The C backend previously reran the whole Python DP just to reconstruct a tour
for `n > 15`; it now returns the tour itself (`lib_hk_tour`), so the C path is
genuinely fast and C == Python bit-identical (value and canonical tour) at
n = 5, 8, 11, 13, 16.

*Lesson for the next toolkit holder:* a "reconstruct from DP parents" routine
is not tested by comparing **values**. Test that the reconstructed tour is a
permutation of the right cost **and** that it is one of the tours the
brute-force optimum list contains. Ties are what break it.

---

## 2. Counting convention for optimal tours (important: M-C builds statistics on it)

`exact.count_optimal_tours(D)` counts **edge-set classes**, not sequences:

* the DP counts directed optimal tours *starting at 0* and divides by 2;
* a Hamiltonian cycle through 0 is visited exactly twice from 0 (its two
  orientations), so `count / 2 = #distinct edge sets`;
* the `2n` rotation/reflection representations of one tour collapse to 1.

So for an all-ties `n`-city matrix the answer is `(n-1)!/2`
(`n=8` → 2520, verified against `all_tours_count`). `enumerate_optimal_tours`
returns one canonical representative per class and deduplicates by edge set
(needed: with zero-cost edges the tight-arrow walk can reach the same tour by
two different arrow paths).

`cap` semantics: the count is **censored** — `None` means "more than `cap`",
never a wrong number. `enumerate_optimal_tours(..., with_flag=True)` returns
`truncated=True` when it hit the cap; the returned tours are the
lexicographically smallest ones.

---

## 3. `altstruct.py` — the corrected symmetric-difference structure (D-MA-001)

Implementing EXT1-01's correction exposed how easy it is to write a
plausible-but-wrong decomposition. Recorded here because M-A is cross-checking
against this module:

* **Degrees.** `deg_D(v) = 4 − 2m(v) ∈ {0, 2, 4}`. A degree-4 vertex (m=0) is
  the case the original theory dropped. Verified on the 5-point artifact:
  vertex 2 has degree 4, and its trail `0-2-1-3-2-4-0` visits vertex 2 **twice**.
* **Decomposition is a transition system, not a greedy walk.** At a degree-4
  vertex the 4 incident `D`-edges (2 T-edges, 2 T′-edges) are paired such that
  each T-edge meets exactly one T′-edge; there are exactly 2 such pairings at
  each degree-4 vertex, so `2^{z(D)}` decompositions. Walking greedily
  ("take the smallest unused opposite-colour edge") produces trails that are
  closed and edge-disjoint but do **not** split at the right places.
* **Closure test.** A trail closes when the *transition pairing* points back at
  the edge the walk started from — not merely when the walk arrives at the
  start vertex (a degree-4 origin needs a second visit).
* **A 3-edge closed alternating walk is not a trail.** `T′–T–T′` returns to its
  origin but splits 2:1 in colours. A valid trail has `|C∩T| = |C∩T′|`, hence
  even length. *(This was my own most persistent bug: I had `verify` requiring
  `len % 2 == 0` while the generator produced odd trails; both were "fixed" in
  turn. The invariant that matters is the colour balance, and even length is
  its consequence.)*
* **The trail count is not determined by D.** Earlier drafts asserted
  `len(trails) == z(D)` (and separately `== max(1, z(D))`). Both are false:
  D-MA-001 (C) says the number of *decompositions* is `2^{z(D)}`; the number of
  trails *within* one decomposition varies with the transition system. `verify`
  now checks only the real invariants: closed alternating trails, exact edge
  partition, colour balance per trail, and `Σ|C∩T| = |T \ T'|`.
  `count_decompositions(D)` gives `2^{z(D)}` separately.
* **`z(D) = 0` does not imply a single trail in general**, but `D` is then one
  simple cycle (checked by `is_simple_cycle`).

Evidence: 3 200 random tour pairs (n = 4..19) × both transition systems
(6 400 decompositions) all verify; `exchange(T, D) == T'` on all of them.

---

## 4. LP normalisation (lpmatrix) — read before comparing tables

Two published formulations differ only by normalisation and the difference has
already caused table-to-table confusion:

* the Lead's validated `research/audits/artifacts-v2/ext1-lp-thresholds.py`
  uses the **slack** form `Σ_e c_e ≤ 1`;
* route-ma's `exactlp.py` uses the **equality** form `Σ_e c_e = 1`.

`lpmatrix.exists_matrix_making_tour_local` implements the **equality** form
`Σ_e c_e = 1` and documents the rescaling: if a matrix with `Σ c = s ≤ 1`
witnesses a gap `δ`, then `c/s` has `Σ c' = 1` and gap `δ/s ≥ δ`, so the
supremum over the equality form is never smaller. Conversely any equality-form
witness is slack-form feasible. **Hence `δ*` from the two forms agree** (the
slack form is a relaxation, but the optimum is attained at `Σ c = 1` whenever a
witness exists, because scaling preserves all constraints and the objective is
homogeneous of degree 1). Tables must state which form was used *and* that the
values are unit-sum-normalised (they are not comparable to raw TSPLIB costs).

---

## 5. LP bugs that make a threshold table quietly wrong (found 2026-12-01)

Both were found only by brute-force verifying a witness, and both produce a
*confident, wrong* answer rather than an error:

1. **Missing far-tour row.** With `c(T) − c(T*) ≥ δ` absent from `A_ub`, δ is
   free and the LP optimises it up to whatever bound is present — it returned
   exactly the cap (`δ = n`) and would have been read as "counterexample with a
   huge gap". Any LP whose objective appears in exactly one constraint must be
   checked by asking *what bounds it from above*.
2. **Incomplete triangle rows.** Generating metric constraints for only one
   "long side" per triple (`a<b<c` with `c` long) certifies non-metric solutions
   as metric. Symptom: `verify_witness(...)["metric_ok"] == False`. Every triple
   needs all three rows.
3. Sign trap: the δ bound row must be `δ ≤ n`, i.e. `+1·δ ≤ n`; `−1·δ ≤ −n`
   states `δ ≥ n` and makes the model infeasible.

**Rule for every LP table in this programme:** each published δ* must be
re-derived by `lpmatrix.verify_witness` (brute force over all tours) on the
witness matrix, and the result `local=True, optimal=False, metric_ok=True`
recorded next to it.

## 6. `dual.certified_exclusion` — a rule that looks right and is not

`rc(e) > UB − LB ⇒ e excluded` was implemented, then **refuted** by
`certified_exclusion_check` (an optimal tour used an "excluded" edge). The
justification usually given silently assumes the reduced costs of the *rest* of
the tour are non-negative, which is only true with a restricted bound on tours
through `e`. The shipped function therefore brute-forces the answer for
`n ≤ 9` and returns reduced-cost *candidates* (flagged, `is_certified(n)=False`)
above that. Do not upgrade those candidates to proofs.
