# A6 REPORT — Joint exchange, graph contraction and parameterised exact search

Round 5, block 1. Owner: A6. Date: 2026-12-03.

## Answer to Q4 in one paragraph

Contraction of two tours' common part **is** an exact low-dimensional search
(`k` = number of common segments, ports DP `O(2^k k^2)`, no decompression
error) — but it cannot be the whole answer, because the common part excludes
the optimum already at `n = 4`.  The parameter that *would* let a
multi-structure exchange decompose — the treewidth `w` of the
alternating-cycle dependency graph — is measured at `w <= 1` on 90 exact
instances, and the difference between a tour and the optimum is a **single**
alternating cycle in 76 % of them.  So the measured regime contains no
decomposition leverage, and everything A6 found is inside what LKH's
`PatchCycles`/`Gain23` and EAX's multi-cycle assembly already cover.

## Block deliverables

| task | result | record |
|---|---|---|
| 1. K8 reproduction | all six BRIEF facts reproduced from the description, with an own class-count proof; exhaustive at n=8 | E5-A6-001 |
| 2. contraction + correspondence | bijection `{R : F ⊆ R} ≅ {port-consistent orders}`, exact DP, scope statement | T5-A6-001 |
| 2b. smallest break witness | `n = 4`, strict metric, blockable gap 8 vs 10 | X5-A6-001 |
| 3. parameterised search | `O(2^k k^2)` ports DP; `w`-DP stated, disconnected case exact; honest constants | ALG5-A6-001 |
| 4. dependency-graph census | 90 exact instances: 1 cycle 76 %, `w <= 1`, 0 cut vertices | E5-A6-002 |

Code (all with selftests, all passing):
`k8_fixture.py` (21 checks), `contract.py` (7), `witness.py` (6),
`altgraph.py` (16), `psearch.py` (16), `census.py` (6).

## 1. Independent K8 reproduction (task 1)

Read the BRIEF description only; constructed the matrix from the four length
classes, *found* the partner tour from those classes (it was not given), then
enumerated all 2520 tours.

| fact | description | A6 |
|---|---|---|
| c(T) for `T = 01234567` | 108 | 108 |
| partner `S` | cost 104 | `0-5-6-3-4-1-2-7`, 104, unique optimum |
| `P = 01,14,45,05` alone | two cycles | 2-regular, 2 cycles |
| `Q = 23,36,67,27` alone | two cycles | 2-regular, 2 cycles |
| joint flip | tour, 104 | `0-7-2-1-4-3-6-5`, 104 |
| one-trail neighbours | none below 115 | 2509 neighbours, best **115**, 12 at exactly 115 |
| all other tours | >= 109 | **>= 115** (stronger); identity-based proof |
| `c(T) = 120 − 4a + e + 6h` | (not in the source) | verified on all 2520 tours |

The proof of "every other tour >= 109" is mine: with `a,e,g,h` = counts of
shared / old-only / new-only / other edges used by `U`,
`c(U) = 11a+16e+15g+21h = 120 − 4a + e + 6h`, and only two profiles
`(a,e,g,h)` can give `c < 109`: `(4,0,4,0) → 104` realised only by `S`, and
`(4,4,0,0) → 108` only by `T`.  The exhaustive scan confirms the actual next
value is 115, so the BRIEF's 109 is valid but not tight.

**Discrepancy found in the reconciliation.** The BRIEF says "no one-trail
neighbour below 115", i.e. there *are* one-trail neighbours, and there are:
2509 of them.  But the same BRIEF (and L-MA-005) uses the K8 pair as the
witness that one-trail descent *fails*.  The two statements are consistent
only because "one-trail neighbour" counts tours reachable by *a* cyclic
alternating closed trail (vertices may repeat), while the two 4-circuits
`P`, `Q` are each a **single flip leaving a 2-factor**.  The individual
circuits have **gain +2** (they lower cost) but are infeasible alone.  This
was my main misreading risk and it is resolved: the fixture is a
*connectivity* (patchability) counterexample, not a cost-gain one.

Also: "exactly two disjoint removed paths" is **not** the one-trail test.  The
two-path structure gives 996 neighbours on this fixture, while the one-trail
walk definition gives 2509; the two coincide only at `n <= 4`.

## 2. Contraction (task 2, T5-A6-001)

Contract each maximal common path of `F = T ∩ S` to a two-port object,
uncovered vertices to single-port objects.

* **C1:** `{R : F ⊆ R}` is in bijection with cyclic port-consistent orders of
  the `k` objects; exact optimum in `O(2^k k^2)`; decompression is the
  identity.  Machine-checked as *set* equality (not just equal counts) for
  n = 6..7 over all tour pairs, and optimum equality on ~400 random pairs at
  n = 6..8 including all `k <= 6` block-order brute force.
* **C2:** the model is a certified sub-neighbourhood, never a relaxation.
* **C3 / X5-A6-001:** `n = 4` strict metric `c01=c23=3`, others 2;
  `T = 0123`, `S = 0132`, `Omega(F) = {T,S}` at 10, while `0213` costs 8.

## 3. Parameterised search (ALG5-A6-001)

Complexities stated in the record.  Honest constants for the ports DP
(Python, single core):

| k | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|
| s | <1e-4 | 2e-4 | 1.4e-3 | 1.0e-2 | ~6e-2 |

Validated on K8: `k = 4` search finds 104 with exactly one feasible move;
`k = 3` gives 115 (the one-trail gap, reproduced by search rather than argued).
The treewidth-parameterised assembly is exact for the disconnected case
(a union of dependency-graph components is a closed, legal cycle set) and is
stated but not implemented for general `w`.

## 4. Census (E5-A6-002) — the deciding measurement

90 instances, n = 8..12, exact optima (`coarsen.opt_ports`, cross-checked
against enumeration at n = 8..9), incumbent = nearest-neighbour tour.

| measured | distribution |
|---|---|
| alternating cycles | 0: 10, **1: 68**, 2: 12 |
| components | 0: 10, **1: 76**, 2: 4 |
| treewidth | **0: 82**, 1: 8 |
| cut vertices | **0 in all 90** |

**Verdict:** there is no "many tiny components" regime to exploit, and no
giant interacting component either — the difference is one alternating cycle.
Decomposition is vacuous; the K8 two-component case is the union of two
positive-gain cycles, i.e. it decomposes but the answer is the whole union.

## 5. Novelty boundary (mandatory, per finding)

| finding | LKH `PatchCycles`/`Gain23`/backtracking | EAX multi-cycle assembly | what they do not reach |
|---|---|---|---|
| exact agreement sub-problem (T5-A6-001) | not attempted; patching crosses candidate edges freely | not attempted | an exact *certificate* over the locked agreement — but the agreement can exclude the optimum (X5-A6-001) |
| `k`-parameterised exact search | candidate sets + `MaxBreadth` + `PatchingC`/`NonsequentialMoveType` limits; no exact exhaustion | greedy/sampled `searchEset` + greedy `makeCompleteSol` | exhaustion with a bound over a *declared* support (DR-FUSION-001 territory, not new here) |
| `w`-parameterised assembly | no dependency-graph notion; `M` capped by `PatchingC` (LKH default `PatchingC=K`) | assembles several AB cycles, no treewidth | exact per-component optimum + optimality certificate |
| 2-component structure of K8 | `PatchCycles` handles `M >= 2` **by design** | multi-cycle assembly handles it | nothing — this is inside their competence |
| single-cycle dominance (census) | `Gain23` covers exactly this | single-AB mode covers this | nothing — no headroom found |

## 6. Standing negatives produced

1. Contraction of the common part cannot be a complete exchange algorithm
   (X5-A6-001, `n = 4`).
2. At n <= 12 with exact optima the dependency graph gives no decomposition
   leverage (E5-A6-002).
3. "Two disjoint removed paths" ≠ one-trail (E5-A6-001 evidence section);
   using it as the one-trail test under-counts from `n = 5`.
