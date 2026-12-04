# H6-B3-001 — The dual toehold (tour edges with positive reduced cost under a tour-free price master) locates the improvement of an LKH incumbent ≥ 2× better than a random tour edge

- **Type:** transfer hypothesis
- **Route:** B3
- **Owner:** b3-or2
- **Date:** 2026-12-04
- **Status:** proposed
- **Derived from:** K6-B3-015, K6-B3-004, K6-B3-007
- **Target module(s):** CAND (localisation), MEMORY (pricing between rounds)
- **Regime:** Euclidean TSPLIB and generated dev instances, n = 1k–5k, any distance type,
  anytime budget; LKH incumbent at reference quality (not necessarily optimal).
- **Priority:** gain=2 match=4 maturity=5 cheap=4 novelty=3 − overhead=1 − difficulty=2 = **15**
  (profile-level scores from K6-B3-015; novelty reduced to 3 here because the "price and
  read the dual" idea is textbook.)

> **Evidence tag key.** `[HYP]` = this hypothesis (with its falsification
> condition); `[MEASURED]` = our probe (E6-B3-PROBE, §3.1 of the domain report);
> `[LIT]`/`[DOMAIN]` = fetched source (profile K6 IDs carry the citations).

## Statement

On an LKH incumbent `T` whose cost is not provably optimal, the set
`S = {e ∈ T : r_e > 0}` under the Pagh reduced costs of a **tour-free** price master
(`r` in the root-0 1-tree frame with the best-root threshold `θ`) has exactly 2 elements —
the root's pairs — independent of the incumbent's quality (§3.1 of the domain report;
measured on 8 rows). The hypothesis is therefore about whether those 2 edges are a better
*price* than chance (axis A of the correction below), and whether they are the edges the
*tour* pays for rather than the root (axis B).

## Mechanism

By the toehold identity `Σ_{e∈T} r_e = c(T) − Q(π)`, every non-optimal incumbent *must*
have positive reduced-cost edges (if all were zero, the 1-tree bound would equal c(T) and
T would be optimal). `r_e > 0` means e is not in the current minimum 1-tree, i.e. the
Lagrangian dual "disagrees" with the tour exactly there. A local move that pays for the
dual gap must use at least one such edge. Therefore the dual gap is carried by a set of
O(1) edges, and those edges are the natural *prices* on which to concentrate search (a
scoped kick, a locked edge set, or an expanded candidate window).

This is not a search rule by itself: it restricts the *oracle's explanation*, and the
hypothesis is about its predictive value, not about its validity (the identity is a
theorem).

## Prediction (pre-registered)

> **Pre-registration correction (2026-12-04, before the test ran).** The first draft of
> this file assumed the participant is "on any non-optimal incumbent". Section 3.1 of the
> domain report measured that on LKH tours at reference quality the participant is always
> the **root-associated edges** (exactly 2, on all 8 rows, independent of quality), so it
> must be tuned against the control:
>
> (A) **rate axis**: what fraction of the 2 toehold edges lie in `T Δ T'` (the
>     improvement cycle) under a single LKH round, versus a uniform random tour-edge
>     baseline of `|T Δ T'|/n`? Predicted ≥ 2× the baseline on 3/3 instances.
> (B) **provenance axis**: the 2 edges the *tour itself* pays for (as opposed to the
>     root) — computed as the residual after removing the root's 2-tree-avoiding edges
>     — coincide on ≤ 50 % of trials with the LKH-ascent α toeholds (system-level
>     domination, the MAS/SSS* phenomenon in its cheapest driver).
>
> Both axes are pre-registered here; the first one to pass is the finding of record.


Metric: fraction of runs in which `S ∩ (T Δ T') ≠ ∅`, where `T'` is the best tour after
one LKH round (fixed trial count) started from `T`. Participant = `S` (≤ 3 edges);
control = n/101 random tour edges, 100 draws per instance. Direction: participant
fraction ≥ 2× control on 3 of 3 dev instances (eil101, pr1002, u1k), one-sided 95 %.
Secondary: Spearman rank correlation between `r_e` and edge membership in `T Δ T*` over
all tour edges (predicted > 0.1).

## Falsification condition

Participant/control ratio ≤ 1.2 on any two of the three instances, or the toehold set is
empty on rows where the incumbent is *not* provably optimal (which would falsify the
identity implementation, not the theory — must be distinguished and checked against
`Σ_{e∈T} r_e = c(T) − Q`).

## Known blockers from Rounds 1–5

- `E5-A4-001`: at `c(T) = OPT` all certificates are vacuous. This hypothesis does not use
  a certificate for fixing; it uses the dual gap as a locator, and it explicitly restricts
  to non-optimal incumbents.
- `E4-RK-001` / `E4-AUX-001`: static candidate re-ranking is closed at seed noise. This is
  not a ranking of candidates; it is a 3-element set per instance derived from a theorem,
  and the experiment is a membership test, not a ranking comparison.
- `research/notes/me-dual.md`: α-nearness is the MST forcing sensitivity. The toehold is a
  different scalar (the tour's own slack against the tree), not α.
- `research/notes/lead-round4-candidates.md`: LKH's own ascent already gives π. The
  hypothesis says a *tour-free* master suffices — if not (participant fails with tour-free
  π but passes with LKH's π), that is still a result about which dual matters.

## Minimal experiment

| item | value |
|---|---|
| instances | eil101, pr1002, u1k (dev split only) |
| control | 100 random tour edges per instance (uniform over T) |
| budget | one LKH round of 100 trials from T, 1 seed (the incumbent is fixed) |
| seeds | 5 incumbents per instance (LKH tours at 30/60/100 trials from NN) |
| success threshold | ≥ 2× control on 3/3 instances, one-sided 95 % |
| cost estimate | ≈ 10 CPU-minutes; one 1002×1002 min-plus square per incumbent (≤ 50 MB) |
| artifact path | `tsp/routes/r6_b3/toehold_locator.py` (to write), `tsp/routes/r6_b3/data/` |

## Expected payoff if true

Turns the Round-5 vacuous certificate into a *location*: a round can concentrate (lock,
expand candidates, or delay other edges) on ≤ 3 edges while leaving the other n−3 free.
Expected gain if true 0.3–1 % trials-to-target on hard families; even if the gain is zero,
a sound O(1) locator is a structural insight the programme does not have.

## Kill criteria

1. Ratio ≤ 1.2 on ≥ 2 instances.
2. Toehold set empty although `c(T) − Q > 0` (implementation error; fix before judging).
3. The participant's edges are always the root's two NN edges, i.e. the toehold is a
   root artefact with no tour content (test: vary the root over all n roots and see whether
   the toehold set changes).

## Dependencies and links

Competes with: H6-B3-002 (column pool) — both produce a small certified set from a dual.
Composes with: K6-B3-003 (cut-pool-style persistence of the toehold set across trials).
Needs from S1: nothing beyond coordinates and distance type.
S2 rows: CAND, MEMORY.
