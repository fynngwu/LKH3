# K6-B2-003 — Petersen decomposition and its exact condition: when does a cycle-valued optimum split along a partition? (with the GA trickle witness)

- **Domain:** graph algorithms (matching, matroid parity, Pfaffian orientation)
- **Route:** B2
- **Owner:** b2-graph
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** production for the matching side (blossom); research-frontier for the parity side at this size
- **Modules:** DECOMP, SUBSOLVE
- **Scores:** gain=2 match=2 scope=3 overhead=3 difficulty=5 maturity=3 novelty=4 cheap=3 → priority = 2+2+3+4+3 −3 −5 = **+6**
- **Sources:**
  - https://arxiv.org/abs/2403.06290 — Krithika, Kutty Malu, Tale, "Revisiting Path Contraction and Cycle Contraction" (fetched): contracting a graph to a path or cycle is **NP-complete**; Path Contraction $O^*(2^k)$, Cycle Contraction $O^*((2+\epsilon_\ell)^k)$; an $O^*(2.5191^n)$ optimisation algorithm; Path Contraction on **chordal** graphs admits no $O(n^{2-\epsilon}2^{o(tw)})$ algorithm unless OVC fails. Supported: (a) the parity/contraction line is not free, (b) treewidth does not rescue it, (c) cycle contraction is the object named by Petersen's theorem.
  - https://arxiv.org/abs/1912.00620 — Matoya & Oki (fetched): Pfaffian pairs/parities; Kirchhoff, Tutte directed matrix-tree, **Pfaffian matrix-tree**, LGV as special cases; "spanning trees … are a countable example of common bases of two matrices", Pfaffian bipartite graphs the countable matching case. Supported: matchings, not arbitrary edge sets, are the linear-algebraically countable object.
  - https://raw.githubusercontent.com/networkx/networkx/main/LICENSE.txt — NetworkX **3-clause BSD** (read). Supported §5.
  - Local: `tsp/routes/r6_b2/ga_gadget.py` (this session) → `data/raw/ga_gadget.json`: measured numbers in §2.

## 1. Origin problem and history

*Evidence in this section: [LIT-UNVERIFIED] (Petersen, textbook); [LIT] (2403.06290) for the complexity side.*
Petersen's decomposition theorem states that every bridgeless cubic graph contains a perfect matching whose complement is an even cycle; as a proof device it is the engine behind the four-colour theorem, and as a graph-structural statement it names a *family* of exceptional cubic graphs (the Petersen family) for which the parity argument fails. [LIT-UNVERIFIED: textbook, not fetched] The algorithmic question that matters here is the converse: given that an optimum is a **2-regular spanning subgraph** (a tour, or a 2-factor), when does it *restrict faithfully* to a partition of the vertices? That is exactly a contraction question — contracting each part either preserves the cycle (the tour visits the part in one run) or not — and contraction to a cycle is NP-complete (2403.06290). [LIT]

## 2. Core mechanism and data structure

*Evidence in this section: [MEASURED] for the GA numbers; [LIT] for the matching/Pfaffian tractability.*
**Petersen's object.** A bridgeless cubic graph contains a perfect matching whose complement is an even cycle; the Petersen family names the cubic graphs where the parity argument degenerates. Textbook; not fetched this session, so no number is quoted. [LIT-UNVERIFIED]

**The algorithmic analogue for a TSP.** Replace "cubic" by "2-regular". A tour is a 2-factor; "does the tour visit a part in one run?" is a **contraction** question, and contraction to a cycle is NP-complete with no treewidth shortcut (2403.06290). The only linear-algebraically countable objects in this neighbourhood are *matchings of Pfaffian graphs* (1912.00620), which a weighted complete-graph tour is not. [LIT]

**The GA witness (measured; `tsp/routes/r6_b2/ga_gadget.py`).** Two cost functions on 8 vertices:

| function | description | exact optimum (full enumeration) |
|---|---|---|
| `c0` | 8-cycle edges cost 1, every other edge 1e6 (forbidden) | 8 |
| `c1` | `c0` with the three edges at vertex 0 raised to 10 | 35 |

Measured: `delta = c1 − c0 = 27`; `beat_edges_used = {(0,1),(0,7)}`, i.e. the `c1` optimum uses **two** raised edges; and `base_optimum_2opt_gain_on_beat_instance = 0.0`, i.e. **no single 2-opt move from the `c0` optimum improves under `c1`**. The gadget docstring proves the identity behind the zero: with structures scored `max(c(R) − max_{z∈Z} c(z), 0)`, the `SETUP` structure for `Z = X` value-dominates every exchange that moves everything at once, so a solver whose neighbourhood is "single element swaps inside the current topology" keeps the base value while the true optimum is 27 lower ("trickle"). [MEASURED for the three numbers; HYP for any transfer to Euclidean k-opt]

**Relation to `X5-A6-001`.** That counterexample shows a *locked common part* excludes the optimum; GA shows the failure survives when nothing is locked, because each element's improvement is carried by an exchange that also contains non-improvable elements. Both close "structure-level local search is complete" from different sides. [MEASURED]

**Why this is filed under parity.** The *object* the trickle destroys is precisely the parity handle: a decomposition rule would say "each space of a P-even cycle partition contributes independently". GA is not a P-even partition instance — it is the stronger negative: the failure already holds when **nothing** is locked, so no parity condition (even/odd, threshold) can rescue a per-space rule. The condition for a decomposition to be exact is therefore *interface completeness* (port states), not space parity. [HYP]

## 3. Why it wins

*Evidence in this section: [LIT] 1912.00620; [HYP] for the transfer statement.*
It does not win on tours; it *constrains*. Petersen's theorem says the only freely movable object in a cubic subgraph is a matching; a tour is not cubic and a weighted tour's "space" has no fixed degree pattern, so the parity handle (perfect matchings of a Pfaffian graph) is not available. The field's own tractability boundary (1912.00620: countability is about *common bases*, i.e. matchings) supports the claim that any parity-based compression of a TSP will be a matching compression, not a tour compression. [LIT]

## 4. Complexity

*Evidence in this section: [LIT] 2403.06290.*
Contraction-to-cycle check of a given partition: $O(n)$ (walk the tour, count runs per part). Exact Cycle Contraction optimisation: $O^*(2.5191^n)$ (2403.06290) — useless at $n\ge 30$. Path Contraction: $O^*(2^k)$ in the number of contracted edges, and hard on chordal graphs with respect to treewidth. So the parity line cannot be used as a *decision* at scale, only as a *classification* of candidate partitions. [LIT]

## 5. Implementations

*Evidence in this section: [LIT] the NetworkX licence; `tsp/mathtools/coarsen.py` read locally.*
Matching subproblem: `networkx.algorithms.matching.max_weight_matching` (NetworkX, 3-clause BSD — licence read at the URL above). Contraction: not in networkx; `contracted_nodes` exists but the cycle-contraction *decision* has no routine. Candidate DP inside a part: our `tsp/mathtools/coarsen.py` (`opt_ports`). [LIT for the licence; local file for the DP]

## 6. Preconditions and known limitations

*Evidence in this section: [HYP] except the stated LIT items.*
- Requires a 2-factor incumbent; LKH has none. The degree-2 LP/assignment relaxation is the nearest object and its cycles are usually one giant cycle on noisy Euclidean data (not measured here; H6-B2-004's first stage would report it).
- The counterexample shows that even a *perfect* parity structure fails to decompose a tour; more strongly the failure is a "trickle" (delta 27 with 2-opt gain 0), the same mechanism as `X5-A6-001`. Any decomposition rule must therefore be complete over port states, not over parts.
- Chordal graphs defeat Path Contraction even with small treewidth (2403.06290): a treewidth-based argument cannot rescue the line. [LIT]

## 7. TSP sub-problem match

*Evidence in this section: [HYP].*
`DECOMP`: it decides *whether a proposed partition can be exact*, i.e. whether the interface state is a port pairing (then `T5-A2-001` DP applies) or a free-port $T$-hull (then `T5-A2-002`'s state is needed). `SUBSOLVE`: the matching subproblem is exact and cheap at small $k$.

## 8. Transfer: whole algorithm or mechanism only

*Evidence in this section: [HYP].*
`analogy-only` for the algorithm; `mechanism` for the **gate**: "a partition is exact for tours iff its interface state space is closed under merging". That gate is a general decomposition criterion and is the reusable output.

## 9. Target instance families

*Evidence in this section: [HYP].*
Clustered instances where the partition follows the clusters; grids where the partition follows strips. Not uniform random Euclidean (one giant cycle ⇒ no interior structure).

## 10. Integration with LKH or our stack

*Evidence in this section: [HYP].*
As a *gate* in a partition chooser (the missing piece named in the brief): given a proposed partition, run the cycle-count test ($O(n)$) and the port-state test (does any part need a $T$-hull?) and only then hand the partition to `CONTIG` DP. No LKH patch.

## 11. Expected gain and its source

*Evidence in this section: [HYP].*
[HYP] Expected 0 ppm in tour quality — the record's value is negative/structural: it removes the parity line from the next block's budget, and it supplies the gate for the one line still open (partition selection). Falsified if a parity-respecting partition shows a strictly smaller interface state space than the geometric partition on a dev instance (then parity is a *cheap* gate and worth keeping).

## 12. Expected cost

*Evidence in this section: [HYP].*
Gate test $O(n)$ per candidate partition; negligible against the DP it gates.

## 13. Minimal falsifiable experiment

*Evidence in this section: [HYP] thresholds, pre-registered before the run.*
No LKH. On `d1291`, `pr1002`, `att532`: compute the assignment relaxation (two permutations from `scipy.optimize.linear_sum_assignment` on the symmetric matrix, union them), report number of cycles and parity split. Threshold: if a single cycle appears on ≥ 2 of 3 instances, the partition-gate has nothing to act on and the record is downgraded to `screened-out` for this suite.
```
cd /home/wufy/projects/LKH3 && PYTHONPATH=. .venv/bin/python -m tsp.routes.r6_b2.ga_gadget selftest
```

## 14. Prior TSP attempts

*Evidence in this section: [LIT] arXiv searches; [MEASURED] the delta/2-opt numbers.*
Searched arXiv titles for "two-factor × TSP" (0 hits), matroid parity × tours (only counting theory 1912.00620), contraction × travelling salesman (Path/Cycle Contraction 2403.06290 and 2505.13996). Programme: `X5-A6-001` (common part excludes optimum), `T5-A2-001` (S1 exact, S2 missing free ports), `T5-A2-002` ($T$-hull). This record does not repeat them: it gives a *gate condition* for when the DP applies, and a measured instance (delta 27, 2-opt gain 0) that joins the "no free decomposition" family.

## 15. Risks and kill criteria

*Evidence in this section: kill criteria — no evidence tag applies.*
1. The assignment relaxation is one giant cycle on the dev suite ⇒ no odd-cycle structure; stop.
2. Someone uses the parity classification as an *algorithm* (run a matching to repair a 2-factor) — that is the NP-complete direction (2403.06290); refuse.
3. The "trickle" witness is dismissed as non-metric: the record already contains a metric-free statement of it (it is a cost function on 8-cycle topologies, not a distance matrix) and the metric closure row in the script is reported only as a cross-check.
