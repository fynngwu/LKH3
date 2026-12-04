# K6-B8-003 — LBD / VSIDS activity with an exact TSP meaning: per-template violation counting with multiplicative decay

- **Domain:** constraint solving / SAT (CDCL statistics)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (in SAT); research-frontier as a dynamic TSP score
- **Modules:** MEMORY, LOCAL
- **Scores:** gain=4 match=4 scope=4 overhead=2 difficulty=3 maturity=3 novelty=4 cheap=4 → priority=14
  (gain4+match4+maturity3+cheap4+novelty4 = 19; overhead 2 + difficulty 3 = 5; 19 − 5 = **14**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/arminbiere/cadical/master/README.md (CDCL solver context; the README does not itself describe LBD or the activity/decay rule);
  https://api.github.com/repos/arminbiere/cadical and https://api.github.com/repos/niklasso/minisat (licence/registry facts used in §5).
  **No dedicated source for VSIDS or LBD was retrieved** (Glucose project page HTTP 404) — §1 stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] LBD ("literal block distance", Glucose) is the number of distinct
*decision levels* among a learned clause's literals. A clause with LBD 2 is protected
forever because it is "glue" between two decision levels; clauses with high LBD are
deleted. **VSIDS** (Chaff) keeps a per-variable activity, increases it when the variable
takes part in a conflict, and halves all activities periodically (a multiplicative
decay `γ < 1` so `act ← γ·act` can be done lazily on one global increment), so "recently
useful" is represented by a single exponential forgetting factor. **EVSIDS** adds a
counter to avoid floating underflow. The mechanism-level point: *a conflict-rate
statistic with decay* beats a static ordering, and the two mechanisms joined in CDCL
loops are not independent — LBD protects exactly the clauses that made it into a
conflict multiple times.

## 2. Core mechanism and data structure
TSP analogue, built on the conflict definition of K6-B8-002. For a fixed incumbent
`T*` and a template set `A` of size `n − 2` (`A = E(T*) \ {a, b}`):

- **Violation count `cnt(A)`**: number of *distinct* tours `S` with `c(S) < c(T*)` that
  contain `A`, as reported by the trial log / probe. In CDCL this is exactly the LBD
  notion turned around: "level 0" in the TSP is the incumbent (depth 1 decision stack)
  and each violating tour is one witness; **`cnt(A) = 0` is a sound S4 clause**
  (K6-B8-002), `cnt(A) ≥ 1` is an unsound soft fact.
- **Activity per pair `(a, b)`**: `act[a][b] += 1` when the template check for `(a,b)`
  finds a witness (soft), and `act[a][b] += 5` when a move *improves* using `(a,b)`
  (the "it worked" event — the TSP analogue of participating in a conflict is
  participating in a **recently useful** event). Decay: every `Δ` trials multiply all
  activities by `γ = 0.95` **lazily** via a global factor `G ← γ·G`. Never rescale per
  element; comparison is `act/G`.
- **Ordering:** bucket or binary-heap over `act/G`; the top `m` pairs (m = 8–32) form
  the candidate *pair set* tried first in each 2-opt neighbourhood.

Why this is not `E4-RK-001`: Round 4 re-ranked a **static** feature (rank, length,
α-value) computed *before* the search. `act` is a function of the search's own recent
events and starts uniform, so it must earn its ordering. It is the one CDCL mechanism
this programme has never touched (charter's B8 row: "Dynamic activity scores over
edges/moves — OPEN").

## 3. Why it wins
In CDCL, activity is a cheap unbiassed estimator of "this variable is on the critical
path of recent conflicts". In TSP the "conflict" is not over variables but over
*region pairs*: a pair `(a, b)` of tour edges that has recently been on the critical
path (i.e. was adjacent to an improving or near-improving move) is `O(1)` to promote.
The rare scarcity is that at mature incumbents there are almost no improving moves at
all (`E5-A7-003`, and the probe: 0 improving tours from OPT at n = 8,9), so the
statistic has nearly no signal; it can only discriminate between *near-misses* (gain 0
or 1) if those are counted. The honest version counts `|gain| ≤ ε` moves too, and
distinguishes this by `γ`: a large `γ` (slow forgetting) turns the statistic into a
long-run frequency; a small `γ` into a "hot now" score. Both are testable with the same
code.

## 4. Complexity
O(1) update per considered move; O(log m) heap if sorted; `O(n²)` counters is too
much at n ≥ 5 000 (25 M int16 = 50 MB) — use hashing over *hot* pairs only (the
touched pairs in the last `W` trials), which is O(#moves) memory. Lazy decay makes the
per-event cost independent of `n`.

## 5. Implementations
[LIT] **CaDiCaL** (github.com/arminbiere/cadical): C++, **MIT** (fetched registry record);
fetched README confirms it is a CDCL solver and gives the build (`./configure && make`)
and the library header `src/cadical.hpp`, so its source is a usable reference to copy the
*data structure* of an activity counter from — but the README does **not** describe LBD or
the decay rule, so the specifics must be read from `src/` before relying on them.
[LIT] **CryptoMiniSat** (github.com/msoos/cryptominisat): **MIT** per fetched README;
C++ and Python interfaces, options settable via `set_option(...)` (README shows
`maxmatrixrows`, `polar`), which is where a decay rate would be exposed if borrowed.
[LIT-UNVERIFIED] MiniSat/Glucose activity and the Glucose LBD threshold rule: searched
"Glucose LBD", "VSIDS decay", "EVSIDS" as direct project URLs; the Glucose project page
returned HTTP 404 this session, so the LBD definition and the "keep LBD ≤ 2" policy stay
[LIT-UNVERIFIED] with no numbers.
[LIT] No TSP implementation exists: `tsp/` keeps no per-pair statistics (the LKH move
generator is stateless across moves). A thin C module in `SRC/` is the natural home.

## 6. Preconditions and known limitations
Needs (P1) a stream of events at a rate comparable to evaluation; (P2) events that
correlate between trials (a pair hot in trial `t` is hot in trial `t+1`) — this is
exactly what fails in LKH because each trial perturbs the tour and the candidate
ordering is static: the pair `(a, b)` is index-based, not vertex-based, so it *does*
carry over. (P3) a stable tour, which holds inside one trial and partially across.

## 7. TSP sub-problem match
`MEMORY` feeding `LOCAL`. Computes the order in which 2-opt/Or-opt port pairs are
evaluated within a neighbourhood. With LKH's `DONT_LOOK_BIT`-driven queue this is a
modification of the node *selection* rather than the neighbour list.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` — the decayed activity with lazy global rescaling. The *policy* around it
(protect LBD-2 clauses) requires LBD-2 clauses to exist; at a mature incumbent they do
not.

## 9. Target instance families
All; most promising on clustered instances where the same region pairs recur across
trials (`E4-RE-002` plateau), least promising on uniform instances where trials are
independent.

## 10. Integration with LKH or our stack
Hook in `SRC/2-opt.c` before `Best2OptMove` and in `SRC/Or-opt.c`; the pair key is the
two positions in the tour array, valid until the next accepted move; the activity must
therefore be keyed by **vertex pair** (`(T[i], T[j])`), not position, to survive
moves.

## 11. Expected gain and its source
[HYP] Direction: fewer evaluations per improvement (cheaper trials). Bracket: 0.3–2 %
fewer evaluations than static ordering on 6 dev instances at 10 s; falsified if
< 0.1 % on 2 of 3 instances at equal seeds. Physical source: the first-evaluated
pairs are the frequent near-misses.

## 12. Expected cost
One hash update per evaluated pair, ~20–40 ns; memory O(hot pairs); no preprocessing.
Cheapest of all B8 mechanisms to implement: the only new state is a dictionary.

## 13. Minimal falsifiable experiment
≤1 CPU-hour. Instances pr1002, pcb3038, c1k; 3 seeds; control = same binary with
`γ = 1` and uniform initial activity (i.e. a no-op ordering). Pre-registered: the
mechanism is kept iff evaluations-per-improvement drops by ≥ 0.5 % and tour quality at
equal trial count is not worse by > 0.01 %. Command: instrumented LKH binary
(`vendor/builds/r4-src/LKH`) with a new `DYN_ACT` switch and a per-trial counter.

## 14. Prior TSP attempts
`E4-RK-001`, `E4-AUX-001`: static re-ranking at k ≥ 5 is at seed-noise level — a
*different* mechanism (this one is dynamic and applies to pair *order of evaluation*,
not admission). `F4-LS-002` repeat detection as restart trigger — adjacent but not
an activity score. Searched `research/features/` for activity/decay: found none.

## 15. Risks and kill criteria
1. The signal is too thin at maturity (measured landscape: one local-optimum cost level,
   E5-A7-003) — the statistic then tracks noise. Kill: after 20 % of budget the top-8
   hot pairs contain an improving move at rate indistinguishable from a random 8 pairs.
2. Vertex-keyed storage at n = 50 000 with hot set → cache misses dominate. Kill:
   per-evaluation cost rises > 20 %.
3. The gain is real but is exactly what LKH's `PositiveGain` + don't-look-bit already
   achieves; then the comparison is `E4-RK-001` in dynamic form. Kill: gain vanishes
   when the control also activates `DONT_LOOK_BIT` on recent misses.
