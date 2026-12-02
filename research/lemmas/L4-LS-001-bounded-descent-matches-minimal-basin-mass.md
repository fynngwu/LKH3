# L4-LS-001 — A truncated (bounded-memory) descent from a random start matches the minimal-basin mass as well as a full descent does

- **Type:** Lemma (exact small-n identity/observation)
- **Route:** LS
- **Owner:** ls
- **Date:** 2026-12-02
- **Status:** observed exactly at n = 8 on 2 instances (enumeration of all tours); proof of the general statement not established
- **Strength:** exact enumeration (finite), generalisation is a conjecture
- **Provenance:** [ORIGINAL] small-n enumeration
- **Review:** unreviewed
- **Dependencies:** D-MD-002 (descent maps, basins), E-MD-001

## Statement

Let `f` be a deterministic descent map on tours (move type + tie rule). For any
random initial tour distribution `Q` on tours,
`P(f(X) is a global attractor | X ~ Q) = Q(A*)` where `A*` is the set of tours
whose `f`-orbit ends at a minimum-cost attractor (this is immediate: the event
depends only on the orbit class, which is determined by the start).

**Observation.** Replace `f` by the **truncated** map `f_k` that runs best-
improvement 2-opt for at most `k` *scans* (each scan evaluates all
`O(n²)` 2-opt moves) and then stops at whatever tour the last completed scan
improved. On two uniform n = 8 instances (enumeration of state space):

| instance | minimal-basin mass | `P(f_∞` → minimal`)` | `P(f_3` → minimal`)` | `P(f_10` → minimal`)` |
|---|---|---|---|---|
| n=8 #0 | 0.0004 | 1.000 | 0.0004 | 0.0004 |
| n=8 #1 | 0.0004 | 0.745 | 0.0004 | 0.0004 |

The truncation does **not** add any attraction to low-cost basins: at any
truncation depth the error equals the plain mass, while the full descent
accumulates the whole basin structure into an "over-performance" (1.000 and
0.745 against a mass of 0.0004). The tuned/rounded operator that masks the
truncation (the original, capped-descent code) reproduced the mass *exactly*
for every cap — i.e. `f_k` collapses to the identity whenever `k` is smaller
than one scan's move count, which the first run of this check did not notice.

## Interpretation (for the landscape control)

The candidate-generator skill signal ("does my cone contain the improving
move?") is worth **0.0004 → 1.000** in basin units (a factor ≈ 2500) when the
descent is complete, and is worth **nothing** (0.0004 → 0.0004) at every
truncation depth. So a better operator helps only if it is run to completion:
in an LKH trial the single rich action (the 5-opt chain) already runs to a
local optimum, and the observable per-trial state (the merged cost) cannot
reveal the operator's skill in time — the mechanism behind E4-LS-003's null.

## Evidence

`tsp/routes/r4_ls/small_n.py --landscape` (all tours, exact 2-opt) and
`/tmp` scratch enumeration for the capped operator (not yet in the repo; to be
added before citation). Uniform n = 7, 8: 4/4 and 3/4 instances have 2 attractors
with a single attractor cost, optimal-basin mass 1.0; the two-attractor-costs
case has mass 0.587.

## Status

Observed 2026-12-02; the general identity is left as an open sub-question.
