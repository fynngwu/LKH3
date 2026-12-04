# K6-B9-016 — Configuration-model generators / null instance calibration

- **Domain:** probability / random graphs (complex networks)
- **Route:** B9
- **Owner:** b9-statphys
- **Date:** 2026-12-04
- **Status:** profiled
- **Maturity:** production
- **Modules:** CLASSIFY
- **Scores:** gain=2 match=3 scope=5 overhead=1 difficulty=2 maturity=4 novelty=1 cheap=5 → priority=8
- **Sources:** none fetched for the configuration model in this session (standard reference [LIT-UNVERIFIED]: Bender & Canfield 1978; Molloy & Reed 1995/1998). The in-programme use is calibrated by local artifacts: `tsp/harness.py` dev-suite seeds (u1k uniform seed 11, c1k clustered seed 13, g1k grid seed 15 — read) and the **constant-offset / plateau null** [MEASURED] in `tsp/routes/r6_b9/data/probe_d_w.json`.

## 1. Origin problem and history
*[LIT-UNVERIFIED]* The configuration model produces a random graph with a prescribed degree sequence by pairing random stubs and removing self-loops/multi-edges, so that degree structure is fixed and all other structure is random. In the network-science programme "null model" means a random graph that preserves a designated statistic and nothing else.

## 2. Core mechanism and data structure
Take a degree sequence (d_1..d_n) with even sum; generate stubs, pair uniformly at random, remove loops/multi-edges by switching; result is asymptotically uniform over graphs with that degree sequence. For TSP the analogue that matters is not the graph but the **geometry-preserving null**: keep the point set and replace a structure of interest (cluster labels, order of points) by a random one with the same statistic.

## 3. Why it wins
*[HYP]* A generator is a null-model device: it turns "structure X matters" into a test. The programme has repeatedly paid for missing nulls (mf-inf; T-MF-001); the cheapest permanent remedy is to have the null generator in the suite.

## 4. Complexity
O(m) to generate the graph; O(n) for geometry nulls ([MEASURED] the probe's plateau null is built by rounding a normalised box, O(n²) for the distance matrix at n=1000, <0.1 s).

## 5. Implementations
networkx 3.7 is installed (`configuration_model` exists in networkx, documented upstream; not fetched this session — so no licence claim). Geometry nulls are ~10 lines of numpy.

## 6. Preconditions and known limitations
The null must preserve the statistic it is *tested against* and randomise the statistic *tested for*. A null that varies several statistics at once cannot attribute anything to one of them: this route's probe compared n=8 and n=1000 cells that differ in instance family, start state and n simultaneously, so its P(same) contrast is a scale observation, not an offset claim (AUD-V-6-001, H6-B9-002).

## 7. TSP sub-problem match
CLASSIFY (instance family calibration). It is not a solver module.

## 8. Transfer: whole algorithm or mechanism only
**analogue-only** for configuration models; **mechanism** for the geometry nulls.

## 9. Target instance families
Any; used to calibrate the harness suite.

## 10. Integration with LKH or our stack
`tsp/features/` (S1) and the harness suite generation.

## 11. Expected gain and its source
No direct gain; it is the calibration device for every [HYP] in this route.

## 12. Expected cost
Seconds.

## 13. Minimal falsifiable experiment
| item | value |
|---|---|
| instances | the dev suite families |
| control | — (this is the null) |
| treatment | report, for each family, the statistic that is preserved and the one that is randomised |
| budget | none |
| seeds | 3 |
| success threshold | the null reproduces E5-A7-002's small-n P(same) = 1.00 structure (a positive control) |
| cost | ≤ 2 CPU-min |
| artifact | `tsp/routes/r6_b9/nulls/` |

## 14. Prior TSP attempts
None; S1 owns instance taxonomy and this record supplies the null-calibration layer. **Not the same line:** S1 characterises instances; this randomises them.

## 15. Risks and kill criteria
1. The null preserves too much (circular test) → report preserved/randomised explicitly.
2. The null is used as a solver input (forbidden: it is a reference, not a feature).
