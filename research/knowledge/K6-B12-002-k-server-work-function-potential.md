# K6-B12-002 — k-server work-function potentials as a lower bound on remaining tour cost

- **Domain:** online algorithms — k-server problem / metrical task systems
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (theory) / textbook (the definitions)
- **Modules:** SUBSOLVE, BUDGET (a lower bound feeds both; see §7)
- **Scores:** gain=2 match=3 scope=3 overhead=4 difficulty=5 maturity=2 novelty=5 cheap=2 → priority=2+3+2+5+2−4−5=**5**
- **Sources:**
  - https://en.wikipedia.org/wiki/K-server_problem — Manasse–McGeoch–Sleator 1988 origin; k-server conjecture (ratio k); truth for k=2 and for tree metrics (Chrobak–Larmore 1991); paging = uniform metric, k-competitive (Sleator–Tarjan 1985); Fiat–Rabani–Ravid 1990 finite ratio; **Koutsoupias–Papadimitriou 1995: WFA is (2k−1)-competitive**; "The most common believed scenario is that the Work Function Algorithm is k-competitive"; **offline** k-server "has been shown to be solvable in polynomial time"; randomized conjecture refuted 2022. Supported: every historical claim in §1.
  - https://arxiv.org/abs/0902.1378 — "if the Work Function Algorithm is c-competitive, then it is also strictly (2c)-competitive … the Work Function Algorithm is strictly (4k−2)-competitive". Supported: the strengthened bound in §3.
  - https://arxiv.org/abs/1203.4920 — "the best known implementation of WFA requires time O(i^2) to process request r_i and this makes WFA impractical for long sequences of requests. The O(i^2) time is spent to compute the work function on the whole history of past requests"; a moving window **loses** competitiveness; a history-forgetting condition restores O(1) per request on finite/bounded metrics. Supported: §4 complexity and §6 precondition failure.
  - https://arxiv.org/abs/2205.08103 — new potential function; WFA is 3-competitive for 3 servers on a circle; "no such canonical potential function can resolve the deterministic 3-server conjecture … under the current analysis framework" (computer-aided verification). Supported: potential functions are *proof artefacts specific to the adversary argument*, not universal lower bounds.

## 0. Why this record exists

Question Q2 of the B12 brief: *"is there a potential usable as a LOWER BOUND on
remaining tour cost — i.e. an admissible heuristic for a partial tour?"* The
answer the fetched sources support is a **qualified no** with one survivable
mechanism (§8). The negative is the valuable part: it closes the "borrow a k-server
potential as an admissible heuristic" line before it costs a probe.

## 1. Origin problem and history

`[LIT]` (Wikipedia, all facts this paragraph) k servers move on a metric space in
response to requests; the online algorithm sees requests one at a time and must decide
which server to move, minimizing total movement. The yardstick is **competitive
analysis**: ALG(σ) ≤ c·OPT(σ) + b for all sequences σ. Paging (uniform metric) is
k-competitive; the conjecture is that some algorithm is k-competitive in every metric
space and for every k (true for k = 2, for tree metrics, for k+2-point metrics).
Grove's offline/paging extension gives polynomial solvability offline `[LIT]`.

## 2. Core mechanism and data structure

**Work function** `w_t(p)` — with `k` servers and request sequence σ₁…σ_t, it is the
minimum total movement over all ways of serving σ₁…σ_t that end with a server at `p`
(so `w_t` is a function on the whole metric space, `n` values, not a scalar). The
precise recurrence is not quoted here: the fetched abstract (arXiv 1203.4920) states only
that the work function is "computed on the whole history of past requests" at `O(i²)` per
request `[LIT]`; the arithmetic of the recurrence is `[LIT-UNVERIFIED]`.

**WFA rule**: serve `r` with the server `p` minimizing `w_{t-1}(p) + d(p, r)`
(`[LIT-UNVERIFIED]` for the exact tie-breaking form; Koutsoupias–Papadimitriou's
statement is fetched only via the secondary sources above).

**Why it is competitive** — the *potential-function* device: define `Φ(state) = w_t(state)`
and prove, per request, `Δ(cost) + Δ(Φ) ≤ c·Δ(OPT)` with a suitable offset/cotangent
rule. `[LIT]` (08103) confirms potentials are *constructed per adversary framework*
and that "no canonical potential … can resolve the conjecture under the current
analysis framework". This is the key structural fact for §8.

## 3. Why it wins (in its own field)

Two quantities are bounded by one potential: the online algorithm's *actual* cost and the
adversary's *optimal* cost are compared through `Φ` at every step. The bound is
**amortised**: it holds over a request sequence, not at any single state. `[LIT]` WFA is
(2k−1)-competitive (KP 1995) and strictly (4k−2) (arXiv 0902.1378).

## 4. Complexity

`[LIT]` (1203.4920): O(i²) per request `r_i` if the whole history is kept — quadratic
in the sequence, i.e. unusable for long sequences; the work function is a function on
the metric space (n points ⇒ n values), so memory is O(n) per *history depth*, and
history must be compressed. With the forgetting condition it is O(1) per request on
finite/bounded spaces. On this host the natural choice for a TSP analogue is
`k` for the server count = number of open tour endpoints (2 for a path, ≤4 in
k-opt), not n — the memory is then O(n) values of `w`, fine at n = 50k (0.4–0.8 MB).

## 5. Implementations

No production code found. The Wikipedia article lists no implementation; the arXiv
papers (0902.1378, 1203.4920, 2205.08103) are proofs plus (2205.08103) a
computer-aided-verification framework — no repository read. Would be implemented from
scratch; that is a *reason to downgrade*, not a reason to trust.

## 6. Preconditions and known limitations

1. **Requests must be a sequence** the algorithm does not control, versus TSP where the
   "requests" (cities) are a set and the order is the output. The k-server lower bound
   bounds the cost of *serving a fixed adversary sequence*; for TSP the adversary is
   the choice of which order to visit, which is exactly the decision variable. This is
   the failure in one sentence.
2. **Amortised, not pointwise.** §3: the competitive bound is a statement about sums
   over a sequence; an admissible heuristic for A*/branch-and-bound needs
   `h(s) ≤ OPT(s)` at *each* node. Work-function values `w_t` are *upper* bounds on the
   cost of completing (they are minima over strategies), not lower.
3. **Offline k-server is polynomial** `[LIT]` (Wikipedia) — so the offline problem is
   not the hard part of TSP; the k-server structure does not carry TSP hardness and
   therefore cannot supply a nontrivial TSP lower bound.

## 7. TSP sub-problem match

`SUBSOLVE` (a lower bound for branch-and-bound / pruning) and `BUDGET` (an estimate of
remaining cost to allocate trial budgets). Concretely, the only candidate that
survives §6 is: treat the **open path endpoints** of a partial tour as `k` = 2 servers
obliged to "serve" the set of unvisited points, and ask for the minimum total server
movement. That quantity *is* (a relaxation of) the path-completion cost — a
**metrical task system lower bound**, not a k-server competitiveness bound. It is a
well-defined `[HYP]` object; it is *not* what the WFA theory proves.

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** for the competitive-analysis machinery (the c-competitiveness and the
potential proofs do not apply to an offline decision problem).
**mechanism** for one component: the *relaxation* "two servers on a line must cover the
unvisited set", evaluated by the work function on the subset — an O(n) computation per
node. This is a real algorithm, but it is a **relaxation**, and a relaxation of the
completion cost is an upper bound unless it is solved as a minimum. The minimum is
`min over placement (a,b) of [cost to cover the rest starting at a,b]`, which is the
original problem. Therefore:

> `[HYP, negative]` No *pointwise* admissible heuristic for the remaining tour is
> obtainable from the work-function potential as defined in k-server. The reason is
> formal (amortised vs. pointwise; served-sequence vs. chosen-set).

What could survive is a **dual** trick: WFA's potential is built from the *offline*
optimum of past requests — i.e. it is a Lagrangian-like object; TSP's 1-tree π serves
the same role and LKH already maintains it.

## 9. Target instance families

If the relaxation were built, it would be a classification/budget feature for clustered
and mixed instances (where "unvisited set" geometry is lumpy) — but §7 says it cannot be
solved as a min in O(n). So: none practically.

## 10. Integration with LKH or our stack

`tsp/harness.py` lower-bound parser exists (`LowerBound` field, harness.py:525 per
B7 note). Anything replacing it must be a lower bound. LKH already has: 1-tree + π
(Held-Karp), and the "Dual" trace level. A k-server-derived relaxation would be a *third*
lower bound — competing with an active line (K6-B3-*) rather than reopening it.

## 11. Expected gain and its source

`[HYP, pessimistic]` Gain: 0 ppm unless the relaxation is both tractable and tight.
The kernel of truth: (i) k-server *offline* is polynomial `[LIT]` — a hint that some
server-style relaxations are easy, but they are easy *because* they are weak; (ii) any
admissible bound tightens the same budget that LKH's own 1-tree bound already
tightens, and the programme has already closed "dual-derived budget rules" as
non-productive (E5-A7-002 in `hypotheses/INDEX.md`). Bracket: 0–0 ppm, falsified by a
budget experiment in §13.

## 12. Expected cost

Per full tour evaluation O(n); per candidate node O(n) — too expensive for the inner
loop (LKH node tests cost µs). Memory O(nk) trivial. Implementation: 2–4 days to a
proof of non-usefulness.

## 13. Minimal falsifiable experiment

**No probe run.** The cheapest decisive test is *analytic* and already done in §6: a
heuristic derived from the (offline) work function has value `w_t(endpoint)` = min cost
of completing from a fixed endpoint — the exact remaining cost, which is the problem
itself; any relaxation makes it an upper bound. The experiment that would remain is a
toy: 3 dev instances, compute the k-server relaxation as a *heuristic* and check it is
a lower bound on the optimum *given a stated relaxation* — but the only such
relaxation with an O(n) solve is the spanning "servers cover all" one, whose value
exceeds the optimum (measured relationship would be needed). If a successor insists:
use `pr1002` (n=1002), 1 CPU-min, control = Held-Karp 1-tree bound, falsified if
relaxation > 1-tree on any instance.

## 14. Prior TSP attempts

Searched `research/knowledge` and `research/hypotheses` for "k-server", "work function",
"potential", "admissible", "lower bound": no k-server record exists; lower bounds are
covered by B3 (Held–Karp, duals). Externally: the connection "TSP as a metrical task
system" is *not* in the fetched sources; `[LIT-UNVERIFIED]` that it has been studied
in the online-algorithms community (e.g. metrical task systems with a known future are
just offline problems). Do not cite any specific paper for that.

## 15. Risks and kill criteria

1. **Formal risk (dominant):** someone confuses amortised competitiveness with pointwise
   admissibility and spends CPU — kill criteria: a record claiming an admissible
   heuristic from WFA must exhibit the pointwise proof, not the sum-over-sequence one.
2. **Triviality risk:** the relaxation is either the problem or weak; kill if its value
   exceeds the 1-tree bound on any instance.
3. **Prior-negative risk:** budget rules from lower bounds were unproductive
   (E5-A7-002); kill if the relaxation does not change a budget decision on ≥3 instances
   in a ≤5 CPU-min replay of existing traces.
