# K6-B8-010 — Band automaton: shortest paths through the cost band above the incumbent

- **Domain:** program optimisation / compilers (bounded-cost search automata; also a
  dynamic-programming construction)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled (construction original to this route)
- **Maturity:** textbook (shortest path with a resource counter), absent as a TSP operator
- **Modules:** SUBSOLVE, BUDGET
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=3 maturity=3 novelty=4 cheap=3 → priority=12
  (gain3+match4+maturity3+cheap3+novelty4 = 17; overhead 2 + difficulty 3 = 5; 17 − 5 = **12**)
- **Sources (fetched 2026-12-04):** **searched** "constant cost band search", "decision diagram sweep", "bounded-cost automaton", "resource-constrained shortest path library" as direct project pages; **no authoritative source retrieved**.
  The nearest fetched items are the e-graph/equality-saturation sources in K6-B8-004 (https://arxiv.org/abs/2004.03082, https://raw.githubusercontent.com/egraphs-good/egg/main/CITATION.bib), which support only the general "reconciliation/rewriting search over expressions" framing, **not** the band construction below.

## 1. Origin problem and history
[LIT-UNVERIFIED] Bounded-cost search (branch-and-bound with a fixed cost band) and
resource-constrained shortest path are standard in compilers (e.g. instruction
selection with a latency budget, scheduling with a makespan bound) and in CP
cost-based filtering. The idea: instead of asking "is there a solution", ask "is there
a solution **of cost in [θ+1, θ+B]**", which turns the problem into a shortest path
with a counter.

## 2. Core mechanism and data structure
Fix the incumbent `T*`, `θ = c(T*)`, and a band half-width `B` (e.g. `B = 1–2 %` of θ).
Consider the class of tours that are `k`-opt exchanges of `T*` for small `k` (k ≤ 4) with
a **fixed port set of size `2k`**. Removing `2k` edges from `T*` leaves `2k` path
segments (some of length 0). A reconnection is a perfect matching on the `4k` endpoints
with the parity constraint "tour, not a set of cycles". State: `(subset of segments closed
so far, last endpoint, accumulated excess over θ)`. Transitions: add one reconnection
edge with cost excess `D[u][v] − D[u][u_old]`. Prune states with excess > `B`. Answer:
is there a tour with excess in `[1, B]`?

The point is not to find the best move (2-opt/3-opt scanning does that) but to answer
**"does this incumbent have any tour within `B` at all"** — i.e. whether the search is
sitting on a plateau or on an isolated point. With `B = 1` (integers) this is an exact
"is `T*` isolated at one unit above" test.

## 3. Why it wins
It replaces a *statistical* statement about the plateau (`E4-RE-002`: pairwise
differences 298–478 edges at 1 838–2 534 ppm) with an **exact local certificate**: "there
exists a tour with cost `≤ θ + 1`" or "there does not exist any tour with cost in
`[θ+1, θ+B]` within `k ≤ 4`". The second is a genuine *proof of local plateauness* at
that radius (a real nogood on `Ω_{θ+B+1}`, soundness by exhaustive enumeration over
matchings). The first is a concrete move target for a `k`-opt operator.

## 4. Complexity
States: `O(2^{2k} · 4k · B)`; for `k = 3`: 64 × 12 × B, tiny. Memory `O(2^{2k}·B)` ints.
Per port set: microseconds. Enumeration over port sets: `O(n^{2k})` — use the
candidate-set port restriction (`O(k^4)` ports per node) → `O((nk)^{2k})` port sets, which
for k = 3 and k = 5 is `O(n³ · 125)` — feasible only with heavy pruning on gain
bounds (standard 3-opt pruning).

## 5. Implementations
[LIT] **No upstream implementation was retrieved.** Searched "constant cost band
search", "bounded-cost automaton", "resource-constrained shortest path" and the
open-source repositories suggested by those terms; found none with a fetched licence, so
none is named. Nothing is vendored. The state machine is ~50 lines. Reusable: `mathtools.local` move/gain
primitives; `coarsen.locked_min_ports` (exact, but for compressed tours).

## 6. Preconditions and known limitations
(P1) band `B` must be in integer units — true for all TSPLIB `EUC_2D` instances after
rounding; (P2) `k ≤ 3` for cost; (P3) the construction certifies "no tour of cost in the
band among `k`-opt exchanges at this port set", **not** "no tour globally" — the
weaker statement is still sound for its own claim, and must be phrased that way.

## 7. TSP sub-problem match
`SUBSOLVE` (a tiny exact solver) + `BUDGET` (choosing the band). Computes a
plateau/isolated-point verdict and an improving tour when in the band.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`: the automaton over reconnection matchings is implementable; the exhaustive
port enumeration is the whole difficulty and is what 3-opt/k-opt already do.

## 9. Target instance families
All; the interesting application is to instances with a *wide* plateau (clustered;
`E4-RE-002` fl1400) where an exact "there is a tour 1 unit away" answer says whether
the plateau is worth walking.

## 10. Integration with LKH or our stack
A standalone analyser on a tour file — no solver patch needed for the *certificate*.
For a move operator, a `k`-opt variant with a band-limited DP instead of a scan.

## 11. Expected gain and its source
[HYP] Direction: as a *diagnostic*, the verdict is new information; as an operator, the
band-limited DP finds only tours that a `k`-opt scan can find, so gain ≈ 0. Bracket: 0 %
as an operator; as a diagnostic it decides whether H6-B8 plateau hypotheses are
testable. Falsified as an operator if a band-limited DP finds a tour the plain 3-opt
scan does not at equal budget.

## 12. Expected cost
Per port set ~1 µs; `n³` port sets at k = 3 → 1 s at n = 1 000, 125 s at n = 5 000.
Restrict to ports near the top of the candidate list (`k_c = 5`) → ~1–10 ms per
incumbent at n = 1 000.

## 13. Minimal falsifiable experiment
≤10 min, n = 10 exhaustive check (all 181 440 tours) on one clustered and one symmetric
instance: does the band automaton at `k = 3`, over **all** port sets, find every tour in
the band `[OPT+1, OPT+B]`? Must be 100 % (it is exhaustive over matchings at each port
set, so the check is "port-set completeness", which is falsifiable). Threshold: any
miss → the automaton's matching enumeration is wrong.

## 14. Prior TSP attempts
Exact window/segment re-opt 0 ppm (`r2-block-lns.md`); 3-opt neighbourhood completeness
alarm H (`X5-A5-002`: `mathtools.three_opt` misses 10–18 % of distance-3). The latter is a
warning that *any* implementation of the automaton must be checked for completeness, and
that the band automaton's DP is a natural way to get it right (enumerate matchings, not
"patterns").

## 15. Risks and kill criteria
1. Port enumeration balloons → kill at n = 1 000 if per-incumbent cost > 50 ms.
2. The verdict is always "isolated" (band empty) because `B` was set too small in a
   metric instance with integer costs; the useful regime is `B ≥ 2`. This is the
   measured "single cost level" of `E5-A7-003` in geometry.
3. It duplicates 3-opt gain scanning → kill as an operator if the found tour is always
   found by the scan first.
