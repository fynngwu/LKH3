# E4-DU-002 — LKH's evaluated α is a *sub-path* maximum, not the pair path maximum

- **Type:** Empirical Finding (with a source-level explanation)
- **Route:** R4-DU
- **Owner:** du lab
- **Date:** 2026-12-02
- **Status:** numerically-supported (EMPIRICAL). One published-belief claim is
  **refuted as a mechanical statement** (see the scope note: this does not
  overturn L-ME-003's scoped proof, it changes which quantity the binary
  evaluates).
- **Strength:** numerical + source reading
- **Provenance:** [ORIGINAL] measurement on LKH 3.0.6 with the `R4DU_DUMP`
  patch (default-off, exported to
  `research/solver-discovery/experiments/patches/`).
- **Review:** unreviewed; V should check the source reading before anyone uses it.
- **Dependencies:** [L-ME-003](../../lemmas/L-ME-003-dense-lkh-chosen-root-alpha.md),
  [L4-DU-001](../lemmas/L4-DU-001-alpha-is-leaf-of-tree-not-length.md),
  `vendor/lkh3-official/SRC/GenerateCandidates.c:56-141`.

## Statement

For each dev instance, LKH's own `GenerateCandidates` α table was dumped and
compared entry by entry with the MST path-maximum formula
`α(i,j) = r^π(i,j) − max_{f ∈ path_S(i,j)} r^π(f)` evaluated at the same π and
the same `Dad` tree.

1. **The two agree on essentially nothing.**  Fraction of entries where the
   reference equals the path-maximum formula: eil51 0.0016 (4/2550), pr1002
   8·10⁻⁶, d1291 4.8·10⁻⁶, fl1400 7.1·10⁻⁶ — i.e. only the tree edges
   themselves plus a handful of coincidences.  Restricted to non-special-node
   pairs the picture is the same (0.0016 / 8·10⁻⁶ / …).
2. **The reference table is row-asymmetric, which no "path in a tree" formula
   can be**: `α(i,j) − α(j,i)` takes exactly two values on every instance
   (0 with 1226/1275 eil51 pairs, and a single constant
   −126 = `r^π_{v,p_v} − q_v` on the 49 pairs incident with the special node).
   Every non-special pair satisfies `α(i,j) = α(j,i)` exactly, on all four
   instances.  So the reference *is* a symmetric tree quantity off the star;
   it is simply not the pair path maximum.
3. **Source-level reason.**  `Beta(To)` is only defined on the *contiguous run*
   of nodes that the `From`-sweep has touched, and the sweep starts at `From`
   and propagates along `Dad`; consequently the maximum is taken over a
   *connected sub-path* of the tree between `From` and `To`, not over the whole
   `From–To` path (the ancestors of `To` above the run are never visited).  The
   dumped values are reproduced by exactly that recurrence.  This is the
   behaviour the Round-3 M-E notebook already recorded as "the β recurrence,
   not the path maximum"; what is new here is the *magnitude*: outside the
   special node this affects ~100 % of entries, not just the star.
4. **Consequence for candidate construction.** The quantity that orders LKH's
   candidates is therefore *not* the α of L-ME-003, and a "restricted α" computed
   as a path maximum on a subgraph is reproducing a different object from the
   first entry.  (E4-DU-001's comparison is unaffected: it uses the reference
   itself for candidate membership.)

## Assumptions

Dev instances pr1002, d1291, fl1400, eil51 at k = 8, default parameters,
`MAX_TRIALS = 0`; π = dump of `Node->Pi` after `CreateCandidateSet`; `Dad` =
dump of `Node->Dad` at the same point.  The 1-tree/`LowerBound` self-healing is
not used (see REPORT: the printed `Lower Bound` is not the minimum 1-tree of the
dumped `Dad` on this binary — Σ r^π over the dumped `Dad` is 636.60 vs 422.44 on
eil51).

## Motivation

The whole "can α be computed cheaper?" question presumes we know *what* α is for
the binary.  The Round-3 records established what a path-maximum would mean; the
binary computes something else.  Anyone implementing a cheaper α must match the
binary's object, not the textbook one.

## Numbers

`tsp/routes/r4_du/exp_alpha_value.py` → `tsp/routes/r4_du/data/alpha_formula.json`:

| inst | entries | equal to path-max formula | off-star entries | equal off-star | distinct row offsets |
|---|---:|---:|---:|---:|---:|
| eil51 | 2550 | 0.0016 | 2450 | 0.0016 | {0, −126} |
| pr1002 | 1 003 002 | 8·10⁻⁶ | 1 001 000 | 8·10⁻⁶ | {0, −5060} |
| d1291 | 1 665 390 | 4.8·10⁻⁶ | 1 662 810 | 4.8·10⁻⁶ | {0, −4145} |
| fl1400 | 1 958 600 | 7.1·10⁻⁶ | 1 955 802 | 7.2·10⁻⁶ | {0, −4650} |

## Counterinterpretations checked

- *"My π or Dad dump is misaligned with the α dump."*  They are written in the
  same instrumented block from the same live structures, and the row-asymmetry
  of the reference proves internal consistency: the same (π, Dad) pair produces
  the observed constant offset.
- *"Only the star is special."*  False: 100 % of off-star entries differ from
  the path-maximum formula (item 1).
- *"This refutes L-ME-003."*  No: L-ME-003 explicitly scopes its α identification
  to the code branch `To ≠ FirstNode` with an ancestor-propagated `Beta`; that
  branch is *not* what runs for most `To`.  The record's proof is about the
  intended recurrence; the binary's realised values differ.  A successor should
  retitle L-ME-003's claim as "the intended α" and cite this record for the
  implemented one.

## Status

EMPIRICAL; source reading is at `GenerateCandidates.c:72-101` (the
`To->Mark != From` guard and the `To->Beta = Max(To->Dad->Beta, To->Cost)`
assignment, which reads `To->Dad->Beta` as left by the sweep, i.e. the
*dad's* run value, not a path-maximum).

## Open Questions

1. Does the *intended* path-maximum α (L-ME-003) produce a different candidate
   list from the implemented one, and if so, is the implemented one better or
   worse at equal budget?  (A one-line change in `GenerateCandidates` would
   answer it; not attempted here.)
2. V should independently confirm the connected-sub-path reading against the
   rule list of `GenerateCandidates.c` rather than against this instrument.
