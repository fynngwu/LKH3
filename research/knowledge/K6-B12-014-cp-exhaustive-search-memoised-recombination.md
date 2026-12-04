# K6-B12-014 — Competitive-programming exhaustive search idiom: meet-in-the-middle and hash-memoised recombination applied to *tour fragments*

- **Domain:** competitive programming — meet-in-the-middle, memoised DFS, pruning by bound
- **Route:** B12
- **Owner:** b12-hpc
- **Date:** 2026-12-04
- **Status:** profiled (mechanism-level; **screened-out as proposed** — the assembly cost is exponential in the number of fragments)
- **Maturity:** textbook in CP; unproven for TSP
- **Modules:** MERGE, SUBSOLVE
- **Scores:** gain=1 match=4 scope=4 overhead=3 difficulty=2 maturity=3 novelty=2 cheap=3 → priority=1+4+3+2+3−3−2=**8**
- **Sources:** no fetched source supports any CP claim in this record; the meet-in-the-middle
  and memoised-DFS idioms are `[LIT-UNVERIFIED]` textbook techniques. The one fetched
  source adjacent to it, https://www.postgresql.org/docs/current/runtime-config-query.html,
  supports only the *effort dial* framing used in §11. **Not a fetched-source deep dive.**

## 1. Origin problem and history

`[LIT-UNVERIFIED]` Meet-in-the-middle halves an exponential search (`2^n → 2^{n/2}`) when
the objective splits into two independent halves joined by a compact interface.
Memoised DFS ("memo on (visited, last)") is the same DP; CP uses it when the reachable
state space is far smaller than `2^n` because of pruning. These idioms are the standard
path to exact TSP at n ≤ 24 in contests.

## 2. Core mechanism and data structure

For a tour split at ports `(a, […], b)` and `(a', […], b')`, the join cost is
`c(b,a')` plus the reversal choice. Meet-in-the-middle:
1. partition the set of fragments currently in the tour into two groups `L` and `R`;
2. enumerate all Hamiltonian paths through `L` between its boundary ports (2^{|L|}|L|²)
   and through `R` likewise;
3. combine on the two boundary edges between the groups: for each pair `(π_L, π_R)` the
   combined tour cost is `cost_L + cost_R + c(port, port') + c(port, port')` — an O(1)
   recombination after an O(k²)-table build per group, where `k` is the number of ports.

The memo (hash table of `(port pair) -> cheapest internal path`) is exactly the
contraction/kernel DP that `coarsen.py` already implements more carefully
(`locked_min_ports`, `merge_fixed_order`). So the CP idiom, applied honestly, is a
*weaker copy* of the programme's kernel DP — the interface table is the same object,
computed less systematically.

## 3. Why it wins in CP

It wins when the split is `n/2 + n/2`; for a tour split into many fragments the
combination is over a distribution of fragments to two groups, which is exponential in
the *number of fragments*, not in n/2. For `2f` fragments the number of ways to split is
`C(2f, f)` — at f = 10 that is 185k splits × the per-split DP. This is the mechanism
failing on TSP's actual structure (many fragments, not two halves).

## 4. Complexity

Per two groups: `2^{|L|}|L|²` ≈ 2^20·400 = 4×10⁸ at |L|=20 (seconds, memory 2^20·20×4 B =
84 MB — **memory-binding on this host**); the combination over all splits multiplies it.
Memory for the hash memo is the same order.

## 5. Implementations

`coarsen.py` (our kernel DP) supersedes it; no CP library worth vendoring.

## 6. Preconditions and known limitations

Requires a *single* interface with O(1) size; TSP tours have O(f) interfaces. Kill
condition visible in §3 arithmetic.

## 7. TSP sub-problem match

`MERGE` and `SUBSOLVE` — but as shown in §2/§3, the programme's `locked_min_ports`
is the correct form of this and already exists. **This record's value is the negative**:
it pre-empts a "let's do meet-in-the-middle on the tour" proposal.

## 8. Transfer: whole algorithm or mechanism only

analogy-only (the mechanism already exists in a better form in `coarsen.py`).

## 9. Target instance families

None beyond what `coarsen.py` covers.

## 10. Integration with LKH or our stack

`tsp/mathtools/coarsen.py` — no change proposed. `tsp/solvers/blocklns/` already
implements the per-window exact DP that CP would construct from scratch.

## 11. Expected gain and its source

`[HYP]` 0 ppm. Falsified if a meet-in-the-middle merge beats `locked_min_ports` on the
same blocks at equal memory — that is exactly the kind of claim the arithmetic in §3
rules out for f ≥ 6.

## 12. Expected cost

Implementation days; memory 84 MB per group at |L|=20 — **over budget** at 1–3 GB free if
run in parallel.

## 13. Minimal falsifiable experiment

Not worth running: `coarsen.py`'s `locked_min_ports` validated 1200/1200 adversarially
per `domains/PRIOR_COVERAGE.md`; a CP reimplementation would be tested against the
programme's own tool. If a successor insists: 3 blocks of ≤ 16 cities, compare
`locked_min_ports` vs meet-in-the-middle — expect exact agreement (the experiment tests
the implementer, not the technique).

## 14. Prior TSP attempts

The programme *is* the prior attempt (exact block DP, R2). `[LIT-UNVERIFIED]` Meet-in-the-
middle TSP is standard CP fare for n ≤ 30 with a sparse graph; no fetched source.

## 15. Risks and kill criteria

1. Exponential in fragments (§3) — kill for f ≥ 6.
2. Memory 84 MB/group — kill under the 1–3 GB budget in any parallel setting.
3. Duplicates `coarsen.py` — kill by construction unless a concrete deficiency is named.
