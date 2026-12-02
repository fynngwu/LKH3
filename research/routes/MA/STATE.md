# MA — persistent state (historical predecessor snapshot)

**Historical, not current evidence.** Use the [fresh Round 3 HANDOFF](HANDOFF.md) and the dated entry in the [MA notebook](../../notes/ma-graph.md). This snapshot predates the all-target audit, cone and trail theorems, and corrected padding; its proof, counts, reversal explanations and normalization claims must not be used.

Original label: 2026-12-02 (round 3, holder `route-ma`)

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

## CRITICAL FINDING (2026-12-02, 22:05) — X-MA-001's "two decompositions" is a counting artefact
Exhaustive enumeration of closed alternating walks covering D (permitting revisits at
degree-4 vertices):
  - **16** distinct closed walks (2 start vertices x 2 directions x 2 orientations x 2 start
    edges), but **exactly 1 distinct EDGE SET**.
Rigorous re-derivation by enumerating TRANSITION SYSTEMS (pairings at degree-4 vertices,
each D-edge paired once, opposite colours): the degree-4 vertex 2 admits exactly 2 pairings,
{02,24}&{12,23} and {02,12}&{24,23}; walking each out gives a single closed trail over all of
D, and the two walks differ only in orientation/rotation. **# transition systems = 1, hence
# decompositions = 1.**

So D = T△T* at n=5 admits ONE decomposition into alternating closed trails, not two.
(The earlier "16 closed walks" count was orientation x rotation x start-edge multiplicity,
not distinct decompositions. My first claim of this finding said "1 distinct edge set" with a
buggy key — corrected: the correct statement is "1 transition system".)
The Lead's artifact `ext1-five-point.py` line 124 *hardcodes* the strings
`["0-4-2-1-3-2-0", "0-4-2-3-1-2-0"]`; both are valid closed alternating walks over D but they
are relabel-complements of each other (the same edge set traversed differently) and use the
edge (2,3) vs the walk-step (3,2) -- a multigraph artefact.
`altcycle.decompositions` reports 2 because `canonical_trail` rotates over positions of the
*minimum* vertex only, and both trails are rotations, so they dedupe as different tuples.
CONSEQUENCE: "non-uniqueness of the trail decomposition is witnessed at n=5" is FALSE.
Non-uniqueness needs z(D) >= 2 (two degree-4 vertices), which needs n >= 6.
Note z(D)=1 does NOT give 2^{z(D)}=2 decompositions: the single degree-4 vertex's two pairings
give two walks of the SAME edge sequence in reverse, i.e. one decomposition.
D-MA-001(C) must be restated; X-MA-001 item 5 and C-MA-001/older text are affected.

## STEP 3 — honest status: NOT completed this block
Q: can two negative-gain alternating exchanges coexist while every single connected exchange
is non-negative? (superposition obstruction)
What IS settled:
1. **Arithmetic barrier.** If pieces P1,P2 with disjoint support are each legal and P1∪P2 is
   legal, then g(P1∪P2) = g(P1)+g(P2) >= 0. So superposition needs a union that is NOT legal.
   At z(D)>=2 the SAME D has several decompositions; the legal unions are exactly the piece
   sets of SOME decomposition.
2. **z(D)=1 gives no superposition** (one decomposition; X-MA-001's D is one trail).
3. **First genuine multi-decomposition instance: n=6, T=(0,1,2,3,4,5), T*=(0,1,3,5,4,2)**
   (z=2, 4 transition systems, 2 decompositions: one 8-trail; a 4-gon pair P1(disconn)+P2).
   LP check (`superpose` block in STATE, reproduced in altstruct): with the 2-opt neighbourhood,
   with strict N_cyc, and with N_trail(k<=3), the value delta*(T->T*) is 0 — **no superposition
   at this instance**. So this candidate does NOT realise the obstruction.
4. The all-far-tour 2-opt scan at n=6 found delta*=0 for every far tour (best=None) —
   consistent with L-MA-003's (6, N_2) value being attained only at the EXTREMAL matrix, which
   here has 2-opt slack, i.e. the obstruction there is NOT a superposition of two pieces.
NEXT: the superposition question needs the LP over D-costs with the constraint set = legal
single moves of ALL decompositions of D simultaneously (not just one), which requires a correct
implementation of the alternative graph at z(D)>=2 — `altstruct.py` now provides the exact
decompositions; the LP is the next step.
WARNING: `superpose.py` was written, found buggy (decomposition walk, LP signs), and DELETED.
Do not cite it. `altstruct.py` supersedes its decomposition logic and passes its selftest.
