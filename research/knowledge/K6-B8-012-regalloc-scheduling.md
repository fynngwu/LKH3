# K6-B8-012 — Register allocation and instruction scheduling: spilling ↔ patching, phase ordering ↔ parameter ordering

- **Domain:** compilers / program optimisation
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** LOCAL, BUDGET, SELECT
- **Scores:** gain=3 match=3 scope=3 overhead=2 difficulty=4 maturity=4 novelty=4 cheap=2 → priority=10
  (gain3+match3+maturity4+cheap2+novelty4 = 16; overhead 2 + difficulty 4 = 6; 16 − 6 = **10**)
- **Sources (fetched 2026-12-04):** **searched** "LLVM greedy register allocator", "optimistic coalescing Applegate", "instruction scheduling list scheduling" as direct project pages; **no authoritative source retrieved**. §1 stays [LIT-UNVERIFIED]; no licence or capability claim is made for any allocator.

## 1. Origin problem and history
[LIT-UNVERIFIED] Register allocation is graph colouring with a fixed number of colours
(registers) plus **spilling** (choose variables to live in memory) and **coalescing**
(merge move-related variables). Instruction scheduling is sequencing with latency
bounds. Modern compilers replace single heuristics by a persistent search
(structural hashing over schedules, or "optimisation phases as a search"). The BRIEF's
question 6 asks: does spilling map to which nodes LKH's patching handles?

## 2. Core mechanism and data structure
- **Interference graph**: vertices = variables, edges = simultaneously live. Colouring
  with `K` colours; a vertex with degree ≥ K is a spill candidate; spilling removes the
  vertex and its edges before colouring and inserts loads/stores after.
- **Coalescing**: merge `move`-related pairs when the merged vertex has < K neighbours
  — an e-graph-flavoured union on the interference graph (see K6-B8-004).
- **Scheduling**: list scheduling with a ready list and priority by critical path;
  "superblocks" and trace scheduling reorder across branches.

**TSP translation, spelled out (and its limits):**
- Colour = tour edge slot. Each vertex has exactly **two** slots (degree 2), not K. So
  "K colours" is fixed at 2, and the colouring problem collapses to a matching: the
  *assignment* (each vertex has degree 2) is exactly a disjoint union of cycles. The
  whole of the TSP's difficulty is **connectivity**: the constraint "one cycle" has no
  analogue in register allocation. The literature's spilling question ("which
  variables to relax") maps to **which edge slots to leave unassigned so that the
  remaining graph is a single path/cycle** — LKH's `PatchCycles` does exactly this on
  the alternating cycles of an infeasible k-opt move (`E5-A6-002`: 1 cycle in 76/90
  cases, treewidth ≤ 1).
- Therefore: the colouring machinery (Chaitin–Briggs, a *perfect graph* structure on
  interval-like live ranges) gives a polynomial algorithm only because the graph is
  chordal in practice; the TSP's assignment graph is 2-regular and always colourable,
  so the spilling heuristic degenerates to "which two edges per node", which is the
  matching, which is the **assignment LP** the programme already has (`lpmatrix`,
  `DR-FUSION-001`).
- **Instruction scheduling** = sequencing = TSP-shaped *as a meta-problem*, not as a
  mechanism for solving the TSP. The transferable idea is "**phase ordering as a search
  problem**": LKH has ~10 heuristic parameters (`RUNS`, `MAX_TRIALS`, `KICK_TYPE`,
  `POPULATION_SIZE`, `INITIAL_PERIOD`…), whose ordering/nesting decides quality; the
  compiler literature says phase *order* matters and phase *schedules* can be learned.
  That is BUDGET/SELECT (Rounds 1–3 tried scheduling and it was closed; see §14).

## 3. Why it wins
In compilers, the win is that a *local* decision (spill this variable) is made against
a *global* resource (register pressure), and selecting the spilling set by degree
order captures the pressure in one pass. In TSP the analogous global resource is the
candidate set size `k` and the "pressure" is the number of vertices with degree > 2 in
the partial exchange — which is the alternating structure EAX/LKH already handle.

## 4. Complexity
Colouring: greedy O(V + E) after a spill pass; the TSP analogue is the 2-factor
assignment, O(n³) Hungarian or O(n) geometric matching.

## 5. Implementations
[LIT-UNVERIFIED] LLVM's greedy register allocator (spill cost heuristics), the
Henderson/Applegate–Cook–Rohe "optimistic coalescing" line (AC94). Licences not read.

## 6. Preconditions and known limitations
The chordal/interval structure that makes colouring easy has no TSP analogue; the
connectivity constraint is the missing piece and is exactly what makes TSP NP-hard.
The mapping is *structural*, not algorithmic: do not expect a method transfer.

## 7. TSP sub-problem match
`LOCAL` (patching), `BUDGET`/`SELECT` (phase ordering).

## 8. Transfer: whole algorithm or mechanism only
`analogy-only`. Survives: the *question* "which degree-constrained slot to relax" as a
framing of patching; does not survive: colouring heuristics.

## 9. Target instance families
All.

## 10. Integration with LKH or our stack
No direct integration; the framing is a question for B3 (CP/assignment) not a mechanism
for B8.

## 11. Expected gain and its source
[HYP] 0 as a mechanism. The one measurable claim: LKH's `PatchCycles` already attains
the optimum patching choice on the measured alternating-cycle structure (E5-A6-002:
≤ 2 cycles, tw ≤ 1 in 90 instances, and Gain23 covers 2 exactly) → falsified if any
n ≤ 12 instance exists where a better-than-PatchCycles choice is needed. In practice
the programme has already answered "no structure these do not already reach".

## 12. Expected cost
n/a.

## 13. Minimal falsifiable experiment
Use `E5-A6-002`'s census (no new runs): enumerate the ≤ 2 cycles and compare the
exhaustive best patching to the greedy one. Threshold: any instance where they differ
warrants a follow-up.

## 14. Prior TSP attempts
`E5-A6-002` (single alternating cycle, tw ≤ 1), `T5-A6-001`/`X5-A6-001` (contraction not
complete), `E5-AUX-001` (partition dominates), Rounds 1–3 scheduling negatives
(`r1-anytime-scheduling.md`). Phase ordering is the "time-budget scheduling of LKH
trials" standing negative.

## 15. Risks and kill criteria
1. This is a *framing*, not a technique — kill if no concrete mechanism is extracted after
   one design session (current status).
2. Overlap with B3 (assignment/CP) and with the closed scheduling line.
3. The `K = 2` degeneracy makes the colouring literature inapplicable — accepted as the
   conclusion.
