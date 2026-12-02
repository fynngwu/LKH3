# D-MC-001 — Four measures on tours: true optimum set (A), solver law (B), reference tour (C), empirical multi-run law (D)

- **Type:** Definition
- **Route:** M-C
- **Owner:** struct-stats
- **Date:** 2026-12-01 (created) / 2026-12-02 (rewritten, see *Correction history*)
- **Status:** definition (A/B/C/D separated); no bias claim for (B) is made here
- **Strength:** n/a (definitions + elementary identities)
- **Provenance:** [ORIGINAL] in wording; the objects themselves are standard
  (uniform distribution on the optimal set; Hamming/replica overlap; plug-in
  edge-occupancy estimators — classical, source to locate; cf. D-MF-002 which
  defines the same edge-occupation entropy for ensembles)
- **Review:** addresses EXT1-04 (external review 2026-12-02)
- **Dependencies:** D-MF-002 (edge-occupation entropy used as H_marg); E-MC-003
  (exact (A) values); E-MC-004 (ε-ensembles); X-MC-001 (edge-filter counterexample)

## 0. Why this rewrite

> **Round 3 scope update:** [D-MC-002](D-MC-002-band-boltzmann-and-observed-laws.md)
> separates uniform full ε-bands from Boltzmann laws and arbitrary band-supported
> laws. [L-MC-002](../lemmas/L-MC-002-signed-replica-overlap.md) fixes iid versus
> distinct-pair conventions. Finite run observations are (D), not proof of
> population support or concentration in (B), per [E-MC-007](../empirical-findings/E-MC-007-support-undersampling.md).

The 2026-12-01 version of this record defined the uniform ensemble (A) and the
LKH ensemble (B) in one breath, called (B) the "near-optimal ensemble", and used
"the optimal tour" (C) in its Counterexamples section. That conflates four
mathematically different objects. EXT1-04 asks for them strictly apart, each with
its own estimator, its own bias, and its own statement of what evidence about it
can be one obtainable. Below, (A)–(D) are separate; anything that holds for one
and is quoted for another is an error.

## 1. (A) TRUE UNIFORM LAW ON THE OPTIMAL SET

**Object.** (I, L*) instance and optimum length. OPT(I) = { T ⊆ E : T Hamiltonian
cycle, c(T) = L* }, m = |OPT(I)|. Tours are undirected edge sets (orientation and
rotation are the same tour). **A := Uniform(OPT(I))**, so for every A-measurable
event B, Pr_A[B] = |B ∩ OPT(I)| / m.

**Edge marginals.** p_e := Pr_A[e ∈ T] = f_e / m, f_e = #{T ∈ OPT(I) : e ∈ T}.
Elementary, exact, no independence used:
- 0 ≤ p_e ≤ 1; Σ_e p_e = n (each tour has n edges);
- p_e ∈ {0} (e in *no* optimal tour), (0,1) (*uncertain*), {1} (*universal /
  backbone*);
- T1, T2 iid ~ A: E|T1 ∩ T2| = Σ_e p_e², E|T1 △ T2| = 2(n − Σ_e p_e²).

**Joint / conditional statistics (the part the 2026-12-01 record lacked).**
For e ≠ f, let p_ef := Pr_A[e, f ∈ T]. Then
- Cov_A(1_e, 1_f) = p_ef − p_e p_f;  Var_A(1_e) = p_e(1 − p_e);
- phi coefficient φ_ef = (p_ef − p_e p_f) / sqrt(p_e (1−p_e) p_f (1−p_f));
- conditional p_{f|e} = p_ef / p_e;
- **joint entropy gap** (EXT1-06 vocabulary): the true entropy of T is
  H_joint = −Σ_{T ∈ OPT} (1/m) ln(1/m) = ln m. The **marginal (first-order)
  proxy** is H_marg := −Σ_e [p_e ln p_e + (1−p_e) ln(1−p_e)] (cf. D-MF-002's
  edge-occupation entropy, which is the same functional without the (1−p_e) term).
  In general H_marg ≥ H_joint = ln m (subadditivity of entropy), so
  **Δ := H_marg − ln m ≥ 0** measures how much of the "diversity" the edge
  marginals overstate. Δ = 0 iff the coordinates (1_e) are independent under A,
  which for n ≥ 4 cannot hold for a single uniform distribution on a discrete
  set of tours (each depends on the others), so Δ > 0 whenever m ≥ 2.

**Order statistics.** The distribution of |T1 ∩ T2| for iid (A) draws is a
function of OPT(I) alone (E|T1∩T2| = Σp_e² is only its first moment); the number
of T ∈ OPT(I) at distances 0, 2, 4, … (alternating-cycle sizes) is fully
determined by the exact enumeration.

**Estimators for (A).** Only one is admissible: **exact enumeration** of OPT(I)
and of the near-optimal set NO(I, ε) = { T : c(T) ≤ L* + ε } by dynamic
programming + tight-edge DFS (`tsp/analysis/struct/enumtours.c`, validated
2026-12-02 against brute force, `enumtours_validate.py`: bad 0 of 90 rows at
n = 6..9, ε ∈ {0,1,5}). n ≤ ~14 practical. No sampling estimator of (A) is
used anywhere in the programme; sampling from any solver gives (B)/(D) —
see §5.

**Bias statement.** None: (A) is a definition evaluated exactly. The only
error source is enumeration truncation, which we control by capping and
reporting `capped` (a capped row is *not* an exact (A) claim).

**What evidence about (A) can and cannot be obtained.** (A) statements are
obtainable only where OPT(I) / NO(I, ε) are enumerable (n ≲ 14, or structured
families where m is known analytically). Beyond that, claims about (A) must be
labelled **model-based** (e.g. BHH-type asymptotics) or **conjecture**.

## 2. (B) SOLVER-INDUCED LAW AT FIXED BUDGET

**Object.** A fully specified solver s (binary + configuration + parameters) and a
deterministic stopping rule (wall budget θ, or #trials, or #runs). Then
**B_{s,θ} := law of the tour returned by one run of s with an i.i.d. uniform
seed at budget θ** (or any other explicitly stated seed law). There is no
requirement that B_{s,θ} be supported on OPT(I); when s is not solved to
optimality, its support ⊄ OPT(I), and when it is, B_{s,θ} restricted to OPT(I)
need not be uniform.

**Edge marginals.** q_e := Pr_{B}[e ∈ T]. Not equal to p_e in general:
- q_e > 0 is possible for e with p_e = 0 (a sub-optimal tour contains edges no
  optimal tour contains); this is the **single-optimum-inverted bias**: a
  solver that always returns one tour has q_e = 1[e ∈ T0], which can be *wrong*
  in both directions relative to (A).
- q_e may be 0 for an edge with p_e > 0 if B gives probability zero to every
  tour containing that edge. Nonappearance in a finite run list does not
  establish q_e = 0 (E-MC-007); "10/10 identical" makes (D), not (B), a point mass.

**Joint statistics.** For e ≠ f, q_ef := Pr_B[e, f ∈ T]; the same algebra as
§1 gives Cov_B, φ^B_ef, q_{f|e}. Joint dependence under B is *not* a property of
OPT(I): it mixes "which optima exist" (an (A) fact) with "how the solver
selects among them" (a B fact). Only the *support* part is shared.

**Estimators for (B).** Run s with k independent seeds (i.i.d. seed law),
q̂_e = k^{-1} Σ_{i≤k} 1[e ∈ T_i]. Uncertainty: bootstrap over runs; or exact
when s's output is deterministic given the seed and the seed space is small.
For LKH-3 in this programme: binary `/tmp/r3/bin/LKH` (LKH-3.0.6), default
config (MAX_CANDIDATES=5, CANDIDATE_SET_TYPE=ALPHA, MOVE_TYPE=5, RUNS=1),
budget θ stated per experiment.

**Bias statement.** (i) *Seed dependence*: different fixed seeds do not imply
an iid sample. Iid draws would follow from the same deterministic run map
with iid seeds, or under corresponding independent and identically distributed
extra randomness. (ii) *Budget dependence*: B_{s,θ} need not be fixed across θ.
(iii) *Selection among optima*: nothing forces B to be uniform even if its
support is contained in OPT. At eil101 (E-MC-002) all ten reported runs were
optimal, not evidence of population support containment or uniformity by itself.
(iv) Those finite summaries do not separate selection and budget effects.

## 3. (C) SINGLE REFERENCE OPTIMUM

**Object.** A fixed tour T0 ∈ OPT(I) — e.g. a reference tour from a solver run,
a TSPLIB-best-known tour, or the lexicographically first optimum. The measure is
the **point mass δ_{T0}**; its edge marginal is 1[e ∈ T0].

**What it is.** A deterministic object, not a distribution over OPT(I). It is a
valid *object of study* (does optimum X have property P?) and an invalid
*estimator of (A)*. Concrete failures: if m ≥ 2, then Σ_e 1[e ∈ T0]²
= n > Σ_e p_e² = E|T1∩T2|, so δ_{T0} systematically overstates self-overlap;
every non-universal edge of T0 gets "probability 1" while its true p_e may be
1/m; and every e with p_e > 0 but e ∉ T0 gets "0".

**Where it may legitimately be used.** (a) feasibility/existence questions
("is there an optimal tour containing edge e?" — a T0 gives a witness, never a
refutation); (b) as the (C)-reference in the designed contrast
(A) vs (B) vs (C) vs (D).

**Estimator.** None; it *is* given. Integrity requirement: a T0 must be
certified optimal (or cleared against a certified L*), and the record must say
which T0 and how it was obtained.

## 4. (D) EMPIRICAL MULTI-RUN LAW

**Object.** Given a finite family of runs T_1, …, T_k produced by a concrete
protocol (same solver, same budget, seeds 1..k, same machine), **D is the
empirical measure** μ_k = k^{-1} Σ_i δ_{T_i} on tours. It is a *finite sample*
of (B) — not equal to (B) at finite k, and time non-homogeneous if the protocol
varies with anything (time, load) across runs.

**Estimators.** p̂^D_e = μ_k(1_e ∈ T); pairwise symmetric-difference statistics
computed from the pairs; jackknife/bootstrap over runs for uncertainty.

**Bias statement.** (i) Sampling error O(k^{-1/2}) per edge; (ii) *protocol drift*
(thermal/wall-clock effects) makes runs non-exchangeable — check cost spread
first; (iii) **D is not (A)**: no pooling of LKH runs produces a uniform draw on
OPT(I) unless (B) happens to be uniform and supported on OPT — an untested
hypothesis; (iv) "10/10 identical tours" is a statement about D (and about B if
k is large enough), never about A.

## 5. Transfer rules (the operational content of EXT1-04)

| From \ To | (A) | (B) | (C) | (D) |
|---|---|---|---|---|
| **(A)** | — | only if the sampler provably samples A | gives T0 (weak) | no |
| **(B)** | **no** | — | samples T0 | D ≈ B at large k |
| **(C)** | **no** | biased to 1[e∈T0] | — | no |
| **(D)** | **no** | estimates B, not proves it | no | — |

- Any statement of the form "edge e always appears / never appears" derived from
  solver runs is at most a (B)/(D) statement.
- Any statement of the form "p_e ≈ fraction of runs containing e" is exactly a
  (D) estimator of q_e, labelled as such, with k, θ and the seed law.
- (A)-statements are *exact* only at enumerable n; elsewhere they are model
  claims.

## 6. Assumptions

Symmetric TSP; integer distances (the enumerator takes an integer matrix; for
Euclidean instances with irrational cost, rounding to integers introduces a
stated quantisation δ which shifts L* and every ε by δ — all (A) computations in
E-MC-003 use rounded integer distances and say so). No metric assumption in the
definitions; the Euclidean experiments state their metric. m ≥ 1 always.

## 7. Motivation

- Candidate/pruning mechanisms must be evaluated against the *union* over
  OPT(I) — a (C)-based evaluation is biased in the direction of "the one tour we
  happened to see" (X-MC-001 shows a non-Delaunay optimal edge exists; (C) can
  hide or exaggerate such edges).
- Recombination/diversity statements need (A) as a baseline (E|T1∩T2| = Σp_e²)
  and must be quoted at the correct level (B or D) when measured empirically.
- The information-theoretic route (M-F) needs ln m vs H_marg, i.e. (A) objects.

## 8. Derivation (the identities used)

- Linearity of expectation over edge indicators: E|T1∩T2| = Σ_e Pr[e ∈ both] =
  Σ_e p_e² for iid draws — valid for (A) and for (B), giving Σ_e q_e² in the
  latter; the identity itself does not identify the distribution.
- Subadditivity of Shannon entropy: H(1_{e1},…,1_{e_n}) ≤ Σ_e H(1_e) = H_marg;
  for T uniform on OPT, H(1_e1,…) = ln m. Hence Δ = H_marg − ln m ≥ 0.
- Hamming/replica overlap q(T_a,T_b) = |T_a∩T_b|/n: cf. D-MF-002.

## 9. Evidence (machinery, all re-validated 2026-12-02)

- `tsp/analysis/struct/enumtours.c` — Held–Karp forward + backward DP + DFS over
  tight edges, exact enumeration of NO(I, ε). **Validated against exhaustive
  (n−1)!-tour enumeration**: `tsp/analysis/struct/enumtours_validate.py`,
  30 instances × n ∈ 6..9 × ε ∈ {0,1,5} = 90 rows, **bad 0**, plus the
  hand-checked unit square (opt = 400, m = 1/3/3 at ε = 0/100/200).
  Two contract facts: **the header line is the LAST stdout line**; and the
  header counts *undirected* tours (the old code printed the directed count,
  i.e. 2·m — that was the bug the unfinished validation was hitting; the
  predecessor's "m = 3 on the unit square" was an artefact of it).
- Exact (A) values n = 6..12: E-MC-003 (m, p_e, Σp_e², Δ, p_e = 0 fractions).
- ε-ensembles: E-MC-004. (A)-vs-(B) at n ≤ 12: E-MC-005.

## 10. Counterexamples

- (A) need not equal (B): on an instance with $m>1$, a solver always returning
  one fixed optimum gives a point mass, a conceptual counterexample. The past
  finite samples (E-MC-002/005) do not prove their population support.
- (C) differs from (A) whenever $m\ge2$: a fixed $T_0$ assigns weight 1 to all
  its $n$ edges and has iid overlap $n$, while (A) has $\sum p_e^2<n$.
- Identity of (D) and (A) is not guaranteed: 10/10 identical runs make (D) a
  point mass but say nothing decisive about OPT multiplicity.

## 11. Status

Definition fixed 2026-12-02. (A)-(D) separated; exact estimators exist for (A)
at n ≤ 12 (E-MC-003/004/005). No bias theorem for (B).

## 12. Dependencies

D-MF-002 (H_marg convention); E-MC-003, E-MC-004, E-MC-005 (exact numbers);
E-MC-002 (solver-law observations, demoted); X-MC-001 (edge-filter
counterexample); `tsp/analysis/struct/enumtours.c` + `enumtours_validate.py`.

## 13. Implications

- Every M-C record must name its level (A/B/C/D) in its Statement.
- Candidate-set coverage is an (A) statement; it must be measured by exact
  enumeration at small n (E-MC-003) before any large-n extrapolation, and the
  large-n transfer is explicitly not established.
- The natural (A)-level scalar for "how diverse is the optimum set" is
  (m, Δ); the natural (B)/(D)-level scalar is Σq_e² / q_e = 0 fractions. They
  must be reported side by side (E-MC-005 does).

## 14. Open Questions

1. Is B restricted to OPT(I) close to uniform when the solver is run to
   optimality with many seeds (n ≤ 12, E-MC-005 partial)?
2. Is Δ = H_marg − ln m ≈ O(?) in n on families where m is enumerable
   (E-MC-003 gives Δ for n = 6..12; the trend is not identified).
3. Does the ε-ensemble transition from "like (A)" to "like (B)" at an ε*(n)
   that also predicts when single-optimum bias appears (E-MC-004)?

## 15. Correction history

- **2026-12-02, Round 3:** “10/10 identical means B is a point mass” (and the
  corresponding u1k inference) confuses the finite empirical measure with the
  solver law. Likewise “all runs optimal, so B ⊆ OPT” does not follow from
  finite runs; and “uniform-family instances with m > 1” was not supported
  by the active solver artifact. See [D-MC-002](D-MC-002-band-boltzmann-and-observed-laws.md)
  and [E-MC-008](../empirical-findings/E-MC-008-round3-overlap-recheck.md).

- **2026-12-02 (this rewrite, EXT1-04).** The record previously defined the
  uniform optimal ensemble and the LKH "near-optimal ensemble" in one
  Statement, used "the optimal tour" as if it were well defined, and quoted
  "E|T1∩T2| = Σp_e²" without stating which law it is computed under. Rewritten
  as four objects (A)-(D) with separate estimators and bias sections; §5 gives
  the transfer table; the single-optimum estimator is now explicitly (C) with
  its failure mode. No numerical claim was retracted (none was made); the
  *linking* of (A) and (B) is retracted.
- **2026-12-02 (evidence section) — TOOLKIT BUG, m COUNTS VOIDED.** The exact
  enumerator `tsp/analysis/struct/enumtours.c` printed the **directed** number of
  optimal tours in the field documented as `m` (undirected), so every `m`
  produced by it before 2026-12-02 was **exactly 2× too large**. Nothing was
  published from it (the only pre-existing derived value, the unit-square
  "m = 3", was itself wrong — the true value is m = 1 because the three
  undirected tours cost 400, 482, 482), but **any other use of that binary
  must be treated as void**. Audit of all M-C records (2026-12-02): the sibling
  `allopt.c` prints `n_directed_optima` by design (its own contract), and
  `optensemble.py`, the only driver that consumed it, never produced output
  (`/tmp/r3/optensemble.json` does not exist), so **no other published M-C
  number depends on a multiplicity count**; `hk.c` (used by X-MC-001) returns
  the optimal *cost* only and is unaffected. The fix: `ncnt >> 1` with the
  header contract documented, plus `enumtours_validate.py` (bad 0 of 90).
- No other changes (2026-12-01 definitions of p_e, universal/uncertain edges
  and m kept unchanged).

## 16. Review Notes

(vacant — for V / external reviewer; specifically: is §5's table complete, and
is the claim "B restricted to OPT need not be uniform" clearly separated from
"B ⊆ OPT" in EXT1-04 vocabulary?)
