# HANDOFF — M-B (math-geom) — generation 3 → successor

**Current:** [Round 3 handoff](#round-3-handoff--current-2026-12-02) below. This first section is historical and does not authorize using the old geometry or restarting its experiments.

**Historical status:** partial block. Two KB records written and on disk. An integrity
alert I raised has been **retracted** (it was my arithmetic error, Lead-verified
— see INTEGRITY-WARNING.md); no numeric claim in D-MB-001/T-MB-001 depends on it.
**Generation:** gen-3 (gen-2 stopped early; gen-1 never started) → successor
**Last updated:** 2026-12-01 21:52 (+08:00)
**Context trigger:** Python in this sandbox computes silently wrong results
(source-spelling dependent). Reported to Lead 21:47.

## What is on disk now (exact state)
| path | content | status |
|---|---|---|
| `research/definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md` | tours, crossings, 2-opt, lens, **β-lune (exact inequalities)**, β-skeletons, conventions | written; `proved` (definition) |
| `research/theorems/T-MB-001-uncrossing.md` | (a) uncrossing (law-of-cosines identity + edge cases), (b) 2-opt ⇔ splice conditions, (c) non-crossing ⇏ 2-opt (8-pt construction, **verified** by `artifacts/verify_t_mb_001c.py`: 0 crossings, best 2-opt neighbour 2819.55 < 3413.14), (d) integer-distance boundary (**conjecture**) | written; (a′) proved, (a″) proved, (c) proof-attempt |
| `research/routes/MB/INTEGRITY-WARNING.md` | **RETRACTED** false-alarm notice + lesson | written |
| `research/routes/MB/artifacts/verify_t_mb_001c.py` | exact verification of T-MB-001(c) | verified |
| `research/notes/mb-geom.md` | appended gen-3 notebook: toolkit findings, blocker, analytic results ready to write, next steps | written |
| `tsp/routes/mb_geom/mbgeom.py` | gen-2 toolkit; grid fixed (`floor(r/h)+1`), β rounding up; **`lune_blocked_pairs` is NOT a lune** (see D-MB-003 note) | unsafe for records |
| `tsp/routes/mb_geom/exact.py` | rewritten minimal predicates (`d2`, `orient`, `lens`, `lune` with `lune_forms`); algebra checked by hand, **not** machine-verified | unverified |
| `tsp/routes/mb_geom/selftest.py` | self-test scaffolding for the gen-2 pseudo-lune (now obsolete; rewrite against the true lune) | stale |

## Retracted alert (read first)
I claimed the sandbox Python computes wrong booleans. **False**: the Lead checked
and I re-derived every point by hand/C/brute force — the disputed booleans were
correct, my arithmetic was not (`3185+1480=4665 > 4525`; a buggy violation loop;
a misread tracer output). Never cite the old notice. Standing rule for M-B:
exact integer predicates + an independent second route for every strict
inequality, and a counterintuitive boolean is *my* error first.

## Mathematical results worked out but NOT yet written as records
1. **T-MB-002 — sharp lune lemma, β\* = √2.**
   * Lemma A (analytic): if `ab` is in the optimum and `x ∈ L_β(a,b)` (β≤2) then
     the only possible tours through `x` are (i) `ab` plus `x` spliced between
     its neighbours (`x` adjacent to both `a`,`b`), (ii) `x` adjacent to `a` and
     `b∘g` with `g∘x∘a` a hull corner (right-angle-ish), (iii) `b`-convex,
     (iv) `/b`, (v) the blob case. Numbers: `x` on the perpendicular bisector at
     `x_c` gives cost comparisons `|ac|+|bc| ≤ √2|ab|` vs `2|x - p*|`.
   * **Sharp β\* = √2** via the family `C_ρ`: `a=(0,0)`, `b=(1,0)` (scaled),
     `c=(ρ,√(ρ²-ρ+½))`, `d=(1-ρ,√(ρ²-ρ+½))`: `c,d ∈ L_β` ⇔ `β ≥ 1/(ρ²-ρ+½)`…,
     best `ρ=3/4` gives `λ(ρ)=…` with supremum `√2`, attained only at `ρ=3/4`,
     and **for every β<√2 the 4-point instance is an explicit counterexample**
     (unique optimum contains a lune-blocked edge). Very-high-precision
     (`Fraction`) arithmetic is needed only to *verify*, not to state.
   * Recommendation: state the theorem for the **open** lune with a
     `β ≤ √2` boundary, give the explicit `C_{3/4}` construction for every
     β<√2 (the boundary point), and prove soundness at β=√2 by Lemma A.
2. **T-MB-003 — convex position.** Convex position ⇒ Kalmanson matrix ⇒ the
   boundary tour is optimal; uniqueness iff no four cocircular points
   (equivalently no `|p_i p_{i+1}|+|p_j p_{j+1}| = |p_i p_j|+…` tie). Handle
   collinear/duplicate hull points by a perturbation argument + monotone limits;
   state the "all optima" version.
3. **L-MB-004 — order-k Delaunay.** `opt ⊆ order-2 DT` is **false** in general
   (explicit stack/3-point counterexample), while `opt ∩ {β≈0.72 lune empty} ⊆
   order-2 DT` is provable from the splice argument. Decide whether any
   `opt ⊆ order-k DT` with fixed k can hold (blob obstruction suggests **no**).
4. **D-MB-003** — the "pseudo-lune" of the gen-2 toolkit (weighted fractional
   distance petal) — record it so the name is not reused.

## Next concrete steps (priority order)
1. Build a **trustworthy arithmetic instrument** first: either a small C kernel
   (`tsp/routes/mb_geom/cpred.c`, predicates: orient, lens, lune, incircle,
   order-k witness via exhaustive third points) or persuade the Lead to run the
   tool on a sound host. Verify against the disputed cases above, then re-derive
   everything.
2. Write T-MB-002 (with the `C_ρ` family) and D-MB-003; then T-MB-003, L-MB-004.
3. Only then run STEP 4 (order-k exhaustive n≤12, Held–Karp exact optima — check
   `/tmp/r3/bin/hk` still exists) and STEP 5 (filter table on the 10 dev
   instances with `/tmp/r3/tours/<inst>/seed*.tour`).

## Must-read
`research/MATHEMATICS_PROGRAM.md` §2 (metric assumptions, all-optima rule);
`research/routes/MB/INTEGRITY-WARNING.md`; `research/theorems/T-MB-001-uncrossing.md`;
X-MC-001 (its blocker point really is inside the *true* β=√2 lune — the arithmetic
must be rechecked with an exact engine); E-MC-001.

## Coordination / resources
Pin `taskset -c 13`. LKH tours at `/tmp/r3/tours/<inst>/seed*.tour`; exact solver
`/tmp/r3/bin/hk` (message format unverified); 10 dev instances: eil101, pr1002,
pr2392, pcb3038, fnl4461 (TSPLIB) + u1k, u5k, c1k, c5k, g1k (generated).

## Round 3 handoff — current (2026-12-02)

- **Status:** audit (assigned bounded block complete)
- **Generation:** Round 3 independent MB → successor and V
- **Last updated:** 2026-12-02 14:53 (Asia/Shanghai)
- **Context trigger:** close bounded Round 3 work block after recovery; no live job
- **Base:** `eea38e6eabcbac2f37303d8b8da8bf82fc76e787`

### Current mathematical problem

Which plane contacts contradict 2-opt-locality for exact lengths or `EUC_2D`?
The relevant exchange must preserve a Hamiltonian cycle. Separate proper
crossings, T-junctions, collinear contact and repeated geometric positions.

### Established definitions and results

| ID | Result and evidence status |
|---|---|
| [D-MB-002](../../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) | Undirected labelled tour; position map may coincide; gain is removed minus inserted; half-up $q_h$ per edge. Cyclic order determines the unique legal 2-opt reconnection. |
| [T-MB-005](../../theorems/T-MB-005-exact-uncrossing-and-contacts.md) | Both geometric repairs strictly improve a proper crossing (antipodal included) or noncollinear T-junction, before selecting the legal one. Positive collinear overlap has gains $2L,0$; endpoint coincidences and zero-length edges can tie. |
| [X-MB-001](../../counterexamples/X-MB-001-noncrossing-not-two-opt.md) | Round 2 eight-point tour: zero proper crossings, one disjoint T-junction and one adjacent overlap. Perturb point 6 to `(220,179)` for simplicity, same gain $87.478805174689$–$87.478805174693$. |
| [X-MB-002](../../counterexamples/X-MB-002-rounded-unique-crossing.md) | Four lattice points with exact positive gain $4\sqrt5-6\sqrt2$ to the hull and rounded gain $-1$; all three rounded costs are 12 (unique crossing optimum), 13 (hull), 17. |
| [T-MB-006](../../theorems/T-MB-006-rounded-uncrossing-margins.md) | $G\ge h$ guarantees a non-worsening rounded swap and $G\ge2h$ a strict one; both thresholds sharp from below on the unit lattice. Angular certificate $G\ge4\rho(1-\cos(\phi/2))$. |

New records are proof-attempt/proof-sketch pending V, not formal `proved`
claims; complete arguments/certificates are supplied and no missing step is
currently known. Historical [T-MB-001](../../theorems/T-MB-001-uncrossing.md)
and [D-MB-001](../../definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md)
are refuted/superseded with preserved IDs and correction histories. Old
T-MB-002–004 were topic placeholders, never files.

### Unproven conjectures

No new conjecture record. A worst bounded-lattice reversal gap as a function
of coordinate range is open here. No inherited `β*=√2`, convex-position tie or
order-Delaunay assertion is adopted. The standard closed $1\le\beta\le2$
disk/radius correction in [D-MB-001](../../definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md)
is terminology only; $\beta<1$ and legacy code untouched.

### Exact position of current proof/derivation

- Exact: remove edges leaving two paths, prove only the cross-path insertion
  yields a new cycle, then use triangle equality at a shared point. No
  termination argument or four-triangle law-of-cosines identity is needed.
- Rounded: four half-up errors give strict error $<2h$; the gain lattice gives
  the weak/strict margins. Min-arm angle bound follows from monotonicity of
  each triangle deficit in each arm. Sharpness uses $m,s$ symmetric trapezoids,
  exact inverse of gain as a function of $m$, and bounded-gap irrational
  rotations of $\sqrt2$ to reach the needed round-up/down parities.
- Witnesses: rational segment parameters and integer root intervals, all 2520
  undirected cycles for 20 original $n=8$ 2-opt neighbours, and all 3 undirected
  cycles for each fixed $n=4$ reversal/tie fixture. The perturbed witness only
  certifies simplicity and the given splice, not its best neighbour.

### Known counterexamples and failed methods

Old “neutral antipodal” is false, and positive collinear overlap can occur
in an exact optimum: line order $0,3,2,1$ has cost $6$ and a tied legal splice.
Illegal reconnections and equal squared sums cannot prove a true move. Strict
orientation signs alone missed the original $05,67$ T-junction and $05,56$
overlap; selecting only the least lower interval endpoint does not certify
a unique minimum. The old [integrity notice](INTEGRITY-WARNING.md) was retracted.
Legacy [lune code](../../../tsp/routes/mb_geom/exact.py) and [vectorized predicates](../../../tsp/routes/mb_geom/mbgeom.py)
are not used; do not rely on the [old selftest](../../../tsp/routes/mb_geom/selftest.py).

### Main mathematical obstacle

A strong geometry-only rule for many edges must respect which path pairing is
admissible. Lattice rounding can change improvement by almost two units on
four edges; an exact sign (or a loose upper bound for the angle of a double
crossing) does not certify rounded pruning.

### Next concrete mathematical questions

1. V: independently recover the exact sign table (especially repeated labels
   at one position and one-edge retained paths), audit the lattice parity and
   interval-width argument, then enumerate the three small rounded cycles.
2. Bound the difference $1-G$ for integer reversals in $[0,M]^2$ using lower
   bounds on distance to half thresholds, and attempt a matching lattice
   family. Compare analytical bounds to finite $n=4$ checks only after review.
3. For interface moves, derive a criterion for improving same-direction
   crossings of a straight cut whose edges do not intersect each other.
   Coordinate with M-A on connectivity (same undirected tour convention, no
   LP comparison), and with M-C on distinctions between rounded geometric
   weight data and exact structures.

### Must-read files and knowledge IDs

Read the five new IDs above and the [Round 3 notebook](../../notes/mb-geom.md#2026-12-02--round-3-bounded-independent-block-asiashanghai),
not the unverified sections of this historical handoff. Primary source
anchors: [2-opt convention](https://arxiv.org/html/2109.00069v2#S2),
[TSPLIB rounding](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html),
[lune radii](https://arxiv.org/html/1007.0054#S2).

### Running experiments and how to resume

None running. Deterministic [verifier](../../../tsp/routes/mb_geom/verify_round3.py),
[compact output](artifacts/round3-uncrossing.json). Rerun from the repo root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 9 python3 -B tsp/routes/mb_geom/verify_round3.py
```

### Resource / coordination notes

Round 3 used CPU 9 and stdlib, no seeds for the exact fixtures, no reference
optima/tours, no solver benchmark, and no shared edits/staging. Archive is
Lead's responsibility. Do not resume the old CPU 13 or temporary-data commands.

### Recommendation to successor

Send the five new records to V; pursue the finite lattice bound or the
cut/exchange problem only after checking the exact/rounded scope.
