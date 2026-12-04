# AUD6 — working notes (independent audit of the Round-6 knowledge block)

Route: AUD6. Opened 2026-12-04. Independent of every authoring route.
Budget: ≤40 URL fetches (used ≈ 8), ~15 CPU-min, no LKH runs.

## Scope

- `research/domains/B1..B12-*.md` (12 domain reports)
- `research/knowledge/K6-*.md` (182 records)
- `research/hypotheses/H6-*.md` (37)
- `research/features/TAXONOMY_ROUND6.md` + `TABLE_ROUND6.md`

## Progress log

- [x] Read AGENTS.md §3, ROUND6_CHARTER §2, audits/README.md, BRIEF.md,
      RESEARCH_STATE_ROUND6, PRIOR_COVERAGE.
- [x] Mechanical passes: schema (section counts), Derived-from resolution,
      priority arithmetic, tag census, DOI/arXiv/licence census, reference-tour grep.
- [x] Citation spot-checks: VTR PathFinder cost code (live §3.1 mechanism),
      arXiv 1508.05647 abstract, hnswlib/faiss licences, faiss README path.
- [x] Question (a) B6 — PathFinder present congestion vs LKH α.
- [x] Question (b) B9 — probe vs E5-A7-002.

## Findings (headline)

### 1. Priority arithmetic is broken at block scale (reporting failure, fixable)

Charter §8: `priority = gain+match+maturity+cheap+novelty − overhead − difficulty`
(range −10…+25); the `Scores:` header records eight axes *including* `scope`.

| formula | records matching | routes |
|---|---:|---|
| charter 5-term (scope not summed) | 65 / 179 that state a number | B3(non-deep-dive), B8, B9(most), B10, B12(most) |
| charter 5-term + scope (6-term) | 7 | scattered |
| profile number ≠ either | 107 | B1, B2, B7(deep-dives) list the **gain** column; B4/B6/B5/B7(non-deep) list an unexplained number |
| no number at all | 3 | K6-B3-001/002/003 (`Scores:` line ends at `→`) |

Deepest defect: **B1, B2 and B7-deep-dive headers print a full correct sum
`→ priority=a+b+c+d+e−f−g = +N` and then report `priority` equal to `gain`.**
E.g. K6-B7-001 "priority=5+3+4+4+5−4−4=13" but the header says 5; K6-B2-004
sum 15, header 4. The domain tables and `knowledge/INDEX.md` carry the
*correct* sums (e.g. B1-001 = +16, B7-001 = 13), so the block's ranking survives;
the per-record headers do not. B6 itself explains the 5-term choice in its own
domain report ("scope is recorded but not summed (the charter formula lists it
in the axis set but not in the sum)").

Consequence for S2: 62 of 161 domain-table priorities disagree with the
corresponding profile header. Anyone sorting profiles gets a different top-10
than anyone sorting domain tables. Fix: recompute from the eight axes with one
formula and regenerate all four surfaces (headers, domain tables, INDEX,
TABLE).

### 2. Question (a): B6's PathFinder claim — argument sound, one premise wrong

Fetched `vpr/src/route/route_common.h:133-173` (raw.githubusercontent).

`pres_cost = 1 + pres_fac·(overuse+1)` if `occ ≥ capacity`, else `1`;
`cost = base · acc_cost · pres_cost`; `acc_cost += overuse·acc_fac` only on
`overuse > 0`.

- Vertex capacity semantics: a tour gives occ(v) = deg(v) = 2 = capacity for
  every v, so `occ ≥ capacity` **holds** on every tour. B6's `route_common.h`
  sentence "+1 at equality" is right; but B6 writes the *Penalising* version as
  "1 + pres_in·(overuse)" (no +1) in §3.1. Under the real code the penalty on a
  tour vertex is `1 + pres_fac` — a **constant** per vertex, identical for every
  tour, so it does not change any move ranking. B6's *conclusion* survives and
  is in fact the stronger statement (the price is identical, not just
  "slightly perturbing"); under B6's own formula the price would be exactly 1
  and equally inert. **PASS on the conclusion, FAIL on the stated formula.**
- Is α the same object as PathFinder's present congestion? **No.**
  `pres_cost` is a *multiplicative share factor* on a resource whose capacity
  can be exceeded: it is a function of `occ − cap` (a count of over-use) and of
  nothing else; it is 1 for anything under capacity; it multiplies a base cost;
  it is recomputed from the current occupancy each iteration.
  LKH's `α = D + π + π − β` is *the base cost itself*: a per-edge static price
  (π from the ascent, β the tree-path max) entering an additively-separable tour
  cost. α prices the edge; PathFinder's present term prices the *excess*. B6's
  table row (ii) says "partly: α is computed once by Ascent" — B6 is right to
  call it partial, and the audit agrees with "partly", not with "α already IS
  the present price". The history term (`acc_cost`) is the multiplicative,
  violation-only accumulation; LKH has no counterpart, as B6 says.
  One correction to B6 §1 claim 4: VPR now also *seeds* `acc_cost` from an
  initial channel-utilisation threshold (`comp_initial_acc_cost`,
  `initial_acc_cost_chan_congestion_{threshold,weight}`) and the code grows it
  in `adjust_one_rr_occ_and_acc_cost` (route_common.cpp:905-921) as well as per
  iteration — so "accumulates only on over-used resources and is never reset"
  is right about the *increment rule* but misses the seeded prior. Minor.

Verdict rows: (i) degree capacity vacuous PASS; (ii) formula as written PARTIAL;
(iii) "α is the present price" FAIL (α is the base price, not the over-use
price); (iv) history has no counterpart PASS.

### 3. Question (b): B9's probe does not contradict E5-A7-002 — different experiment

Three differences, each fatal to a direct comparison:

1. **Not the same instances.** E5-A7-002's instances are `tsp/routes/r5_a7/instances.py`
   `symmetric` (mirror/reflection construction, nint-rounded) and `generic`;
   the probe's n=8 cells are 8 uniformly random points in the unit square,
   scaled ×1000 and nint-rounded (`gen_points` + `build_d`). Different point
   sets, different construction method.
2. **Not the same n.** E5-A7-002 *excludes* its degenerate groups: "29/36 groups
   … P(same) = 1.000 for all five operators (unique local optimum)"; the quoted
   0.124 comes from the 7 non-degenerate `symmetric` groups at n 6–9, **not**
   from a "matched n=8" cell. The probe's n=8 `P0 = 1.00` is *that* degenerate
   regime, reproduced on a different family — it is a reproduction of item 4,
   not of the 0.124.
3. **Not the same start state.** E5-A7-002 starts from the enumerated cheapest
   local optimum (the global one) on a landscape with a single cost level;
   the probe starts from one NN construction + local optimisation whose cost is
   not asserted to be the global optimum (the n=8 cells all land on one cost,
   so for these cells it does not matter — but nothing in the probe checks it).

And the arithmetic: at n=8 on the probe's own instances P0(db) = 1.000
**exactly**, and with `w = c(final) − c(T0)` in units of `int(round(d))` the
only reachable values are integers. A design whose measured return probability
is 1.000 under a slack of a few integer levels cannot demonstrate that a
mechanism "must return". This is a **forced ORACLE-CEILING result**, not an
independent property of the generator.

What the probe DOES establish independently (checked): at n=1000 a single
double bridge + ≤60-move descent does not return (0/20), and the **return-or-
improve** probability `P0 + Pbetter` = 0.35 (u1k) and 0.15 (c1k) —
i.e. the probe's own pre-registered "ordering survives" rule
(`P0(db) ≤ 0.35 at n ≥ 2000`) **fired at n = 1000 by the equalities
0.35 ≤ 0.35 and 0.15 ≤ 0.35**. H6-B9-002's own pre-registered threshold is
thus crossed at n=1000 on 2/2 cells by its own instrument, and its kill
criterion 1 ("P₀(db) > 0.5 ⇒ E5-A7-002 transfers") is not met. So H6-B9-002
is at risk of being *settled against* by the data it cites.

Reproduced independently (own code path): on the probe's own n=8 instances
(seeds 7, 8), 40 random constructions + the probe's own unbudgeted descent all
reach the *same* cost (3332 / 3055); 200 double bridges start from a random
permutation, descend, and **all** terminate at that same cost: P(w ≤ 0) = 1.000,
P(w > 0) = 0 in both cells. So "every route back is a tie" is a property of
these 8-point instances, whichever descent is used.

Classification (pinned):

| failure class | rows here | small-n | ORACLE-CEILING | DIFFERENT-EXPERIMENT |
|---|---|---|---|---|
| B9 n=8 cells → P=1.00 | 4 | ✓ | ✓ | ✓ |
| B9 n=8 cells → "constant offsets make every 2-opt move a tie" | 1 | ✓ | ✓ | **✗** — the probe does not add a constant offset; it measures on *fixed-scale* 1000-unit instances. The word "constant offset" is imported from E5-A7-002's vocabulary. |

Verdict for the BRIEF's (b): **NOT REPRODUCED / DIFFERENT-EXPERIMENT**, not a
contradiction of E5-A7-002, and **not** a transfer claim either. B9's inference
in the domain report — "the E5-A7-002 ordering is a constant-offset artefact of
small n" — is **unsupported**: none of the three differences was held fixed,
and the probe never measures a zero-gain operator at n=1000 (its `run_large`
only runs `double_bridge`). The right experiment is stated in H6-B9-002 §13
itself and has not been run: **same tie structure at two n's**, e.g. the
probe's n≈1000 point set embedded with the distances quantised to m integer
levels (m ≈ 10 reproduces the 8-point split, m ≈ n the realistic one), both
arms run through the identical descent.

### 4. Citation integrity spot-checks

See `../audits/AUD-V-6-001-round6-knowledge-block.md` §2. No invented DOIs
in K6/H6: the 5 DOIs found all trace to Crossref/GitHub records, and B12-012
explicitly says its Crossref query failed and marks the record
`[LIT-UNVERIFIED]`. B10-002 cites `faiss/main/faiss/README.md`, which **404s**
(README is at `/README.md`); it also cites it as the source of the licence,
which is in `LICENSE`. Licence statements checked live: hnswlib = Apache-2.0 ✓,
faiss = MIT ✓. arXiv 1508.05647 abstract ✓ ("two algorithms are similar in
efficiency though with different strengths and weaknesses") — B9's `[LIT]`
wording matches.

---

## 5. Final reconciliation (2026-12-04, close)

Verdicts in the ledger: PASS 18 / PARTIAL 10 / FAIL 8 / NOT REPRODUCED 2 (38 rows).

Three numbers reproduced by an independent path (BRIEF obligation):
1. B1 recall/admission table from `tsp/routes/r6_b1/data/recall.json` (numbers match).
2. S1 taxonomy separator ranges recomputed from TABLE_ROUND6's own 45 + 23 rows (match);
   plus the "57 of 94 lattice-aligned" sentence — 63/104 = 61 % on the coordinate-bearing
   rows, 57 = C2 + C8; both readings agree.
3. B9 n=8 collapse re-derived with AUD6's own descend (40 random constructions → one cost;
   200 double bridges → P(w≤0) = 1.000) and the probe-D(w) ceiling relation
   P0 + Pbetter = 0.35 / 0.15 ≤ 0.35 (H6-B9-002's own "ordering survives" rule fires at
   n = 1000 by equality).
   Plus an arithmetic reproduction of K6-B12-004's transition count (order 5–10 × 10⁶ at w=20).

One attempt failed and is recorded as such (row 30(i)): `occ_slot_ratio`'s normalisation
constant is not derivable from `F6-S1-005-occ`'s formula alone (the formula makes uniform
points n-invariant, which matches, but makes clustered points n-invariant too, which the
table contradicts). Documentation gap.

## 6. Corrections made during the audit to the ledger itself

- Row 21 (B6-009 Steiner NP-completeness quote) downgraded PASS → PARTIAL: source not
  re-fetched within budget.
- Row 10 (B7 probe) downgraded PASS → PARTIAL: the claim reproduces but the instrument is
  optimal-start-initialised (hygiene FAIL, row 34).
- Row 30 first draft asserted a "ideal-gas baseline" reproduction that AUD6 then withdrew:
  the table's column it depended on (`dns_nn_mean_raw` for the uniform rows, ≈ 0.74) is not
  the ideal-gas value 0.7268, and AUD6 could not establish whether that is the documented
  constant-offset effect or a different normalisation. Recorded honestly in row 30.
