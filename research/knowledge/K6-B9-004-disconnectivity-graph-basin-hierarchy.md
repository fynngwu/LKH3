# K6-B9-004 — Disconnectivity graphs as a basin hierarchy for perturb targeting

- **Domain:** statistical physics / energy-landscape analysis
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** deep-dive
- **Maturity:** research-frontier (methods exist; TSP application unmeasured)
- **Modules:** PERTURB, MEMORY, CLASSIFY
- **Scores:** gain=3 match=4 scope=3 overhead=3 difficulty=4 maturity=3 novelty=4 cheap=3 → priority=9
- **Sources:**
  - <https://arxiv.org/abs/2403.01320> (Dobrynin et al., *Energy landscapes of combinatorial optimization in Ising machines*) — Fig. 1 caption and text defining the DG (leaves = local minima, branch heights = lowest barrier), §II sampling ("save max[E_a,E_b] on each performed transition", saddle reclassification when a zero barrier is found, K-cluster histogram construction, "implementation … publicly available"). Read as PDF in this session.
  - <https://arxiv.org/abs/0710.5403> (Seyed-allaei et al., *The energy landscape networks of spin-glasses*) — exact enumeration of connectivity and disconnectivity graphs up to 27 spins (abstract).
  - local `research/theorems/T5-A7-001-exact-minimax-barriers-between-optima.md`, `research/notes/md-dyn.md`, `research/counterexamples/X-MD-002-equal-kick-cost-different-destination.md` — read in this session; they supply the exact small-n barrier facts this record must respect.

## 1. Origin problem and history
*[LIT]* Disconnectivity graphs (DGs) arose in theoretical chemistry and biology to visualise exponentially large potential-energy landscapes as a tree: each leaf is a local minimum, each branch junction sits at the lowest energy at which two groups of minima become connected `[LIT]` 2403.01320 Fig. 1 and surrounding text. The method's recent combinatorial-optimisation use is to *diagnose* why a machine's local search struggles: the Ising-machine paper samples DGs of PUBO/QUBO landscapes and concludes that QUBO landscape properties "lead to the subpar performance for quadratic IMs", i.e. the graph is an explanation, not a fix. The TSP has an exact DG only at n ≤ 10 (M-D: `descent.py` + `barrier.py`, 19 min 37 s for the full n=6..10 sweep, E-MD-003).

## 2. Core mechanism and data structure
*[LIT] for the sampled construction; [HYP] for the TSP use.*
Exact DG: merge-tree (single-linkage) of basins at increasing cost thresholds; junction cost of a merge = minimax barrier β between the two basins (this is D-MD-005 / T5-A7-001's β).
Scalable sampled DG `[LIT]` 2403.01320: keep K lowest-cost clusters; on every performed transition x_a → x_b record h = max(E_a, E_b) as the current barrier estimate between the clusters of x_a and x_b; if a zero barrier is found from a state believed to be a minimum, reclassify it as a saddle and merge its histogram into the lower basin; merge clusters as the estimates resolve; the remaining states go into a (K+1)-th "overflow" column.
TSP instantiation proposed here:
- **Venue = the tours the search actually visits** (each LKH trial's final tour after the kick + local search, or a synthetic perturb-and-descend scan). A node is a canonical tour; identity by edge set (the programme's convention).
- **Union-find keyed by cost**: each new tour t with cost c(t) joins all already-visited tours within the move-neighbourhood (2-opt + Or-opt) whose cost ≤ c(t); the junction cost is c(t).
- **Read-out for perturb targeting (§11):** the top m merge events partition the visited tours into m "macro-basins"; a kick crosses a top-level branch iff its 4 cut positions lie in different macro-basins. The hypothesis is that branch-crossing kicks have higher D(w)-non-return probability than same-basin kicks at equal γ.
- **Read-out for classification:** the merge-tree's top-3 junction cost gaps (normalised by tour length) as a CLASSIFY feature; it is invariant to the tour's cost level and therefore not a re-encoding of the cost.

## 3. Why it wins
*[LIT]* The DG's claim in its own field is that it separates *energetic* from *entropic* barriers and shows which minima are separated and by how much `[LIT]` 2403.01320 abstract. *[HYP]* For TSP the only quantity a kick can act on is *where it lands* — the perturb-and-descend experiments (E5-A7-002, X-MD-002) establish that at equal cost different kicks reach different destinations; the DG is the cheapest object that assigns a *destination class* to a kick before it is evaluated. If the merge-tree is flat (all junctions inside the plateau), it adds nothing — that is the measured risk (`[MEASURED]` this route's probe and T5-A7-001 item 2: barriers between equal-cost optima collapse to zero once Or-opt is admitted).

## 4. Complexity
*[HYP]* Exact DG: O(|V|·k) per insert with a union-find over the visited set (|V| tours, ≤ k neighbours each) + O(|V| log |V|). Memory O(|V|·n) if tours are stored (n=1000, |V|=10⁴ → 10⁷ ints = 80 MB if int64 — must store edge sets or hashes instead, 40 MB at int32 with sorted-edge hashing). Sampled DG: O(K·n) plus O(1) per transition `[LIT]` (K clusters + overflow).

## 5. Implementations
- The Ising-machine paper states its sampling implementation is publicly available but gives no repository URL or licence in the text read this session; therefore **no repository and no licence are cited here** (the arXiv HTML we fetched does not expose a licence identifier, and no GitHub URL was verified). Do not vendor it.
- Local primitives: `tsp/routes/md_dyn/descent.py` (exact kicks, `is_double_bridge`, `kick_context`) and `tsp/routes/md_dyn/barrier.py` (minimax Dijkstra) are M-D's and are the exact reference at n ≤ 10; a re-implementation for n ≥ 1000 is new code (~300 lines).
- Our own probe generator `tsp/routes/r6_b9/probe_d_w_times.py` has the perturb + budgeted descent primitive already (24.8 s for the probe; see its defect log in `research/routes/B9/NOTES.md`).

## 6. Preconditions and known limitations
1. The visited tour set must be rich enough that the K lowest-cost clusters are distinct *states*; on uniform instances at 60 s LKH reaches one tour level (C-MF-002 N_eff≈1), so the DG venue must be short-budget or synthetic.
2. Plateau dominance: if β ≈ 0 between all clusters, the hierarchy is flat (T5-A7-001 item 2). The DG must report its top gap; a flat tree is the kill signal.
3. Sampling bias: the visited set is biased toward what the search found, so the DG describes the *search's* landscape, not the instance's. This is admitted and is why the classification feature is read as a search diagnostic.
4. Integer costs make junctions coincide; the merge order must be tie-broken by count, not by position.

## 7. TSP sub-problem match
PERTURB (choosing which kick), MEMORY (the visited-tour merge structure), CLASSIFY (top-gap features). It does **not** choose candidate edges and does not decompose.

## 8. Transfer: whole algorithm or mechanism only
**Mechanism only.** The whole DG is a visualisation; the transferable part is the *merge-tree over the visited set* and the *branch-crossing label of a kick*.

## 9. Target instance families
Clustered/mixed at n 1k–5k (where multiple basins exist per C-MF-002 at short budgets), uniform as the flat control, grid as a degenerate-tie control.

## 10. Integration with LKH or our stack
A wrapper around the kick: LKH-1 chooses kick positions from its own rule (`Kicks`/`KickType`); a DG-guided selector would need the cut positions, which are logged only indirectly (the kicked tour is the trial's starting tour, visible in `TRACE_LEVEL=2` as the pre-trial tour if `TOUR_FILE` dumping per trial is enabled — not verified in this block). Otherwise it is a preprocessing stage: a synthetic perturb-and-descend scan whose merge-tree is turned into a per-vertex-pair "branch label" vector that a kick sampler consumes.

## 11. Expected gain and its source
*[HYP]* Predicted: among 20 seeds × 20 kicks at n=1000, the D(w)-non-return probability of branch-crossing kicks exceeds same-basin kicks by ≥ 2× under a paired test, and at a fixed 400-kick budget the best tour improves. Source: the kick's landing basin is chosen by where the branches sit, not by cost. If the top gap is < 1 unit on ≥ 2/3 instances, the expected gain is 0 and the record closes negatively.

## 12. Expected cost
Preprocessing: a scan of 10³–10⁴ perturb-and-descend visits ≈ 5–60 s at n=1000 in pure Python (probe: 20 kicks + descents in ≈ 0.6 s → 10⁴ ≈ 5 min; too slow — needs numpy-vectorised descent or the C local search). Memory: edge-hash set of visited tours.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | u1k, c1k, g1k (dev) |
| control | same kick budget, kick positions uniform at random (LKH's own rule) |
| treatment | branch-crossing kick positions from the visited-set merge-tree, same count |
| budget | 400 kicks + budgeted descent (≤60 moves) per seed |
| seeds | 20 |
| success threshold | paired non-return advantage ≥ 2× on ≥ 2/3 instances AND top gap ≥ 1 unit |
| cost | ≤ 60 CPU-min (exceeds the block's probe allowance; a cheaper version uses 100 kicks) |
| artifact | `tsp/routes/r6_b9/dg/` |

## 14. Prior TSP attempts
Barrier computation on TSP is closed at small n (M-D, T5-A7-001) and no scaled DG for TSP was found: searched arXiv for "disconnectivity graph" and "energy landscape TSP" in this session and found no TSP record. **Not the same line as M-D:** M-D computed *exact* barriers on the full state space for n ≤ 10 to settle landscape questions; this record uses a *sampled* merge-tree over the search's own visited set at n ≥ 1000 to choose kicks, and its comparison unit is the kick's D(w), which M-D did not measure.

## 15. Risks and kill criteria
1. Flat merge-tree (top gap 0 or < 1 unit) on ≥ 2/3 instances → close.
2. Branch-crossing label not better than a *control label* that uses the same number of position categories but random assignment (the null of K6-B9-005) → close.
3. The cost of building the venue (perturb-and-descend scan) exceeds 10 % of the budget it is meant to save → close on cost.
