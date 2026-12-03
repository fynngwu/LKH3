# A2 REPORT — Path-block interface matrices, min-plus merge algebra and multi-port boundary states

Round 5, route A2. Date 2026-12-03. Owner `a2`. Status: **Round-5 checkpoint**.

Code: `tsp/routes/r5_a2/` (run everything with `.venv/bin/python -m ...`).
Records: see §7. Convention: symmetric integer matrices, exact arithmetic,
distances used as given (L1 unless stated), no rounding, ties irrelevant.

---

## 0. Headline

1. **The S1/S2 coarse solver is the interface matrix + a block DP that carries
   the entrance port** (T5-A2-001, repaired AUD-V-5-001: 38, not 46). The
   `coarsen.py` compressed space (fixed internal path classes) is **not** S1.
2. **The merge is exact only on its own domain and only under contiguity**
   (L5-A2-001). The BRIEF's literal formula (ports may repeat) is a strict lower
   bound; the union's interface matrix is smaller than the merge.
3. **Merge algebra:** associative on the restricted domain / on the chain
   (balanced trees legitimate **for a fixed block order**); the block *order* is
   chosen outside the merge; distributivity over element-wise min holds
   (min-plus bilinearity); the closed iteration without the entrance port is not
   a cycle solver (L5-A2-002).
4. **Error propagation is additive, `Σ_l ε_l`, independent of tree shape and of
   port count** (L5-A2-003).
5. **Multi-port states:** the 4-port pairing-only state (3 pairings) is **not**
   closed; the closed state is the T-hull `(T, pairing)` with **10** states for
   4 ports and **76** for 6 ports (T5-A2-002). Verified against an independent
   brute force: 96 values (36 at 4 ports, 60 at 6 ports), 0 mismatches.
6. **The single-entry restriction loses**: smallest witness n=5, loss 1
   (asymmetric matrix); metric L1 witness n=8, loss 12/188 = 6.4 %
   (X5-A2-001). Multi-entry optimal tours exist and the block representation
   cannot represent them.

## 1. Spaces (the distinction that organises the whole block)

| space | definition | is the interface-matrix DP exact? |
|---|---|---|
| **S1** | every block visited in exactly one contiguous run | **yes** (T5-A2-001(1)) — this is the block-DP space |
| **S2** | blocks visited in a fixed cyclic order; no contiguity | same optimum as S1 on every metric instance tested (30/30); conjecture, refuted without the triangle inequality (X5-A2-001) |
| **ΣPATH** | as S1 but each block uses one *fixed* internal order (up to reversal) | **no** — 46 vs 38 on AUD-V-5-001 (X5-A2-002); this is `coarsen.py`'s compressed space |

## 2. The merge and its hypothesis (BRIEF item 1)

**Lemma L5-A2-001.** For disjoint `A, B`, `i ∈ A`, `j ∈ B`:

```
M_AB(i,j) = min_{p∈A\{i}} min_{q∈B\{j}} M_A(i,p) + c(p,q) + M_B(q,j)
          = min cost of a path i → A (contiguous) → B (contiguous) → j.
```

Hypotheses actually needed: (uniform) symmetric `C`; (b) `A`, `B` disjoint;
(c) **exactly one crossing edge** inside the merged path, i.e. the `A`-part and
`B`-part are vertex-disjoint and both non-empty, which forces `p ≠ i`, `q ≠ j`.
Without (c) the formula is the "walk" product `c(i,q)+M_B(q,j)` etc. and is
strictly smaller (9/9 cross pairs on an n=8 instance). The unrestricted
interface `M_{A∪B}` is ≤ the merge and strictly smaller on 4/6 cross pairs of an
n=7 instance: **the merge is not the Hamilton-path minimum of the union**.

Restoration: concatenating the two optimal paths and the crossing edge is the
identity on the tour — there is **no decompression error** (as in `coarsen.py`).
The loss is the restriction itself.

## 3. The correction of AUD-V-5-001 (T5-A2-001, X5-A2-002)

Instance and numbers:

| quantity | value |
|---|---|
| all tours | 38, tour `0-1-4-3-5-2`, block runs `(1,1)` |
| `coarsen.py`-style fixed-path classes | **46** |
| interface-matrix cyclic min-plus composition | **38** (`M_A(0,1)=6`, `c(1,4)=13`, `M_B(4,5)=12`, `c(5,0)=7`) |
| DP without first entrance port | 25 (Hamilton-path value, not a tour) |
| DP with first entrance port / explicit order enumeration | 38 |

Why 46: the `B`-run of the optimal tour is `4-3-5`, whose cost `c(4,3)+c(3,5)=12`
equals `M_B(4,5)` but is neither `c(3,4)+c(4,5)=15` nor its reversal `17`.
The coarse solver's state must therefore be the **interface matrix**, not a
stored path.

**The coarse solver (block DP).** `cyclic_dp_firstport`:

```
for f in ports(B_0):                       # first block's entrance port
  dp[(mask, b)][(q, r)] = min cost of the chain starting at f, visiting the
                         blocks of mask, ending having traversed b from q to r
  transition: enter nb at q' and leave at r'  → dp + c(r, q') + M_nb(q', r')
  close:      + c(r, f)
```

Complexity `O(ν · 2^k · k^2 · p^2)` time, `O(2^k k p^2)` memory
(`p = max_l |B_l|`, `ν = max_l |B_l|`; the outer loop is the first entrance
port). Verified against explicit order×port enumeration and brute force on 30
instances (`n = 5..8`, partitions up to 4 blocks): 30/30.

## 4. Merge algebra (BRIEF item 2) — L5-A2-002

| property | verdict | evidence |
|---|---|---|
| associative on the restricted (cross-port) domain | **yes** — equals the chain brute force; the left-nested k=4 chain over 4 blocks reproduces the chain brute force | `compute s4`: 96/96 chain port pairs (k=3), 40/40 endpoint pairs (k=4) |
| associative as a total operation on full matrices | **open** — needs the pad-and-hide device; the earlier probe was not responsive (NOTES §5) | HANDOFF P0-2 |
| commutative (values on a macro port pair) | **yes** — the merge value does not depend on which block is listed first | `compute s4` (iii) |
| distributes over element-wise min | **yes** — min-plus bilinearity in each argument | `compute s4` (iv), 2 cost functions on one block |
| closed (full-matrix) iteration = tour value | **no** — without the entrance port it is a path value (25 < 38) | T5-A2-001(4) |

**Answer to "may a balanced merge tree be used?"** Yes, for a *fixed block
order* and with the entrance port carried; the tree shape does not change the
value (associativity on the chain) nor the error bound (§5). The block *order*
is not a merge decision: it is an outer minimisation (or the DP's subset mask).

## 5. Error propagation (BRIEF item 3) — L5-A2-003

* `|Φ(M̂_A, M̂_B) − Φ(M_A, M_B)| ≤ ε_A + ε_B` per output entry, because each
  output entry is a minimum of sums with **exactly one** entry from each
  operand. Port count does **not** enter; tree shape does **not** enter; a tree
  over blocks gives `≤ Σ_l ε_l`. Verified: max |error| = 2 over 2000 random
  ±1 perturbations with `ε_A = ε_B = 1` (`compute s5`).
* Under a *uniform* shift (`+ε` on all entries of both operands) the merged value
  shifts by exactly `ε_A + ε_B` (computed). The worst case over *renderable
  symmetric per-entry sign shifts* is at least the serial bound and can exceed
  it (X5-A2-004 area; the exact optimiser was not finished — HANDOFF P0-3).
* With a 4-port state one **cannot** improve the restriction loss: the 4-port
  object is a different problem, not an approximation (X5-A2-004).
* Low-rank min-plus: the correct carried bound remains the entrywise `ε_S`; the
  cheapest correct reduction is the **span form** `max_i (M̂_i − M_i)^+` applied
  after the incoming costs are known (L5-A2-003(4)). Computing it costs `p²` per
  block, which is the same order as storing `M_S`.

## 6. Multi-port boundary states (BRIEF item 4) — T5-A2-002

* State definition: `Multiport_S(P, T, Γ)` — ports in `T` are interiors
  (degree 2), ports in `P \ T` are endpoints paired by `Γ`; all non-ports are
  used once with degree ≤ 2 (path cover).
* Verified by an independent brute force (`reference.pairing`, different
  traversal): **96 values, 0 mismatches**, 4 ports (12 instances, n = 6) and
  6 ports (4 instances, n = 8).
* T-hull sizes: `k = 2: 2`, `4: 10`, `6: 76`, `8: 764`.
* The pairing-only state (3 pairings at 4 ports, 15 at 6 ports) is **not
  closed**: "these two ports are cut" is inexpressible (X5-A2-003); even for 4
  ports through a block of size 5 a *mixed* state (`T` non-empty **and** a
  pairing) appears.
* **6 ports**: the state universe is 76, not 15 — finite and small
  (`compute s8`). Tractable per block; the DP cost rises by `(76/p²)²` per
  transition but stays `O(2^k k^2 · p^4)` — polynomial in `k` for fixed ports.
* **Does it compose exactly under merge?** The *value* composes (each fragment
  is a path cover and the merge is min over vertex-disjoint concatenations), but
  the A2 computation did **not** close the merge over T-hulls at 4 ports in
  this round (HANDOFF: measure `Multiport_{A∪B}` vs merge-composed T-hulls on the
  AUD instance).

## 7. Records

| ID | file |
|---|---|
| D5-A2-001 | `research/definitions/D5-A2-001-port-interface-and-boundary-state.md` |
| L5-A2-001 | `research/lemmas/L5-A2-001-two-block-interface-merge.md` |
| L5-A2-002 | `research/lemmas/L5-A2-002-merge-algebra-associativity-commutativity-distributivity.md` |
| L5-A2-003 | `research/lemmas/L5-A2-003-error-propagation-in-merges.md` |
| T5-A2-001 | `research/theorems/T5-A2-001-s1-exact-block-dp-and-free-port-defect.md` |
| T5-A2-002 | `research/theorems/T5-A2-002-multiport-pairing-state-and-closure-defect.md` |
| X5-A2-001 | `research/counterexamples/X5-A2-001-multi-entry-optimal-tour.md` |
| X5-A2-002 | `research/counterexamples/X5-A2-002-fixed-path-block-defect.md` |
| X5-A2-003 | `research/counterexamples/X5-A2-003-four-port-pairing-not-closed.md` |
| X5-A2-004 | `research/counterexamples/X5-A2-004-four-port-bound-insufficient.md` |
| X5-A2-005 | `research/counterexamples/X5-A2-005-non-witness-matrix.md` |

## 8. What fails / honesty

* The n=5 multi-entry witness is **asymmetric** (2 vs 1 between the two tours);
  no symmetric n=5 witness was found.
* The metric multi-entry witness is n=8; no n≤7 metric witness was established
  (search not exhaustive at n=7).
* S2 = S1 is a **conjecture** (metric only).
* Full-matrix associativity (with the pad-and-hide device) is **open**.
* The per-block **loss** `L_S` (X5-A2-004 draft) was not finalised: the quantity
  `min_{x,y∈A} Ac_{A∪B}(x,y) − Mac_A(x,y)` is not the needed one; the correct
  per-block/chain loss is postponed (HANDOFF).

## 9. Regeneration (all run before this report was written)

```
.venv/bin/python -m tsp.routes.r5_a2.selftest     # 27/27 checks passed
.venv/bin/python -m tsp.routes.r5_a2.audit_repair # 38 / 46 / 25 / 38
.venv/bin/python -m tsp.routes.r5_a2.compute      # TOTAL: 35 checks ok, 0 failed
```

`compute.py` is organised as `s1, s2, s3, s4, s5, s6, s6b, s7, s8, s9, s11`;
`s2` is the retired per-block-residual idea kept as a negative check, `s6b` is
currently vacuous (0 comparison instances — see X5-A2-003), `s10`/`s12` do not
exist. The last full run printed `TOTAL: 35 checks ok, 0 failed`.
