# MA — persistent state (context-reset safety)

Updated: 2026-12-02 (round 3, holder `route-ma`)

## Plan (short steps, persist immediately)
- [x] STEP 0: read/verify X-MA-001 (see CORRECTIONS.md), rerun altcycle + lpthresh quick.
- [ ] STEP 1: correction records: D-MA-001, D-MA-002, L-MA-001, L-MA-002, DR-MA-001,
      C-MA-001, C-MA-002, O-MA-001 (+ INDEX/registry rows).
- [ ] STEP 2: L-MA-003 exact thresholds, Farkas certificates in exact rational arithmetic
      (new code: `tsp/routes/ma_graph/exactlp.py`).
- [ ] STEP 3: superposition obstruction (X-MA-002 / L-MA-004).
- [ ] STEP 4: EAX structure (only if time).

## Verified facts this round
- `altcycle.py --selftest`: 8717 checks, 0 failures.
- `lpthresh.py --quick`: (5,2) non-metric delta*=1/3, metric 1/9; (5,3) exact both;
  (6,3) non-metric 1/6, metric 1/16.
- X-MA-001 has textual corruption (line 30 truncated) and wrong values in its
  "Implications" item 3 (trail gains) and Open Questions (`delta*` numbers); see CORRECTIONS.md.

## STEP 1 — DONE (2026-12-02)
Written: D-MA-001, D-MA-002, L-MA-001, L-MA-002, DR-MA-001, C-MA-001, C-MA-002, O-MA-001.
Each has `## Correction history` quoting the wrong sentence. INDEX/registry rows still TODO.

## STEP 2 findings (2026-12-02, exact rational LP `exactlp.py`, verified by brute force)
δ* (max c(T)-c(T*) with Σc_e = 1), family = neighbourhood:
| n | X | non-metric | metric |
|--|--|--|--|
| 4 | all | vacuous | vacuous |
| 5 | N_2=N^2=N_cyc | 1/3 | 1/9 |
| 5 | N_3 | 0 (cert) | 0 (cert) |
| 5 | N_trail, N_trail2 | vacuous (=every tour is one trail) | |
| 6 | N_2 | 1/4 | 2/17 |
| 6 | N_3, N_trail3 | 1/6 | 1/16 |
| 6 | N^3 (genuine 3-opt, single 6-cycle) | 2/5 | 4/25 |
| 6 | N_cyc | 1/5 | 2/21 |
| 6 | N_4 | 0 (cert) | 0 (cert) |
| 6 | N_trail, N_trail6 | vacuous | |
PROOF PIECES: (5,N_3) exact = (6,N_4) exact + (a) k=3 => single trail & every k=3
tour has z(D)=1; (b) N_trail = N_3 ∪ {k=3 tours} for n<=6; (c) k=3 tours: T△D1 trail
with k=2 and T△D2 with k=1 -> at most one negative piece among the two.
NOTE vs old artifacts: gap in reports (0.2857 etc.) is EXT1-02's *slack* normalisation,
not Σc_e=1.

## STEP 3 (superposition) — in progress
Setup: D = D1 ⊔ D2, each a 4-gon component; z(D) = 2; 2^{z(D)} = 4 transition systems;
transitions {01;23} and {03;21} cut D into two 4-gons (T△D1 must be a TOUR), transitions
{03;01} and {21;23} leave it a single 8-trail (the strict k-opt move). Question: exist two
4-gons both connected-type with g<0 while the 8-trail has g>=0? Code: superpose.py.
