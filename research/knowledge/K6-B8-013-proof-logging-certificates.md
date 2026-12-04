# K6-B8-013 — Proof logging / DRAT checking and unsat cores as a template for "certified exclusion" in TSP

- **Domain:** SAT solving (proof production and checking)
- **Route:** B8
- **Owner:** b8-sat2
- **Date:** 2026-12-04
- **Status:** profiled (nominated as *discipline*, not as algorithm)
- **Maturity:** production (SAT), absent (TSP)
- **Modules:** MEMORY, LOCAL
- **Scores:** gain=3 match=4 scope=4 overhead=2 difficulty=3 maturity=3 novelty=4 cheap=3 → priority=12
  (gain3+match4+maturity3+cheap3+novelty4 = 17; overhead 2 + difficulty 3 = 5; 17 − 5 = **12**)
- **Sources (fetched 2026-12-04):** https://raw.githubusercontent.com/marijnheule/drat-trim/master/README.md (DRAT clause-addition redundancy, RAT/AT), https://www.cs.utexas.edu/~marijn/drat-trim/ (checking strategies, `-c CORE`), https://raw.githubusercontent.com/msoos/cryptominisat/master/README.md (XLRUP proofs checked by the formally verified `cake_xlrup`), https://api.github.com/repos/marijnheule/drat-trim (MIT).

## 1. Origin problem and history
[LIT-UNVERIFIED] A SAT solver can emit a **DRAT** proof (deletion + resolution
asymmetric tautology) that an *independent checker* validates without trusting the
solver. The value is not speed but **believable negative answers**: "unsat" is a claim
that costs a proof. The programme's Round 5 reached the same place from the TSP side
(`L5-A4-001`: "every permanent exclusion must be a genuine certificate"; `X5-A4-001`
the explicit tie counterexample).

## 2. Core mechanism and data structure
Each learned clause carries a *derivation*: either an input clause (unit, or from the
formula) or a resolvent whose two parents are already in the proof. The checker replays
the chain with unit propagation. The analogue here:

**A nogood record is a tuple** `(A, θ, oracle, witnesses)` where `A` is an edge set,
`θ` an integer threshold, `oracle` a symbolic id of the completeness argument used, and
`witnesses` the data the oracle consumed. The checker recomputes `max{ c(S) : S ⊇ A }`
through the oracle in exact integer arithmetic and accepts iff the result `≥ θ`. For a
template clause (`|A| = n − 2`) the oracle is the enumeration of the ≤ 3 endpoint
pairings (K6-B8-002 §2) — a *complete* enumeration, so the checker is a 10-line
function. For a star clause (`|A| = 2`) the oracle would have to enumerate all tours,
which is why star clauses can never be certificates.

## 3. Why it wins
It makes the distinction the round asks for *operational*: a **soft score** is a
heuristic function with no checker; a **hard exclusion** is a `(A, θ, oracle)` tuple
that a checker accepts or rejects. The programme's most expensive failure mode in
Rounds 1–5 was not a bad heuristic but a bad *permanent* decision (X5-A4-001). Under
this discipline, no exclusion reaches the move generator unless its certificate
replays.

## 4. Complexity
Checking a template certificate: ≤ 3 cost evaluations × O(n) = O(n). One certificate per
excluded port pair. Storing a trial's certificates: O(#pairs · n) edges — cap at `m` and
keep the `m` cheapest to check.

## 5. Implementations
[LIT] **DRAT-trim** (github.com/marijnheule/drat-trim, C, registry reports **MIT**;
author Marijn Heule, University of Texas at Austin per the fetched README footer) is the
fetched model of an independent checker: `gcc -O2 -o drat-trim drat-trim.c`, usage
`./drat-trim FORMULA PROOF [options]`, options `-c CORE`, `-l LEMMAS`, `-r TRACE`,
`-f`/`-S` forward modes. The fetched page lists the reference publications (Wetzler,
Heule & Hunt, SAT 2014; Heule, Hunt & Wetzler, FMCAD 2013; CADE 2013) — titles and venues
read from the page; no page numbers or DOIs are reproduced here.
[LIT] The fetched CryptoMiniSat README points to the formally verified checker
`cake_xlrup` (meelgroup/frat-xor) for XLRUP proofs, printing `s VERIFIED` on success —
[LIT-UNVERIFIED] the stronger claim that `cake_lpr`/`cake_xlrup` are *formally verified
in CakeML* was not read from a primary source this session.
[LIT] `cake_lpr` itself: not fetched; licence unknown. For TSP: a checker over `mathtools` (`tour_cost`, `two_opt_gain`,
`coarsen`), ~50 lines; must be written by a *different* party from the producer (the
charter's "independent quantity" rule).

## 6. Preconditions and known limitations
The certificate language must be fixed **before** the experiment (else the checker
re-derives the producer's belief). The template oracle only covers `|A| = n − 2`; for
any smaller `A` (multi-leaf) completeness is `(n−1)!/2` and the certificate becomes
useless exactly where it would be most powerful.

## 7. TSP sub-problem match
`MEMORY` + `LOCAL`. Provides the *interface* through which any learned fact must pass.

## 8. Transfer: whole algorithm or mechanism only
`mechanism` (the certificate record and the independent checker).

## 9. Target instance families
All; the checker runs offline, n ≤ 200 where O(n) per certificate is negligible.

## 10. Integration with LKH or our stack
A `certify_nogoods.py` module that takes the trial log + tour file and emits accepted
exclusion pairs; LKH consumes only accepted pairs. Without the checker, the feature
must run with alternating *soft* mode, not hard.

## 11. Expected gain and its source
[HYP] Indirect: it converts the K6-B8-002 hard-exclusion variant from "risky" to
"safe", enabling a clean A/B. Bracket 0 % direct; the benefit is that a negative result
becomes *interpretable* (zero recalls are then a fact about the landscape, not about the
implementation). Falsified if the checker rejects > 0 templates that the producer
accepted (a bug), or accepts 0 exclusions on all dev instances (the landscape has no
certifiable exclusions — then the hard variant is archived for free).

## 12. Expected cost
Writing the checker: ~1 h. Runtime: negligible. Producer cost is K6-B8-002's.

## 13. Minimal falsifiable experiment
n ≤ 9 exhaustive (all tours) on 3 cells: every certificate the producer emits must be
accepted by exhaustive enumeration of all tours. Threshold: 100 % agreement. This is
also the selftest that catches the candidate-restricted-oracle bug of `L5-A4-001`
clause 5.

## 14. Prior TSP attempts
`L5-A4-001` clause 3/7 (strict certificates; set direction false), `X5-A4-001`
(tie counterexample), `E5-A4-001` (coverage). These are certificates in the
*extension-bound* language; this record proposes the *enumerative* language for
templates, which is new here.

## 15. Risks and kill criteria
1. Checker written from the producer's code (shared belief) → passes wrong certificates.
   Kill: require a separate implementation and random instances.
2. Certificate language too narrow (templates only) → nothing to certify (measured
   0/1536). Then the record's value is purely the safety discipline; keep the record,
   drop the feature.
3. Overlap with `L5-A4-001` — acknowledged; the difference is the object (edge sets vs
   1-tree bounds) and the completeness mechanism (enumeration vs (B1)).
