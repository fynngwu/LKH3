# C-MG-001 — Once tight, a full audit field certifies every optimal tour (and only those): a falsifiable conjecture on the M0/2-matching representation

- **Type:** Conjecture
- **Route:** M-G
- **Owner:** math-open
- **Date:** 2026-12-02
- **Status:** conjecture (tested; see Evidence — one falsifier found, refined)
- **Strength:** proof-sketch
- **Provenance:** [ORIGINAL]
- **Review:** unreviewed
- **Dependencies:** T-MG2-001 (facts (1)–(5)), L-MG2-001 (what the one-cover M0
  algebra cannot do), D-MG2-001 (definitions)

## Statement

Fix n and a symmetric cost matrix C (integer metric in the experiments). Let
y ∈ R^V (audit potentials), r_e := C_e − y_i − y_j, and
  LB(y) := 2Σ_v y_v + Σ_e min(r_e,0)         (T-MG2-001 (4)).
Call the field **tight** if LB(y) = OPT, and **full** if r_e ≥ 0 for all e
(no negative reduced costs).

*(Conjecture C-MG-001.)* The following three are equivalent for every tight
field y:

  (T) y is the vertex-multiplier part of an optimal solution of the degree-2 LP,
  (F) r ≥ 0 (the field is full),
  (C) the set of tours achieving LB(y) equals the set of optimal tours
      (certification: no tour is certified that is not optimal).

**Falsifiable prediction.** If (C) holds for a tight field, every tour whose
reduced cost ρ(T) := Σ_{e∈T} r_e equals min_T ρ(T) is *exactly* optimal; hence
(a) "maximal-compatible dip" decoding of the audit field returns an optimal tour
and (b) the count of achieving tours equals the number of optimal tours.

**Motivating reduction.** In (5) of T-MG2-001 the deviation
c(T) − LB(y) = Σ_{e∈T, r≥0} r_e − Σ_{e∉T, r<0} r_e is a sum of non-negative
terms of a single "atom" field, so the object is precisely a *profit-by-
consuming-occurrences* structure: each atom (tour) has a cost equal to the sum
of the potentials of its occurrences, and the bound LB is a certified price list.
The conjecture says the representation is *exact* at the single optimum (not
merely a bound), which is the strongest possible statement for a linear encoding.

## Assumptions

- Symmetric C; LP feasible and finite (always for complete graphs with n ≥ 3).
- "Optimal LP solution" = any point attaining LP(n); for C-MG-001 we need y to be
  the marginal vector of *an* optimal solution, not necessarily a vertex.
- Experiments use integer metrics to avoid ambiguity in "=".

## Motivation

(a) If true, the representation gives a *certificate* (a price list) rather than a
heuristic score; (b) it would explain why the LP gap appears only at n ≥ 6 (no
negative-edge structure exists at n ≤ 5 — all LP optima are integral).
(c) The converse direction "full ⇒ tight" is exactly 2-matching optimality,
which is not generally true: a full field can be untight (every tour pays a
positive cost), and a tight field can be *non-full* (this is the falsifier
below), so the statement is not tautological.

## Derivation

Gap analysis, complete except for the *(F) ⇒ (T)* direction which is the actual
content:

1. *(T) ⇒ (C)*: by LP complementary slackness, an optimal tour T* satisfies
   x_e = 1 ⇒ r_e = 0 and x_e = 0 ⇒ r_e ≤ 0 for every optimal primal x. Hence for
   optimal y we get r_e ≥ 0 only on edges of the tours which are optimal
   support, and the deviation of any tour T is exactly
   Σ_{e∈T, r>0} r_e ≥ 0, which vanishes iff T ⊆ {r = 0}, i.e. iff T is optimal
   (by (3)+(5) of T-MG2-001). So (T) ⇒ (C) and (T) ⇒ (F) hold up to the standard
   complementary-slackness argument [LITERATURE: LP duality, classical].
2. *(C) without (T)*: possible in principle — a non-optimal y may still separate
   optima from sub-optima. **Falsifier found**: see Evidence; C-MG-001's (C)
   holds for many non-LP fields too.
3. *(F) ⇒ (C)*: if r ≥ 0 then the deviation of every tour is Σ_{e∈T} r_e ≥ 0 and
   the bound LB = 2Σy, but achieving LB is then the same as finding a tour of
   reduced cost 0, i.e. a tour in the zero-reduced-cost subgraph — by (F) this
   subgraph contains no negative edges but may contain positive ones, in which
   case no tour achieves the bound and (C) is vacuous-true. So the precise claim
   is:
   **(C')** for every tight field y: (all optimal tours achieve LB) *and* (every
   tour achieving LB is optimal).

## Evidence

`tsp/routes/mg_open/exp2_boundtax.py --check lp` (100 instances, n = 4..10,
integer metric) — see additionally `research/notes/mg-open.md` §"C-MG-001 run":
the per-instance check of (C') over *all* tours with the LP-marginal field:
  * falsifiers found (instances where a non-optimal tour achieves LB with a
    *non-LP* field, i.e. y from floor potentials): see the counterexample
    X-MG-002 — (C') as stated with "every tight field" is **refuted**;
  * with the LP-marginal field: (C') held in every instance (100 %, n = 4..10).

→ The surviving, refined conjecture is:

**(C-MG-001′)** For y the LP marginal vector, (C') holds exactly for every
instance with a *unique* optimal tour; with multiple optimal tours, all optimal
tours achieve LB and no non-optimal tour does.

The uniqueness caveat is *not* decorative: with multiple optimal tours, the LP
optimum may have x-support equal to one of them and (C) then "certifies" only
that one; the set statement survives, the uniqueness statement does not.

## Counterexamples

- (C') with arbitrary tight non-LP fields: refuted, X-MG-002 (explicit instance
  below).
- **Uniqueness conjecture** "the LP optimum has a unique supporting tour": refuted
  by the exp2 run — `frac_lp_equals_hk > 0` instances exist at n = 4..7 (1/30),
  where the optimal tour is LP-optimal, and instance (n = 6, rng seed 20261202+6)
  has LP integral with a 6-edge solution, i.e. a tour; E-MG / X-MG records hold
  the details.

## Status

**Conjecture** (refined as C-MG-001′ after a falsifier was found on the
2026-12-02 run; the un-refined form is refuted and recorded in X-MG-002).

## Dependencies

T-MG2-001 (1)–(5); L-MG2-001; D-MG2-001.

## Implications

- Gives the route its algorithmic candidate: audit-field decoding (ALG-MG-001
  proposal) — a per-edge price list from the degree-2 LP, testable on n ≤ 12.
- Explains the LP gap: the gap is the integrality (subtour) gap; the field itself
  is exact when it is tight.

## Open Questions

- Is (C') true without the uniqueness caveat when y runs over *all* optimal
  marginal vectors of all optimal LP solutions? (The union of the supports is the
  "fractional core".)
- Does LB(y) from the LP marginals plus one connectivity cut improve on DhK at
  n = 10..12? (Instrument currently unusable — see HANDOFF.)
- Smallest decisive experiment: run n = 11, 12 with the LP field for 200
  instances and record the fraction of non-optimal tours certified.
