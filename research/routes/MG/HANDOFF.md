# HANDOFF — M-G (math-open)

**Status:** active — block 1 complete, block 2 not started.
**Generation:** 1 → successor
**Last updated:** 2026-12-02 (agent math-open)
**Context trigger:** 30 % / session closed / time budget

## Current mathematical problem

The **algebra of the tour polytope under the canonical inner product**: tours as
0/1 points x^T ∈ {0,1}^E, M0 energies ⟨H,x^T⟩²−⟨x,x⟩, entry potentials h (of
covers) and rank families (D-MG2-001); and the **degree-2 ("segment"/2-matching)
LP** as the linear relaxation of the same point set (T-MG2-001). The question the
block answered: *which squared-linear / relaxation views can be exact, and which
provably cannot?*

## Established definitions and results

| ID | record | status |
|---|---|---|
| D-MG2-001 | M0 arithmetic, entry potentials, rank families | definitions accepted; D6 proved |
| L-MG2-001 | one-cover M0 = algebra of k(T)=|T∩T_0|; n+1 values; cost-blind | **proved** |
| T-MG2-001 | segment LP: LP ≤ 2Mopt ≤ OPT; LP=OPT ⟺ integral tour exists; LB(y) valid for all y; deviation identity | **proved** (5 parts) |
| X-MG-001 | inherited Sobolev sandwich refuted (Q = Σc³/2L², local) | refuted |
| C-MG2-001 | tight audit field certifies only optima | conjecture, 0 falsifiers / 8 tight fields |
| C-MG2-002 | "integral LP optimum is a tour" | **refuted** (700 integral, 14 = OPT) |
| DR-MG2-001 | what the representation cannot do | proof-sketch |

## Unproven conjectures

* **C-MG2-001** (general fields): every tight y certifies only optimal tours.
  Proved for LP-marginal y by complementary slackness. Open: construct tight
  non-LP fields and test; look for a proof via the residue polytope
  {x ∈ 𝒫 : Σ r_e x_e = 0}.

## Exact position of current proof/derivation

* L-MG2-001: complete.
* T-MG2-001: complete (elementary; needs independent review, and a literature
  check — (1)–(3) are almost certainly folklore).
* C-MG2-001: LP-marginal case complete; general case tested only.

## ID collision with a parallel M-G session (must read)

A parallel M-G agent (`math-open2`, ~21:25–21:35) created records whose IDs
collide with this block's: `D-MG-001-sobolev-tour-form`,
`X-MG-001-defect-negative-tree-metric`, `C-MG2-001-sobolev-energy-predicts-quality`,
`C-MG2-002-squared-cost-nearest-neighbour`, `T-MG-002-defect-level-stationarity`,
`T-MG-004-sobolev-sandwich`. **All of that line is `refuted`** (its own
`CORRECTION-2026-12-01.md`) and is superseded by this block's X-MG-001
(`sobolev-quarter-x-moment-sandwich`), which refutes the sandwich for every metric
with an explicit energy formula. IDs are permanent, so **neither side renames**;
each colliding file now carries a banner. When citing any `*-MG-001/002`, append
the slug. My collision-free IDs: **L-MG2-001**, **T-MG2-001** (one-cover k-algebra;
segment-LP first-order optimality) and DR-MG2-001 / C-MG2-001(A), C-MG2-002(A).

## Known counterexamples and failed methods

* **Dead code**: `tsp/routes/mg_open/mgcore.py`, `exp1_sobolev.py` — see
  `tsp/routes/mg_open/DEAD.txt` and X-MG-001(A). Do not reuse.
* **Dead line**: the whole Sobolev/θ/Q_θ line, including `exp1_sobolev.py` and the
  parallel session's D/C/T records — refuted by two independent routes
  (`CORRECTION-2026-12-01.md`; X-MG-001(A)).
* **Unvalidated instrument**: `mgm0.dhk_exact` (exact Djurdjevic–Held–Karp).
  Currently produces values **above** Held-Karp on some n ≤ 8 instances → invalid.
  Everything it computes is suspect; no record uses it.
* Numerical traps (cost me a lot of time): `cand < arr - 1e-9` with `arr = inf`
  is `inf < inf` = False (DP never fires); `dp[mask]` views alias;
  `np.array` of `np.float64` values — do not trust "impossible" numpy readings
  before re-checking the comparison logic.
* Do not trust scipy's LP marginal sign; compute LB(y) explicitly (implemented in
  `mgm0.lb_from_report`).

## Main mathematical obstacle

The representation's remaining slack is **connectivity (subtour/integrality)**,
and the algebra used here (degrees, squared norms, reduced costs) is blind to it
beyond the degree equations. Any further progress needs either (a) a connectivity
cut / blossom layer, or (b) a genuinely second-order statistic (multi-cover rank
family) that is provably cost-consistent.

## Next concrete mathematical questions

1. Fix DhK (`mgm0.dhk_exact`): the most reliable route is to model it as an
   ILP/assignment with vendored blossom or scipy's `milp`, and validate
   `DhK ≤ OPT` on 100 % of n = 4..10, 100 instances each; then measure LP/DhK.
2. Prove or refute C-MG2-001 in general: try to build a tight field from a
   non-LP price rule and search for a certified non-optimal tour at n = 6..8.
3. Multi-cover rank family: is the vector (k_1(T),…,k_L(T)) injective on 𝒯 for
   L = ⌈log₂|𝒯|⌉? (Random-projection argument.) Test at n = 6..8 exhaustively.
4. ALG-MG-001 (proposal only): audit field r from LP, candidate list, compare to
   α-nearness (needs M-E records; do not build on unreviewed M-E claims).

## Must-read files and knowledge IDs

`research/MATHEMATICS_PROGRAM.md`; `research/routes/MG/REPORT.md`;
`research/notes/mg-open.md`; D-MG2-001, L-MG2-001, T-MG2-001, X-MG-001, C-MG2-001,
C-MG2-002, DR-MG2-001; `tsp/routes/mg_open/mgm0.py` (validated: held_karp,
segment_lp, min_perfect_matching, entry_potential, lb_from_report);
`tsp/routes/mg_open/exp2_boundtax.py` (gauge / lp / conj checks).

## Running experiments and how to resume

```
taskset -c 14 .venv/bin/python tsp/routes/mg_open/exp2_boundtax.py --check gauge
taskset -c 14 .venv/bin/python tsp/routes/mg_open/exp2_boundtax.py --check lp  --nmax 10
taskset -c 14 .venv/bin/python tsp/routes/mg_open/exp2_boundtax.py --check conj
```
Artifacts in `tsp/routes/mg_open/data/{gauge,lp,conj}.json`.

## Resource / coordination notes

Pin `taskset -c 14`. n ≤ 10 Held-Karp is ~1 s/instance; the `lp` and `conj`
checks take minutes. Do not launch sweep jobs > 15 min without declaring them.

## Recommendation to successor

Trust the KB records only after reading their Status; L-MG2-001 and T-MG2-001 are
ready for review (ask V). Do **not** restart the Sobolev/Q_θ line (dead) and do
not use `dhk_exact` until it validates. The most valuable next step is fixing the
DhK instrument, because the LP/DhK/OPT comparison is the one measurement the
charter asks for that this block could not deliver.
