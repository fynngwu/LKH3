# K6-B8-002 — Sound nogoods for tour local search: template clauses, the extension-exhaustion certificate, and its cost

- **Domain:** constraint solving / SAT (conflict learning formalism)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** deep-dive (definition + theorem-shaped argument + one measured probe)
- **Maturity:** research-frontier (as adapted; the underlying formalism is textbook SAT)
- **Modules:** LOCAL, MEMORY
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=4 maturity=3 novelty=5 cheap=4 → priority=13
  (gain3+match4+maturity3+cheap4+novelty5 = 19; overhead 2 + difficulty 4 = 6; 19 − 6 = **13**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/arminbiere/cadical/master/README.md (CDCL solver context);
  https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md (assumption-based incremental solving, §Incremental Python Usage / Library Usage);
  https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md (DRAT proof semantics: additions must be redundancy-checkable, deletions unchecked);
  https://www.cs.utexas.edu/~marijn/drat-trim/ (`-c CORE` unsat-core emission, `-r` dependency graph, backward checking).
  None of these was used for a TSP claim; they support the "learned clause = certified nogood" reading only.

## Prelab. The definition this record is about

A **failed 2-opt move is not a conflict.** A 2-opt move `(i, j)` on tour `T` is a
*decision attempt*; its failure (gain ≥ 0, or a worse incumbent) is an *observation*
about one tour. A conflict is a statement about a **set of tours**:

> **Definition (tour conflict / nogood).** Fix a domain `Ω` of tours (below we use
> `Ω_θ = {T : c(T) < θ}` for a threshold `θ`). A set of edges `A` is a **nogood on
> `Ω`** iff no tour `S ∈ Ω` satisfies `A ⊆ E(S)`. Written as a clause over edge
> literals: `∨_{a ∈ A} ¬ a`. A nogood `A` **prunes** a move/incumbent `T` iff
> `A ⊆ E(T)`; it prunes a *move* only through the tour the move is applied to.

Three consequences that separate this route from "penalise bad moves":

1. A nogood is *unconditional*: it is true for every tour in `Ω`, not statistically
   true for typical tours. Its value is exactly the set of tours it removes.
2. The right `Ω` is the one the search is solving: `Ω_θ` with `θ = c(T_inc)` — "find
   something **strictly better** than the incumbent". This is the same domain as the
   Round-5 lock/ban certificates (`L5-A4-001`), which is not a coincidence: it is the
   only domain in which an edge decision has a monotone consequence.
3. **A nogood `A` on `Ω_θ` is a lock in reverse.** If `A ⊆ E(T_inc)` and no tour in `Ω_θ`
   contains `A`, every improved tour must break out of `A`; if `|A| = |E(T_inc)| − 1`,
   `A = E(T_inc) \ {a}` and the nogood is exactly `L5-A4-001`'s **lock certificate**
   for `a`. If `|A| = |E(T_inc)| − 2` it is stronger per-tour: it says that *both*
   dropped edges `a, b` must be replaced together to reach `Ω_θ`, i.e. **no 2-opt
   move at ports `{a, b}` can improve**, in an asymptotic sense explained in §2.

## 1. Origin problem and history
[LIT-UNVERIFIED] CDCL learned clauses are nogoods over the decisions in a partial
assignment; unsat cores and MaxSAT/SMT explanations are nogoods over a set of *assumed*
literals (the original papers were not fetched).
[LIT] The certified-negation reading is supported by the fetched DRAT-trim material:
every clause *addition* in a DRAT proof "should preserve satisfiability" and must carry
the RAT property (with AT as the special case used for the final empty clause), while
deletion steps are "not checked" — i.e. a learned clause is admissible only if an
independent checker can re-derive that it is redundant.
[LIT] The fetched DRAT-trim page exposes `-c CORE` (unsatisfiable-core emission) and
`-r` (TraceCheck+ dependency graph), the closest deployed SAT objects to "which subset
of assumptions is needed"; the fetched CryptoMiniSat README documents the
assumption-based incremental interface that produces such cores in practice.
This is exactly what the Round-5 lesson demands for any permanent TSP exclusion
(`L5-A4-001`, `X5-A4-001`).

## 2. Core mechanism: two sound clause forms

Notation. `T` is a Hamiltonian cycle on `V` (`n = |V|`), `E(T)` its edge set,
`c(T)` its length, exact integers. `T*` is the incumbent and `θ = c(T*)`. `K` is the
candidate-edge set (`k` nearest per node). For an edge `q ∉ E(T*)` write
`cl_T(q)` (the **closure**) for the unique minimal tour that contains
`E(T*) \ {a, b}` and `q` — for 2-opt this is well defined because a tour minus two
edges is two paths and the completion with one extra edge is unique. `cl_T(q)` exists
iff `q` joins the two endpoint pairs correctly.

**S4 — the template clause (soundness by exhaustive extension).**

> **Claim.** Let `A ⊆ E(T*)` with `|E(T*) \ A| = 2` and let `q` range over `K ∖ E(T*)`.
> If (*every* closure exists but) `c(cl_{T*}(q)) ≥ θ` for all `q`, then `A` is a nogood
> on `Ω_θ`: no tour `S` with `c(S) < θ` contains both edges of `E(T*) \ A`.

*Proof sketch.* A tour `S` with `E(T*) \ A ⊆ E(S)` and `|E(T*) \ A| = n − 2` must be
`E(T*) \ A` plus exactly two edges `q₁, q₂ ∉ E(T*)`. The `n − 2` edges of a tour form
two paths; a tour adds two edges to join the four cut endpoints. For `S` to be a single
cycle, `{q₁, q₂}` must be an *endpoint-pairing* of those four ends — of which there
are exactly three, one of them `(a, b)` itself. So the space of extensions of
`E(T*) \ A` is finite and enumerable: the pair `{a,b}`, the pair `{cl_T(q), …}` — more
precisely the three pairings, each of which is a single closure `E(T*) \ A ∪ {u, v}`.
Hence it suffices to check the ≤ 3 pairings, and `θ` bounds each one. ∎

*Practical form.* The check `c(cl_{T*}(q)) ≥ θ` for all `q ∈ K ∖ E(T*)` is **one scan
per template** (`O(|K|)`, i.e. `O(nk)`), and it is evaluated by set inclusion against a
list. For `θ = c(T*)` all three pairings obviously satisfy it, so the clause is
**trivially true** at a mature incumbent — see §3.

**S4′ — the weak template clause (the useful one).** The scan above need not be
exhaustive: it may stop at the first `q*` with `c(cl_T(q*)) < θ`. Then only the pair
`{a, b}` — the incumbent's own edges — needs to be excluded:

> If `c(cl_{T*}(q*)) < θ` for some `q* ∈ K`, then **`{a, b}` is an "exclusive pair"**:
> the strictly better tour `cl_{T*}(q*)` does not contain both `a` and `b`. Any
> improving 2-opt move at ports `(a, b)` **from an already better tour** is thereby
> impossible to be *the incumbent's* tour — but from `T*` the move itself is exactly
> the closure, so the statement "no 2-opt move at `(a,b)` improves" needs `c(cl) ≥ θ`
> for all `q`, i.e. S4. S4′ is the **soft** statement that the ports are not jointly
> needed *by the witness we found*, which is a much weaker and possibly misleading
> fact. Consequence for the design: **hard exclusion requires S4 (all ports scanned),
> soft scoring is allowed to use S4′.**

**S1 — the anchoring clause (always sound, always true at maturity).** `E(T*)` minus one
edge `a`, `A = E(T*) \ {a}`: a tour containing `A` is `A ∪ {a}`, i.e. `T*`. So `A` is a
nogood on `Ω_{c(T*)}` — **trivially**, with exactly the vacuity that `L5-A4-001`
clause 4 records for lock/ban: "at `c(T) = OPT` everything is zero-evidence". Measured
here: 0/648 of the S4-closure templates on the 6 tested cells had an exclusive
extension (§3).

**The clause lattice.** Every nogood has a minimal generating tour `T*` in the walks the
search visited; single-leaf clauses (S1) are the top of the lattice, the empty nadir
is unsound (empty clause = "no tour beats θ" = global optimality proof), and the only
clauses that pay are those **anchored on a tour in the current basin**. This is the
CDCL intuition (learn from the *current* decision stack, delete the rest) arriving in
a much weaker place: our decision stack has depth 1 (the incumbent).

## 3. Verification, cost, and use

| form | what is verified | cost per clause | sound? | use |
|---|---|---|---|---|
| S1 (single leaf) | only closure is `T*` | O(1) | yes, trivial | none |
| S4 (all `q ∈ K`) | whole extension space ≥ θ | `O(nk)` set tests | yes (mirrors `L5-A4-001` (B1) when the extension test is exact 1-tree for the closure) | hard exclusion |
| S4′ (first witness) | one closure < θ | O(1) after scan prefix | **no** (soft only) | penalty |
| star (two non-tour edges at one vertex) | share a tour? | O(n) after one witness | only with proof | soft |
| exact set membership | enumerate all tours | `O((n-1)!/2)` | exact | yardstick only, n ≤ 10 |

**Measured (one probe, exhaustive n ≤ 9, no LKH):** on 9 cells (generic / symmetric /
clustered × n = 8,9), S4 over `K = 12` nearest non-tour edges per endpoint reported
**0 exclusive extensions in 0/672 (n=8) and 0/864 (n=9) template scans** — the extension
space is never exhausted within `K`, i.e. S4 is *inconclusive* at OPT and *never*
fires as a pruning clause. Star nogoods: **0 sound out of 80/135 star pairs per instance** (the
two edges always lie in some tour). [MEASURED] Reproduce with the script in `research/routes/B8/HANDOFF.md`
§Probe (`/tmp/b8_probe4.py` in session; re-implementable from §2); instance IDs
`r5_a7.instances.make(fam, n, 0..1)`, 6 + 3 cells.

**Consistency with the literature of this programme.** The measured vacuity is the
template-level twin of `L5-A4-001`'s 1-tree vacuity and of `E5-A4-001`'s coverage
result; the zero recall is the twin of `E5-A7-003`'s "single cost level" (there is
nothing to learn *against*: `Ω_θ` at `θ = OPT` is empty, and the first nonempty level
contains a single tour, measured: `|X| = 1` in 5/6 cells; the sixth is
`symmetric n=8` with `|X| = 3` and one `k = 2` pair). Hence B8's central negative:
**clause learning has no learnable content at a mature incumbent, by construction, and
that is not a tuning failure.**

## 4. Complexity
- S4 scan: `2n` templates × `|K ∖ E(T)| ≤ 2k` closure tests × O(`n`) cost each (the
  closure cost is O(1) in incremental form, but membership test is O(1) with a hash) →
  `O(n²k)` naive, `O(nk)` with the closure cost in O(1). In Python measured
  ~0.3–1.5 µs per set test; in C ~0.1 µs.
- Storage: the exclusive-pair set is `O(n)` pairs, 8–16 B each (fits L1 for n ≤ 2 000).
- At n = 5 000 a full scan is 10 000 templates × 20 closures = 200 000 tests per
  trial, ≈ 20–60 ms — **more than one whole trial** at n ≈ 2.4 k. Truncation to `q ≤ 8`
  keeps it at O(n), which is why S4 can only be applied to a *fixed* small part of the
  complement.

## 5. Implementations
[LIT] No SAT library performs this construction; the closest deployed machinery is the
proof-checking side: DRAT-trim (C, fetched repo registry reports **MIT** licence; author
Marijn Heule, University of Texas at Austin per README footer) and `cake_xlrup`
(the formally verified checker that CryptoMiniSat's README points to for its XLRUP
proofs). [LIT] Neither can be applied to a TSP nogood — they check CNF proofs, not
edge sets — so the TSP-side construction below has no upstream implementation. It is a
TSP-side construction. Reusable parts: the
`coarsen.locked_min_ports` exact compressed-tour solver (validated 1200/1200) for the
"is there an extension below θ" oracle, and `mathtools.local.two_opt_gain` for closures.
Do not re-implement the exact solver.

## 6. Preconditions and known limitations
Needs (i) an incumbent that is *not yet optimal* — else the clause is vacuous (§1, S1);
(ii) a threshold `θ` compiled in as an integer (exact, no tolerance); (iii) a
certificate-producing extension oracle if the claim is made in the
certificate language of `L5-A4-001` (`L(F)` with (B1)); a *candidate-restricted* oracle
is **unsound** (L5-A4-001 clause 5). Fails on EXPLICIT matrices only if the matrix is
non-metric and non-integer; fails on clustered instances in the opposite direction:
there `|Ω_θ|` is large (`E4-RE-002`'s hundreds of edges differ at near-zero cost), so
S4 could fire — never measured.

## 7. TSP sub-problem match
`LOCAL` + `MEMORY`. Computes: a set `P ⊆ E(K_n)²` of port pairs that may be hard-excluded
for the remainder of a trial, with a witness list. It does not compute a move.

## 8. Transfer: whole algorithm or mechanism only
`mechanism`. What survives the transfer: (a) the clause is a *set of edges*, not a move;
(b) soundness needs a certificate in the same sense as `L5-A4-001`; (c) soft scores are
allowed to be wrong, hard exclusions are not (charter §2 and Round-5 lesson). What does
not survive: propagation, unit resolution, and the 1-UIP minimisation.

## 9. Target instance families
Best chance: clustered / multi-scale instances with many near-tied tours (`E4-RE-002`
plateau), n = 1 000–5 000; and instances where the incumbent is *provably above* a
cheap lower bound (`c(T) − LB ≥ 1`), i.e. early trials, not mature ones.

## 10. Integration with LKH or our stack
Post-trial hook in `SRC/LinKernighan.c` (`Best2OptMove` consumers) or a `MoveType`
wrapper. Interface: `TrialNogoods { pair: [(edge,edge)], witnesses: Vec<Vec<edge>> }`,
queried before a 2-opt gain evaluation. A second, cheaper integration: the
*exclusion list* is fed as `FORCE`/`AVOID`-style edge states to the **next trial** —
that is B3's territory for 1-tree locks, but pairs are not representable in LKH's edge
state model, so the pair filter must live in the move generator.

## 11. Expected gain and its source
[HYP] Direction: fewer wasted 2-opt/3-opt evaluations per trial (cheaper trials), only
on instances where the incumbent is above the bound. Magnitude bracket: 0–2 % of
evaluations, and 0 by construction at mature incumbents. Falsified if on the same
incumbent the S4 probe produces < 1 exclusive pair per 100 templates at a **non-mature**
incumbent (e.g. after 1 trial on pr1002).

## 12. Expected cost
`O(nk)` membership tests per template scan, `O(n)` memory; 20–60 ms/trial at n = 5 000
naive, 2–6 ms/trial at n = 1 000. Amortised only across trials that share the
incumbent, which is rare when every trial ends in a new incumbent.

## 13. Minimal falsifiable experiment
≤1 CPU-hour, dev instances pr1002, c1k, g1k, seeds 1–3. Control: trial log with the
probe off. Pre-registered threshold: the hard-exclusion path is kept **iff** the probe
yields ≥ 1 sound S4 exclusion per 100 trials **and** the run's trial count increases
by ≥ 2 % at equal quality on ≥ 2 of 3 instances. Otherwise archive. Cost estimate:
3 instances × 3 seeds × 20 s ≈ 3 CPU-min plus post-analysis.

## 14. Prior TSP attempts
The programme has no prior clause-learning experiment (searched `research/` for
"nogood", "clause", "explanation", "core"; only briefs). The closest formal results are
`L5-A4-001` (lock/ban are single-leaf clauses; vacuous at maturity) and `E5-A6-002`
(the difference is one alternating cycle; treewidth ≤ 1). Literature on SAT-based TSP
encodings exists but was not fetched; see `research/domains/B8-sat-compilers.md` §9.

## 15. Risks and kill criteria
1. Vacuous at maturity (measured, this record §3). Kill: probe yields 0 exclusions on
   the mature incumbent — expected, do not retire the hypothesis on mature incumbents.
2. Probe cost > saved evaluations. Kill: per-trial wall time +10 %.
3. Unsound candidate-restricted oracle silently loses improvements (the X5-A4-001
   failure mode). Kill the implementation on the first re-check counterexample at n ≤ 9.
