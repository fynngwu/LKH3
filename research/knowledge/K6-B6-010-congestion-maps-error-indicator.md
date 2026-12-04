# K6-B6-010 — Congestion maps as a-posteriori error indicators (and the compliance of LKH with the routing worldview)

- **Domain:** EDA / VLSI routability analysis
- **Route:** B6
- **Owner:** b6-eda
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production (every placer ships one)
- **Modules:** CLASSIFY, MEMORY, BUDGET
- **Scores:** gain=3 match=3 scope=4 overhead=1 difficulty=3 maturity=5 novelty=1 cheap=4 → **priority=12**
  arithmetic `(gain+match+maturity+cheap+novelty) − (overhead+difficulty)` = `(3+3+5+4+1) − (1+3)` = 16 − 4 = **12**
- **Sources:**
  - https://vtr.readthedocs.io/en/latest/vpr/graphics/ — fetched. "Routing Congestion: … clicking on the Congestion drop-down … will show a heat map of any overused routing resources (wires or pins). Lighter colours (e.g. yellow) correspond to highly overused resources, while darker colours (e.g. blue) correspond to lower overuse." That is the a-posteriori indicator verbatim.
  - https://en.wikipedia.org/wiki/Placement_(electronic_design_automation) — fetched. "Routing congestion: local congestion is the difference between the lengths of wires in a region and the length of routing tracks available in that region; local values can be aggregated … such as adding up the top 10 % greatest values." — a *regional, top-k aggregated* error indicator.
  - https://www.ispd.cc/contests/16/ISPD_2016_Contest_CFP.pdf — fetched. Evaluation order: legality, **routability (routable or not)**, routed total wire length, placement runtime — i.e. routability is ranked *before* length.
  - https://www.ispd.cc/contests/19/metrics_and_ranking.pdf — fetched. Violation-weighted score with wire length weighted far below violations.
  - https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD/master/README.md — fetched. The GUI is described as a "visualization, analysis, and debugging tool".
- **Not fetched:** Kahng & Wang FREP; the congestion-estimation literature generally — `[LIT-UNVERIFIED]`.

## 1. Origin problem and history

[DOMAIN] Placers optimise wire length, then discover the placement cannot be routed (the fit to the routing resources fails in a few regions). The fix is a *congestion map*: a grid of bins with supply (tracks) and demand (wire length), and the difference is the local overflow. Placing with the map in the loop (congestion-driven placement) is the standard remedy, and the ISPD contest series ranked routability above wire length ([ISPD 2016 CFP], [ISPD 2019 metrics], fetched).

## 2. Core mechanism and data structure

- Bin grid (e.g. 120 × 120 in the ISPD 2005-era density check described in the ISPD 2006 contest page, fetched: "superimpose a bin grid (120 x 120 …) … to calculate bin utilization").
- supply(bin) = tracks available; demand(bin) = routed or estimated wire length through the bin (HPWL-based estimates count each net's bounding box through the bins it spans).
- overflow(bin) = max(0, demand − supply); the scalarisation for ranking is top-k sum or a weighted sum ([placement wiki], fetched: "adding up the top 10 % greatest values").
- Congestion-driven placement converts overflow into a *force* or a *penalty* per bin and iterates (this is where the map meets the analytic objective, K6-B6-004).

## 3. Why it wins

[DOMAIN] It is a *purely a-posteriori* signal: it needs no model of why a region is congested, only a measurement of how much. That makes it usable as a global ranking (which placement to keep) and as a regional force.

## 4. Complexity

O(#bins + #nets × #bins spanned) per evaluation; the grid is the point.

## 5. Implementations

- VPR (MIT) — congestion display and routing utilisation (docs fetched).
- OpenROAD (BSD-3) — global routing creates routing guides, GUI shows congestion.
- No TSP implementation.

## 6. Preconditions and known limitations

Requires a spatial supply/demand field. A tour has no capacity anywhere, so the only analogue of supply is *the set of admissible edges* (α ≤ 0 or in the candidate set) and of demand *the tour's edges*. The map then measures "how often the tour uses an edge that the dual does not endorse" — which is a *spatial proxy for slack against the dual*, not congestion.

**The compliance point (this profile's real finding for TSP).** LKH's ascent already scores the tour the way a router scores a route: on the edge set with the 1-tree-added edges, the cost is `Σ D − 2·Σ_π = (tour length) − 4·(expectation over tour vertices of π_v)` (`me-dual.md`, fetched: `W = C − 2Σπ`). So the **tour length (minsum) is compliant** with the routing descriptor — the two objectives are computable from the same state — while **the minimax (bottleneck) objective is not**, because the ascent leaves the edge-incremental move operator in an invalid state: changing one edge changes the whole tree and the β values of its path. And the minimax objective *is* what the router optimises (max overflow / max wire length are the routers' secondary objectives, [ISPD 2007 contest page]: "Tie is broken by the max overflow value"). **Conclusion: the routing worldview maps onto LKH's *_minsum_* form, not onto the min-max tour, and the minsum form is exactly the dual LKH already has.**

## 7. TSP sub-problem match

**CLASSIFY** (which tour/region is "congested") and **BUDGET** (where to spend). Weak **MEMORY** link (the map is a snapshot; K6-B6-003 makes it persistent).

## 8. Transfer: whole algorithm or mechanism only

**analogy-only** as a map; **mechanism** as a scalarised global ranking statistic — but the ranking statistic "top-k regional excess over the dual-endorsed edges" is a novel instance/tour feature worth measuring (see §13).

## 9. Target instance families

All; the map is family-agnostic but the *scale* of the bins must be family-appropriate (a 120 × 120 grid on a clustered instance with a small hull is mostly empty).

## 10. Integration with LKH or our stack

A post-trial feature: compute the map from a tour + the α dump (`lkhdump`). Feed to B10's feature ladder or to a kick selector (K6-B6-003).

## 11. Expected gain and its source

[HYP] Predicted: a *predictor* with Spearman ρ > 0.5 between "regional excess over dual-endorsed edges" and the remaining gap of a tour, measured across LKH tours at several budgets on one instance. If it predicts, the map becomes a budget allocator (B4's open "a-posteriori error indicator as budget allocator"). If not, screened.

## 12. Expected cost

O(n + #nets) per evaluation; a 60 × 60 map over a 5 k instance is milliseconds in Python.

## 13. Minimal falsifiable experiment

- **Instances:** pr1002, pr2392, pcb3038 (3 budgets × 2 seeds each = 18 tours).
- **Test:** rank the 18 tours by the map statistic; correlate with the true gap (reference optimum known for pr1002/pr2392; pcb3038 opt 137 694 per `r2-block-lns.md`). Threshold: ρ ≥ 0.5 and better than the tour's own "number of edges with α > 0".
- **Cost:** ~10 CPU-minutes, Python only (needs α dumps — one LKH run per budget per instance is a *reference instrument*, not a timing comparison; if not available, skip and mark "blocked on dumps").

## 14. Prior TSP attempts

- `X5-A5-003` (spectral predictor worse than edge count) is the closest negative on *global* predictors.
- `E5-A5-001`/`C5-A5-001` (residual structure fine-scale only) — the residual is not multi-scale, so a coarse bin map is the wrong scale.
- Congestion maps on TSP: **searched, found none this session**.

## 15. Risks and kill criteria

1. The map statistic correlates with tour length rather than gap (a length proxy), so it predicts nothing new.
2. Spatial bins at n ≤ 3 000 are dominated by noise; the top-10 % aggregation (the wiki's scalarisation) is a fragile ranker.
3. Blocked on α dumps; without them the experiment measures only geometry.
