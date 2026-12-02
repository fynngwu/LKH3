# L-MA-003 — Exact small-n locality for distance neighbourhoods

- **ID:** L-MA-003 (retained, Round 3 repair)
- **Type:** Lemma
- **Route:** M-A
- **Owner:** MA Round 3; preceding version route-ma
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (EXT1-01 supplied the five-city starting witness; Round 3 uses fresh finite graph and rational primal–dual checks, no priority claim)
- **Review:** reviewed-by-AUD-V-002 (PASS, corrected proof and exact finite certificates only)
- **Dependencies:** [D-MA-001](../definitions/D-MA-001-alternating-cycle-decomposition.md), [D-MA-002](../definitions/D-MA-002-cycle-exchange-neighborhood.md), [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md), [L-MA-004](L-MA-004-padding-locality.md), [L-MA-005](L-MA-005-cyclic-trail-threshold.md)

## Statement

`N_{≤k}` contains every non-base tour differing by at most `k` deleted edges; exactly-`k` uses equality and need not contain smaller moves. For undirected symmetric TSP, at-most-2, -3 and -4 are universally exact up through `n=4,5,6` respectively and first fail at `n=5,6,7`, respectively, even for positive metrics. Each failure persists for larger `n` by L-MA-004. At-most-5 is exact at `n≤7`; no larger threshold for it is claimed. Strict simple-cycle exchange is exact at `n≤4` and fails at every `n≥5`; unbounded one-trail exchange has a different threshold (L-MA-005). Neither simple-cycle nor exactly-`k` can be substituted for `N_{≤k}`.

## Assumptions

Undirected complete simple graph, `n≥3`; tours are Hamiltonian cycles. Costs symmetric, with ties allowed for locality. The universal exactness statements allow all real costs; the numerical normalisation uses nonnegative costs. The *closed triangle cone* also permits off-diagonal zero; a positive metric requires strictly positive off-diagonal costs. No Euclidean or implementation claim. Tours in tables are cyclic vertex strings.

## Motivation

Exactness can be non-vacuous: a far tour may be absent from the move set yet forced by a conic combination of moves. This is the true reason for at-most-3 exactness on K5 and at-most-4 exactness on K6.

## Derivation

**K4 and K5.** Nonempty differences decompose into cyclic alternating trails each changing at least two red edges, so distance 1 is impossible and distance 2 is a simple alternating 4-cycle. K4 has three tours, each the complement of a perfect matching; distinct matchings are disjoint, so all other tours are at distance 2. K5 has 12 tours. Fix `T=01234`; its complement `S=02413` is its sole distance-5 target. For any tour `U`, `k(T,U)+k(S,U)=5`, so distance 4 would give an impossible distance 1 from `S`. The five pairs of disjoint edges on `T` give its five legal distance-2 neighbours (delete the two edges; of the two nonoriginal pairings, one reconnects the paths and one closes them separately). The other five tours are at distance 3. For `S`, the five 2-opt moves remove and add each difference edge twice; weight each by `1/2`. Explicitly the deletion pairs are `i(i+1),(i+2)(i+3)` for `i mod 5`, adding `i(i+2),(i+1)(i+3)`. Thus `S` is cone-forced even by at-most-2; at-most-3 covers the other ten directly and is exact **with one far tour**. The independent five-point metric [X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md) shows at-most-2 failure; simple alternating cycles at `n=5` have length 4 only, so simple-cycle locality also fails. See [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md) for why the cover need not be integral and for exactly-3 failure at `n=5`.

**K6: all targets, no symmetry-orbit shortcut.** Fix `T=012345`. Relabelling can fix the base, not independently the target. Among 60 undirected tours, excluding the base, distances `2,3,4,5,6` occur `9,20,15,12,3` times; the strict simple-cycle subset has 9 at distance 2 and 8 at distance 3 (none farther). For completeness, enumerate all permutations of `1..5`, prepend 0 and retain only `second<last`. Comparing removed/added undirected edge sets against `T` gives the counts. To reproduce the columns below, for each `S` at distance 4 or greater filter all 29 `N_{≤3}` tours `U` by `D_U⊆D_S`, i.e. by fixed agreement and no extra edges. In an overlay cell the displayed two `D_U` are disjoint and union to `D_S` (both weights 1); a missing-edge cell lists **all** compatible neighbours (one) and an uncovered blue edge. This is also a literal incidence-vector certificate for each non-neighbour, not an LP solver flag.

| distance | far `S` | disjoint legal overlay, or sole compatible tour / uncovered edge |
|---:|---|---|
| 4 | `013542` | `013245` / `02` |
| 4 | `014352` | `014325` / `02` |
| 4 | `015243` | `012543` / `15` |
| 4 | `015324` | `012354` / `15` |
| 4 | `015342` | `012435` + `015432` |
| 4 | `021354` | `012354` + `021345` |
| 4 | `021453` | `032145` / `02` |
| 4 | `021534` | `043215` / `02` |
| 4 | `023154` | `015432` / `04` |
| 4 | `024315` | `021345` / `15` |
| 4 | `031254` | `012543` / `04` |
| 4 | `032415` | `032145` / `15` |
| 4 | `041325` | `014325` / `04` |
| 4 | `042135` | `012435` / `04` |
| 4 | `042315` | `013245` + `043215` |
| 5 | `013524` | `012354` + `013425` |
| 5 | `014253` | `012435` + `014523` |
| 5 | `023514` | `012354` + `023415` |
| 5 | `024135` | `012435` + `023145` |
| 5 | `024513` | `013245` + `021543` |
| 5 | `025134` | `013452` + `043215` |
| 5 | `025143` | `012543` + `023415` |
| 5 | `025413` | `012543` + `023145` |
| 5 | `031425` | `013245` + `034125` |
| 5 | `032514` | `014325` + `032154` |
| 5 | `035124` | `012354` + `034215` |
| 5 | `035214` | `012354` + `034125` |
| 6 | `024153` | `012453` + `023415` |
| 6 | `025314` | `012534` + `023145` |
| 6 | `031524` | `013254` + `034215` |

For a missing-edge cell, give agreement edges cost 5, the uncovered blue edge cost 6, extras cost 9 and all other edges cost 7. Every compatible neighbour ties; every incompatible neighbour incurs at least a 2-unit penalty for leaving agreement or taking an extra and sees at most a 1-unit discount. `S` improves by one. The triangle inequalities hold strictly (`2·5>9`). This proves exactly 12 separable directions for at-most-3 on K6, all at distance 4. At-most-4 tests those 12 directly, as well as the other three distance-4 tours; all 15 remaining targets have the displayed at-most-3 overlays, which are also at-most-4 overlays. No claim about exactly-4 or about simple cycles follows from including smaller moves in a certificate.

**K7 and extension.** The 360 canonical tours have counts `(14,49,91,112,70,23)` at distances 2 through 7, plus the base. At-most-4 has 205 far tours; an exact metric witness at distance 5 is the K7 row below (`F` includes `01`). At-most-5 has 93 far tours (70 at distance 6, 23 at distance 7); the finite verifier finds and checks disjoint compatible covers for all 93. This last result is a complete finite case check; no uniform structural proof for larger `n` is supplied. The first failing witnesses at `n=5,6,7` share edges with their improving targets; apply L-MA-004 to pad at-most-2, -3, -4 and simple-cycle failures.

**LP signs, exact bounds and metric scope.** For a fixed far target set `d=v_T−v_S` and let `A` have rows `v_U−v_T` for neighbours. Let `G` have rows `−A`, plus the rows `c_ab−c_ax−c_bx≤0` in the closed triangle case (three rows per unordered triple). The exact fixed-target problem maximises `d·c` with `Gc≤0`, `c≥0`, `1·c=1`. Each upper bound is checked in `Fraction` arithmetic with `y≥0` and `d−Gᵀy≤β1`; multiplying by `c` gives `d·c≤β+yᵀGc≤β`. Each attained bound additionally has an exact feasible `c` with `d·c=β`. At `β=0` without triangles the certificate is `d+Aᵀλ≤0`, necessarily equality by equal tour cardinalities (T-MA-001). A zero certificate is not a claim that every feasible `c` has tied costs. The base is fixed by relabelling; the maximum over far targets requires one check per target unless symmetry of that reduced set is proved.

The unit simplex is compact and the constant cost vector yields zero, so for a nonempty far set `Σc≤1` and `Σc=1` give the **same** optimum: a positive gap at mass `s<1` increases under division by `s`; if no positive exists then both contain a zero-gain vector. If no far target exists the gap is undefined (`—`), not an attained far-tour zero. Strictly positive metrics are not a closed set in this normalisation. Adding the same `ε>0` to every edge of a closed-triangle optimum and renormalising preserves locality and tends to the optimum, so the closed value is the supremum for positive metrics. For K6 at-most-2, all twelve targets attaining the closed bound have exact duals with a strictly slack edge coordinate, forcing that edge to be zero at equality. Thus the positive-metric supremum is not attained there. This is separate from the qualitative shift argument in T-MA-001.

## Evidence

`δ*` below means the maximum over all far targets and unit-sum costs in the stated **closed** cone. The appended verification column applies to the exact triangle maximizer on its matching **at-most** family, not to exactly-k, simple-cycle, or trail-only moves. `metric_ok` in the verifier tests triangles; positivity is stated separately.

| `n,k` at most | neighbours / far | nonnegative `δ*` | closed triangle `δ*` | integer triangle maximizer, `c(T) → c(S)` | `lpmatrix.verify_witness` on that matrix |
|---|---:|---:|---:|---|---|
| 4,2 | 2 / 0 | — | — | — | — |
| 5,2 | 5 / 6 | `1/3` | `1/9` | `01342`, `8 → 6`, positive | `local=True, optimal=False, metric_ok=True` |
| 5,3 | 10 / 1 | `0` | `0` | — | — |
| 6,2 | 9 / 50 | `2/7` | `2/17` | `013254`, `6 → 4`, has zero edges | `local=True, optimal=False, metric_ok=True` |
| 6,3 | 29 / 30 | `1/6` | `1/16` | `013542`, `10 → 8`, positive | `local=True, optimal=False, metric_ok=True` |
| 6,4 | 44 / 15 | `0` | `0` | — | — |
| 7,4 | 154 / 205 | `1/10` | `1/25` | `0135642`, `12 → 10`, positive | `local=True, optimal=False, metric_ok=True` |
| 7,5 | 266 / 93 | `0` | `0` | — | — |

The witness columns are integer scalings of exact rational primal solutions, not shifted/rounded approximations. For the K7 metric, the lexicographic upper triangle is `(1,1,3,3,3,2,2,2,4,4,3,2,2,4,3,2,2,3,2,1,1)`; exhaustive check finds unique optimum `0135642`, min neighbour gain 0. K6 `N_{≤3}` has 18 far zeros and six each at the two positive exact bound values in each cone (see per-target results). There was no random seed and no reference tour or evaluated solver. Reproduce from workspace root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 8 .venv/bin/python tsp/routes/ma_graph/exactlp.py --all
```

Add `--certificates` to emit each primal and sparse dual (including positive dual slack certs for K6 at-most-2) to stdout. [Source](../../tsp/routes/ma_graph/exactlp.py) and [compact output](../../tsp/routes/ma_graph/exactlp.json). HiGHS proposes points; exact inequalities and attained objective are checked for every target, and failure to reconstruct is an error, never a claim of zero. Metric `lpmatrix.verify_witness` is a separate tour-level witness check, not the proof of optimality of the LP value. No normalized extrema asserted here for non-distance families.

## Counterexamples

[X-MA-001](../counterexamples/X-MA-001-n5-metric-2opt-local-nonoptimal.md), [X-MA-002](../counterexamples/X-MA-002-neighbour-cone-distinguishers.md), the K7 metric above, and the [padding counterexample](L-MA-004-padding-locality.md#counterexamples). [L-MA-005](L-MA-005-cyclic-trail-threshold.md) treats the different, unrestricted one-trail question.

## Status

`proved` (2026-12-02): [AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently accepted K4/K5, all displayed K6 cases, the finite K7 thresholds, and the normalization/certificate checks. No all-`n` exactness rule for arbitrary `k` is advanced.

## Dependencies

T-MA-001 gives support restriction and cone certificates; D-MA-001 supplies balance and minimum trail length; D-MA-002 fixes move-family conventions; L-MA-004 is the replacement padding proof; L-MA-005 is the replacement trail theorem; X-MA-001/002 provide explicit counterexamples and overlay.

## Implications

Locality thresholds differ even for cost-blind neighbourhoods. Exactness is monotone under expanding a family on a fixed instance space; going to a **subfamily** cannot be justified by exactness of a superset. Sequential implementation restrictions must be audited separately.

## Correction history

Round 3 withdraws the following wording from the base version (IDs retained):

> `N_3(5)` contains all 11, so "3-opt-local" is a statement about the optimum only.

> **every far tour `T*` (there are 25 of them, `k ∈ {5,6}`) admits `λ ≥ 0` with
> `v_T − v_{T*} + Σ_{T' ∈ N_4(T)} λ_{T'} (v_T − v_{T'}) ≤ 0`**

> their decompositions are `(2,2)`, `(2,1,1)`, `(1,1,1,1)`-type pieces

> `(6, N_cyc2 …)` | sub-family of `N_4` ⇒ δ* ≤ `(6, N_4)` = 0

> its numbers (1/3 for non-metric (5,2), 0.2857 for n = 6, k = 2, …) are *not* comparable term by term with the table below.

> Every tour has exactly two edges at `n`. A neighbour `u` of `T⁺` either uses both `B`-edges
> (cost ≥ 2B) or exactly one

The K5 far complement exists and is forced by X-MA-002's overlay. There are 15 K6 at-most-4 far targets, not 25. Correct cone signs and cover test are [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md); a cyclic alternating trail of half-length 1 cannot occur. The subfamily implication was reversed. The old table's K6 at-most-2 nonmetric `1/4` is wrong (the exact maximum is `2/7`); equality vs slack under these homogeneous rows is not an explanation. The prior instrument had target/rounding and bound-verification issues; its boolean summaries were not exact proof objects. There are two new spokes in *every* enlarged tour under the old all-`B` construction; correct replacements and an explicit refutation are [L-MA-004](L-MA-004-padding-locality.md). Connectivity and actual single-trail threshold replace the earlier scope suggestions in [L-MA-005](L-MA-005-cyclic-trail-threshold.md).

## Open Questions

Does each far target on `K_8` admit a compatible fractional cover for at-most-6? Euclidean realizability of the small metric failures is a separate question (the supplied X-MA-001 matrix is not Euclidean). For normalized extrema of exactly-k/simple-cycle-only families, verify using their actual neighbourhoods before publication.

## Review Notes

[AUD-V-002](../audits/AUD-V-002-round-3-exchange-and-forcing.md) independently passed the corrected scope, checking the 30 K6 rows, 93 K7 far overlays and 800 exact fixed-target/metric-cone certificates. This is not retroactive approval of the [baseline proof](../audits/AUD-V-001-round-2-baseline.md).
