# K6-B8-014 — Hash-consing and dominance-pruned memoisation of partial exchanges

- **Domain:** compilers (hash-consing) / program optimisation (dominance pruning)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** textbook
- **Modules:** MEMORY, SUBSOLVE, COMPRESS
- **Scores:** gain=3 match=3 scope=4 overhead=1 difficulty=2 maturity=4 novelty=2 cheap=5 → priority=14
  (gain3+match3+maturity4+cheap5+novelty2 = 17; overhead 1 + difficulty 2 = 3; 17 − 3 = **14**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/egraphs-good/egg/main/README.md and https://api.github.com/repos/egraphs-good/egg (hash-consed e-graph DAG, Rust, MIT) — the nearest fetched analogue of hash-consing. **No source for dominance pruning in label-setting DP was retrieved** (e.g. Desrochers–Soumis), so §2's dominance rule stays [LIT-UNVERIFIED].

## 1. Origin problem and history
[LIT-UNVERIFIED] Hash-consing gives every distinct term exactly one object, so equality
testing is pointer equality; used in compilers (hash-consed DAGs), in SMT solvers
(e-graphs), and in any DP with structural states. Dominance pruning keeps only Pareto-
optimal labels per state. Both are "compute each thing once" mechanisms.

## 2. Core mechanism and data structure
- **Hash-cons of a partial exchange**: a state is `(sorted tuple of the port vertices
  used so far, set of edges already committed)`. Two different move sequences reaching
  the same state produce the same key; store `best cost` per key and drop worse ones.
  This is the standard DP over subsets of a port set, hash-consed to avoid rescanning.
- **Dominance**: for two partial exchanges `x, y` on the same port set, `x` dominates `y`
  if every completion of `y` is a completion of `x` with cost ≤ — for symmetric TSP
  partial matchings this is set inclusion of committed edges (weaker commitment
  dominates) plus cost order; keep only the Pareto front.
- **The TSP instance this solves**: for a fixed incumbent and a fixed order of up to
  `m ≤ 8` candidate edges, decide which subsets of them can appear in an improving tour —
  a 2^m DP with dominance, ~microseconds, versus 2^m separate 2-opt checks.

## 3. Why it wins
It removes **redundant re-evaluation** of exchanges that share a prefix — the same
argument that makes DP beat enumeration for `k`-opt (Held–Karp over port sets). The
gain is not asymptotic but constant: at `m = 6` subsets 64 → unique prefix states often
≈ 20.

## 4. Complexity
States `2^m` keys, hash O(m) each; memory `2^m` doubles. At `m = 16` → 65 536 states,
500 KB, ~1 ms in Python — the size at which this becomes a *real* subsolver.

## 5. Implementations
[LIT] **egg** (github.com/egraphs-good/egg), Rust, **MIT** (fetched registry record):
the fetched abstract states an e-graph "efficiently represents a congruence relation
over many expressions" and the fetched project page says it "compactly represents many
equivalent programs" — i.e. shared subterms with one representative per class, which is
hash-consing with congruence bookkeeping. (The word "hash-consed" itself was **not**
read in the fetched text; this is our reading of it at the mechanism level.) Usable as a *model* only: its public objects are terms and e-classes, not tour states.
`functools.lru_cache` on a canonical key (Python) is sufficient for a prototype. The
programme's `coarsen.py` solves the exact compressed tour, which is the same DP without
hash-consing.

## 6. Preconditions and known limitations
(P1) the port set must be fixed and small (the exchange must be a `k`-opt with fixed
ports) — true for 2/3-opt, not for Or-opt with free insertion position; (P2) dominance
must be *sound*: an unsound dominance relation silently loses improving tours (the
Round-5 failure mode again). Pairs to relax must be verified by enumeration at n ≤ 10.

## 7. TSP sub-problem match
`SUBSOLVE` + `MEMORY` + `COMPRESS`. Computes: the best tour using a subset of a small
candidate pool, exact.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (hash-consed key + sound dominance). It is essentially "exact k-opt for
fixed ports", i.e. the same family as `coarsen` and as the band automaton
(K6-B8-010); the honest novelty is the *dominance relation over partial matchings*.

## 9. Target instance families
All small-port exchanges; most useful where the candidate pool within a region is
small (clustered instances).

## 10. Integration with LKH or our stack
A Python/C subsolver called on the `k` candidate edges around a hotspot; no solver patch
needed for the diagnostic, a `MoveType` wrapper for a move.

## 11. Expected gain and its source
[HYP] Direction: cheaper `k`-opt at equal quality — fewer evaluations. Bracket 0.5–2 %
of total evaluations if used for Or-opt clusters; falsified if < 0.1 % on 2 of 3 dev
instances or if `coarsen` already covers the same cases (which it does for contiguous
candidate orders — check first: `E5-A8-003` says multilevel coarsening is exact
*containment* in the FIX objective).

## 12. Expected cost
2^m states per call; ~0.1–1 ms at m = 12; memory tiny. Amortised per call only.

## 13. Minimal falsifiable experiment
< 10 min, n = 8..10 exhaustive: compare hash-consed dominance DP against full
enumeration on 6 cells; must agree on 100 % of instances for the best tour in the pool.
Then a cost measurement: how many evaluations does the DP save vs. scanning all
subsets? Threshold: ≥ 30 % fewer state evaluations.

## 14. Prior TSP attempts
Memoisation as an HPC technique is B12's remit (per the brief); `coarsen.py`
(`locked_min_ports`, validated 1200/1200) already implements the exact compressed-tour
solver, and `E5-A8-003`/`X5-A6-001` say compressed solving is exact containment in the FIX
objective. So the *mechanism* is known; what is new is only the dominance relation over
free ports. Searched `research/` for "dominance": nothing on tours.

## 15. Risks and kill criteria
1. Overlap with `coarsen` makes it redundant. Kill after the containment check.
2. Unsound dominance → loses improvements. Kill on first n ≤ 10 counterexample.
3. Bounded by B12's scope (memoisation) → hand off, do not run in block 2.
