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

---

## Round 3 handoff

**Status:** audit, then continue · **Generation:** agent-12 → successor

**Last updated:** 2026-12-02 (Asia/Shanghai) · **Context trigger:** bounded work block complete

**Base:** `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`. This section supersedes the inherited claims and CPU assignment above. No shared files or git staging/commits were changed by this lab.

### Current mathematical problem

Recover exact edge fixings of the optimal capped or SEC LP face, and decide what it can certify about tours without confusing a relaxation gap with uniqueness, fractionality, or connectivity.

### Definitions and results

- [T-MG2-002](../../theorems/T-MG2-002-degree-two-models-and-duals.md): `U=min{c·x:Ax=2,x≥0}`, `C` adds `x≤1`, `I` restricts the latter to binary simple 2-factors, `S` adds all cut lower bounds `x(δ(W))≥2` to the capped LP, `T` is TSP. `U≤C≤I≤T`, `C≤S≤T`, `I,S` incomparable. Uncapped vertices are integer (doubled edges/odd unit cycles); capped fractional vertices have disjoint odd half-cycles (at least two). For `n≤5`, `C=S=I=T`, but `U<T` already at `n=4`.
- Capped/SEC dual: free `y`, nonnegative `λ,z,q`; `c=A^Ty+D^Tλ−z+q`. Projected `r=c−A^Ty−D^Tλ`, `B=2Σy+2Σλ+Σ min(r,0)`; omit `λ` for `C`. At equality require every negative edge, forbid every positive edge, and saturate positive-price cuts. Uncapped instead requires `r=c−A^Ty≥0`, objective `2Σy` and `r_e x_e=0`. If `B=T`, all tied optimum tours attain it; otherwise none. Tight prices are optimal capped dual prices, not necessarily uncapped feasible.
- [T-MG2-003](../../theorems/T-MG2-003-optimal-face-recovery.md): any exact optimum dual describes the whole LP face by slack equalities. An exposing dual exists with all universal inequalities positively priced. A sequence of LPs on the face maximizing sums of unresolved nonnegative slacks recovers exact mandatory (`x_e=1` universally) and forbidden (`x_e=0` universally) edges in at most `2|E|+1` auxiliary solves. These are **LP** fixings; for tours use them only at a certified closed bound.
- [X-MG2-001](../../counterexamples/X-MG2-001-degree-two-separation-witnesses.md): integer metrics, exact tuples `(U,C,I,S,T)` in fixture order: `(4,4,4,4,4)`, `(4,6,6,6,6)`, `(6,6,6,7,7)`, `(6,9,10,9,10)`, `(10,10,10,10,11)`. The weak capped dual in the bridge example labels `0` mandatory / `8` forbidden; the exact face gives `6/9`, including the zero-residual bridge as forbidden. The Petersen SEC allowed graph is 3-edge-connected; zero tours at `S=10`, 120 at `T=11`.
- New proofs are written completely with standard LP duality/attainment, marked `proof-attempt` / `proof-sketch` pending V, not independently validated. No new open conjecture about attainment of a tight bound.

### Exact position of the derivation and known failures

T-MG2-002 proves the hierarchy by inclusions, classifies extreme points by support-column independence and odd-cycle parity, and derives the componentwise gaps by substitution. T-MG2-003 proves strict exposure by perturbing the cost against an identically vanishing slack at the finitely many vertices, then averaging exact duals. No known mathematical gap in those written arguments; the generic recovery loop has not been implemented or run. The checker verifies explicit primal and dual witnesses, edge fixings, and exhaustive binary counts, not general numerical LP output.

- [T-MG2-001](../../theorems/T-MG2-001-segment-lp-first-order-optimality.md) and [C-MG2-001b](../../conjectures/C-MG2-001b-once-tight-full-audit-field.md) are refuted as stated; [C-MG2-001](../../conjectures/C-MG2-001-certification-by-tight-audit-field.md) is definitional. The alleged nonoptimal tight-attaining tour and `X-MG-002` citation are withdrawn. Sign errors and old assertions are quoted under Correction history.
- [C-MG2-002](../../conjectures/C-MG2-002-integral-lp-is-a-tour.md) stays refuted, now by a bona fide **binary** witness. Legacy `700/700, 14/700` does not characterize the capped LP: the [legacy code](../../../tsp/routes/mg_open/exp2_boundtax.py) uses `(0,None)`, and displayed [conj cells](../../../tsp/routes/mg_open/data/conj.json) total 7/700 for the `nz==n`-filtered predicate, not a pure value-equality test. No rerun of legacy data. The LP limits in [DR-MG2-001](../../derivations/DR-MG2-001-what-the-representation-cannot-do.md) were updated.
- Don't use the Sobolev scaffold or `dhk_exact`. Don't inherit the unreviewed M0 range from [L-MG2-001](../../lemmas/L-MG2-001-gauge-lemma-and-affine-even-null.md) or gauge from [D-MG2-001](../../definitions/D-MG2-001-entry-potential-m0-arith.md): overlap `n−1` is impossible (replacing one edge must preserve both endpoints by equal degrees), and squaring can merge overlap levels. For a fixed 4-cycle the only overlaps are 2 and 4; with `β=1, α=−1/12`, `αn+β(k−n²/|E|)` is −1 or 1, so the squared template is constant. This side line was not reopened.

### Next questions / review needed

1. **V:** independently derive capped and uncapped signs, the universal-slack perturbation, and the Petersen non-Hamiltonicity/cut claims; rerun the five fixtures. Review should not cite the predecessor as evidence.
2. Implement the auxiliary exact LP loop and start the bridge case from `y=1/2`; it must recover the hidden bridge zero and all six mandatory triangle edges. Then verify all five known flags without giving any optimum tours to a solver.
3. **M-E / TOOL:** coordinate exact LP pricing/extraction, not an α comparison. MG uses one undirected edge coordinate, `Ax=2`, no root and `r=c−y_i−y_j−D^Tλ`; [D-ME-001](../../definitions/D-ME-001.md) counts undirected edges of fixed-root 1-trees with `r^π=c+π_i+π_j` and subtracts `2Σπ`. The two bounds/fixing rules are distinct; no numerical cross-route or quality comparison was made.

### Must-read / namespace inventory at the base

Use T-MG2-002/T-MG2-003/X-MG2-001 and the [dated notebook](../../notes/mg-open.md#2026-12-02--round-3-degree-two-lp-and-optimal-face-asiashanghai). Base `MG`: `D-MG-001`, `C-MG-001/002`, `T-MG-002/004`, and two `X-MG-001` slugs (`defect-negative-tree-metric`, `sobolev-quarter-x-moment-sandwich`); avoid the deleted draft `T-MG-003` as well. Base `MG2`: `D-MG2-001`, `L-MG2-001`, `T-MG2-001`, `C-MG2-001/001b/002`, `DR-MG2-001`. New: `T-MG2-002/003`, `X-MG2-001`.

### Experiments and coordination

Closed, no jobs left. [Checker](../../../tsp/routes/mg_open/round3_exact_faces.py), [compact output](../../../tsp/routes/mg_open/data/round3-exact-faces.json). Five deterministic metrics (`n=4,6,10`), all binary factors and tours per fixture (max 286,884 factors, 181,440 tours). Rational LP checks, stdlib only, CPU **13**, one thread; no seeds, no reference data, no performance comparison or large artifacts. Rerun from repository root:

```sh
set -o pipefail
taskset -c 13 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 tsp/routes/mg_open/round3_exact_faces.py | diff -u tsp/routes/mg_open/data/round3-exact-faces.json -
```

**Recommendation:** obtain V review, implement exact recovery, then study a connectivity obstruction without assuming that connected support proves a tour.
