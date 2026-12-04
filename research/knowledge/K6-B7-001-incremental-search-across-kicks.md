# K6-B7-001 — Incremental search across kicks (D* Lite / LPA* / AD* bookkeeping applied to a tour local search)

- **Domain:** robotics, path planning and autonomous navigation (incremental replanning)
- **Route:** B7
- **Owner:** b7-robotics
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (fielded on robots) / research-frontier (the TSP variant)
- **Modules:** RESTORE, MEMORY, LOCAL, PERTURB, BUDGET
- **Scores:** gain=5 match=3 scope=5 overhead=4 difficulty=4 maturity=4 novelty=5 cheap=4 → priority=5+3+4+4+5−4−4=13
- **Sources:**
  - https://cdn.aaai.org/AAAI/2002/AAAI02-072.pdf — Koenig & Likhachev, *D* Lite*, AAAI-02 (8 pp). Supported: Invariant 1 (rhs/g), locally consistent/overconsistent/underconsistent definitions, key k(s)=[min(g,rhs)+h(s,s_goal); min(g,rhs)], Theorem 1 (each vertex expanded at most twice), Theorem 6, Theorem 7, the heuristic requirement "nonnegative and consistent … h(s,s_goal) ≤ c(s,s') + h(s',s_goal)", "no restrictions on the graph except that it needs to be able to determine the successors and predecessors", the km (Heap Reordering) construction for a *moving* start.
  - http://www.cs.cmu.edu/~ggordon/likhachev-etal.anytime-dstar.pdf — Likhachev, Ferguson, Gordon, Stentz, Thrun, *Anytime Dynamic A\**: An Anytime, Replanning Algorithm* (AAAI, "Copyright 2005, American Association for Artificial Intelligence"). Supported: the ARA* pseudocode (OPEN/CLOSED/INCONS, key = [rhs+ε·h; rhs] for overconsistent, [g+h; g] otherwise; ε decrease moves INCONS back to OPEN, clears CLOSED, recomputes keys), the statement of the ε-bound property of weighted A*, the AD* `UpdateState` rule and the "increase ε or replan from scratch" hook.
  - https://raw.githubusercontent.com/whoenig/libMultiRobotPlanning/master/LICENSE — MIT License (Copyright (c) 2017 whoenig); repository contains D* Lite and ARA*/wA* implementations. Licence read verbatim.
  - Local source: `vendor/lkh3-official/SRC/{LinKernighan.c,FindTour.c,StoreTour.c,Activate.c,Excluding/C}` (source reading, tag `[MEASURED]` per `research/notes/lead-round6.md`).
  - `research/notes/lead-round6.md` (Lead correction on the "reactivates all nodes" claim).
  - `research/notes/lead-round4-candidates.md` Finding 4 (8–13 ms/trial α vs 14–23 ms/trial quadrant at pr2392).

## 1. Origin problem and history

D* and D* Lite plan a shortest path from a robot's *current* position to a fixed goal while the
robot discovers obstacles (`[LIT]` D* Lite §Motivation: "the robot always observes which of its
eight adjacent cells are traversable and then moves … It always computes a shortest path from its
current cell to the goal cell").  The expensive event is not the search but the *replanning after
each move*: the graph barely changes (the robot learns about a few cells), yet the search state must
be brought back to consistency.  LPA* (the A* analogue) supplies the bookkeeping; D* Lite adds a
start that moves.  AD* (`[LIT]` Anytime Dynamic A*) fuses that with ARA*-style ε-scheduling.

## 2. Core mechanism and data structure

The whole mechanism is three arrays and one priority queue.

```
g(s)    : current best *stored* distance estimate (from the goal, in D* Lite)
rhs(s)  : one-step lookahead; rhs(s) = min_{s' in Succ(s)} c(s,s') + g(s'),  rhs(s_goal)=0
key(s)  : lexicographic [k1, k2] = [min(g,rhs) + h(s_start, s), min(g,rhs)]   (+ km, see below)
U       : priority queue that contains EXACTLY the locally inconsistent states  (Invariant 2)
```

`s` is **locally consistent** iff `g(s)==rhs(s)`, **overconsistent** iff `g(s)>rhs(s)`,
**underconsistent** iff `g(s)<rhs(s)` (`[LIT]` D* Lite, LPA* paragraph).  The loop:

```
ComputeShortestPath():
  while U.TopKey() < CalculateKey(s_start) or rhs(s_start) != g(s_start):
      u = U.Top(); k_old = U.TopKey()
      if k_old < CalculateKey(u): U.Update(u, CalculateKey(u))      # stale key: raise it
      elif g(u) > rhs(u):          # overconsistent: RE-USE the better rhs
          g(u) = rhs(u); U.Remove(u); for s in Pred(u): rhs(s) = min(rhs(s), c(s,u)+g(u)); UpdateVertex(s)
      else:                        # underconsistent: INVALIDATE
          gold = g(u); g(u) = INF;  for s in Pred(u) ∪ {u}: if rhs(s) == c(s,u)+gold: recompute; UpdateVertex(s)
Edge-cost change of (u,v):
  if c(u,v) decreased: rhs(u) = min(rhs(u), c(u,v)+g(v))
  elif rhs(u) == c_old + g(v): rhs(u) = min over Succ(u)          # only the witness is invalid
  UpdateVertex(u)
```

Two facts matter for a TSP transfer.  (i) The **overconsistent** branch *re-uses* previously
computed g-values; the **underconsistent** branch *throws them away* and re-derives from
predecessors.  (ii) The claim of locality is not "only a few states are touched" but the weaker,
less-known **Theorem 6** (`[LIT]` D* Lite): "ComputeShortestPath() does not expand any vertices
whose g-values were equal to their respective start distances before ComputeShortestPath() was
called" — i.e. *consistent-before* states are never re-expanded.  Theorem 7 bounds the expansion key
by `[f(s_goal); g*(s_goal)]`.  Theorem 1 bounds each vertex to **at most twice** per run.

The moving-start device (`km`) is a constant added to k1 for every state.  `[LIT]` D* Lite: the
priorities computed w.r.t. the old start are lower bounds on the new ones because
"the first element of the priorities can have decreased by at most h(s,s')", and since that term is
the same for all states "the order of the vertices in the priority queue does not change if the
subtraction is not performed".  `km += h(s_last, s_start)` is the only bookkeeping a moving start
needs.

## 3. Why it wins

The invariant is that `U` holds exactly the inconsistent set, so the *queue itself* is a complete
description of what the previous search has not finished.  A change that preserves consistency of a
region (a cost change far from the shortest-path structure, or no change at all) costs `O(1)` queue
elements; a change that breaks one witness costs one `UpdateVertex`.  In its own field the win is
large because *each move changes one cell*, so between replans almost nothing is inconsistent.

## 4. Complexity

`[LIT]` D* Lite/AD*: each vertex is expanded at most twice while it stays inconsistent with respect
to the current search, so one `ComputeShortestPath` call is `O(E log V)` in the worst case but
`O(k log V)` where `k` = number of vertices whose consistency the change touched.  Space: three
`n`-arrays + the heap.  Constants on our host: `n = 4461` floats ≈ 107 kB per array; the heap is the
cost, not the arrays.  `[LIT]` LPA*'s "Initialize() only needs to initialize a vertex when it
encounters it during the search" (lazy initialisation) matters at n = 20k+.  Sources give no
per-operation timings that we can borrow.

## 5. Implementations

- `whoenig/libMultiRobotPlanning` — C++, **MIT** (licence fetched verbatim).  Contains D* Lite,
  ARA*, wA*, CBS.  Vendoring a single header-level D* Lite is trivial; the templated state type would
  have to be re-instantiated for our tour state.
- `atb033/multi_agent_path_planning` — Python, **MIT** (licence fetched verbatim).  Educational
  implementation; useful as a reference oracle for unit tests of our own port, not as a dependency.
- No TSP-side implementation of "incremental repair of a local-search state" was found (see §14).

## 6. Preconditions and known limitations

D* Lite's own stated preconditions are minimal — "no restrictions on the graph except that it needs
to be able to determine the successors and predecessors" (`[LIT]`) — but **the semantics it assumes
do not hold for a tour**.  These are the parts of the proof that do **not** carry over:

| D* Lite requirement (`[LIT]`) | Tour local search (LKH-like) | Consequence |
|---|---|---|
| a **fixed goal** `s_goal` with `rhs(s_goal)=0` | a tour has *no* goal node; "the answer" is a cyclic permutation, not a path to a terminus | `rhs` has no seed vertex; g-values cannot be *goal* distances |
| `search state = node`, edge cost `c(s,s')` static between changes | the "state" is the tour; a kick changes the tour globally in the node-identity sense (4 edges, but every node's successor index shifts) | the state space is `S_n`, not a graph of `n` nodes; "successors of a state" is a move set, not a fixed adjacency |
| the solution is a path whose cost is the **sum of edge costs** (additive) | the objective is additive in edge costs too — this part *does* transfer | the cost model is the only requirement that survives cleanly |
| a **consistent** heuristic `h(s,s_goal)` exists | unknown whether any cheap admissible `h` on tour space is good (see K6-B7-005, K6-B7-006) | without an informative `h`, keys degenerate to `[min(g,rhs); min(g,rhs)]` = Dijkstra, and Theorem 7 gives no pruning |
| the start moves; `km` absorbs the heuristic change | our "start" is fixed per trial; `km` is not the issue | the moving-start machinery is irrelevant here |

A second, subtler precondition fails: the proof's efficiency comes from *unchanged states staying
consistent*.  For the tour, a kick changes the tour, so **every** state (every "partial tour")
changes cost simultaneously.  The TSP analogue therefore cannot be "the same graph with a few changed
edges"; it must be a *different* object.  See §7.

## 7. TSP sub-problem match — the mapping an implementer would actually write

The useful mapping is not "nodes ↔ network vertices" but **two nested searches over the tour**:

1. **Outer (trial) layer = the "world"**.  Each *trial* = choose `FirstNode` + apply kick to the
   incumbent → a new "problem" `P_t = (tour after kick)`.  Consecutive problems differ by 4 edges.
2. **Inner (descent) layer = "the search to be repaired"**.  LKH's descent maintains
   (a) a doubly-linked tour list with a *segment list* (rotation/reversal bookkeeping:
   `Segment.h`, `Between`, `Join`) and (b) an active set of don't-look nodes (`Next`/`FirstActive`,
   `Activate.c`), and (c) a hash table of visited tours (`Hashing.c`, reset on each improvement:
   `FindTour.c:104-105`).  These are exactly the structures LPA* keeps for a graph: the tour list is
   `Pred/Succ`, the segment list is the *witness* for the path, the active set is `U`, the hash table
   is the memo of `g`-values.

So the honest D*-Lite-shaped design is:

```
node     := a tour vertex v (a "state" is the vertex plus its direction flag in the segment list)
g(v)     := current don't-look flag (g = the best 1-tree/candidate-based estimate that v cannot
            improve; rhs(v) := min over candidate edges (u,v) not on the tour of
            c(u,v) - c(v, Succ v)  -- the best 2-opt gain available through (v, Succ v))
c(u,v)   := for a *tour* edge, the edge length (static); for a *candidate* edge (u,v), the "cost of
            inserting it" = its length (static)
change   := a kick: 4-opt -> removes 4 old tour edges, adds 4 join edges.  In LKH's data model this
            is 4 segment list operations + revivals of the O(4) vertices touched.
admissible h := the *only* known admissible lower bound on "cost still to be added if this partial
            tour is kept": min(0- or 1-tree bound over the remaining free vertices) or simply
            Held–Karp-style 1-tree bound computed on the *frozen* prefix/suffix; it is expensive,
            and on tour space is usually 0 for a full tour (nothing "remains to be added")
```

The mapping that *does* work is the **underconsistent/overconsistent split at the segment level**:

- A 2-opt move reverses a path `b..c`.  With LKH's segment list this is `O(1)` pointer work.
- The nodes whose `g` (don't-look) becomes stale are exactly the nodes adjacent to the **4 changed
  edges** plus the nodes on the boundary of the two reversed segments.  That is a *bounded* set
  (`O(1)` per accepted move), which is the genuine analogue of `UpdateVertex` on `Pred(u) ∪ {u}`.
- The `Excludable`/`OldPred`/`OldSuc` fields in `LinKernighan.c` + `StoreTour.c` are already an
  LPA*-ish "old witness" for the current k-opt chain (restored by `RestoreTour`); they are *per
  chain*, not per trial.

**What invalidates which queue entry, concretely** (answering the brief):

| event | states whose key/witness is invalidated | D* Lite analogue |
|---|---|---|
| a 2-opt/3-opt move is accepted | the 4 endpoints of the changed edges + both segment-list boundaries (reversal) | `UpdateVertex(u)` for `u ∈ Pred(x)∪{x}`, overconsistent branch |
| a *kick* is applied to the incumbent | the 4 cut-edge endpoints + the 4 join-edge endpoints; every node whose don't-look was "true" keeps its flag (the kick did not examine its neighbourhood) — but any node whose *old tour edge* got cut must be reactivated | `c(u,v)` increase → underconsistent branch (invalidate) for the 4 cut edges; `c(u,v)` decrease → overconsistent for the 4 join edges |
| the incumbent improves | the whole hash table of visited tours (`HashInitialize`) | "significant edge cost change → replan from scratch" (`[LIT]` AD* `Main`) |
| the search returns to best tour (`BackboneTrials`) | the candidate sets (`SwapCandidateSets`) | a global cost change |

The key negative result from our probe (D6-B7-001, below): **under the only grounded models of
tour-state locality we could write, the *derivable* region stays ~n**, so "cost proportional to the
changed region" is `[MEASURED]` false for a kick plus a 30-move 2-opt descent — while the *node tests*
actually performed can still be ~6× fewer.  The two are different quantities and the D* Lite proof
supports the second, not the first.

## 8. Transfer: mechanism only

`mechanism`.  What survives: the consistent / overconsistent / underconsistent classification, the
`U ≡ inconsistent set` invariant, `UpdateVertex(u)` on `Pred(u) ∪ {u}`, the "only the witness is
invalidated" rule for cost **decreases**, and the `km` trick for a moving *reference* (here: a moving
incumbent).  What does not survive: fixed goal, additive path cost to that goal, and the
"unchanged states stay consistent" premise, because a kick is a global relabelling of every node's
successor pointer in the *state* space, even though only 4 edges change in the *tour* space.

## 9. Target instance families

All Euclidean and EXPLICIT instances; the mechanism is cost-model agnostic (only candidate and tour
edge lengths are read).  Largest expected value at large `n`, where a cold descent is `O(n · cand)`:
`fnl4461`, `d18512`, `pla85900` (if memory allows; the probe's 2-opt stand-in used 10-nearest
candidates).  Grid (`g1k`) and symmetric (`d1291`) families are the stress case: at a plateau every
node is near-tied, so locality of the *value* is likely to be poor even if locality of the *edge
set* is good.

## 10. Integration with LKH or our stack

- **Where:** `SRC/LinKernighan.c` (the activation loop at lines ~70-87, the `Activate(t1)` after an
  improving move, and `StoreTour.c`), plus a new `SRC/IncrementalActive.c` that keeps a
  `dirty` array and a heap of nodes whose `rhs` is stale.  Interface: `Activate/Deactivate` become
  `MarkDirty(v)`; `FirstActive/LastActive` list is replaced by a min-heap keyed by
  `rhs(v) - g(v)` (a "gain" priority).
- **Persistence point:** `FindTour.c` trial loop (the `for (Trial=1; ...)` block).  State to persist
  across trials is exactly: the `Next` (active) flags, `Cost` (min candidate cost per node), and the
  segment list of the *best* tour — `FindTour.c` already resets `t->OldPred = t->OldSuc = t->NextBestSuc
  = t->BestSuc = 0` at entry, and `LinKernighan.c` re-activates via the `InBestTour` mask; the change
  is to *not* clear `Next` (the don't-look flag) for nodes not touched by the kick.
- **Correction to the brief's premise** (`[MEASURED]` source reading, `research/notes/lead-round6.md`):
  LKH does **not** reactivate all nodes every trial.  The activation is guarded by
  `if (KickType == 0 || Kicks == 0 || Trial == 1 || !InBestTour(t1, t1->Pred) || !InBestTour(t1, t1->Suc))`
  with `#define InBestTour(a,b) ((a)->BestSuc == (b) || (b)->BestSuc == (a))` (`SRC/INCLUDE/LKH.h:29`).
  LKH therefore already has a **best-tour mask**: a node is skipped when *both* its current tour edges
  are incumbent edges — but only when `KickType != 0 && Kicks > 0 && Trial > 1`.  In our default
  symmetric-TSP configuration the kick is gated off (E4-LS-001 statement 2, `[MEASURED]`), so the
  mask reduces to "Trial > 1 and both edges in best tour".
  The untested lever is therefore: **persist the final don't-look state of trial t−1 into trial t**
  (the mask is computed from the *incumbent*, not from search history).  Our probe shows the mask is
  satisfied by 99.4–99.9 % of nodes for `pr1002`/`fnl4461` — it is not discriminating on these
  instances, which is itself a reason to expect it to be cheap but also weak.
- **Probe artefact:** `tsp/routes/r6_b7/probe_kick_locality.py`,
  `tsp/routes/r6_b7/data/probe_kick_locality.tsv` (regenerate:
  `OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 --kmax 30 --seg 300`).

## 11. Expected gain and its source

`[HYP]` The gain must come from **cheaper trials** (fewer node examinations per trial), not from
better tours.  Bracket: a persistent-state trial could touch 20–60 % of the nodes a cold LKH trial
touches, i.e. a predicted per-trial cost reduction of 0–40 %, falsified if the measured node-visit
ratio (persistent / cold) is ≥ 0.9 on 6 dev instances.  **Warning:** `[MEASURED]` R1 P3 at u5k B=60
showed that cutting per-trial cost by 2–3× (DELAUNAY IP=100: 818 trials vs default's 414) did **not**
change the final cost (5,077,851 vs 5,077,931) — so "cheaper trials" is only worth something in the
regime where trials are scarce (`B < T_break_even`), i.e. large `n` and short budgets.

## 12. Expected cost

Preprocessing: none (the data structures already exist).  Per-decision: one heap push per dirty node
(`O(log d)`), d = dirty count; memory: one `int32 dirty flag + heap index` per node (≈ 8 n bytes; at
n = 85 900 that is under 1 MB).  Recurring per trial.  The *risk* cost is that the persisted state is
stale in the wrong direction (a node marked "don't look" that *can* now improve), which pays a full
cold pass later; that is the failure mode E5-A7-002's zero-gain operator suffered in another form.

## 13. Minimal falsifiable experiment

| item | value |
|---|---|
| instrument | a patched LKH (`vendor/builds/`, patch not run this block) that counts **node examinations in `LinKernighan()` per trial** and persists `Next` across trials |
| instances | `fnl4461`, `pcb3038`, `pr2392`, `d1291`, `fl1400`, `c1k` (6 dev) |
| control | identical binary with persistence disabled (`R6_PERSIST=0`), same seeds 1–3, same `TIME_LIMIT` |
| budget | 10 s and 60 s per cell, trials and wall both recorded (wall-honest convention, R1 F5) |
| success threshold | pre-registered: **≥ 20 % fewer node examinations per trial at equal `Trials`**, and no loss > 100 ppm in cost-at-budget on ≥ 5 of 6 instances |
| cost estimate | ≈ 6 instances × 2 budgets × 3 seeds × 2 arms ≈ 72 LKH runs ≈ 45–60 CPU-min at 10–60 s each |
| artifact | `tsp/routes/r6_b7/` |

## 14. Prior TSP attempts

- **Searched** (this session, repository): `grep -ril "don't look\|dontlook\|persistent" research/`,
  `research/notes/lead-round4-candidates.md` — the only prior record is the Round-4 handoff's
  "persistent don't-look bits" *bet*, never implemented.  `[MEASURED]` the handoff's premise ("LKH
  reactivates all nodes") is corrected in `research/notes/lead-round6.md`.
- `research/notes/r1-anytime-scheduling.md` (P3) is the closest measured neighbour: cutting the
  *per-trial* cost via candidates did not buy quality at B=60 — but it also cut the *value* of each
  trial (weaker candidates), while persistence does not change the candidate set.
- No D*/LPA*/incremental-search application to the TSP tour space was found in the fetched sources.

## 15. Risks and kill criteria

1. **The persisted state is wrong more often than it is right** (a node skipped wrongly): kill if
   the cold-pass complement at trial end ≥ 50 % of nodes on 3 of 6 instances.
2. **The cost is dominated by recovery**: kill if (trials with recovery) / (total trials) > 0.3 and
   recovery passes are not cheaper than cold passes.
3. **The gain does not convert**: kill if the node-visit ratio improves but cost-at-budget moves by
   < 50 ppm on 6 instances at 3 seeds — that replicates R1 P3 and the lever dies regardless of the
   structural elegance of the persistence.

## 16. Probe result (this block, `[MEASURED]`)

**Tag: ORACLE-CEILING diagnostic (audit AUD-V-6-001, option (b)).** The descent starts from the published
optimal tour.  Per `research/algorithm_eval_protocol.md` A.3 that is a reference tour used as a
*solver input*.  The file is kept as an **upper bound** on what a real run sees.  **It is not a
kick-quality measurement.**  The neutral-start control (`--start nn`) is in
`data/probe_kick_locality_nn.tsv` and gives start-independent dirty fractions (1.00 n / 0.42 n) but
different kick/improvability numbers; read section (1) below only for the bookkeeping fact.

Command (14 s, one process, `OMP_NUM_THREADS=1`, ≤ 3 instances):
`OMP_NUM_THREADS=1 .venv/bin/python tsp/routes/r6_b7/probe_kick_locality.py --insts pr1002,fnl4461 --seeds 8 --kmax 30 --seg 300`

Stand-in instrument: a 10-NN 2-opt descent with segment-list-free bookkeeping that *mimics* the
grounded model (a 2-opt move among tour-contiguous chains).  Kick = LKH `KSwapKick` form.

| inst | n | kick Δ (median) | filtered gain | moves (median) | improving nodes before → after | grounded dirty region (median) | node tests: cold vs restricted |
|---|---|---|---|---|---|---|---|
| pr1002 | 1002 | +14 958 | **< 0 in 8/8** | 30 | 12.5 → 12.5 (equal in 8/8) | median **1.00 n** (range 0.94–1.00) | 2501 vs 1002 (2.5×) |
| fnl4461 | 4461 | +4 724 | **< 0 in 8/8** | 30 | 13 → 13 (equal in 8/8) | median **0.42 n** (range 0.33–0.54) | 11 124 vs 1867 (6.2×) |

Readings (each is a separate, falsifiable statement):

1. **`[MEASURED]` The derivable dirty region is not small.** After a kick plus a 30-move descent a
   chain-based dirty set that must take the prefix and suffix of every old-contiguous chain covers
   `0.94–1.00 n` on `pr1002` (median `1.00 n`, i.e. every chain was re-cut end to end) and
   `0.33–0.54 n` on `fnl4461` (median `0.42 n`).  A D* Lite claim of "cost ∝ changed region" would
   therefore reduce to "cost ∝ n" on these instances.  (The post-descent tour was *not* measured for
   chain interleaving beyond this set size, so the sentence stops here.)
2. **`[MEASURED]` But the *node tests* can be cut 2.5–6.2×** with the same restricted campaign: the
   node visit ratio (cold / restricted) has median 2.5 on `pr1002` and 6.2 on `fnl4461`.  Quality is
   **not identical**: after the restricted campaign the number of improvable nodes equals the cold
   campaign's in **8/8** `pr1002` runs but only **4/8** `fnl4461` runs (12/16 overall) — the
   restricted campaign is a genuine gamble, not a free lunch.  So the lever is *sampling* leverage
   with a measurable quality cost, not *incremental-repair* leverage.
3. **`[MEASURED]` The kick is never improving on these runs:** LKH-filtered gain < 0 in **16/16**
   runs (median −14 961 on `pr1002`, −4 728 on `fnl4461`).  With a 10-NN candidate set the best
   improving 2-opt move through a kicked-in edge is therefore never a gain — consistent with the
   E4-LS-001 observation that LKH's kick is gated off for symmetric TSP.  It does **not** say LKH's
   acceptance of kicks is wrong (LKH does not use `FilteredGain` to accept), and it says nothing
   about instances where `INITIAL_TOUR_ALGORITHM=WALK` is the only randomness (E4-LS-001 st. 2).
4. **`[MEASURED]` The `InBestTour` mask leaves 0.60 % (`pr1002`) / 0.13 % (`fnl4461`) of nodes
   activated** after a kick on the reference tour (median `pct_same_both` 0.9940 / 0.9987), i.e.
   LKH's existing best-tour mask masks out *almost everything* on these instances.  Its
   discriminating power is therefore low (it cannot tell "genuinely finished" from "untested"), which
   is exactly the state the persisted-don't-look proposal would supply.  The *masked-out* nodes
   (`0.13–0.60 %`) are the ones whose neighbourhood the kick touched.
5. **`[MEASURED]` The kick + 30-move 2-opt descent never beats the reference tour on the recorded
   runs.** Δ(after descent) = `c_after − ref` is positive in **16/16** runs: `pr1002` +9 549 … +24 973
   (median +14 958), `fnl4461` +1 886 … +9 183 (median +4 724).  LKH's trial accepts a kick only if
   `Cost < BetterCost` after the descent, so on this instrument the kick is never an accepted move —
   which agrees with LKH gating kicks off for symmetric TSP (E4-LS-001 st. 2) and with the
   filtered-gain result (item 3).  It does not show that the descent cannot *re-enter* the sheet of
   2-opt local optima lower down: this probe stops after 30 accepted moves and the reference tour is
   already 2-opt optimal, so the observation is bounded by the instrument, not by the principle.
6. The 8–13 ms per trial at n = 2.4k in the brief is `[MEASURED]` (Round-4 `lead-round4-candidates.md`
   Finding 4, pr2392) — cited, not re-measured here.

**Integrity note.** An earlier draft of the probe reused a node-id nearest-neighbour cache after the
tour had moved and fallback-reversed whole tours on `d1291` (kick Δ = +1 239 740 on a 50 801-tour);
it also costed kicks with a uniform double bridge whose re-links span the 2-D plane (Δ ≈ +5.2e6,
i.e. 20–25 % of tour length).  Both were fixed before the recorded run; the guards (`FATAL` if the
kick changes the permutation or the Δ disagrees) keep it honest.

## 17. Verdict for the transfer matrix

Transfer to TSP under the "cost ∝ changed region" spelling: **precondition fails** `[MEASURED]` on
the only suite available.  Transfer under the "re-use consistency, re-test only what can change"
spelling: **alive, cheap, and testable** with the C.1 experiment in H6-B7-001.  The D* Lite proof's
theorems 6 and 7 are about *expansion counts under a consistent heuristic*; there is no tour-space
heuristic in hand (K6-B7-005), so the theorems do not apply as stated.
