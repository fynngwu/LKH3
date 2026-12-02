# M-G (open-ended mathematics) — REPORT, block 1 (2026-12-02)

> Historical Round 2 report. Its degree-two LP and tight-field conclusions are superseded by the [Round 3 handoff](HANDOFF.md#round-3-handoff), [T-MG2-002](../../theorems/T-MG2-002-degree-two-models-and-duals.md), and [T-MG2-003](../../theorems/T-MG2-003-optimal-face-recovery.md). The old `700/700, 14/700` is not capped-LP evidence. The M0 overlap/gauge line is not validated.

**Object chosen.** The algebra of the tour polytope under its canonical
(Euclidean) inner product: tour incidence vectors x^T, M0 energies
⟨H,x^T⟩²−⟨x,x⟩, entry potentials and rank families (D-MG2-001), plus the
degree-2 ("segment"/2-matching) LP as the linear relaxation of the same point set
(T-MG2-001). Not spectral (tour Laplacians are always C_n — vacuous), not
Sinkhorn, not Birkhoff (M-E owns LP duality proper; the 2-matching algebra is
distinct and measured here).

## Coordinate note: ID collision

A parallel M-G session (21:25–21:35) had already used `D-MG2-001`, `X-MG-001`,
`C-MG2-001`, `C-MG2-002`, `T-MG-002`, `T-MG-004` for the Sobolev line it then
retracted itself (`research/routes/MG/CORRECTION-2026-12-01.md`). IDs are
permanent, so nothing is renamed; every colliding file now carries a banner and
citations must pair the ID with the file slug. This block's collision-free IDs
are **L-MG2-001**, **T-MG2-001**, **DR-MG2-001**; the others are marked "(A)" in the
table below. The Lead/registry should mint a fresh namespace (e.g. `MG2`) for
future blocks.

## Records created

| ID | Type | Title | Status |
|---|---|---|---|
| X-MG-001 | counterexample | Refutation of the inherited "Sobolev" sandwich Q_θ ≥ θ/5 and Q_θ(T*) = θ*/5 | refuted (proved counterexample) |
| D-MG2-001 | definition | M0 arithmetic, entry potentials, rank families | definitions accepted; D6 proved |
| L-MG2-001 | lemma | One-cover M0 algebra = algebra of the 2-opt overlap count k | **proved** |
| T-MG2-001 | theorem | First-order optimality of the segment LP at K_n itself (5 parts) | **proved** |
| C-MG2-001 | conjecture | A tight audit field certifies only optimal tours | conjecture (8 tight fields, 0 falsifiers) |
| C-MG2-002 | conjecture | "Integral LP optimum is a Hamiltonian cycle" | **refuted** (700/700 integral, 14/700 = OPT) |
| DR-MG2-001 | derivation | What the representation explains and cannot do | proof-sketch |

## Proved statements (headline)

1. **L-MG2-001.** For a fixed cover T_0 and H = α𝟙 + βh (h its entry potential),
   M0[H](T) = (αn + β(k(T)−n²/S))² − n with k(T) = |T ∩ T_0|. Hence every
   tour-affine-even M0 template is a step function of **one integer** (exactly
   n+1 values for 5 ≤ n ≤ 10; n+1 values attained for all n via the explicit
   second-neighbour constructions) and **never sees the costs**. Consequently it
   cannot rank tours cost-consistently; measured P[M0's best tour is optimal] =
   0.38, 0.11, 0.04, 0.00, 0.00 for n = 4..8.
2. **T-MG2-001.** (1) LP ≤ 2-matching optimum ≤ OPT; (3) LP = OPT ⟺ some optimal
   LP point is a Hamiltonian cycle (so **no subtour-elimination/min-operator is
   missing** — all gap is integrality); (4) LB(y) = 2Σy + Σ min(r_e,0) is a valid
   lower bound for **every** y ∈ R^V; (5) the exact deviation identity
   c(T) − LB(y) = Σ_{T∋e,r≥0} r_e − Σ_{T∌e,r<0} r_e.

## Refuted statements

* **X-MG-001** (inherited scaffold): Q_θ = Σc_e³/(2L²) is local; both halves of
  the θ-sandwich fail (n = 4 witness: Q = +2.207 ≥ θ/5 = −1.77 is false);
  400/400 instances violate at n ≥ 5.
* **C-MG2-002**: the degree-2 LP optimum was **integral in 700/700** random
  integer-metric instances (n = 4..10) yet **equal to OPT in only 14/700 (2 %)**:
  the gap is the *subtour* gap, an integral 2-factor need not be a tour
  (n = 6 witness: LP = 2 × perfect matching = 182, OPT = 232).

## Falsifiable conjecture + experiment

**C-MG2-001**: for every *tight* audit field (LB(y) = OPT), every certified tour
is optimal. Tested over 4 channels (LP marginals, random ±y, projection onto the
degree constraint hyperplane, floor-shift field), exhaustive over all tours:
~2400 fields, **8 tight**, 8 certified tours, **0 non-optimal certified**. No
falsifier, but the tight cases are rare, so the test is weak; the LP-marginal
subclass is *proved* by complementary slackness.

## Numbers (artifacts under `tsp/routes/mg_open/data/`)

* `gauge.json`: distinct k / τ / M0 = n+1 for n = 5..8, 100 instances each;
  P[opt and worst tour share k] = 0.08–0.37.
* `lp.json`: LP ≤ OPT always; P[LP integral] = 1.00; mean (OPT−LP)/OPT = 0.17–0.24.
* `conj.json`: as C-MG2-002 above.

Reproduce: `taskset -c 14 .venv/bin/python tsp/routes/mg_open/exp2_boundtax.py
--check {gauge,lp,conj}`.

## What it explains / what it cannot (DR-MG2-001)

Explains: why M0/squared-linear views cannot rank tours (L-MG2-001); why the
2-matching bound is structurally limited (T-MG2-001, C-MG2-002); how to build
audit fields valid for any y (T-MG2-001 (4)) and what a certificate looks like.
Cannot: see anything but edge lengths in local energies; rank tours with
single-cover templates; close the LP gap (it is connectivity); certify frequently
enough to serve as a decoder; say anything about search dynamics.

## Blockers

* The exact Djurdjevic–Held–Karp instrument (`mgm0.dhk_exact`) is **not
  validated** (a few n ≤ 8 instances exceed Held-Karp). It is not used in any
  record. Until it is correct, the "DhK vs LP vs OPT" comparison requested by the
  charter cannot be delivered. Banked lessons (in `research/notes/mg-open.md`):
  `cand < inf − 1e-9` never fires; numpy row views alias; three LP solvers must
  be cross-checked before believing "fractional LP".

## Next questions

1. Fix DhK (or use a vendored blossom), then measure LP-vs-DhK ratio at n ≤ 12.
2. Prove the general (non-LP) case of C-MG2-001 or construct tight non-LP fields.
3. Test whether the LP audit field improves candidate lists vs α-nearness
   (ALG-MG-001 proposal, not yet implemented).
4. Multi-cover rank families: is the k-vector of L ≈ n log n covers an injective
   signature of the tour? (L-MG2-001 Open Questions.)
