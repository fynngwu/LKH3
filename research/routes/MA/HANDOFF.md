# HANDOFF — MA (Graph theory & combinatorics of TSP tours)

**Status:** continue
**Generation:** math-graph (session 2026-12-01 17:19–17:30) → successor
**Last updated:** 2026-12-01 17:30
**Context trigger:** session closed by user (stop-and-handoff, compute not yet started)

## Current mathematical problem

Characterize the **cycle-exchange neighbourhood** of a tour and its exactness as a local
search: N_cyc(T) = {tour T' : T△T' is a single alternating cycle}. We proved CE-local
optima are globally optimal for n <= 7 (counting: >=2 alternating cycles need >=8
vertices) and reduced the failure case at n=8 to a precise obstruction: a CE-local
non-optimal tour must have T△T* = two 4-cycles, each of disconnected type, with total
negative gain (DR-MA-001). The open problem is whether this obstruction is realizable —
i.e. whether the single-cycle-exchange neighbourhood is exact for all n or fails at n=8.

## Established definitions and results

- **D-MA-001** Alternating-cycle decomposition of T△T' + cycle gain g(C)
  (`research/definitions/D-MA-001-alternating-cycle-decomposition.md`) — proved prep.
- **D-MA-002** Cycle-exchange neighbourhood N_cyc(T); CE-local tour; connected- vs
  disconnected-type alternating cycle (`research/definitions/D-MA-002-cycle-exchange-neighborhood.md`).
- **L-MA-001** Gain identity sum_i g(C_i) = c(T')-c(T); |C∩T|=|C∩T'|=|C|/2 — fully proved
  (`research/lemmas/L-MA-001-alternating-cycle-gain-identity.md`).
- **L-MA-002** Exactness thresholds, fully proved, no metric assumption: 2-opt-local =>
  optimal for n<=5; 3-opt-local => optimal for n<=7; CE-local => optimal for n<=7
  (`research/lemmas/L-MA-002-small-n-exactness-thresholds.md`).
- **DR-MA-001** Obstruction: negative-gain cycles of T△T* (T CE-local) must be
  disconnected-type; at n=8 T△T* must be two 4-cycles. Partial theorem + exact gap
  (`research/derivations/DR-MA-001-obstruction-negative-cycles.md`).
- **O-MA-001** Open problem: minimal n where 2-opt / 3-opt / CE local search can fail
  (`research/open-problems/O-MA-001-minimal-counterexample-thresholds.md`).

## Unproven conjectures

- **C-MA-001** CE-local non-optimal tour exists for n=8. Prediction: explicit symmetric
  cost matrix (28 distances) + tour T + finite certificate that every connected
  single-cycle exchange has gain >= 0 while some tour is cheaper. Evidence: none yet
  (DR-MA-001 gives only the necessary structure). This is the decisive experiment.
- **C-MA-002** CE-local non-optimal tours exist for every n >= 8 (extension construction
  from the n=8 object). Evidence: none.

## Exact position of current proof/derivation

L-MA-002 proved through "n<=7 => D is a single alternating cycle". DR-MA-001 proved
through "negative cycles are disconnected, hence n>=8 and at n=8 D = two 4-cycles".
The precise missing step: show the system of strict linear inequalities
{ g(C) >= 0 for all connected-type alternating cycles C of T } is feasible together with
{ c(T*) - c(T) < 0 } for a concrete n=8 instance (or prove it infeasible). Difficulty:
the constraints are over the cycle lattice of T, not only the two 4-cycles; the union
exchange must give a tour; gains are signed sums over disjointly supported cycles, so no
termwise sign argument works (superposition obstruction).

## Known counterexamples and failed methods

None yet. Failed method: none attempted computationally. Rejected approach (mathematically):
trying to prove CE-local => optimal by a termwise gain argument fails because sum_i g < 0
does not imply some g_i < 0.

## Main mathematical obstacle

Realizability/joint feasibility of the n=8 obstruction: find 28 distances making all
connected single-cycle exchanges non-improving while a two-4-cycle superposition tour is
cheaper. New tool that would unblock it: exhaustive tour enumeration at n=8 + CE scan
(code not yet written), or an LP over distance variables with symbolic tour inequalities;
if infeasible, a cycle-lattice/parity argument to prove CE-local = optimal for all n.

## Next concrete mathematical questions

1. (decisive, cheap) Exhaustive n=8 hunt for C-MA-001: for random symmetric matrices,
   enumerate 20160 tours, filter 2-opt-local, then scan all connected single-cycle
   exchanges; check whether any CE-local tour is non-optimal. Smallest experiment:
   100 random iid-uniform symmetric matrices n=8.
2. If found: is the 2-opt-local threshold at n=6 and the 3-opt-local threshold at n=8
   (counting suggests 2-opt failure needs a single 6-cycle => n>=6; 3-opt failure needs
   n>=8)? Construct minimal examples.
3. If not found: prove CE-local => optimal for all n, or find a larger-n counterexample
   by LP-guided search (n=9,10); characterize exactness of N_cyc vs OPT(n).

## Must-read files and knowledge IDs

`research/routes/MA/REPORT.md`; D-MA-001, D-MA-002, L-MA-001, L-MA-002, DR-MA-001,
C-MA-001, C-MA-002, O-MA-001; `research/notes/ma-graph.md`. Do not re-read the whole KB.

## Running experiments and how to resume

None running; no partial state. Planned module (not written):
`tsp/routes/ma_graph/altcycle.py` — enumerate_tours(n) (canonical: start 0, orientation
fixed), vectorized 2-opt-locality mask, cyclic_matchings(n) (precomputed subsets of edge
indices with no two cyclically adjacent), perfect matchings avoiding T-edges, connectivity
test of the exchange by contracting T-edges of the alternating cycle, gain computation,
symmetric-difference decomposition. Experiments: `.venv/bin/python
tsp/routes/ma_graph/exp1_hunt.py`, pinned `taskset -c 7`. Expected: n=8 exhaustive over
20160 tours is seconds; CE scan is a few hundred candidate cycles per 2-opt-local tour.

## Resource / coordination notes

Python/numpy only, tiny n (<=10 exhaustive); <=2 processes pinned `taskset -c 7`; 1-2 GB
RAM. Write only under `tsp/routes/ma_graph/**`, `research/notes/ma-graph.md`,
`research/{definitions,conjectures,lemmas,theorems,derivations,open-problems,counterexamples}`
matching M-A IDs, `research/routes/MA/**`.

## Recommendation to successor

Continue the same object, start with the decisive n=8 exhaustive hunt (question 1); it is
cheap (minutes) and settles C-MA-001. Do not skip the finite certificate: CE-locality must
be shown by listing/checking all connected single-cycle exchanges, otherwise the status
stays conjecture.
