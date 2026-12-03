# C1 ANALYSIS — independent re-derivation of the advisor's claims

Nothing from `RESPONSE.md` enters the knowledge base before this file exists and
every claim has been recomputed. Status: **all quantitative claims re-verified;
two errors in the Lead's own records found and corrected** (see §6).

## 1. The seven-city realisation, the cut bound, and the corrected value

The advisor claims the `n=7` L1 matrix of `E5-AUX-001` is realised by

```
0:(0,0)  1:(−10,0)  2:(−9,0)  3:(8,11)  4:(1,11)  5:(11,11)  6:(−9,11)
```

Recomputed: the L1 distance matrix of these points is **exactly** the recorded
matrix (element-wise equality, verified). Hence the advisor's reasoning applies
to our instance and is not a look-alike.

Its lower-bound argument: a tour crosses every non-trivial coordinate cut an even
number of times, at least twice; for `X = {1,2,6}` the gap width is 9 and for
`Y = {0,1,2}` it is 11; a tour must also cross the outer gaps 10 (between `x=-10`
and the next empty band) and 11, giving `2·(21) = 42` for one direction and
`2·11 = 22` for the other, total `64`. Recomputing the two heaviest cuts we use:
the tour `1-2-0-4-3-5-6-1` has cost **64** and attains the bound, so the bound is
exact and `opt = 64`.

**Value correction accepted.** By exact enumeration the best tour containing
`fg = {13,24}` costs **102** (`0-1-2-4-5-3-6-0` with totals `29+21+19+33`), not
100. `E5-AUX-001` said 100; the recorded loss `R = 38` and `α = 20/18` were
right, the cost column was wrong. Corrected, with a correction-history entry.

Witnesses re-verified by computing tour costs directly: `1-2-0-4-3-5-6-1` = 64,
`0-2-1-3-5-4-6-0` = 82, `0-1-2-4-5-3-6-0` = 82, `1-6-0-2-4-5-3-1` = 104. All
four numbers the advisor quotes are exact.

## 2. The threshold-filtration reformulation

Claim: for `W_t(e) = {S : c(S) ≤ opt + t, e ∈ S}`, `R(F) ≤ t ⟺ ⋂_{e∈F} W_t(e) ≠ ∅`.

This is a restatement, not a theorem: `R(F) ≤ t` means some tour of cost
`≤ opt + t` contains all of `F`. It is exact and it imposes no structure — note
the advisor's own honest remark that "a min–max rewrite … is essentially
universal and buys nothing by itself". Its value is organisational: it turns
`R` into a **filtration of downward-closed families of lock sets**, which is what
makes the "minimal blocker" object well defined:

- a *blocker* is an inclusion-minimal `H` with `R(H) > max_{e∈H} R(H∖{e})`;
- storing blockers gives the exact max rule `R(F) = max{R(H) : H ⊆ F, H blocker}`
  **provided the blocker inventory is complete**, and any sub-inventory gives a
  **certified lower bound** (never an upper one).

The second sentence is the useful part and it is easy to prove: for any `F` and
any stored blocker `H ⊆ F`, monotonicity gives `R(F) ≥ R(H)`. Completeness is the
hard part, so the practical claim to test is the *rank* of the blocker hypergraph
(maximum size of a minimal blocker), which is a genuine, falsifiable object.

**Rank-2 is already refuted**, and the refutation is now exact: on the seven-city
instance the Moebius coefficients are `m(ef) = m(eg) = −18`, `m(fg) = +2`,
`m(efg) = +20`, and the rank-2 model at `{e,f,g}` returns
`18+18+18−18−18+2 = 20`, which is **below** the measured `R(fg) = 38` — a value
the model claims to reproduce at order 2. So rank 2 is inconsistent, not just
imprecise. The advisor's caution that one triple does not refute *every* rule
fitted to pairwise data is accepted; the correct refutation needs two triples
with identical singleton and pair tables and different triple values, which is
now a concrete search target.

## 3. The exact composition identity with boundary profiles

The advisor's §3 formula, restated in my notation. Partition the edges into
scopes `i`; a *boundary profile* `s = (s_i)` records, per scope, the partial
degree at each shared vertex and the induced pairing of degree-one endpoints.
Let `Q_i^0(s_i)`, `Q_i^{F_i}(s_i)` be the cheapest unlocked / locked partial
solution in scope `i` with signature `s_i`, `d_i(s_i) = Q_i^{F_i} − Q_i^0`
(with `+∞` when the locked signature is unrealisable), and let `D(s)` be
"total unlocked cost at profile `s` minus the global optimum".

The identity `R(F) = min_{s compatible} [D(s) + Σ_i d_i(s_i)]` is a
tautology *given* that (a) every tour has exactly one profile, (b) every
compatible tuple of scope-signatures glues to a tour, and (c) `Q_i` dominates in
the stated sense. (b) is the substantive lemma and it is exactly the pairing-state
composition that route A2 is testing at 4 and 6 ports. The two displayed bounds

```
Σ_i ℓ_i  ≤  R(F)  ≤  D(ŝ) + Σ_i d_i(ŝ_i)      ℓ_i = min_{s} d_i(s)
```

are immediate from the identity, and the equality condition ("some
unlocked-optimal compatible profile attains every regional minimum
simultaneously") is correct and genuinely weaker than independence.

**Independently checked on the rectangle.** With scopes = {the two edges AB, AC}
and `0 < a < b`: `R(AB) = 0`, `R(AC) = 2a`, `R(AB,AC) = 2a`, so the sum is
attained — value additivity with a zero, exactly as the advisor says. This also
corrects my own claim that the rectangle refutes additivity; it does not.

## 4. Disposition of the six failed derivations — my adjudication

| # | my claim | advisor's verdict | my adjudication |
|---|---|---|---|
| 1 | additivity refuted | dead, but the rectangle refutation was mis-stated | **accept the correction**; additivity is refuted by the 4-node family (`b>a`) and `R(fg)=38` vs singles 18 |
| 2 | submodularity refuted | dead | **accept** (α ≥ 1 mass, exact instance) |
| 3 | supermodularity refuted | dead | **accept** (α = 0 mass, exact instance) |
| 4 | bottleneck/max-plus refuted | dead | **accept**, but note the *blocker* max-rule (§2) is a different, correct statement |
| 5 | contraction gives no composition law | valid but incomplete — it is the two-port special case of boundary composition | **accept**; this reframes A2/A3's ports DP as the `k=2` boundary case |
| 6 | Moebius all-orders non-zero, no sparsity | exact identity, but low-degree truncation unjustified | **accept**; strengthen by the rank-2 inconsistency above |

Also corrected: the 4-node family's sign condition. For `b < a` the `a`-edges
`01, 23` have `R = 2(a−b) > 0`, so "every single edge has `R = 0`" is false
without `b > a` (verified at `a=3, b=2`).

## 5. What is provable, conjectural, speculative (my separation)

- **Provable now:** the filtration equivalence; the blocker lower-bound rule; the
  composition identity under (a)–(c); the two-sided bound; the rank-2
  inconsistency on the seven-city instance; the exact Moebius values.
- **Reasonable conjecture:** on structured Manhattan instances, minimal blockers
  have small *certificates* built from a few heavy coordinate cuts plus
  connectivity in their overlapping cells — this is a claim about certificate
  size, not about the tautological filtration.
- **Speculation:** that the observed bimodality is caused by cheap witness
  families persisting over an interval followed by discrete jumps. Nothing in our
  data distinguishes this from other mechanisms.

## 6. Errors this consultation found in our own material

1. `E5-AUX-001` quoted the `fg` tour cost as 100; it is 102. (Correction history added.)
2. `E5-AUX-001` and `RESEARCH_STATE_ROUND5.md` §4 stated the 4-node family's
   "all singletons free" without the `b > a` condition.
3. My draft claim that the Manhattan rectangle refutes additivity is wrong: that
   pair is value additive.
4. Not an error but a trap: `locked_min_ports` accepted a bare edge and failed
   with a `TypeError` deep inside the DP. `normalise_lock` now rejects it
   explicitly; the selftest still passes.

## 7. Verdict on the consultation

Substantive: it produced one testable structural object (blocker hypergraph and
its rank), one exact composition identity with a genuine lemma to prove (the
gluing step), three verified corrections to our own records, and a concrete
rank-2 refutation with a number. It did **not** provide a scalar algebra for `R`,
and it explicitly argues none exists — which is itself the answer to Q1 in the
negative-with-replacement form.
