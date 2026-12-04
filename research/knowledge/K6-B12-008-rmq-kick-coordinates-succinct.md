# K6-B12-008 — Succinct RMQ + Hamiltonian-path-profile kicks: selecting a double bridge by 3 coordinates in O(1)

- **Domain:** succinct data structures (range minimum query), Astroinformatics (sky-tiling / multi-join indices)
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled — **unassigned field** (see §0)
- **Maturity:** research-frontier origin (Astroinformatics catalogue joins), research-frontier transfer
- **Modules:** PERTURB, BUDGET
- **Scores:** gain=3 match=5 scope=4 overhead=1 difficulty=3 maturity=2 novelty=5 cheap=4 → priority=3+5+2+5+4−1−3=**15**
- **Sources:**
  - **Attempted and rejected:** `https://arxiv.org/abs/1901.09092` — fetched, title
    "Near-resonance in a system of sub-Neptunes from TESS" (an astronomy detection
    paper, **not** the multi-join-index paper). The guessed id was wrong; no citation
    may be built on it. The multi-join-index work is therefore `[LIT-UNVERIFIED]`
    (attribution only: the astroinformatics "multi-join index" stack over galaxy-
    catalogue cross-matches; no author, venue, year or number is asserted here).
  - https://raw.githubusercontent.com/simongog/sdsl-lite/master/README.md — `[LIT]` SDSL: "a powerful and flexible C++11 library implementing succinct data structures … space close to the information-theoretic lower bound … while supporting operations of the original object efficiently". Supported: a mature implementation exists (§5).
  - No fetched source defines RMQ/±1-RMQ (Bender–Farach-Colton; Fischer–Heun) — `[LIT-UNVERIFIED]` standard references.

## 0. Unassigned field — why no route owns this

**Field: succinct/compressed indices over permutations used by astronomers to join
huge catalogues** ("multi-join index", Z-order permutation reduction, RMQ-based
neighbour finding). It belongs to no route: astronomy/catalogue processing appears in no
brief; RMQ as a *structure* is a data-structures topic (unowned); B1 owns
computational geometry (KD-trees, Delaunay) but not order-statistics structures over
permutations; B10 owns learned indexes-adjacent ML. The **TSP-relevant core** is:
a permutation of `n` keys, stored succinctly so that the *minimum of a range* — which
in a tour means "the cheapest reconnection among a contiguous block of tour positions"
— can be found in O(1) with O(n) bits. Nothing in the programme holds this.

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Cross-matching two galaxy catalogues is a multi-way join whose
implementation is a stack of range-minimum / range-structure queries over space-filling
(Z-order) sorted data; the published insight is that after sorting by a space-filling
order the join becomes range structure, and range structures on permutations can be
made *succinct* — a permutation needs `n log n` bits; the supporting index can be made
near-information-theoretic. `[LIT-UNVERIFIED]` The RMQ itself (Bender–Farach-Colton,
Fischer–Heun `±1`-RMQ) is the reason the index is small.

## 2. Core mechanism and data structure

Let `π` be a tour written as the sequence of *positions* `pos[v]`. Define an array
`A[i] = cost of the tour edge entering position i` (or any key). Then:

1. **RMQ over `A`** answers "which position in `[l, r]` has the most expensive incident
   edge" in O(1) after O(n) preprocessing and `2n + o(n)` bits — this is a *kick site
   selector* with uniform, parameter-free rules.
2. **The Hamiltonian-path profile trick**: a tour is a path `[0, l]` plus a path
   `[r, n−1]` plus a closing edge. After ONE double bridge, the tour splits into
   **three** juxtaposed path segments; each double-bridge kick is therefore fully
   described by **3 split coordinates** (2 bridge cuts + the reversal choice).
   This is the *same combinatorial object* as a range-join over a Z-order permutation
   (`[HYP]` structural analogy, not a fetched claim): a point in a 3-coordinate space
   where each coordinate is an RMQ-selected extreme. A kick *policy* therefore can be: choose the three coordinates as the argmin/argmax
   of three RMQ classes (longest edge, largest gap between consecutive positions whose
   endpoints are candidates, weakest tour edge by candidate rank).
3. Storage: `pos[]` as a permutation (n·⌈log n⌉ bits, 5 B/city at n=1e6 — compared with
   LKH's `Pred/Suc` int32 arrays), RMQ index at `2n + o(n)` bits, and a "gap" array.

Cost of one kick-site selection: O(1) – O(log n) queries; the kick application is O(1)
(three pointer reversals are the *path* view; in LKH's doubly-linked list, O(length)).

## 3. Why it wins

(a) The kick *site choice* stops being a random draw and becomes a *deterministic,
space-filling-consistent extreme* — the analogue of choosing a chunk boundary in a
Z-order range, which is exactly what makes joins fast there: work is proportional to
the *answer size*, not to the *data size*. For kicks the answer is the damage; choosing
damage by RMQ means each kick's damage is *known before applying it* (the cost of the
cut edge), avoiding the random double bridge whose expected damage is uncontrolled.
(b) Memory: `pos[]` in succinct form is the only order structure needed — **on this host
memory is the binding constraint**, and a succinct tour representation is 4–8× smaller
than `Pred/Suc` + fixed arrays for n ≥ 1e6 (out of current harness scope but the only
regime where memory matters).
(c) The three-coordinate parametrisation makes kick *families* enumerable and
**comparable** — the budget question of K6-B12-003 (which move family to spend on)
gets a coordinate space rather than an opaque operator list.

## 4. Complexity

- RMQ build O(n) time, `2n + o(n)` bits (`[LIT-UNVERIFIED]` for the bit count of the
  Fischer–Heun variant; the *existence* of near-linear-bit RMQ is standard).
- One RMQ O(1); kick selection with 3 RMQ classes O(1) each.
- Tour `pos[]` from `Pred/Suc`: O(n) pass; maintaining `pos[]` under a k-opt move costs
  O(reversed-segment length) unless replaced by a balanced binary tree / implicit
  treap (O(log n) per split), which *increases* memory. **Precondition risk** (§6).
- On this host, n ≤ 50k: all structures ≤ (50k × 20 B) = 1 MB. Memory is not binding at
  current n; this record's memory claim only matters if the programme moves to n ≥ 1e6.

## 5. Implementations

- **SDSL-lite** (simongog/sdsl-lite) — C++11, README fetched `[LIT]`, implements RMQ
  and rank/select structures; **licence not read** in this session (`[LIT-UNVERIFIED]`,
  commonly a permissive/free licence — must be checked before vendoring).
- Astroinformatics code: not found (the guessed id was wrong; see Sources).
- Would we vendor? Only if a Python/C alternative is worse; a 50-line RMQ (sparse table
  or Fischer–Heun) is cheaper than a dependency and fits the 1–3 GB memory budget trivially.

## 6. Preconditions and known limitations

1. **`pos[]` maintenance** is the killer: k-opt moves reverse contiguous tour segments,
   so `pos[]` updates are O(segment); LKH avoids `pos[]` entirely for that reason (it
   reads tour order from `Pred/Suc`). A succinct RMQ over `pos[]` assumes `pos` is
   *static* per kick — which is true if the RMQ is rebuilt once per trial (O(n) per
   trial against 8–13 ms: at n=2.4k that is ~0.05 ms, acceptable).
2. RMQ answers "extreme by a *static key*"; a useful kick selector needs a key that
   changes as the tour changes, so the index is per-trial, not incremental. That is a
   cost, not a correctness problem.
3. The three-coordinate parametrisation must be *compatible with LKH's double-bridge
   application* (`SRC/` kicks operate on the linked list; the path view is equivalent
   but needs a mapping).

## 7. TSP sub-problem match

`PERTURB` (where to kick), `BUDGET` (how many kicks / how much damage), and marginally
`MEMORY` if `pos[]` replaces `Pred/Suc` traversal. Not `LOCAL` (no local optimality is
established).

## 8. Transfer: whole algorithm or mechanism only

**mechanism** — the RMQ-based extreme selector and the 3-coordinate kick description.
The whole astronomical join machinery is not a TSP algorithm.

## 9. Target instance families

All families; most valuable where random double bridges are known to be poor (r2 showed
3.4 % damage recovery on u5k, and E5-A7-002 showed kick quality is the bottleneck).
Grid instances (kick site extremes are degenerate on grids — many ties).

## 10. Integration with LKH or our stack

`SRC/C.c`/`SRC/Best3OptMove.c` kicks are in `LKHmain.c`/`Kick` code; a wrapper can
*pre-select* kick cuts from a per-trial RMQ and pass them through a parameter file
(`KICK_TYPE`, but LKH's kick selection is internal). Cleanest: an external script that
generates kicked tours (apply kicks, write `INITIAL_TOUR_FILE`) and LKH's `KickType=0`.
This is exactly the r2 control pipeline (`blocklns` kicks + LKH tour), so the interface
already exists.

## 11. Expected gain and its source

`[HYP]` Selecting cuts by RMQ-extremes (longest incident edges, then largest gap)
increases the *recoverable fraction* of kick damage above the measured 1.75–3.41 %
(`r2-block-lns` control) — the gain comes from better **PERTURB targeting**, which is
the `MEMORY`/`PERTURB` channel of H6-B6-002 (bottleneck-radius rip-up kick). Predicted:
+0–300 ppm on kicked pipelines; falsified if recovery fraction ≤ control (3.4 %).

## 12. Expected cost

RMQ build O(n) once per trial (n=2.4k: <0.1 ms) or once per kick batch; memory ≤ 3n
words (2.4k → 30 KB). Negligible; the binding constraint (free RAM 1–3 GB) is not
touched.

## 13. Minimal falsifiable experiment

Take the r2 kick-control setup (u5k 60 s tour, 4 cuts, seed 7) and generate 20 kicks
per policy: (i) random double bridge (control), (ii) RMQ-extreme cuts (highest-edge
positions), (iii) mixed. Measure damage-recovery by `blocklns` m=14 (existing tool,
no LKH). Pre-register: policy (ii) recovery ≥ 1.5× control. Cost ≤ 5 CPU-min, memory
< 100 MB.

## 14. Prior TSP attempts

Searched knowledge base and notes for "RMQ", "range minimum", "succinct",
"catalogue", "astro": none. `[LIT-UNVERIFIED]` Astroinformatics group has published a
"TSP library"-adjacent set of *tour representations* ("concise tour") used for very
large instances — not fetched, not cited with numbers.

## 15. Risks and kill criteria

1. **Index staleness:** per-trial rebuild wipes the advantage if trials are already
   dominated by LKH's own scans — kill if RMQ build > 1 % of trial time.
2. **Ties:** grid instances make RMQ extremes non-unique — kill if the kick-variance
   reduction disappears on `g1k`.
3. **Overlap:** H6-B6-002 already proposes a bottleneck-radius kick; if that is
   accepted this record is the *selector implementation* of it, not a new hypothesis.
