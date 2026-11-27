# LKH-3 internals & prior accelerated work — research notes

**Scope.** What LKH-3 actually does internally (candidate sets, k-opt, kicks/restarts, CVRP/VRPTW feasibility),
and what each prior "accelerated LKH" effort changes, claims, and fails to cover — as grounding for
*large-scale + cross-task + long-run* LKH-3 research.

**Reading convention.** `SRC/X.c:12` means `vendor/c4v4/lkh3/SRC/X.c` line 12 **in the tree as settled on
2026-11-27 ~17:56** (see §0 for that tree's provenance and caveats). Citations that could not be verified are
marked **UNVERIFIED**. Claims I infer rather than read are in §9 ("Facts vs. interpretation") and are marked *[interp]*.

---

## 0. Source lineage, provenance and the license — read this first

> **Correction (Phase 1, applied after this note was first written).** The
> snapshot this document describes had `vendor/lkh3-official/` and
> `vendor/c4v4/lkh3/` as *the same tree*.  That was a mid-setup state, not the
> intended artefact.  The final layout separates them:
>
> | Tree | What it is | State |
> |---|---|---|
> | `vendor/c4v4/lkh3/` | c4v4/LKH3 as published: official LKH-3 + `CAVA_*` features | builds only with `CAVA_PENALTY`/`CAVA_CACHE`; default build broken (`petalP`) |
> | `vendor/lkh3-official/` | derived from the above by removing every `CAVA_*` region (`scripts/build_reference_lkh3.py`) | builds clean, 0 `cava_` symbols, reproduces pr2392 = 378032 |
> | `/tmp/neurolkh/SRC` | NeuroLKH's copy | does not link standalone; not used |
>
> **All `file:line` citations below are to the fork tree
> `vendor/c4v4/lkh3/SRC/…`**, which is the artefact a reader can obtain; the
> derived tree differs from it only inside the removed `CAVA_*` regions.
> Provenance and the behavioural validation are in
> `docs/adr/0001-reference-lkh3-tree.md`.
>
> The `petalP` question raised below is resolved: the `#else` fallback term sits
> behind `if (Size < MTSPMinSize)` with `MTSPMinSize = 1`
> (`ReadParameters.c:523`) while `Size` starts at `-1` and is pre-incremented,
> so replacing `petalP` with the official accumulator `P` is behaviourally
> neutral for every parameter file this project generates.

**Version lineage / latest release.** Probed from this machine: `http://webhotel4.ruc.dk/~keld/research/LKH-3/` → timeout;
`http://www.akira.ruc.dk/~keld/research/LKH-3/` → HTTP 302 `→ http://akira.ruc.dk/~keld/research/LKH-3/`, which times out;
`https://akira.ruc.dk/...` times out. **The official host is unreachable from here**, so "3.0.6 = latest" and the existence
of later-version files (`AdjustEdge.c`, `RestrictedCandidate.c`) are **UNVERIFIED** — not testable offline. Treat the patch
level as open; the only version evidence on disk is the README strings above.

**License (quoted exactly).** `README.txt:3-4`: "The code is distributed for research use. The author reserves all rights to the code." `README.md:7`: "The code is distributed for academic and non-commercial use. *All rights reserved to the original author.*"
**Implication for this project:** any accelerated variant we build is a **derivative under research-use-only terms** — no redistribution, no commercial use, no relicensing (e.g. we cannot re-license our patches as MIT/Apache while they contain or link LKH code). Documentation/papers may describe changes; shipping binaries or a public fork requires the author's permission.

---

## 1. Architecture of one run

`main` (`SRC/LKHmain.c:9`): `ReadParameters()` (`:19`) → `ReadProblem()` (`:24`) → optional subproblem partitioning
(`:25-41`) → `AllocateStructures()` (`:42`) → format reductions (`:43-48`) → **`CreateCandidateSet()`** (`:49`) → early exit if
the ascent already proved optimality (`:56-67`) → **run loop** `for (Run=1; Run<=Runs; Run++)` (`:71-187`): `FindTour()`
(`:78`), optional GA recombination (`:79-122`), merge with best (`:123-124`), best bookkeeping (`:125-132`), `SRandom(++Seed)`
(`:186`). `FindTour()` (`SRC/FindTour.c:21`) is the **trial loop** (`:51`): per-trial time check (`:52-56`),
`ChooseInitialTour()` (`:63`), `LinKernighan()` (`:67`), merges (`:68-81`), accept-if-better (`:82-93`), stop-at-optimum
(`:94-102`), `AdjustCandidateSet()` (`:103`), backbone candidate swap (`:111-121`). Three nested levels —
**Runs ⊃ Trials ⊃ LK iterations** — where RUNS×MAX_TRIALS are restarts over the *same* candidate set.

**Parameter defaults (TSP/CVRP/VRPTW)** — set at `ReadParameters.c:485-557`, documented beside each keyword, some
post-adjusted in `ReadProblem.c:473-511`:

| Parameter | Default | Cite | Note |
|---|---|---|---|
| `CANDIDATE_SET_TYPE` | `ALPHA` | `:492`, choices `:635-655` | also `DELAUNAY, NEAREST-NEIGHBOR, POPMUSIC, QUADRANT` |
| `MAX_CANDIDATES` | 5 | `:515` (modifier `:821-835`) | `[ SYMMETRIC ]`; verified output = 5/node |
| `ASCENT_CANDIDATES` | 50 | `:485` | candidates used *during* ascent |
| `EXCESS` | 1/dim × salesmen | `ReadProblem.c:502-503` | doc says `1.0/DIMENSION` (`:90-93`) |
| `EXTRA_CANDIDATES` | 0 | `:499`, type `:501` | default extra type `QUADRANT` |
| `KICK_TYPE` / `KICKS` | 0 (=WALK) / 1 | `:512-513`, doc `:155-163` | ≥4 ⇒ random K-swap kick |
| `MAX_TRIALS` | −1 → `Dimension` | `:518`, `ReadProblem.c:504-505` | per run |
| `RUNS` | 0 → 10 | `:543`, `ReadProblem.c:484-485` | per invocation |
| `SEED` | 1 | `:546` | 0 ⇒ wall-clock (`ReadProblem.c:474-475`) |
| `TIME_LIMIT` | `DBL_MAX` | `:556`, checks `:1123-1128` | seconds |
| `TRACE_LEVEL` | 1 | `:557` | |
| `MOVE_TYPE` / `MAX_BREADTH` | 5 / `INT_MAX` | `:520` / `:514` | breadth caps in `Best3OptMove.c:65,94`, `Best5OptMove.c:70,98,152` |
| `GAIN23`/`GAIN_CRITERION`/`RESTRICTED_SEARCH` | YES/YES/1 | `:502-503, :541` | L&K criteria |
| `PRECISION` / `SUBGRADIENT` / `BACKBONE_TRIALS` | 100 / 1 / 0 | `:534, :549, :486` | fixed-point costs |
| `SALESMEN`/`VEHICLES` | 1 | `:544`, `ReadProblem.c:515-533` | CVRP: auto ⌈Σd/q⌉; 1 ⇒ downgraded to TSP |
| `MTSP_MIN_SIZE` | 1 | `:523` | used by the fork's short-route term (§0) |
| `POPMUSIC_*` | 10 / 50 / 5 / 1 / 0 | `:535-539` | sample / solutions / neighbours / trials / initial-tour |

---

## 2. Candidate sets

### 2.1 What is built, in what order

`CreateCandidateSet()` (`SRC/CreateCandidateSet.c:18`): (1) zero π and run **`Ascent()`** when no `PI_FILE` and type is
neither `QUADRANT` nor `NN` (`:69-77`); (2) set **`MaxAlpha = |EXCESS × LB|`** (`:136`), tightened by a known optimum
(`:137-143`); (3) `ALPHA` → `GenerateCandidates(MaxCandidates, MaxAlpha, symmetric)` (`:149`), else
`OrderCandidateSet(...)` (`:147`); (4) `EXTRA_CANDIDATES` + `AddTourCandidates()` (`:152-157`), `ResetCandidateSet()` (`:158`),
enforce ≥1 candidate per node (`:162-172`), `WriteCandidates()` (`:175`), `CandidateReport()` (`:185`).

### 2.2 α-nearness (the default)

`struct Candidate {To; Cost; Alpha}` (`INCLUDE/LKH.h:171-175`). `GenerateCandidates()` builds, for each node, the
`MaxCandidates` edges of smallest α (`SRC/GenerateCandidates.c:5-15`). Mechanism:
- For each `From`, walk up its 1-tree path setting `Beta` values (`:75-83`), then for each other node `To` compute
  `a = d(From,To) − Beta(To)` — the classical α-nearness (`:87-101`), `a = INT_MIN` for fixed/common edges (`:102-103`).
- Insertion is a sorted insert by (α, cost) with early exit (`:112-117`, `:130-147`), capped at `MaxCandidates`.
- `IsPossibleCandidate(From,To)` gates insertion (`:130`, impl. `SRC/IsPossibleCandidate.c:11-61`).
- File comment: "The algorithm for computing Alpha-values in time O(n²) and space O(n) follows … Helsgaun, An
  Effective Implementation of the Lin-Kernighan Traveling Salesman Heuristic, Report, RUC, 1998" (`GenerateCandidates.c:23-29`). *The O(n²) claim is LKH's own comment, not a measurement.*
- `OrderCandidateSet()` (used for Delaunay/POPMUSIC) additionally closes the candidate set transitively
  ("if (i,j) and (j,k) are candidates, add (i,k)") and re-sorts by α (`SRC/OrderCandidateSet.c:3-10`).

### 2.3 Ascent (π optimization) and why it matters for cost

`Ascent()` (`SRC/Ascent.c:22-202`) is subgradient optimization of the Held–Karp 1-tree bound: π update
`Pi += T*(7V+3LastV)/10` (`:105`), period/step halving (`:93-94`), `AscentCandidates` doubling when the bound rises
too fast (`:121-133`), `FreeCandidateSets()` + rebuild after the ascent (`:185-189`).
The transformed cost used everywhere in search is `C(i,j) = c(i,j) + π_i + π_j` and tour cost subtracts `2Σπ`
(`LKH.h` `Distance`/`C` prototypes `:395-440`; usage e.g. `LinKernighan.c:61`, `69-71`). Ascent is the *cross-cutting*
expensive pre-step: in the NeuroLKH paper's measurements it "needs 20s, 51s, 266s, 1028s, 4501s and 38970s"
(for 1000 instances at |V| = 100…5000, i.e. ≈0.02 s → ≈39 s per instance), "which grows superlinearly with |V|"
(NeuroLKH, arXiv:2110.07983, §5.1 "Further discussion").

### 2.4 Alternatives

| Type | Mechanism | Source |
|---|---|---|
| `DELAUNAY` | Delaunay triangulation edges added to candidate sets; `MAX_CANDIDATES=0` means "pure Delaunay" | `SRC/CreateDelaunayCandidateSet.c:5-40`; `ReadParameters.c:656-665` |
| `POPMUSIC` | build candidate set by iterated 3-opt over POPMUSIC sub-paths, then trim/order by α | `SRC/Create_POPMUSIC_CandidateSet.c:5-46` (refs: Taillard & Helsgaun, EJOR 272(2):420-429 (2019); Helsgaun 2018 TR) |
| `QUADRANT` | k/L cheapest neighbours in each of L geometric quadrants (L=4 in 2-D, 8 in 3-D) via a k-d tree | `CreateQuadrantCandidateSet.c:26-37, 49-86` |
| `NEAREST_NEIGHBOR` | K cheapest neighbours, `O(K·N²)` | `CreateNNCandidateSet.c:3-12` |

### 2.5 Gating: only candidate edges are ever added by r-opt moves

**Facts.** Every r-opt move generator iterates `for (Nt2 = t2->CandidateSet; (t3 = Nt2->To); Nt2++)`
(`Best3OptMove.c:59`, `Best5OptMove.c:70`, analogous in `Best2/4/KOptMove.c`). The only non-candidate alternatives are
tour neighbours (`t4 = PRED(t3) : SUC(t3)`, `Best3OptMove.c:69`). Consequently:
- A solution edge not in some node's candidate list can only be re-introduced via a *tour* edge of the current tour,
  or via extra/tour candidates; `IsPossibleCandidate` refuses an edge if both endpoints already have two
  fixed/common candidates (`SRC/IsPossibleCandidate.c:23-26`).
- Candidate *order* is search priority: `ChooseInitialTour` prefers α=0 candidates that are in the best/next-best tour
  (`SRC/ChooseInitialTour.c:140-152`, Case C); the appendix of the NeuroLKH paper states the same
  ("edges with smaller α-measures will have higher priorities to be searched over").

### 2.6 Extra and tour candidates

- `AddExtraCandidates(K, type, sym)` (`SRC/AddExtraCandidates.c:15-48`) builds a K-neighbour set of another type and
  merges it into the existing set via `AddCandidate`.
- `AddTourCandidates()` (`SRC/AddTourCandidates.c:10-82`) always inserts: fixed edges (α=0), `MERGE_TOUR_FILE` edges,
  `INITIAL_TOUR_FILE`/`INPUT_TOUR_FILE`/`SUBPROBLEM_TOUR_FILE` edges (α=1). This is the supported hook for injecting
  externally proposed edges (e.g. a learned model) **without** touching the search code — or simply write a
  `CANDIDATE_FILE` (`ReadCandidates`), as NeuroLKH does.

---

## 3. Local search: k-opt, tour representation, activity queue

- **Driver.** `LinKernighan()` (`SRC/LinKernighan.c:14-193`): initialize segments, all nodes "active" (`:45-88`;
  with kicks, nodes whose best-tour edges are both on the best tour stay inactive, `:84-86`), compute tour cost/hash,
  then loop `t1 = RemoveFirstActive()` (`:107`), try `t2 ∈ {PRED,SUC}` (`:116-123`), chain `BestMove`/`BestSubsequentMove`
  until the chain fails (`:127-130`); accept when `PenaltyGain > 0 || Gain > 0` (`:131`), `StoreTour()` (`:140`),
  re-`Activate(t1)` (`:151`); after the queue drains, a non-sequential `Gain23()` pass (`:162-184`); a repeated-tour hash
  check terminates (`:148, :159`).
- **Move search.** `Best3OptMove` explores `(t3)` from `t2`'s candidates, `(t5)` from `t4`'s candidates, and `t4/t6` as
  tour neighbours, partitioned into "cases" (`Best3OptMove.c:26-32, 58-121`); positive-gain moves are made immediately,
  otherwise the best move is recorded and made (`:163-171`). Breadth per level is capped by `MaxBreadth` (`:65,94`).
- **Feasibility gate.** `Improvement()` (`SRC/Improvement.c:10-40`): without a penalty function it is pure gain
  (`:14-22`); with one it computes `NewPenalty = Penalty()` on the tentative tour and accepts iff
  `NewPenalty < CurrentPenalty || (== && Gain > 0)` (`:23-33`), else `RestoreTour()` (`:35-39`). So **for CVRP/VRPTW every
  tentative submove costs a policy-feasibility evaluation** — the hot path c4v4 optimizes (§6.1).
- **Activity queue ("don't-look bits" LKH style).** `Activate` inserts a node into a circular queue (`SRC/Activate.c`),
  `RemoveFirstActive` pops (`SRC/RemoveFirstActive.c`), `StoreTour` re-activates all four endpoints of every applied
  swap and recomputes each node's cheapest candidate (`SRC/StoreTour.c:28-43`). No boolean "inactive" field; queue
  membership is `Next != 0`.
- **Tour representation.** Two-level tree by default (`Segment.h:4-10`): `PRED/SUC` are `Reversed`-aware macros (`:46-53`),
  `BETWEEN→Between_SL`, `FLIP→Flip_SL`; one-level uses `Between`/`Flip`, three-level uses the `_SSL` variants (`:38-61`);
  `SegmentSize` is O(1) but *approximate* under a tree (`SRC/SegmentSize.c:5-11`); `Swap1..5` compose flips into r-opt (`Segment.h:69-78`).

---

## 4. Perturbation, restart, and instance augmentation

- **Kicks.** Default `KICK_TYPE=0, KICKS=1`: for `Trial > 1`, `ChooseInitialTour` starts from the **best tour** and applies
  `Kicks` random kicks (`SRC/ChooseInitialTour.c:37-44`). With `KICK_TYPE = K ≥ 4` each kick is a random K-swap
  (generalized double bridge, `SRC/KSwapKick.c:3-50`), skipping fixed/common edges.
- **Restarts.** `RUNS` independent calls to `FindTour` (`LKHmain.c:71-78`), each merging with the incumbent
  (`MergeTourWithBestTour`, `LKHmain.c:123-124`, impl. `SRC/MergeTourWithBestTour.c:11-34`), and `Seed` bumped per run
  (`LKHmain.c:186`). Within a run, `MAX_TRIALS` trials (`FindTour.c:51`).
- **Termination & output.** `TIME_LIMIT` is checked only at run start (`LKHmain.c:73-77`) and trial start (`FindTour.c:52-56`),
  so a long trial overshoots it; `STOP_AT_OPTIMUM` (default YES, `ReadParameters.c:548`) is the only cost target
  (`LKHmain.c:154-164`, `FindTour.c:94-102`) ⇒ the real budget is `RUNS × MAX_TRIALS`. Best tour: `BestCost/BestPenalty`
  (`LKHmain.c:125-132`) from per-trial `Better` (`FindTour.c:82-93`), restored at run end (`FindTour.c:138-148`).
- **CVRP/VRPTW augmentation (facts).** A VRP is encoded as a single TSP tour over customers + `Salesmen` depot copies:
  `DimensionSaved = Dim`, `Dim = customers`, `Dimension = Dim + Salesmen − 1` (`ReadProblem.c` CreateNodes/normalisation;
  depot copies get `DepotId` `ReadProblem.c:643-648`). `VEHICLES`/`SALESMEN` from the file (`ReadProblem.c:453-455`,
  `SRC/Read_SALESMEN` at `:2201-2204`); for CVRP a single salesman is auto-set to ⌈Σd/q⌉ (`ReadProblem.c:515-531`) and a
  **1-vehicle CVRP degenerates to a TSP** (`:532-533`). Routes are delimited by `DepotId`, and route steps use
  `SUCC/PREDD` (`Segment.h:63-64`) which respect reversed segments.
- **Penalty = the only constraint mechanism (CVRP).** Original body `SRC/Penalty_CVRP.c:262-316` (`Penalty_CVRP_Old`
  under `CAVA_PENALTY`, `Penalty_CVRP` otherwise): it scans **every route from a rotating `StartRoute`** (`:266-275`),
  summing demands until a depot copy (`:281-289`), adding `DemandSum − Capacity` (`:286-294`) and, if `DISTANCE` is set,
  `DistanceSum − DistanceLimit` plus service times (`:296-310`), with early exit once `P` exceeds `CurrentPenalty` or ties
  with non-positive gain (`:290-291`). The `StartRoute` reset gives amortized-cheap positives, but every rejection is an
  O(n)-in-tour scan. **Empty routes incur no CVRP penalty** (the original CVRP body has no `MTSP_MIN_SIZE` term — unlike
  `Penalty_MTSP_MINSUM`, `SRC/Penalty_MTSP.c:20-21`), so the *number* of routes is effectively free.
- **Penalty (CVRPTW).** Original body `SRC/Penalty_CVRPTW.c:292-347` (`Penalty_CVRPTW_Old` under `CAVA_PENALTY`): walks each
  route with `Forward`/`SUCC`/`PREDD` (`:299, :331-334`), accumulating demand vs. capacity (`:317-318`), `Earliest`/`Latest`
  time windows (`:319-322`), service times (`:329`), travel time with π (`:333`), depot `Latest` (`:338-344`), with the same
  early exit (`:323-328`). Line `:336-337` adds `MTSPMinSize − Size` for too-short routes using the undefined `petalP`
  (see §0): even where the fork does account for short/empty routes, the fallback is broken.
- **⚠ Short/empty-route accounting is fork-only and currently broken** (term absent in stock CVRP; the fallback's copy
  fails to compile, §0). *[interp]* Benchmark CVRP/CVRPTW with **vehicles > ⌈Σd/q⌉** only after this is resolved, or route-count
  preferences may differ from stock LKH-3. Also `static _Thread_local Node *StartRoute` in `Penalty_CVRPTW.c:238` and `:296` (a fork multi-threading
  experiment): LKH-3.0.6 is otherwise single-threaded and `_Thread_local` is C11 — harmless, but it marks the tree as
  *not* upstream 3.0.6.
- **Consequence.** Feasibility is *soft*: infeasible tours are searched; a tour counts only when `CurrentPenalty == 0`
  (`FindTour.c:91-101`, `LKHmain.c:136-139`).

---

## 5. Where the time goes (and what the papers claim)

| Component | Complexity stated by the source | Source |
|---|---|---|
| α computation (one pass) | O(n²) time, O(n) space | `GenerateCandidates.c:23-29` |
| Ascent (subgradient, repeated 1-trees) | no complexity statement; *measured* superlinear, dominating large n | NeuroLKH arXiv:2110.07983 §5.1 |
| Nearest-neighbour candidate set | O(K·N²) | `CreateNNCandidateSet.c:5-8` |
| CVRP/VRPTW penalty | **O(n) per call** ("although optimized with many early-exit conditions, displays a O(n) time complexity") | c4v4 `README.md:49` |
| r-opt move search | O(MaxCandidates²) per anchor per level (nested candidate loops) | *[interp]* from `Best3OptMove.c:59,87` |
| Cost lookups `C(u,v)` inside moves | O(1) via `SucCost`/`PredCost`, else O(k) candidate scan, else hash cache (`CacheSig`) — *the* innermost cost | `C.c:35-82` (`C_FUNCTION`); fork moves the cache check to an inlined prologue, `LKH.h:739-768` |

**Dominant-cost hypothesis (my reading of the evidence, not a quoted claim).** Two regimes: (a) *large-n, short budget* →
ascent + candidate construction dominate (6.8 s vs 1.0 s per run on pr2392 at 50 trials, measured; NeuroLKH's 39 s vs 51 s at |V|=5000);
(b) *long-run, many trials* → r-opt move evaluation plus the per-submove `Penalty()` call dominate, and that penalty is
O(n) in tour length (fork README). A "faster LKH" that only optimizes the ascent will not help long-run search, and
vice versa — the project should measure the split per regime before choosing a target.

---

## 6. Prior accelerated work (c4v4 first — it is what we actually have on disk)

### 6.1 c4v4/LKH3 (`vendor/c4v4/lkh3`, Zenodo `10.5281/zenodo.6644959`, release `v.1.0` 2022-06-15; local git HEAD `5bd6368` "Readme update", 2025-04-15)

**What changes** (`README.md:19-62`):
1. **Penalty (CVRP, CVRPTW).** Restrict penalty evaluation to the routes touched by the current r-opt move, using the
   saved moves in `SwapStack` and per-node route metadata (`PetalId`, `PFlag`, `PetalRank`, `prevPenalty…`; `LKH.h:286-292`),
   with an O(n) `update_Penalty_CVRP()` run only when an improvement is accepted; falls back to the original function in
   special cases (`Penalty_CVRP.c` fork body comments; `README.md:47-53`).
2. **Flip (asymmetric).** Under ATSP→TSP (Jonker–Volgenant) no real reversal happens, so `Flip` can be O(1) with an O(n)
   update on improvement — but this forces the one-level tree, which "affects the search trajectory, resulting in
   different solutions" (`README.md:54-58`; code `Flip.c:34-44`, `cava_FlipAsym`, `cava_FlipAsym_Update`).
3. **Cache.** Move the cost-cache check into an inlinable prologue (`README.md:60-62`; `LKH.h:739-768`).

**Variants** (`README.md:91-95`): **Orig** (original LKH-3), **Pen** (penalty + cache; claimed to maintain the same
search trajectory), **All** (Pen + Flip; different trajectory).

**Claims.** CVRP: Uchoa (100) + Belgium (10, up to 30 000 customers), 4 seeds, 1 run, 10 000/5 000 trials; CVRPTW: 60
Homberger instances (200–1000), 4 seeds, 10 000 trials; "only the time of the single RUN has been counted, ignoring the
setup time needed by the ascent procedure" (`README.md:70,73-89`). **No numeric speedup appears in the README** — only charts
in external Google Sheets (`:79,83,98`), unfetched ⇒ **reported speedup UNVERIFIED numerically**; the qualitative claim and
protocol are verified.

**Limitations.** (a) The claims exclude ascent — precisely the large-scale bottleneck; (b) it is VRP-only (no TSP speedup
path); (c) "All" deliberately diverges from LKH's trajectory, so quality/wall-clock comparisons are confounded;
(d) it does not touch the core r-opt search or candidate construction; (e) as shipped, both vendored trees are this fork
and **do not compile without `-DCAVA_PENALTY`**, and c4v4 compiled output is not otherwise covered.

### 6.2 NeuroLKH (Xin, Song, Cao, Zhang; NeurIPS 2021; arXiv:2110.07983; code `github.com/liangxinedu/NeuroLKH`)

**What it changes.** A Sparse Graph Network (SGN) predicts **edge scores β** (supervised, labels = edges of Concorde-optimal
tours) and **node penalties π** (unsupervised 1-tree-degree objective) (§4.1–4.2, loss `L = L_β + η_π L_π`). Outputs are
converted into (i) the transformed cost `c_ij = s_ij + π_i + π_j` and (ii) the candidate set = top-k scored edges (§4.3,
"Create Edge Candidate Set"). It then runs **stock LKH trials** on the learned `.cand` file
(`CANDIDATE_FILE = …`, `MAX_CANDIDATES = 20`, `tsplib_test.py:18-22` in `/tmp/neurolkh`), i.e. **it replaces ascent +
α-candidate construction, not the search**. Architecture: γ=20 directed edges/node in the sparse graph, D=128, L=30 SGC
layers, trained 16 epochs ≈ 4 days on one RTX 2080Ti on 101–500-node uniform TSP (≈780 000 instances).
Inside LKH it adds `SRC/FeatureGenerate.c` (verified present in `/tmp/neurolkh/SRC`) which builds a 20-NN candidate set to
emit edge features, plus `FeatFile`/`GeneratingFeature` globals in `INCLUDE/LKH.h` (`:361,370,387,606` of that copy).
The redone `AdjustCandidateSet` is **UNVERIFIED** — I did not read a NeuroLKH-specific version of it.

**Reported results (verified from Tables 1–3).** Gap reductions: 100/200/500 nodes at 1000 trials, LKH gap 0.010/0.045/0.178 % → NeuroLKH 0.000/0.000/0.010 %; generalisation to 1000/2000/5000 (with a <1-min node-decoder
finetune) 1-trial gap ≈10.6→0.90, 11.3→0.76, 12.3→0.48 (‱). CVRP 500 customers 1000 trials: 1.515 % → 1.233 % gap.

**Limitations (authors' own).** π "does not have any knowledge about how to penalize the nodes for larger TSP instances"
without the <1-min decoder finetune (§5.1); for CVRP/PDP/CVRPTW "node penalties do not apply … NeuroLKH only learns the edge
candidate set", and "it is hard to directly generalize to other distributions of demands and time windows without training"
(§5.2, §6); labels need Concorde or 10 000-trial LKH; one model per problem family. The vendored copy (`/tmp/neurolkh`) does
not link standalone (patched headers) — evidence only of "starts from 3.0.6".

### 6.3 "Reinforced LKH" = VSR-LKH (Zheng, He, Zhou, Jin, Li; arXiv:2207.03876v2; earlier title "Reinforced Lin-Kernighan-Helsgaun Algorithms for the TSPs")

**Identity correction.** The hypothesis in the brief (Wu, Song, Cao, Zhang, "Learning Improvement Heuristics for Solving
Routing Problems") is the **wrong paper**: arXiv:1912.05784 is an RL *improvement-operator* learner with a self-attention
policy, using LKH3 only as a *baseline* (Table: "LKH3 3.83 0.00% 42s …"; no LKH internals changed). The primary source for
"Reinforced LKH" is **VSR-LKH** by Zheng et al. (code `https://github.com/JHL-HUST/VSR-LKH-V2`, cited at line 574 of the
arXiv text). It is a **TSP / TSPTW / CTSP** line, *not* CVRP.

**What it changes.** Keeps LKH's candidate sets but **replaces the fixed α-/POPMUSIC ordering with learned state-action
values Q(i,j)**, updated online after each k-opt move via Q-learning/Sarsa/Monte Carlo, switching learner when the incumbent
stagnates (`N_max`), then **re-sorting every node's candidate set by descending Q** each LK iteration (Algorithm 2, steps
14, 18); storage ≈ 5n Q-values.

**Claims.** 236 TSP benchmarks up to 85 900 cities; on 137 medium/hard instances VSR-LKH-α better (average) than LKH-α on
116, worse on 11; VSR-LKH-P better on 87, worse on 33; ablation shows even the *initial* Q-ordering alone (FixQ-LKH)
beats LKH. LKH-3 variants (VSR-LKH-3) beat LKH-3 on TSPTW and CTSP.

**Limitations.** (i) No reported wall-clock speedup over LKH — it's a quality/robustness method (it also spends RL update
time); (ii) No VRP; (iii) per-instance online learning (no transfer, no model); (iv) constant hyper-parameters
`I_max, T_max, N_max, λ1, γ1` per instance class.

### 6.4 Zheng et al., "Learning to Search Feasible and Invalid State-Spaces for TSP" (TELO)

**UNVERIFIED.** A CrossRef bibliographic query for the exact title returned no match; I could not locate a primary
source (no arXiv ID, no DOI) within the time budget. Not used further.

---

## 7. Gaps for "large-scale + cross-task + long-run"

1. **Ascent is the wall at scale** (NeuroLKH §5.1: ≈39 s/instance at 5 000 nodes vs ≈0.02 s at 100). NeuroLKH attacks it
   with a trained, per-size-finetuned model; nothing in-tree offers an *untrained* cheaper π/candidate bootstrap (POPMUSIC
   exists, `README.txt:71-102`, but VSR-LKH reports it is much worse on constrained problems, arXiv:2207.03876 §7.2.2(1)).
2. **Long-run cost is O(n)/submove for VRPs** (`Penalty_CVRP/TW`; c4v4 `README.md:49`) and gated by a candidate set whose
   *ordering* is static. Re-ordering helps quality (VSR-LKH); no one has shown it helps large-scale wall-clock.
3. **Cross-task**: one `Penalty` function pointer (`LKH.h:74, 391`) re-scanned per submove; only CVRP/CVRPTW got an
   incremental version. A generic incremental `Penalty` interface is missing.
4. **Coarse restart/budget semantics**: `RUNS × MAX_TRIALS`, kicks re-used from the best tour, no target-cost termination,
   `TIME_LIMIT` checked only per trial (`FindTour.c:52-56`).
5. **Protocol drift**: `.cand` fixes the trajectory (`CreateCandidateSet.c:174-175`), and papers differ on whether ascent
   time is counted (c4v4 excludes it, `README.md:70`; NeuroLKH counts LKH search + GPU inference, §5). Fix a protocol first.

---

## 8. Appendix: provenance snapshot

- **[SUPERSEDED — see the correction box at the top]** the two trees were byte-identical in the mid-setup snapshot; in the final layout `vendor/lkh3-official` is the derived tree and differs in the 10 files that carried `CAVA_*` code.
- **[SUPERSEDED]** Pre-built `vendor/lkh3-official/LKH` md5 `581ab2b35ff92655c7d8ce815fbe1288` (fork build); my `-O3 -flto -DCAVA_*` build md5
  `c73f5002dc60e1eae9375742d4d605c1`; `-O2` build `babc9d44563aaeebf379f7e847348abb`.
- Default (no-define) build of **both** trees fails: `Penalty_CVRPTW.c:337: 'petalP' undeclared`.
- Line counts (settled tree): `LKH.h` 800, `LKHmain.c` 239, `FindTour.c` 164, `CreateCandidateSet.c` 189,
  `GenerateCandidates.c` 158, `Ascent.c` 202, `LinKernighan.c` 193, `Best3OptMove.c` 202, `Improvement.c` 45,
  `Penalty_CVRP.c` 316, `Penalty_CVRPTW.c` 347, `ReadParameters.c` 1196, `ReadProblem.c` 2254, `KSwapKick.c` 81,
  `ChooseInitialTour.c` 203, `StoreTour.c` 45, `C.c` 230, `Flip.c` 239.
- **Caveat for the lead:** earlier in this session the same path held a *different* tree (LKH.h 609 lines,
  Penalty_CVRP/TW 45/46 lines) and was later reorganised. All line numbers above were taken from the settled tree;
  the two trees are now identical, so a citation to either path resolves to the same text.

## 9. Facts vs. my interpretation

**Facts (read or run):** every file:line and quoted paper text above, plus (superseded where noted): the two trees were byte-identical mid-setup; the default
build fails while the CAVA build works (50 trials on pr2392: LB 373488.5, ascent 3.44 s, preprocessing 3.50 s, run 1.08 s,
cost 378074); the `EXCESS` default mismatch (doc `ReadParameters.c:90-93` "1.0/DIMENSION" vs code
`ReadProblem.c:502-503` "1.0/DIMENSION×SALESMEN"); stock CVRP penalty has no empty-route term; 1-vehicle CVRP becomes
TSP; LKH host unreachable; c4v4 numbers exist only as external charts; Wu et al. 1912 is not VSR-LKH.

**My interpretation:** the "two regimes" cost model (§5); O(MaxCandidates²) per anchor; the claim that the vendored
"official" tree cannot honestly be called pristine; that `TIME_LIMIT` granularity is a reproducibility problem; and all
"gaps" in §7.

**UNVERIFIED:** latest official LKH patch release; whether `AdjustEdge.c`/`RestrictedCandidate.c` exist in later 3.0.x;
c4v4 numeric speedups; NeuroLKH's `AdjustCandidateSet` diff; TELO paper identity; exact compile flags of the vendored `LKH` binary.

## Sources

Local (all under `/home/wufy/projects/LKH3/`):
- `vendor/lkh3-official/README.md`, `README.txt`, `pr2392.par`, `pr2392.tsp`, `LKH`
- `vendor/lkh3-official/SRC/INCLUDE/LKH.h`, `INCLUDE/Segment.h`, `SRC/LKH.c`, `SRC/LKHmain.c`, `SRC/FindTour.c`,
  `SRC/ReadParameters.c`, `SRC/ReadProblem.c`, `SRC/CreateCandidateSet.c`, `SRC/Ascent.c`, `SRC/GenerateCandidates.c`,
  `SRC/OrderCandidateSet.c`, `SRC/CreateDelaunayCandidateSet.c`, `SRC/CreateNNCandidateSet.c`,
  `SRC/Create_POPMUSIC_CandidateSet.c`, `SRC/CreateQuadrantCandidateSet.c`, `SRC/AddExtraCandidates.c`,
  `SRC/AddTourCandidates.c`, `SRC/IsPossibleCandidate.c`, `SRC/CandidateReport.c`, `SRC/LinKernighan.c`,
  `SRC/Best3OptMove.c`, `SRC/Best5OptMove.c`, `SRC/Improvement.c`, `SRC/StoreTour.c`, `SRC/Activate.c`,
  `SRC/RemoveFirstActive.c`, `SRC/ChooseInitialTour.c`, `SRC/KSwapKick.c`, `SRC/SegmentSize.c`,
  `SRC/MergeTourWithBestTour.c`, `SRC/Penalty_CVRP.c`, `SRC/Penalty_CVRPTW.c`, `SRC/Penalty_MTSP.c`, `SRC/C.c`,
  `SRC/Flip.c`, `SRC/Makefile`
- `vendor/c4v4/lkh3/README.md`, `README.txt`, `SRC/Makefile` (byte-identical to the above; verified by `diff -r`)
- `/tmp/neurolkh/README.md`, `/tmp/neurolkh/SRC/FeatureGenerate.c`, `/tmp/neurolkh/SRC/INCLUDE/LKH.h`,
  `/tmp/neurolkh/CVRP_test.py`, `/tmp/neurolkh/tsplib_test.py`, `/tmp/neurolkh/SRC_swig/FeatureGenerate.c`
- Builds/smoke test: `/tmp/b_pen`, `/tmp/b_all`, `/tmp/b_o3`, `/tmp/probe/*`

Web:
- NeuroLKH paper: https://arxiv.org/abs/2110.07983 (v1, 15 Oct 2021), PDF https://arxiv.org/pdf/2110.07983 — §4–6, Tables 1–3
- NeuroLKH code README (vendored) / https://github.com/liangxinedu/NeuroLKH
- VSR-LKH ("Reinforced LKH"): https://arxiv.org/abs/2207.03876 (v2, 15 Jul 2022); code https://github.com/JHL-HUST/VSR-LKH-V2
- Wu, Song, Cao, Zhang, Lim, "Learning Improvement Heuristics for Solving Routing Problems": https://arxiv.org/abs/1912.05784 ;
  DOI 10.1109/TNNLS.2021.3068828 (IEEE TNNLS)
- c4v4/LKH3 Zenodo: https://doi.org/10.5281/zenodo.6644959 ; release https://github.com/c4v4/LKH3/releases/tag/v.1.0
- Cavaliere, Bendotti, Fischetti, MPC 14:749-779 (2022): https://doi.org/10.1007/s12532-022-00224-2
- Taillard & Helsgaun, EJOR 272(2):420-429 (2019): https://doi.org/10.1016/j.ejor.2018.06.039
- LKH-3 official host (tried, unreachable): http://webhotel4.ruc.dk/~keld/research/LKH-3/ ,
  http://www.akira.ruc.dk/~keld/research/LKH-3/ (302 → http://akira.ruc.dk/~keld/research/LKH-3/, timeouts)
