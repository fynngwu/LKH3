# AUD6 — handoff

- **State:** complete for Round 6 block 1. `AUD-V-6-001` written (38 rows:
  PASS 18 / PARTIAL 10 / FAIL 8 / NOT REPRODUCED 2). No record edited. No LKH run.
- **Files:** `research/audits/AUD-V-6-001-round6-knowledge-block.md`,
  `research/routes/AUD6/{BRIEF,NOTES,REPORT,HANDOFF}.md`.
- **Next auditor:** the next unused ID is `AUD-V-6-002`.

## Actions owed by the Lead (in order)

1. **Pick one priority formula** (charter 5-term vs 5-term+scope; B6 argues for 5-term
   and the charter text supports it) and regenerate, by script: K6 headers, all 12 domain
   tables, `research/knowledge/INDEX.md`, `TABLE_ROUND6.md`'s priority column if present.
   Until then no ranked shortlist is well defined. Ratios: 65 charter-5-term / 7 six-term /
   3 missing / 107 other; 62 domain-table vs profile disagreements; 83 INDEX vs profile.
2. **B6:** replace "α is the present price" (§3.1 one-sentence answer, §5 bullet 3) with:
   "α is the additive base price; PathFinder's present term is a multiplicative factor of
   occupancy excess, which on a tour is the uniform constant `1 + pres_fac` (the real code
   applies it at `occ ≥ cap`), hence move-inert". Also fix the printed formula in §3.1
   (`1 + pres_fac·(overuse+1)`, not `1 + pres_in·overuse`) and note VPR's seeded initial
   `acc_cost`. **No change to H6-B6-003 or the top-3.**
3. **B9:** demote the "constant-offset artefact" sentence in `B9 §1 Arg 3` to `[HYP]` and
   attach it to the granularity experiment (same instance, same start, same operator, m cost
   levels from ~10 to ~n, kick arm and zero-gain arm both at n≥2000 — H6-B9-002 §13 already
   states it). Add `pbetter = 0.35 / 0.15` to Arg 3 and record that H6-B9-002's own
   "ordering survives" rule fired at n=1000 by equality.
4. **B7:** wherever D6-B7-001's numbers are reused, prefix "optimal-start instrument".
   H6-B7-003's success criterion should be restated relative to an incumbent, not the optimum.
5. **B1-001 §6 and B1 §3.5:** relabel 0.215/0.205/0.097 as *edge recall* (the artifact has
   cost-weighted values 0.240/0.334/0.087 as a separate column).
6. **B10-002:** replace the 404 URL `faiss/main/faiss/README.md` with `faiss/main/README.md`;
   keep `LICENSE` as the licence citation.
7. **Tag ruling:** decide whether H6 records and B3/B11 domain reports must carry the
   four tags sentence by sentence. As written, charter §2 says yes and the template says no.

## Open questions left for later audits

- **B9 vs E5-A7-002 at matched tie structure.** Not run. Needs a granularity sweep, not a
  bigger n: `m` integer cost levels × {kick, zero-gain} × n ∈ {1000, 2000/5000}. If
  P0(zero_gain) ≥ 3·P0(kick) survives at matched `m`, B9 is right and E5-A7-002 does not
  transfer; if the ordering flips at n≤9 within a fixed `m`, E5-A7-002 is an n effect.
  ~40 CPU-min, numpy only, no LKH.
- **H6-B12-002 vs the closed time-budget-scheduling line** (row 22): a Lead-level ruling is
  needed on whether a between-trial bandit over move families is the same object.
- **B6-006 probe** (row 11) not reproduced: 30 s/instance on this host; a rerun needs the
  host idle. Its algebraic half is a tautology given paired costs, so a rerun would settle
  only the "0 in 2 046 draws" claim.
- **`occ_slot_ratio` normalisation constant** (row 30(i)): the table's own formula predicts an
  n-invariant uniform value (✓ 0.993 vs 1.001) but cannot produce the clustered values seen
  (c20k 0.688) unless the slot count varies with n, which contradicts `d = round(√(n/4))`.
  Needs one line of code from `tsp/features/extract.py` to settle; documentation gap, not a
  measurement error.
- **`opt-edge-mass` column** used by B1-001 is not in any F6-S1-* record nor in TABLE's
  column list. Where does it come from?

## What the next auditor should not repeat

- Re-deriving the priority table: the recomputation above is mechanical; reuse
  `research/routes/AUD6/NOTES.md` §1 if the records have not changed.
- Fetching hnswlib/faiss licences again (verified).
