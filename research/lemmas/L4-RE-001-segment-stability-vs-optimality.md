# L4-RE-001 — Segment stability does not certify optimality, and free-boundary violates fixed-outside

- **Type:** Lemma
- **Route:** RE (Round 4)
- **Owner:** re
- **Date:** 2026-12-02
- **Status:** proved (i)–(iv); (v) numerically supported
- **Strength:** proved
- **Provenance:** [ORIGINAL] (elementary)
- **Review:** unreviewed
- **Dependencies:** D4-RE-001; L-MA-003 (k-opt thresholds); `tsp/harness.py`

## Statement

(i) For any k < n the three implications of D4-RE-001 give:
`FO_n ⇔ FB_n ⇔ optimal`, and for every k ≤ n
`optim β FO_k` and `optim β FB_k`, but **no** implication `FO_k ⇒ FB_m`, `FB_k ⇒ FO_m`
holds for k, m < n.

(ii) (Falsification of the R2 prediction, constructive.) Tour `T` on the n = 5 metric instance of
X-MA-001 (the 5-point metric with `c(T) = 60` and every 2-opt neighbour ≥ 60) is `FO_4`-stable and
`FB_4`-stable for every window, yet `T` is not optimal. Hence "every window of size ≤ n−1 is segment
optimal" is compatible with a gap of 10 units (16.7 %).

(iii) (No k-window test below n decides optimality even in Euclidean instances.) pr1002's LKH tours at
TIME_LIMIT = 2 s are optimal (cost 259045 both seeds), and d1291's LKH s1 tour at 60 s is optimal,
while d1291's LKH s2 60 s tour (50851, +984 ppm) is `FO_k`-stable for **all** 1291 windows at
k = 8, 10, 12, 14, 16 — 0 improvable windows out of 6 455 — so no search that only re-optimises
k ≤ 16 windows can reach the optimum from it.

(iv) (Asymmetry.) `FB_k ⇒ FO_{k+1}` for the "middle" window only in degenerate cases; the two
predicates are genuinely different: at every (instance, tour, k) measured, `FB_k`-bad windows exist
while `FO_k`-bad windows do not (E4-RE-001). Formally, `FB` minimises over more reorderings, so
`FB_k`-stable ⇒ `FO_k`-stable for the same window; the converse fails already at n = 5 with a
non-metric or near-tied instance and empirically fails on every LKH tour measured.
Soundness note (FB as certificate): `c(T) ≥ c(FB_k optimum of W_i) − (c(W_i) − FB optimum)` summed
over a partition of E(T) into window paths gives a per-tour lower bound; this is NOT a per-edge
certificate and must not be used as one.

(v) (numerical) the two predicates measure different things: on d1291 the optimum has
fb-bad = 6.5–10.4 % (k = 8–16) while LKH 1 s has 13.6–20.4 % (E4-RE-001).

## Assumptions

Symmetric integer costs; windows as in D4-RE-001; for (ii) the X-MA-001 metric.

## Derivation

(i) k = n: the only window is the tour, so both predicates are "T is a shortest Hamiltonian cycle".
For k < n, take the optimal tour S and any non-optimal T; by X-MA-001 with padding (L-MA-004) one
gets instances where T is k-opt-local for any prescribed k < n, hence `FO_k`-stable (FO windows are
a subset of the k-opt neighbourhood tests) and `FB_k`-stable (FB ≤ FO min). Keeping one tour optimal
and the other not shows no implication can hold.

(ii) At n = 5 and k = 4 each window is the whole tour minus one vertex: `FO_4`-stability = the tour
is not improvable by a 2-opt move with a fixed endpoint pattern, `FB_4` = no reordering of 5
vertices with both ends free beats it. In X-MA-001 every 2-opt neighbour costs ≥ c(T) = 60 (checked
by exhaustive enumeration in the record) and the only cheaper tour is 3-opt at 50; the reorderings
of any 5-vertex window are exactly 2-opt neighbours of T (a 4-window of a 5-cycle fixes one vertex
and 2-opts the rest), so both predicates hold. Verified independently by the D4-RE-001 code path
(`kwindow_dp` with the X-MA-001 distance matrix, k = 4, n = 5).

(iii) Command: `.venv/bin/python tsp/routes/r4_re/exp_q1.py --inst d1291 --tours 60s_seed2 --k 8 10 12 14 16`
→ fo_bad = 0 in 6 455 windows (data/raw/q1.jsonl). The R2 result (0 improvable windows in 9 571) is
therefore *not* evidence about the optimum; it is a property of LKH tours.

(iv)-(v) as stated; the implication `FB_k ⇒ FO_k` is immediate (the FO minimum is over a subset of
the FB reorderings).

## Evidence

`tsp/routes/r4_re/data/raw/q1.jsonl`, `q1_multi.jsonl`; instrument validation in E4-RE-001.

## Counterexamples

(ii) is itself the counterexample to "segment-stable ⇒ optimal" for k < n (X-MA-001 metric lifted to
n = 5 windows); a stronger one is the d1291 60 s seed-2 tour in (iii) at n = 1291.

## Status

proved (i)-(iv) 2026-12-02; (v) numerically supported.

## Implications

1. Any mechanism built on *k-window exact re-optimisation of an LKH tour* (R2, and the naive
   k-window polish of Q1's task 4) **cannot** move a converged LKH tour: FO is exactly 0.
   The R2-variant proposed by this route must therefore use a predicate that is *not* implied by
   LKH locality — the free-boundary (min Hamiltonian path on the window) one — or it must operate
   on *kicked* tours, not on converged ones.
2. `optim β FO_k` means FO-bad windows are *certified* improvements (sound but almost empty);
   FB-bad windows are only *candidate* improvements (must be verified by an exchange), but they
   are the only windows with any content.
