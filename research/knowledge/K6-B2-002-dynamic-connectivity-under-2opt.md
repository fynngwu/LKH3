# K6-B2-002 — Dynamic connectivity under 2-opt: the 2-edge-connected certificate, bridge maintenance and whether $\alpha$ time is the true cost of a move check

- **Domain:** graph algorithms (fully dynamic connectivity; here: the single-edge deletion structure of a tour)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production (Holm–de Lichtenberg–Thorup at the frontier; the bridge certificate is textbook)
- **Modules:** LOCAL, DECOMP
- **Scores:** gain=3 match=2 scope=4 overhead=2 difficulty=4 maturity=4 novelty=3 cheap=3 → priority = 3+2+4+4+3 −2 −4 = **+10**
- **Sources:**
  - https://arxiv.org/abs/1812.08958 — Saranurak–Wang, expander decomposition and *pruning*: "expander pruning … is the key tool for maintaining an expander decomposition on dynamic graphs". Supported the general claim that dynamic maintenance is done by certifying a sparse sub-structure and repairing only it.
  - https://arxiv.org/abs/1008.1975 — Madry, cut-based graph decompositions: tree-based approximations of cut structure extend to general graphs "losing only a poly-logarithmic factor". Supported the idea that a spanning-tree certificate represents cut-flow structure up to polylog, which is the licence for the bridge certificate below.
  - https://export.arxiv.org/api/query?search_query=ti:%22Dynamic%22+AND+ti:%22Matching%22+AND+cat:cs.DS — Van den Brand–Kumar–Zhang (arXiv 2605.09917) and Bernstein et al. (arXiv 2410.18936): update times that scale with a *small* structural quantity ($r^{1.405}$ per entry update; weight-range reduction to $\mathrm{poly}(1/\epsilon)$) rather than with $n$. Supported the framing "the cost of an update should scale with the size of the changed structure".
  - Local: `research/notes/ma-graph.md` (programme notes on 2-opt feasibility) — read only the sections named in the brief.

## 1. Origin problem and history

*Evidence in this section: [LIT] via 1812.08958/1008.1975 for the framing; [LIT-UNVERIFIED] for HdLT specifics.*
Fully dynamic connectivity asks: maintain, under edge insertions and deletions, enough state to answer "are $u$ and $v$ connected?" Holm–de Lichtenberg–Thorup gave polylog-amortised answers with a hierarchical forest; the whole line exists because naive recomputation is $O(m)$ and every application wanted something cheaper. [LIT-UNVERIFIED for HdLT specifics] A *tour* is the degenerate instance of this problem in which the update is known in advance: a 2-opt move cuts exactly two edges and joins the four pieces with two edges. The classic question "does a 2-opt move keep the tour a single cycle?" is a dynamic-connectivity question under two simultaneous deletions — and the involution $R(T)$ that LKH searches on makes it the *only* question. [HYP]

## 2. Core mechanism and data structure

*Evidence in this section: [DOMAIN] for the certificate; [LIT-UNVERIFIED] for LKH's swap-compatibility test; [MEASURED] for the certificate sizes.*
**Setting.** A tour $T$ on $n$ vertices is a cycle. Any move sets $T' \leftarrow T \oplus \Delta$ with $|\Delta|$ even. In LKH's involution formulation a trial walks the alternating tree; the single most frequent move (2-opt) cuts edges $e_1,e_2 \in T$ and adds $f_1,f_2 \in R(T)$.

**The classical feasibility test is a swap-compatibility test**: $f = (a,c)$ is accepted only if it is compatible with at least one of $R(e_1)\cap R(x)$, $R(e_2)\cap R(x)$, where $x$ is an edge swap-compatible with both $e_1,e_2$ and $f$ (unverified detail; see `research/notes/ma-graph.md` and LKH `Flip_SL.c`). This is an $O(1)$ per-check test once the rotation sets are built, but the *rotation sets themselves* are maintained by $\alpha$-scanning candidate files, and the staleness of a rotation set is the real cost. [LIT-UNVERIFIED for LKH internals; DOMAIN for the technique]

**The dynamic-certificate mechanism proposed here** (re-implementable in ~150 lines):

1. **State.** A spanning tree $F$ of the *tour projected onto the candidate graph* $G_c = G_k^{\mathrm{NN}\cup\mathrm{FN}} \cup E(T)$ (K6-B2-001), stored as a rooted forest with edge IDs; per vertex a `pos[]` in the tour array; per candidate edge a flag `in_Gc`.
2. **Invariant (certificate).** "Every tour edge is either a tree edge of $F$ or a non-tree edge of $G_c$ whose fundamental cycle is in $G_c$." For a cycle graph this holds trivially with $F = T$ minus one edge; the useful version is $F = $ BFS forest of $G_c - E(T)$, which measured on the dev instances is a **tree spanning all $n$ vertices** (`d1291` 1290 of 1290 tree edges, `pr1002` 1001, `att532` 531). [MEASURED] Hence the whole tour is contained in $F$ plus $n-1$ cycle edges — the certificate is exactly the *bridge-free part* of the candidate graph, and bridges are 0 at `k=2` on all three dev instances. [MEASURED]
3. **Update rule** on a 2-opt move swapping $\{e_1,e_2\} \to \{f_1,f_2\}$: candidate edges are fixed during a trial, so only the tour changes. Replace $e_1$ by $f_1$ in the kept set: if $e_1$ is not a tree edge of $F$, touch one non-tree edge; if it is, a DFS from the smaller side of its cut either finds a replacement (a non-tree edge crossing, which the certificate guarantees for a 2-edge-connected $G_c$) or reports a bridge — in which case the move is rejected. Cost per update $\le$ size of the smaller component, and $\sum$ over an $O(n)$-move trial is $O(n\log n)$ by the small-to-large argument. [DOMAIN]
4. **What is *not* claimed:** the invariant does not certify that the *new* tour is a tour of cost less — only that it is a tour. Cost evaluation stays $\delta = c(f_1)+c(f_2)-c(e_1)-c(e_2)$.

## 3. Why it wins

*Evidence in this section: [HYP].*
The reason is the *size of the object being updated*. LKH's per-trial bookkeeping is (as far as the programme has measured) dominated by maintaining rotation sets over the candidate file (8–13 ms per trial at $n=2.4$ k, brief §Q4) — an object of size $\Theta(\text{cand}) \approx 10n$. A certificate of size $O(n)$ with $O(\log n)$ amortised update removes the "rebuild after every accepted move" pattern. The bound that matters is HdLT's: connectivity queries in polylog amortised under deletions *with the data structure knowing the update sequence*, which is exactly our case. [HYP; LIT-UNVERIFIED for the HdLT bound]

## 4. Complexity

*Evidence in this section: [DOMAIN] for the amortisation; [MEASURED] only the certificate sizes.*
Per-instance certificate construction $O(n+m)$. Per 2-opt update: tree-edge case $O(\min(|A|,|B|))$ with $A\cup B$ the two sides of the cut, non-tree case $O(1)$; amortised over a descent $O(\log n)$ per update, $O(n\log n)$ per trial. Space $O(n+m)$ — at $n=5000$, $m\approx 10n$, about 50 k edge records ≈ 2 MB. [DOMAIN for the small-to-large argument; MEASURED only for the certificate sizes]

## 5. Implementations

*Evidence in this section: [LIT-UNVERIFIED] for LKH file names; the certificate code does not exist yet.*
Nothing in-repo. LKH's own machinery is `SRC/Flip_SL.c` / `SRC/Segment.c` (`Run_Segment`) which maintains segments and checks swap compatibility, not connectivity — the certificate is *orthogonal* to it and can coexist. A 150-line numpy/C version in `tsp/routes/r6_b2/dyncert/` would be the deliverable of the first experiment. [LIT-UNVERIFIED for LKH file names]

## 6. Preconditions and known limitations

*Evidence in this section: [MEASURED] for the k=1/k=2 bridge facts; [LIT-UNVERIFIED] for LKH settings.*
- Requires the *candidate graph to be 2-edge-connected and tour-complete*, which is measured true at `k=2` on the three Euclidean dev instances but false at `k=1` (475 components adversarial-only). If LKH runs with a small candidate set on a clustered instance, the certificate degenerates to "reject moves that cut a bridge" — a cost, not a win. [MEASURED]
- Requires candidate edges frozen during a trial; LKH rebuilds candidates between runs, so the certificate must be invalidated (or repaired) at `CreateCandidateSet` boundaries — a whole-instance event, cheap.
- Hard k-opt moves (3-opt, 5-opt) cut *more* than two edges; the "single cycle" condition is then not a per-edge cut question. The certificate answers only 2-opt feasibility; for higher-order moves commutation with containment is required (`research/notes/ma-graph.md`). [LIT-UNVERIFIED]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`LOCAL` (the move filter) and `DECOMP` (the certificate is a decomposition of the tour into a tree plus a small excess). It computes, per candidate move, a **boolean feasibility certificate** in $O(\log n)$ amortised instead of a segment-compatibility check over rotation sets.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [DOMAIN].*
`mechanism`. The full HdLT structure (levels, polylog) is overkill for a graph that is a cycle plus a bounded excess; the transferable content is the certificate and the small-to-large repair.

## 9. Target instance families

*Evidence in this section: [HYP].*
Best on large $n \ge 2$ k uniform/grid where trials are long and the candidate file is large; worst on clustered instances with many bridges at the chosen `k` and on EXPLICIT matrices where candidate generation is not geometric. [HYP]

## 10. Integration with LKH or our stack

*Evidence in this section: [LIT-UNVERIFIED] for file names; the instrumented binary is as RESEARCH_STATE_ROUND6 §1 states.*
Patch inside `SRC/Flip_SL.c`: replace `Segment` bookkeeping for 2-opt with the certificate; or wrap outside: replay LKH's accepted moves from an instrumented log (`R4_TRIAL_FILE`, `vendor/builds/r4-src/LKH`) to measure how much of the per-trial time is segment maintenance. The second is a measurement, not a change, and is the cheaper first step. [LIT-UNVERIFIED for file names; the instrumented binary and env var are stated in RESEARCH_STATE_ROUND6 §1]

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] If per-trial bookkeeping is a measurable share of the 8–13 ms at $n=2.4$ k, a certificate could cut that share by 30–70 %, i.e. 25–60 % more trials at equal wall time. Falsified if per-trial time is < 1 ms in segment maintenance (then there is nothing to remove). The gain comes from *cheaper trials*, not better tours.

## 12. Expected cost

*Evidence in this section: [HYP] for the timing estimate.*
Certificate build $O(n+m)$ ≈ 0.1 s at $n=5000$; per update amortised $O(\log n)$; invalidation at candidate rebuild, $O(n+m)$ each run. Memory ≈ 2 MB at $n=5000$. Amortised, not repeated per trial.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
Two stages. Stage 1 (no LKH, ≤ 2 CPU-min): replay `R4_TRIAL_FILE` logs of `d1291`/`pr1002` and report (a) the share of accepted 2-opt moves that cut a bridge of $G_c$ (predicted 0 by K6-B2-001), (b) the mean number of candidate edges examined between accepted moves. Control: the same statistic on `k=1` candidates, where bridges exist. Threshold: the `k=2` bridge-cut share is exactly 0 and the `k=1` share is > 0 — otherwise the certificate idea is inert and the record is killed at stage 1. Stage 2 (with LKH, ≤ 1 CPU-hour): the instrumented binary's own timing, 3 instances × 2 seeds, 60 s budgets; threshold: ≥ 5 % more trials at equal wall time.

## 14. Prior TSP attempts

*Evidence in this section: [LIT] arXiv searches; [LIT-UNVERIFIED] for the A9 record beyond its title.*
Searched arXiv for "dynamic matching × TSP" (nothing about tour maintenance) and the programme's own records: `A9` (accelerated coarse correction) found the coarse space has no move space of its own (`X5-A9-001`). The present record is *not* the A9 line: A9 tried to run a coarse search, this maintains a certificate about *feasibility* of fine moves. Open in PRIOR_COVERAGE: "Dynamic/incremental graph maintenance of a tour | OPEN | never tested".

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. Stage-1 replay shows LKH's per-trial cost is dominated by *cost evaluations*, not connectivity checks ⇒ nothing to win.
2. Bridges are common at LKH's actual settings (not `k=2`) ⇒ the certificate turns into a rejection filter and slows the search.
3. The candidate graph at scale is not 2-edge-connected even at `k=2` (the dev instances are all Euclidean and round-number; `k`-NN ties at scale could disconnect it) ⇒ re-measure on clustered/holey instances before spending CPU.
