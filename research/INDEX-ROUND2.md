# Research index — round 2 (2026-12-02)

> Historical snapshot. The [Round 3 index](INDEX-ROUND3.md) and its formal
> AUD-V ledger supersede the mathematical and measurement status below. In
> particular, an old “proved” label is not evidence of independent review.

Supersedes the round-1 snapshot in `INDEX.md` for *current* state. Round 1 is
kept unchanged as the historical record.

**Review status: no record has a formal `AUD-V-*` link yet.** Route V has never
run a formal audit (its sessions were killed before writing one). Every
mathematical claim below is therefore `Review: unreviewed` unless its own file
says otherwise. Treat them as research material, not settled results.

## 1. Inventory (66 knowledge files)

| type | n | IDs |
|---|---:|---|
| Definition | 15 | D-MA-001/002, D-MB-001, D-MC-001, D-MD-001/002/003/004/005, D-ME-001, D-MF-001/002/004, D-MG-001, D-MG2-001 |
| Lemma | 6 | L-MA-001/002/003, L-MC-001, L-ME-001, L-MG2-001 |
| Theorem | 6 | T-MB-001, T-ME-001/002, T-MG-002/004, T-MG2-001 |
| Empirical finding | 16 | E-MC-001…007, E-MD-001/002, E-ME-001, E-MF-001…006 |
| Conjecture | 13 | C-MA-001/002, C-MC-001, C-MD-001/002, C-MF-001/002/003, C-MG-001/002, C-MG2-001/001b/002 |
| Counterexample | 6 | X-MA-001, X-MC-001, X-MD-001, X-ME-001, X-MG-001 (×2, see §4) |
| Derivation | 3 | DR-FUSION-000 (plan), DR-MA-001 (void), DR-MG2-001 |
| Open problem | 1 | O-MA-001 |

## 2. Results that survived round 2 (with their scope)

**Proved, and the proof was checked by recomputation:**
- **L-MA-003 / O-MA-001 answer.** 3-opt-local ⇒ optimal for n ≤ 5, every symmetric
  matrix, no metric assumption; 4-opt exact at n = 6; 3-opt first fails at n = 6
  (metric δ* = 1/16). Exact rational LP with Farkas certificates.
- **L-MC-001.** E|T1∩T2| = Σ p_e² for every m (linearity of expectation; no edge
  independence needed). Any measured deviation from this identity is an
  instrument bug — this is now a standing test.
- **T-MB-001.** Every optimal Euclidean tour is crossing-free (a′), the
  antipodal case is the only neutral one (a″), and **non-crossing ⇏ 2-opt
  optimality** (c), verified with exact 2^-100 interval arithmetic.
- **T-ME-001.** Certified edge exclusion is sound; the proof is repaired (the
  original had the inequality backwards).
- **T-MG2-001(4).** LB(y) = 2Σy + Σ min(r_e, 0) is a valid lower bound for every y.
- **E-MF-004.** H_marg ≥ log m by subadditivity, hence N_eff ≤ m always.

**Measured, with scope stated:**
- **L-ME-001 (conditional).** LKH's α is the MST forcing sensitivity γ on every
  non-leaf pair — 1,006,900/1,006,900 pairs, exact integer equality on four
  instances — with an O(n) leaf-star exception. The unconditional claim is
  withdrawn.
- **E-ME-001 (ranking reversed).** α ≥ Δ on 4/4 instances; all dual scores lie
  within 0.002 AUC of each other; reduced cost is clearly worst (~0.5).
- **E-MC-003.** Generic Euclidean instances at n ≤ 12 almost always have a
  **unique** optimum (m = 1 in 21/21 uniform, convex, circle). Multiple optima
  require exact ties or clustered structure.
- **E-MD-001/002.** At n ≤ 10: K ∈ {1,…,6}; optimal-basin mass never below 0.75;
  0/300 basins disconnected; barriers < 3 % of cost range; **kick-graph distance
  is constant (75.9 % of pairs adjacent, max 2) and carries no information about
  barrier height**.
- **E-MF-002/003/005.** The improvement hazard decays as a power law
  p ∝ t^(−α), α ≈ 1.46; **age is not a state variable** (worse than plain
  time-decay in 0/8 held-out runs); the record-process mechanism survives and the
  defect-saturation and constant-perturbation mechanisms are refuted; LKH elites
  are information-singular (d_inf = 0 within a seed family).
- **C-MG2-002 (refuted).** The degree-2 LP is integral in 700/700 random
  instances yet equals OPT in 14/700 — the gap is the subtour gap, not
  fractionality.

## 3. Retracted in round 2 (kept, never deleted)

D-MA-001's original degree claim; L-MA-002's n≤5/n≤7 clauses; DR-MA-001 and
C-MA-001/002; L-ME-001 unconditional; E-ME-001 F3 and (ii); E-MF-001 items 1–2
and C-MF-001(a),(b); E-MC-003 statement 4 and 33 rows of E-MC-003/E-MC-005 (the
"att532 lattice" family was collinear points); D-MD-004; the whole MG Sobolev
line (D-MG-001, T-MG-002, T-MG-004, C-MG-001, C-MG-002); M-B's integrity alarm;
and two **Lead** claims (the m=2 overlap formula; "two decompositions" of the
5-point symmetric difference — the correct object is a transition system with
2^z(D) systems and fewer distinct cycle-sets).

## 4. Process rules adopted this round

1. **Every published δ* carries a `lpmatrix.verify_witness` result in the same
   table** (local=True, optimal=False, metric_ok=True).
2. **Every cross-route comparison states both sides' conventions.** Four
   convention errors occurred (slack vs equality LP normalisation; directed vs
   undirected counting; marginal vs joint entropy; unrooted π in rooted formulas).
3. **A selftest must be checked against an independent quantity**, because a test
   derived from the same wrong belief as the code passes reliably (`len(set(decs))
   == 2**z`; the LP "optimal at δ = n").
4. **A counterintuitive boolean is more likely correct than a broken tool**; an
   integrity alarm must be reproduced by a second party before propagation.
5. **A numerical experiment never promotes a record to `proved`.**
6. One live agent per route; a successor must `ls research/` before minting IDs.

## 5. Open threads

- Route V has never produced a formal audit — the single largest gap.
- M-A: superposition obstruction (no n=6 witness found).
- M-B: the β* = √2 splice step; order-k Delaunay containment.
- M-E: subtour-LP (C-ME-001); α measured on the same 32 n=9–12 instances as Δ.
- M-G: `dhk_exact` invalid and unused; a m ≫ 20 testbed for joint entropy.
- M-F: defect saturation needs a per-trial tour hash, i.e. a patched LKH.
- M-D: exhaustive n = 11 for the K and barrier growth laws.
- TOOL: `geometry.py`, `stats.py` unwritten; `dual.certified_exclusion` is a
  proof only for n ≤ 9.
