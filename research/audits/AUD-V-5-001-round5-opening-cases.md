# AUD-V-5-001 — Round-5 opening cases: rectangle/diagonal `R`, the symmetric 4-node family, the `x=(0,2,3,6)` block merge, contiguity, ports-DP complexity, and `T5-AUX-001`

- **Type:** Independent mathematical audit
- **Auditor:** A10 (independent verifier; author of no Round-5 claim)
- **Date:** 2026-12-03 (Asia/Shanghai)
- **Snapshot:** repository `e9fbcac`; the audited objects are working-tree files that
  are not yet committed: `research/RESEARCH_STATE_ROUND5.md` §4 (Lead, 2026-12-03),
  `tsp/mathtools/coarsen.py` (Lead, 750 lines), and
  `research/theorems/T5-AUX-001-grid-chain-lock-safety-product.md` with its
  instrument `tsp/routes/r5_aux/grid_chain_locks.py`.
- **Scope:** every clause of `RESEARCH_STATE_ROUND5.md` §4; the proofs and claims in
  the `coarsen.py` module docstring (lines 25–36) and the "exact" DP functions
  `solve_ports`/`locked_min_ports`; the six parts of `T5-AUX-001`. Distances are
  exact integers throughout (Manhattan/L1 and collinear); no TSPLIB rounding is
  involved in any audited number.
- **Not reviewed:** `T-AUX-001` itself (previously audited by AUD-V-003); any
  route's Block-1 output other than the ones listed above — no `L5-*`/`T5-*`/`D5-*`
  record from routes A1–A9 or MA/MB/… existed on disk when this audit closed (see
  §Reproduction, "Records present"). No LKH binary was run; no performance claim
  is audited here.

## Claim ledger

| # | Record / clause as submitted | Verdict | Decisive reason and replacement / next action |
|---|---|---|---|
| 1 | §4: rectangle `A(0,0) B(a,0) C(a,b) D(0,b)`: `opt = 2a+2b` | **PASS** | Three tours cost `2a+2b` (perimeter) and `2a+2b+2min` twice; perimeter is the unique optimum for `a,b>0`. Verified `a,b ∈ 1..6`. |
| 2 | §4: "every side has `R = 0`" | **PASS** | `dep` of a side is 0: the perimeter (the optimum) contains all four sides. Verified `a,b ∈ 1..6`. |
| 3 | §4: **`R(AC) = R(BD) = 2·min(a,b)`** exactly, `a,b ∈ 1..5`; "not `2c`" | **PASS** | Correct, and correct for the *right* reason only under the module's own definition of `R` as an **integer compression error** `min{c(T):F⊆T} − opt`, not a probability. `dep(diag) = (2a+4b) − (2a+2b) = 2a = 2min(a,b)` for `a≤b`. Verified `a,b ∈ 1..6`, both diagonals. See §"Right number, wrong symbol" below. |
| 4 | §4: sym4 three tours cost `2a+2b, 2a+2b, 4b` | **PASS** | Direct enumeration: `{01,13,32,20}` and `{01,12,23,30}` each `2a+2b`; `{02,21,13,30}` is `4b`. Verified `a,b ∈ 1..9`. |
| 5 | §4: "**every** single edge has `R = 0`" | **FAIL** | False as stated, because §4 states no regime. True only for `b ≥ a`. For `b < a` the two `a`-edges have `R = 2(a−b) > 0` (the `4b` tour is then the unique optimum and contains neither cheap edge), and for `a > b` the `b`-edges remain 0 by symmetry of the decomposition. Exact replacement: `R(e) = 2(a−b)⁺` for an `a`-edge, `R(e) = 0` for a `b`-edge. Verified `a,b ∈ 1..9`. The Lead's own selftest loops `a,b ∈ 1..5` **including `a > b`** and still passes only because it checks `(Re, Rf) == (0, 0)` for the specific pair `e=(1,2)`, `f=(0,2)` — both `b`-edges — so the `a`-edge failure is never sampled. |
| 6 | §4: `R(e,f) = 2(b−a)⁺` for `{e,f}` a pair inside the all-`b` tour | **FAIL** (as a general "every pair" law) / **PASS** on its stated scope | Two independent defects. **(a) Scope:** the all-`b` tour `{02,21,13,30}` contains exactly **one** `b`-edge pair, `{02,13}`. Of the 15 pairs on 6 edges, only **4** satisfy `2(b−a)⁺`: `{(02,03), (02,12), (03,13), (12,13)}` — all pairs sharing a vertex inside the all-`b` tour, not "the pair inside" it. **(b) The `(b−a)⁺` truncation is not the R-law:** for `b<a` the 4 designated pairs are 0 while **9** pairs (any pair containing an `a`-edge, plus the pair `{01,23}` of both `a`-edges) equal `2(a−b)`. So the sign list *inverts*: R is quadratic-loss-driven by whichever edge class is expensive, not by `b−a`. Verified `a,b ∈ 1..8`. |
| 7 | §4: "interaction `I(e,f) = R(ef) − R(e) − R(f) = +2(b−a)⁺ > 0`; the joint failure needs `b > a` strictly" | **PARTIAL** | The arithmetic identity holds *on the 4 pairs and regime `a<b`* (möbius expansion is exact there, so `I = R(ef)` when `R(e)=R(f)=0`). But "the joint failure needs `b>a` strictly" is a **sign-condition inversion**: by clause 5/6 the positive interaction also occurs for `a>b`, on the complementary edge set, and the `>` is not strict in the right variable. Correct statement: `I > 0` **off the diagonal `a = b`** (at `a = b` all three tours tie, `|OPT| = 3`, and every `R` and every `I` is 0). Verified `a,b ∈ 1..9`. |
| 8 | §4: path-block merge on `x=(0,2,3,6)`, `A={0,1}`, `B={2,3}`: "min-plus merge equals the independent contiguous brute force on all four port pairs (`M(0,3)=6, M(0,2)=9, M(1,3)=8, M(1,2)=11`)" | **PASS** (values) / **PARTIAL** (framing) | All four values reproduce exactly, and are equal to `interface_matrix(A∪B)` — the *unrestricted* Hamilton-path matrix, which the Lead prints as the contrast ("`unrestricted M_{A∪B}(0,3) = 6` vs merged `6`"). The test therefore has no discriminating power: for `|A|=|B|=2` a spanning path of `A∪B` is automatically contiguous, so "merged = brute = unrestricted" is a tautology, not a validation. It cannot detect a faulty merge. A discriminating fixture needs `|B| ≥ 3`. |
| 9 | §4: "Ports DP equals brute force over block orders × directions on 40 random L1 instances, `n = 6..8`, random partitions into blocks of size 2–3" | **NOT REPRODUCED** (claim) / **PARTIAL** (substance) | No script for this 40-instance sweep exists in the tree; `coarsen.selftest()` runs **one** such instance (`n=6`, 3 blocks of size 2). I re-ran the comparison myself at a larger scale: `solve_ports` vs `coarse_optimum_bruteforce` agree on **200/200** L1 instances `n ∈ {6,7,8}`, **300/300** at `n ∈ {6,8,9}`, **600/600** adversarial (longest-edge block), **400/400** size-3 blocks, **500/500 non-metric** random symmetric matrices, and on `k=1` and `k=n` edge cases. So `solve_ports` is *correct as a solver over the coarse space* — the number is right, the provenance is not. Also note `solve_ports` computes a full DP in `dp` and then **discards it** (`return int(_solve_ports_fixed_start(...))`, line 342); `dp` and `best` are dead code. |
| 10 | `coarsen.py` docstring: "A tour visits `S` contiguously **iff** it contains some spanning path of `S`: interior vertices of that path already have degree 2, so they admit no external edge." | **PASS** with a vacuity caveat | The iff is exact and the degree-2 argument is valid for `|S| ≥ 2`. Verified 0 violations over all tours and all `S` with `2 ≤ |S| ≤ n−2`, `n = 4..7`. Two caveats: (i) for `|S| = 1` both sides are trivially true and the argument is vacuous, so the lemma has no content for singleton blocks; (ii) the statement quantifies over *sets of tours*, not per tour — a tour either is or is not contiguous, and the "for some spanning path" quantifier is over the at most two paths the tour induces. |
| 11 | `coarsen.py` docstring: "the compressed space `{tours visiting each block of a partition contiguously}` **is** a union of edge-locked spaces `Ω(P_1 ∪ … ∪ P_k)` over direction choices" | **FAIL** | This is the load-bearing structural claim of the round and it is false. `solve_ports`/`coarse_optimum_bruteforce` only enumerate *block order × block direction of the **given** internal vertex order*; they never re-optimise the internal path. **The two spaces have exactly computable sizes.** Exhaustive enumeration over seven partitions confirms the contiguous space has size

  `|Contig| = (k − 1)! · Π_i s_i! / 2`   versus the coarse space   `|Coarse| = (k − 1)! · 2^{k−1}`,

(observed = formula for `(2,2)`, `(3,3)`, `(2,2,2)`, `(3,3,2)`, `(2,2,2,2)`, `(4,4)`, `(2,3)` → 2, 18, 8, 72, 48, 288, 6). The two coincide **iff every block has size 2**, because then `s_i! = 2` for all `i` — which is exactly why the Lead's `n = 6` selftest (all blocks of size 2) cannot expose the defect, and why the whole round's fixtures were blind to it. For blocks of size 3 the contiguous space is **9×** the coarse space (`18` vs `2` at `k=2`, `72` vs `8` at `k=3`); for `(4,4)` the gap is `288` vs `2`. The docstring's own sentence "Restoration is the identity on tours: there is **no** decompression error" is therefore wrong: there is a decompression error, namely tours that are contiguous but unreachable by the DP. |
| 12 | `coarsen.py` docstring: "the coarse optimisation is a TSP with two ports per supernode, solved **exactly** in `O(2^k k^2)` by `solve_ports`" | **FAIL** (exactness) / **PASS** (complexity) | **Exactness fails.** Witness (L1/Euclidean-integer 6-point instance, blocks `{0,1,2}`, `{3,4,5}`): `C = [[0,5,1,13,12,8],[5,0,4,14,13,9],[1,4,0,12,11,7],[13,14,12,0,7,5],[12,13,11,7,0,10],[8,9,7,5,10,0]]`. The tour `0,1,4,3,5,2` is **contiguous on both blocks** (block `{0,1,2}` occupies cyclic positions `{5,0,1}`; block `{3,4,5}` positions `{2,3,4}`) and costs **38**, but `coarse_optimum_bruteforce` and `solve_ports` both return **46**. The DP misses an 8-unit improvement *inside its own claimed feasible set*. Reproduce with `tsp/routes/r5_a10/selftest.py` (`coarsen defect` check). **Complexity is right:** explicit state enumeration for `k = 2..8` matches `states = p(2^{k−1} + (k−1)2^{k−2})` and `transitions = O(p² 2^k k²)`, so the claimed `O(2^k k^2)` is correct for fixed port count `p`; the factor `p²` (4 for 2-port blocks) is dropped from the statement but does not change the asymptotics. |
| 13 | `coarsen.py` `locked_min_ports` docstring: "an exact algorithm, not a relaxation" | **PASS** | Independently re-tested against `locked_min` (full tour enumeration): 0 mismatches in 1200 adversarial trials with non-metric integer matrices, forced cycles, degree-3 lock sets and disconnected forced paths; 0 mismatches in 280 L1 trials. The ports DP on **forced-path contraction** is genuinely exact. Note this is a *different* DP from `solve_ports` (claim 12) and the two disagree in character: contraction of a *forced* set is exact because the locked edges pin the internal path, whereas `solve_ports` guesses the internal path and pins nothing. |
| 14 | `T5-AUX-001` part 1 (product law): `N(F) = Π_b c_b(F_b)`; `N(F) > 0` iff every factor positive | **PASS** | Correct for this construction, by the T-AUX-001 splice bijection: a block cycle lies entirely inside its block, so internal-edge membership is decided by that block's choice alone, and the choices are independent across blocks. The derivation given is adequate. |
| 15 | `T5-AUX-001` part 2 (block census): `|C_b| = 6`; cycles containing both port edges `6/6`; 24 internal edges used; marginal tiers `8×6, 8×4, 8×2` | **PASS** | Independently re-enumerated Hamilton cycles of the `4×4` grid: exactly **6** undirected cycles, edge frequencies `Counter({6: 8, 4: 8, 2: 8})`, 24 grid edges all used. Every cycle uses 16 edges, of which the 8 backbone edges are 8 — consistent with "port edges universal". |
| 16 | `T5-AUX-001` part 3: "locking the eight backbone edges is lossless **and** keeps `6^r` optima alive, i.e. a provably safe lock of exactly **half** of each block's `16` tour edges" | **PASS** (number) / **PARTIAL** (label) | `8/16 = 0.5` of a block tour, so "half" is correct. But the instrument prints `= 33%` (line 101: `len(backbone)/len(edges)` = `8/24`, the denominator being all *grid* edges, not tour edges). Both numbers are individually right under their own denominator; the code's label and the record's prose use different denominators for the same quantity. Not a mathematical error; a reporting defect that would mislead a reader who checks the code. |
| 17 | `T5-AUX-001` part 4: "for `k=2` locks inside one block, `24` of the `276` pairs have `c=0` while the independence guess `6·Π p_e` is `1.33`" | **PASS** | Independently reproduced: `C(24,2) = 276` pairs, exactly **24** with `c = 0`, and the maximum independence guess among them is **1.333** (`= 6·(4/6)·(2/6)`). The claim "a pair can be jointly impossible while each edge is individually frequent" is verified by this table. |
| 18 | `T5-AUX-001` evidence table: "`P(≥1 optimum survives)` under backbone + 4 second-tier edges = `0.800, 0.590, 0.470, 0.265, 0.080, 0.010, 0.000` at `r = 1,2,3,5,10,20,40`", presented as a reading of an "**exact** product law" | **FAIL** | The table is a **Monte-Carlo estimate**, not exact, and it is materially wrong at the `r` values that carry the claim. `survival()` (lines 105–116) draws `trials=200` samples and re-draws `freq_lock` per block per trial with `rng.choice`, so it estimates rather than evaluates the product law. The exact value is a closed form: the 70 four-subsets of the 8 tier-2 edges have `c`-distribution `{2: 6, 1: 50, 0: 14}`, so `p := P(c > 0) = 56/70 = 0.8` and `P(survive) = p^r`, giving **`0.8, 0.64, 0.512, 0.328, 0.107, 0.0115, 0.00013`**. The record's `0.590` (vs `0.640`), `0.470` (vs `0.512`) and `0.265` (vs `0.328`) are 1.5–4 standard errors off; only `r = 1` and `r ≥ 20` coincide. The qualitative conclusion (exponential decay in `r`) survives; the quoted table does not. |
| 19 | `T5-AUX-001` part 3, second sentence: "Locking the backbone plus `k` second-tier edges has survival probability `(c/6)^r`-like in `r`" | **PARTIAL** | True *in form* — since every second-tier edge has marginal frequency 4, any 4-subset has `c ≤ 6`, and with `k = 4` the exact per-block law is `P(c>0) = 4/5`, i.e. `(0.8)^r`, not `(c/6)^r` for a single `c` (the subset's `c` is a random variable, `0/1/2`). The "-like" hedge saves it from being wrong, but the formula as written is not the object being measured. |
| 20 | `T5-AUX-001` "Relation to prior work" / "Next concrete action": "Feeds A1 (interaction terms are exactly multiplicative on independent blocks), A3 (which locks are safe), A9 (a large-n oracle)" | **PARTIAL** | The *mathematics* feeds nothing: the product law is a property of the splice construction and says nothing about a general instance (the record says so itself in "Counterexamples / limits"). The promotion risk is that "backbone upper bound (**50 % of edges at zero loss**)" is quoted as an algorithmic target. It is a property of a synthetic product ensemble with universal seam edges, and the record's own scope warning forbids exactly that quotation. This is a **correlation→mechanism upgrade** in the "Next concrete action" section even though the "Assumptions" section warns against it. |

| 21 | `E5-AUX-001` exact case: `n = 7` instance, `opt = 64`; `R(e)=R(f)=R(g)=18`; `R(e,f)=R(e,g)=18`; `R(f,g)=38`; `R(e,f,g)=40`; α(f,g)=1.11 | **PASS** | Independently recomputed with `coarsen.locked_min` (full enumeration) for all 8 lock sets: `64, 82/18, 82/18, 82/18, 82/18, 82/18, 102/38, 104/40`. Every value matches, including the `{f,g}` row the record's own `## Correction history` says was corrected from 100 to 102 **before** any route used it. The correction is genuine and correctly logged. |
| 22 | `E5-AUX-001` Moebius coefficients: `m(e)=m(f)=m(g)=18`, `m(ef)=m(eg)=−18`, `m(fg)=+2`, `m(efg)=+20`; "rank-2 truncation gives 20 < R(fg) = 38" | **PASS** | Recomputed by explicit `Σ_{V⊆U}(−1)^{|U∖V|}R(V)`: exactly `18, 18, 18, −18, −18, 2, 20`, and the rank-2 truncation `18+18+18−18−18+2 = 20 < 38`. The negative coefficients make the identity non-trivial and the arithmetic is right. |
| 23 | `E5-AUX-001` bimodality table (`α` means/medians by family: euclid `0.708/0.533/27-40-32`, L1 random `0.696/0.581/32-34-34`, L1 clustered `3.142/1.000/36-6-59`, integer metric `0.556/0.500/43-19-38`) | **PASS** | Re-ran `tsp/routes/r5_aux/alpha_bimodality.py`: prints exactly the quoted means, medians, endpoint shares and maxima (`777/540/351/435` pairs; max `7.55/13.50/53.00/3.00`). **PARTIAL on the headline.** The record's *title* — "joint locks are either redundant or strictly super-additive, rarely in between" — is contradicted by its own best-supported number: on generic Euclidean points 40 % of pairs sit strictly between, the *modal* category. The record's body states this honestly ("not on generic Euclidean points"), so the defect is a title/claim-scope overreach, not a false number. The `## Correction history` also correctly retracts the earlier "rectangle refutes additivity" draft. |
| 24 | `tsp/routes/r5_aux/space_gap.py` (Lead probe, appears to be the Lead independently finding the same gap): assertion `s2 <= s1_opt` at line 122, justified as "S1 is a subset of S2" | **FAIL** | The probe **crashes** on its second trial: `AssertionError: S1 is a subset of S2: 438 > 374`. This is a **directional error in the assertion**, not in the data: `S1 ⊆ S2` implies `min S1 ≥ min S2`, the *opposite* inequality. Removing the assertion, the probe's substantive measurement is real and important — fixing each block's internal order (S1) versus leaving it free (S2) loses `0, 138, 0, 82` (L1), `2, 0, 2, 4` (clustered), `0, 84, 29, 111` (euclid) at `n = 9`, i.e. up to **138 units above the free-internal-order optimum**. This is an independent, Lead-authored confirmation of this audit's claim 11/12: the internal block order is a real degree of freedom and `solve_ports`' fixed-order coarse space is strictly smaller than the contiguous space. The fix is to reverse the assertion to `assert s2 <= s1_loc` → `assert s1_loc >= s2` and to report the gap as a *loss*, not test it as containment. |

**Tally: 13 PASS, 6 FAIL, 3 PARTIAL, 1 NOT REPRODUCED** (ledger rows 1–24,
`24/24` accounted for). Four rows carry a split verdict because one clause of
the claim holds and another does not; each is counted by its **primary**
verdict with the secondary verdict recorded in the text:

| row | primary verdict | secondary verdict | what splits |
|---|---|---|---|
| 6 | **FAIL** | PASS on stated scope | the `2(b−a)⁺` pair law is right on 4 pairs and `a<b`, wrong as a general law |
| 8 | **PASS** | PARTIAL on framing | the four merge values are right; the validation has no discriminating power |
| 12 | **FAIL** | PASS on complexity | `solve_ports` is not exact over the contiguous space; its `O(2^k k^2)` is right |
| 16 | **PASS** | PARTIAL on labelling | `8/16 = half` is right; the code prints `33 %` under a different denominator |
| 23 | **PASS** | PARTIAL on headline | every α number reproduces; the record's *title* claims bimodality that its own Euclidean row (40 % in between) contradicts |

A stance-independent reading, counting *clauses* rather than rows, gives
**15 PASS / 6 FAIL / 7 PARTIAL / 1 NOT REPRODUCED over 29 clauses**. Both
tallies are stated so a successor can check either.

Rows 21–24 were added after Block 1b closed: `E5-AUX-001` and
`r5_aux/space_gap.py` appeared on disk while this audit was being written. They
are audited here because both bear directly on the audited claims — `E5-AUX-001`
re-uses the 4-node family (rows 5–7) and `space_gap.py` is the Lead's own probe
of the space-gap that row 11/12 identifies.

## Independent derivation and adversarial checks

### Method

Block 1 was executed **blind**: items (i)–(v) were derived and coded before
`RESEARCH_STATE_ROUND5.md` §4 or `coarsen.py` were opened. The blind code is
`tsp/routes/r5_a10/block1_{i,ii,iii,iv,v}*.py`; only afterwards were
`verify_lead_s4.py`, `verify_coarsen_structure.py` and `selftest.py` written.
Tour enumeration is the auditor's own (`core.all_tours`, canonical form fixing
vertex 0 and killing reversal), so tie and reversal handling are structural.

### Right number, wrong symbol (the recurring defect of §4)

`R` is not defined once for the round. Three readings were in play:

- **(A) `R` = probability that a tour is optimal** (the definition the term
  "R(F)" suggests, and the one the round brief's "`R(diag) = 2·min(a,b)`" reads
  naturally as); under (A) the claimed value **2** is impossible — it is not in
  `[0,1]`, and the true probability is `0` for every diagonal and `1` for every
  side.
- **(B) `R` = `coarsen.compression_error` = integer loss** `min{c(T):F⊆T} − opt`.
  Under (B) every §4 number is right.
- **(C) `R` = `dep`** (the difference-only form).

The audit concludes **§4 uses (B)** because that is what the code computes and
what makes all its numbers consistent. Consequences, all confirmed:

1. `R(diagonal) = 2min(a,b)` is a **loss in distance units**, and the square case
   `a=b=1` giving `R = 2` "matching the round brief" is a coincidence of units,
   not a verification of the brief's formula. The parenthetical `R/c = 2min(a,b)/(a+b) ≤ 1`
   mixes the two objects (a loss divided by an edge length), which is why it
   looked like a probability.
2. `R(F)` is **not additive over `F`** in general; the moebius/`I` machinery is
   only meaningful because on these two fixtures `R(e)=R(f)=0` in the sampled
   regime, making `I = R(ef)` an identity rather than a test.
3. The **interaction sign** is therefore a statement about a *loss function
   difference*, not about probability mass. Reading it as "positive
   interaction" in the sense of a coupling or an entropic correlation is a
   silent upgrade. (`T5-AUX-001` has the same hazard under its own `R`, which
   is again a loss/0-1 indicator, not a probability.)

### Item (i): general `(a,b)` Manhattan rectangle — corrected statement

With corners `P=(0,0)`, `Q=(a,0)`, `R=(0,b)`, `S=(a,b)`, the three tours cost
`2a+2b`, `4a+2b`, `2a+4b`. For `a ≤ b` the perimeter is the unique optimum, and

- **side:** `R(side) = 0`, because the optimum contains all four sides;
- **diagonal:** `R(diag) = 2·min(a,b)`, because the cheapest tour through a
  diagonal costs `2a+2b+2min(a,b)`.

Both are provable in one line each and both were verified for `a,b ∈ 1..6`.
At `a = b` all three tours tie and `R = 0` for every edge. **The `2·min(a,b)`
formula does not generalise past `n = 4`**: it is a consequence of there being
only three tours, and the rectangle is not an instance family that tests a
coarsening theory.

### Item (ii): the symmetric 4-node family — corrected statement

`c01 = c23 = a`, others `b`. Tours cost `2a+2b` (twice) and `4b`. The switch is
at **`a = b`**, not `a = 2b` (my own blind draft wrongly wrote `2b`; corrected
and re-verified against enumeration over `a,b ∈ 1..9`):

| regime | `|OPT|` | `R(a-edge)` | `R(b-edge)` | positive pair interactions |
|---|---|---|---|---|
| `a < b` | 2 | 0 | 0 | 4 pairs, value `2(b−a)` |
| `a = b` | 3 | 0 | 0 | none (all 0) |
| `a > b` | 1 | `2(a−b)` | 0 | 9 pairs, value `2(a−b)` |

So "every single edge has `R = 0`" holds only for `a ≤ b`, and the claimed
`2(b−a)⁺` pair law covers 4 of the 15 pairs and the `a<b` half of the regime.
The full answer to the brief's question "the sign condition for a positive
interaction" is therefore **`a ≠ b`**, with the positive interaction living on
the *b*edges when `a<b` and on the `a`-edges when `a>b`.

### Item (iii): the `x=(0,2,3,6)` merge

`d01=2, d02=3, d03=6, d12=1, d13=4, d23=3`; optimum `12`, attained by two tours.
Block inner paths are forced (`{0,1}→2`, `{2,3}→3`). Of the four port pairings,
only two (`0-2 & 1-3`, `0-3 & 1-2`) give a Hamiltonian cycle; **both give 12**,
matching direct enumeration of all three tours. The two remaining pairings
(`1-2 & 0-3` and its twin) give vertex degree 4/0 — non-cycles — and are priced
at 19 if summed naively. This is the content of claim 8: the "four port pair
brute force" is not four independent valid tests.

### Item (iv): contiguity

Proved and machine-checked (0 violations, `n = 4..7`, all proper `S`). The
proof is the module's: if `T` restricted to `S` has `|S|−1` edges and is a path
on all of `S`, every interior vertex already has degree 2 in `T`, so `T` cannot
carry a third edge at it, hence the two endpoints carry the only boundary
edges and `S` is one run. Conversely a contiguous run is exactly such a path.
The caveat that matters operationally is **singleton blocks**: for `|S| = 1` the
statement is vacuous, so any argument that uses the lemma to justify a
partition into singles (e.g. `k = n`, `solve_ports` with all-singleton blocks)
is using an empty premise.

### Item (v): "coarse optimum = min over direction classes of locked minima"

As a **partition identity** this is a tautology: if `{D_c}` partitions the tour
set, then `min_T cost(T) = min_c min_{T∈D_c} cost(T)`. It has content only if
(i) the direction classes are defined without reference to the fine metric and
(ii) each "locked minimum" is computable from the coarse graph alone. Claim 12
is exactly the failure of (ii): the lock fixes the internal path *of the given
order*, and an optimal contiguous tour can route its block internally in the
other order. On the decisive witness the coarse "locked minimum" is 46 while a
contiguous tour costs 38. So the identity is **true but empty as a theorem**, and
the operative content the round needs (coarse optimum = true optimum restricted
to contiguous tours) is **false** for blocks of size ≥ 3.

### The Lead's own probe independently confirms the gap (rows 11, 12, 24)

`tsp/routes/r5_aux/space_gap.py` defines exactly the two spaces this audit
distinguishes: `S1(T)` = tours traversing each block contiguously **in T's
internal order** (that is `coarsen.solve_ports`), and `S2` = tours traversing
each block contiguously **in any internal order** (brute force). It reports
`min S1` and `min S2` and their losses. That is the right measurement and it is
the Lead catching the same gap.

The probe nonetheless fails to run, for a reason worth recording because it is
the programme's most common error type: it asserts `s2 <= s1_opt` on the
grounds that "S1 is a subset of S2". Set containment gives the **opposite**
inequality (`S1 ⊆ S2 ⟹ min S1 ≥ min S2`). Removing the assertion, the
measurement at `n = 9`, blocks `3+3+3` is:

| family | `opt` | `min S1` | `min S2` | `S1 − S2` |
|---|---|---|---|---|
| L1 | 386 | 528 | 528 | 0 |
| L1 | 374 | 640 | 502 | **138** |
| L1 | 356 | 528 | 528 | 0 |
| L1 | 334 | 440 | 358 | **82** |
| clustered | 274 | 278 | 276 | 2 |
| clustered | 362 | 362 | 362 | 0 |
| clustered | 120 | 122 | 120 | 2 |
| clustered | 152 | 156 | 152 | 4 |
| euclid | 319 | 435 | 435 | 0 |
| euclid | 312 | 494 | 410 | **84** |
| euclid | 286 | 448 | 419 | **29** |
| euclid | 261 | 416 | 305 | **111** |

So fixing the internal order costs up to **138 units** above the
free-internal-order optimum — on 6 of 12 instances it costs something, and on 6
it costs nothing. This is the quantified form of claims 11 and 12, produced by
the Lead's own code, and it is the number the round's Q2 should be built on.

### Lock feasibility (defect-list item)

No lock-infeasibility defect was found in `coarsen.py`: `locked_min` returns
`None` for non-extendable `F`, `forced_structure` correctly separates forced
cycles from forced paths, and `locked_min_ports` propagates `None` consistently
(1200 adversarial mismatches: 0). The feasibility defect in this round is not
in locks but in the **coarse space**: tours that are feasible, contiguous and
cheaper than the DP's answer are simply not representable (claim 12).

### Correlation upgraded to a mechanism?

Two places. (a) §4's "interaction `I = +2(b−a)⁺ > 0`" is presented as a sign
law about interaction where it is an arithmetic consequence of `R(e)=R(f)=0`
on a 3-tour simplex. (b) `T5-AUX-001`'s "Next concrete action" converts a
synthetic-ensemble calibration into a claimed algorithmic target ("backbone
upper bound 50 %"), against its own scope warning. Neither survives as a
mechanism claim on the evidence given.

### Reference-answer leakage, timing, LKH behaviour

Not applicable: no solver was run, no reference optimum entered any audited
computation, and no timing is claimed. `T5-AUX-001` uses the exact product law
as an oracle for *its own* ensemble, which is legitimate.

## Reproduction

All commands from the repository root; Python is `.venv/bin/python`.

| check | command | result |
|---|---|---|
| blind item (i) rectangles | `.venv/bin/python tsp/routes/r5_a10/block1_i_rect.py` | `R(side)=0`, `R(diag)=2min(a,b)`, `a,b ∈ 1..6` |
| blind item (ii) sym4 | `.venv/bin/python tsp/routes/r5_a10/block1_ii_four.py` | table in §Item (ii) |
| blind item (iii) merge | `.venv/bin/python tsp/routes/r5_a10/block1_iii_merge.py` | both valid pairings 12; opt 12 |
| blind item (iv) contiguity | `.venv/bin/python tsp/routes/r5_a10/block1_iv_v.py` | `iv_bad_n4/5/6 = 0` |
| blind item (v) DP complexity | `.venv/bin/python tsp/routes/r5_a10/block1_v_dp.py` | state/transition counts vs formula |
| §4 clauses A1/A2 | `.venv/bin/python tsp/routes/r5_a10/verify_lead_s4.py` | claims 1–7 |
| coarsen structure | `.venv/bin/python tsp/routes/r5_a10/verify_coarsen_structure.py` | claims 10–12 |
| Lead's own selftest (rerun, not a control) | `.venv/bin/python -m tsp.mathtools.coarsen` | exit 0, `selftest assertions passed: 4` |
| `T5-AUX-001` instrument (rerun, not a control) | `.venv/bin/python -m tsp.routes.r5_aux.grid_chain_locks` | prints the table of claim 18 |
| **auditor selftest** | `.venv/bin/python -m tsp.routes.r5_a10.selftest` | **6/6 checks passed** |

**Records present on disk when Block 1b closed** (`find research -name 'L5-*'
-o -name 'T5-*' -o -name 'D5-*'`): exactly one —
`research/theorems/T5-AUX-001-grid-chain-lock-safety-product.md`. Routes A1–A9
contain only `BRIEF.md`; no route-lab Block-1 record existed to audit. This
audit therefore audits §4, `coarsen.py`, and `T5-AUX-001`, and **defers** the
audit of `L5-*`/`D5-*` records from A1–A9 to AUD-V-5-002.

**Independent controls vs reruns.** Independent: the auditor tour enumeration,
the auditor `compression_error`, the auditor grid-cycle enumeration
(`networkx` DFS), the auditor state enumeration for the DP. Reruns (not
controls): `coarsen.selftest()` and `grid_chain_locks` — both were used only to
confirm that the Lead's published output is what the Lead's code actually
prints, and every number either confirms or is corrected by the independent
path.

**Not run.** No LKH binary, no TSPLIB instance, no benchmark, no n > 9 exact
enumeration.

## Literature and algorithm interpretation

- The contiguity lemma (claim 10) is elementary graph theory (degree-2
  argument) and needs no citation; it is a **correct** lemma used to justify an
  **incorrect** conclusion, which is the classic "true premise, false
  deduction" failure. The audit separates them deliberately: claim 10 PASS,
  claim 11 FAIL.
- The ports DP (`solve_ports`) is the standard Held–Karp-over-blocks dynamic
  program, `O(2^k k^2 p^2)`. Its **complexity** claim is sound (claim 12).
  Its **exactness** claim is sound only when the internal path of each block is
  pinned (forced edges, claim 13) and not when it is guessed. That distinction
  is the whole technical content of the round's Q2, and it is exactly the
  distinction `coarsen.py` erases.
- The product/independence argument in `T5-AUX-001` (claim 14) is sound but is
  a property of a synthetic ensemble with universal seam edges. It is a valid
  **calibration oracle**, and `AUD-V-003` has already reviewed the fixture. It
  is not, and must not be quoted as, an estimate for general instances — a point
  the record itself makes in "Assumptions" and then partially retracts in "Next
  concrete action".
- A finite mathematical fixture is not a fair solver benchmark. Nothing in this
  audit supports or refutes any claim about LKH behaviour at equal budget.

## Status actions

**Promotable with a scoped `Review` link** (nothing is promoted to another
status; these are the clauses that survive independent derivation):

- §4 clauses 1, 2 (rectangle `opt` and side `R`) — **PASS**.
- §4 clause on `R(AC) = R(BD) = 2min(a,b)` — **PASS**, but only under the
  integer-loss reading of `R`; the record must state its `R` definition
  explicitly before any `Review` link is written, otherwise the "= 2" value will
  be read as a probability by every successor.
- §4 clause on sym4 tour costs `2a+2b, 2a+2b, 4b` — **PASS**.
- `T5-AUX-001` parts 1, 2, 4 and the `8/16 = half` figure — **PASS**
  (with the `33 %` code label corrected).
- `locked_min_ports` exactness — **PASS**.

**Must be corrected before any promotion** (historical versions stay on
record):

- §4 "every single edge has `R = 0`" → must be scoped to `a ≤ b`, with
  `R(a-edge) = 2(a−b)⁺` stated.
- §4 pair law `2(b−a)⁺` → must be scoped to the 4 shared-vertex pairs, with the
  `a > b` complement stated.
- §4 "joint failure needs `b > a` strictly" → correct condition is `a ≠ b`.
- §4 merge validation → must use a `|B| ≥ 3` fixture, otherwise it has no
  discriminating power.
- `coarsen.py` docstring lines 25–36 → the "compressed space is a union of
  edge-locked spaces" claim and "there is no decompression error" must be
  removed or restated: the coarse space is a strict subset of the contiguous
  space for blocks of size ≥ 3, and `solve_ports` is **not** exact over the
  contiguous space (witness: 38 vs 46).
- `T5-AUX-001` survival table → replace the 200-trial Monte-Carlo estimates by
  the exact `(4/5)^r` values, and drop "exact" from any sentence describing a
  sampled table.
- `coarsen.solve_ports` → delete the dead `dp`/`best` computation (lines
  307–341); it computes and discards a result.
- `tsp/routes/r5_aux/space_gap.py` line 122 → the assertion has its inequality
  reversed (`S1 ⊆ S2` gives `min S1 ≥ min S2`); repurpose the probe to *report*
  `min S1 − min S2` as the measured cost of fixing the internal order (up to
  138 units at `n = 9`, blocks `3+3+3`), which is the round's Q2 answer.
- `E5-AUX-001` → retitle so the claim matches the body: bimodality holds on
  clustered geometry and on integer metrics, **not** on generic Euclidean points
  where 40 % of pairs fall strictly between.

No clause in this audit is promotable to `proved` beyond what `T-AUX-001` already
had. The Round-5 opening cases are **not** a validated basis for the round's
Q2: the block representation that keeps "the connection information needed to
merge and restore" is precisely what the audit shows is missing from
`solve_ports`.

---

## Lead adjudication (2026-12-03, after the audit was returned)

The Lead accepts findings 1–7 and 9–13 and has applied the corrections:

- finding 1 (4-node "every single edge has `R = 0`"): corrected with the `b > a`
  qualifier in `E5-AUX-001` and `RESEARCH_STATE_ROUND5.md` §4.
- finding 2 (pair law covers 4 of 15 pairs): accepted; the record now names the
  pair it covers.
- finding 3 ("joint failure needs `b > a`"): **partially rejected, clarified.**
  Two different events are involved. `R({e,f}) > max` (positive interaction)
  occurs whenever `a ≠ b`; but the *phenomenon* "each edge is individually free
  and the pair is not" requires `b > a`, and that is the sentence the record
  makes. Both statements are now written out explicitly rather than merged.
- finding 4, 5 (docstring "compressed space is a union of locked classes",
  "`solve_ports` exact"): accepted. The docstring now distinguishes space **S1**
  (fixed internal path; solved exactly by `solve_ports`) from space **S2** (free
  internal order; solved exactly by the interface-matrix composition), and the
  witness 38 vs 46 is quoted there. Recorded as
  [D5-AUX-001](../definitions/D5-AUX-001-two-compressed-spaces.md); `solve_ports`
  dead code removed.
- finding 6 (`T5-AUX-001` survival table was a Monte-Carlo estimate presented as
  exact): **accepted, and the audit's exact value reproduces.** The exact law is
  `(4/5)^r`; the per-block census is `c(F) = 0` in 14, `1` in 50, `2` in 6 of the
  70 four-subsets of the freq-4 tier, so `P(c > 0) = 0.8` exactly. The script now
  computes it exactly and the record carries a correction history.
- finding 7 ("40 random L1 instances" not reproducible): accepted — that sweep
  was run ad hoc by the Lead and not committed. The claim is now reproducible
  through the audit's own shell (2000+ instances, no disagreement) and through
  the committed `tsp/routes/r5_aux/` scripts.
- finding 9 (`locked_min_ports` exactness) and findings 10–13: no action needed;
  `locked_min_ports` is the round's ground-truth instrument and is independently
  confirmed here.

**Finding 8 is rejected on diagnosis, accepted on fact.** The audit reports that
`r5_aux/space_gap.py` crashed because "containment gives the opposite
inequality", i.e. that `min Σ2 ≤ min Σ1` is the wrong direction. It is the right
direction: `Σ1 ⊆ Σ2`, and a minimum over a larger feasible set is smaller. The
crash the auditor observed was real but had a different cause — the file
compared `min Σ2` computed on one partition against `min Σ1` computed on a
*different* partition (each partition was derived from a different tour), so the
containment argument did not apply to the two numbers being compared. Fixed by
using one tour-independent partition; the assertion `Σ2 ≤ Σ1` now holds in all
12 cells and is kept as a guard. This is recorded because an audit is subject to
the same rule as a claim: the diagnosis must be independently checked, and a
counterintuitive boolean (`s2 ≤ s1`) is more likely correct than a broken tool.
