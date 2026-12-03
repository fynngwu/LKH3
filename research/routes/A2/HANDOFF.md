# A2 HANDOFF — next block for route A2

Status at handoff: checkpoint round-5, 2026-12-03. Everything in
`REPORT.md` is reproducible from:

```
.venv/bin/python -m tsp.routes.r5_a2.selftest       # 27/27 checks
.venv/bin/python -m tsp.routes.r5_a2.audit_repair    # AUD-V-5-001 repair numbers
.venv/bin/python -m tsp.routes.r5_a2.compute         # every quoted number
```

Code map (`tsp/routes/r5_a2/`):

| file | content |
|---|---|
| `core.py` | interface matrices (Held–Karp + perm), merge, `path_cover_states` (T-hull), `multiport_simple_closed`, `naive_walk_product`, `solve_ports_dp`, `solve_ports_brute` |
| `reference.py` | independent brute force: `interface`, `pairing`, `contiguous` (no shared code with core) |
| `algebra.py` | merge on full matrices, extension, associativity/commutativity checks, error propagation |
| `merge3.py` | three-block chain restriction (parenthesisation tests) |
| `cycles.py` | `cyclic_dp` (no entrance port — the defect), `cyclic_dp_firstport` (exact), `cyclic_composition`, `cyclic_bruteforce` |
| `paren.py` | `by_orders` (independent exact solver), `restricted_values` (**broken** — see P0) |
| `audit_repair.py` | AUD-V-5-001 report |
| `witness.py` | multi-entry witness family |
| `compute.py` | all sections s1..s11 (s1, s3, s4, s5, s6, s6b, s7, s8, s9, s11 verified this round) |
| `probe_assoc.py` | quick associativity probes (scratch; not a test) |

## P0 — finish or fix

1. **`paren.restricted_values` is wrong** (it raises `KeyError` on the audit
   instance). It was meant as the "restrict the interface matrix and merge"
   alternative to `by_orders`. `by_orders` is correct and independent; delete
   `restricted_values`/`by_restriction_dp` or repair them. This blocks the
   associativity question below.
2. **Associativity of the full-matrix merge (L5-A2-002 §B, open).** Needed
   experiment: the *pad-and-hide* device. Pad block `D` with clones `D'` at
   distance 0 from `D`; any optimal matrix entry `M̂_{AB}(x, y)` (with
   `y ∈ B`, not on the block boundary) can be realised as the interface value
   of `AB ∪ D'` on `(x, y')` with `y' ∈ D'`; therefore
   `E(E(A,B),C)` vs `E(A,E(B,C))` can be compared on the same vertex set.
   Expected: not associative; the defect is "one port used twice". The previous
   probe found no counterexample but was **not responsive** (it compared 0
   discriminating patterns) — do not trust it.
3. **`algebra.error_propagation_exact`** implements the *renderable symmetric*
   per-entry shift model heuristically (the true worst case needs an optimiser
   over `2^{|A||B|}` sign matrices). The *serial* bound `ε_A + ε_B` is proved
   (L5-A2-003(1)); the model question of whether the worst case over
   renderable symmetric matrices is `ε_A + ε_B` is FIXME-verified only
   numerically (bound ≤ 12 found on n=6 examples). Either prove that a
   symmetric renderable shift cannot move the minimiser beyond enforcing the
   owner's `+2ε` per-entry bound, or retract the "attained" claim.

## P1 — the next mathematics (ordered by value)

1. **Close the merge over T-hulls at 4 ports (the BRIEF's item 4 headline we
   did not finish).** Define, for two blocks, the merge

   ```
   Multiport_{A∪B}((x1,x2), σ) = min over how the two fragments
     (A-fragment on (x1,x2), B-fragment on (y1,y2)) are joined by two edges
     = min_{u ∈ {x1,x2}^?} ...   (each joins one A-port to one B-port)
   ```

   and check on the AUD-V-5-001 instance split as `{0,1,2} | {3} | {4,5}`
   whether the merged 4-port state (composed from 4-port states of `{0,1,2}`,
   `{3}`, `{4,5}`) reproduces the true 4-port state of `{0..5}`. If it does,
   the T-hull composes and multi-entry boundaries are representable; if not,
   produce the smallest failing instance. **This is the decisive computation
   for the whole multi-port line.** Code hooks: `core.path_cover_states`
   (ground truth), `core.perfect_matchings`.

2. **Is the T-hull exact on tours?** X5-A2-004 shows a 4-port state below the S1
   optimum; the question is whether a block-DP whose state is the T-hull at
   *every* boundary (ports = 2 per crossing, i.e. 4 in / 4 out) reproduces the
   unrestricted tour optimum on small n (≤ 7). Expected cost: enumerate tours
   by their block-crossing pattern. This turns "the block representation loses"
   (X5-A2-001) into "the block representation with 4-port states costs how much
   memory, and is exact or not".

3. **Smallest metric multi-entry witness.** We have n=8 (L1, loss 12/188).
   Exhaustive at n=7 needs ~ 5·10^5 metric integer matrices × 360 tours —
   feasible in one CPU-hour if restricted to structured families
   (two clusters + distance-0 duplicates). Deliverable: either n=7 witness or
   the statement that n=8 is minimal for L1.

4. **6-port composition.** The T-hull for 6 ports has 76 states; verify that a
   6-port block that is crossed three times composes (same construction as 1).
   Cost: `76^2` per join; feasible at n ≤ 8.

5. **Retire `paren.restricted_values` and the "per-level loss" idea.** S2 of the
   BRIEF (min over `x,y ∈ A` of `Ac_{A∪B}(x,y) − Mac_A`) is **not** the right
   loss: the interface matrix is already the exact object; the loss is
   `F* − opt` (X5-A2-001), not a per-block residual.

## P2 — for the Lead / AUD-V

* **AUD-V-5-001 is repaired by T5-A2-001** (38 vs 46, DP with entrance port;
  `audit_repair.py`). Ask the auditor to re-run with
  `cyclic_dp_firstport` / `paren.by_orders`.
* `coarsen.py` (Lead's file, not edited by A2) should store the interface
  matrix per block instead of one path; `solve_ports` should take
  `(i, j) → M_S(i,j)`. A2 has not edited it (ownership).
* T5-A2-001(2) (S2 = S1 under metric) is **conjecture**: only 30 instances.
