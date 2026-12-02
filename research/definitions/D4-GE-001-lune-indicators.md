# D4-GE-001 — Lune occupancy indicators used by the GE route

- **Type:** Definition
- **Route:** GE
- **Owner:** ge (Round 4)
- **Date:** 2026-12-02
- **Status:** proved (definition; elementary)
- **Strength:** proved
- **Provenance:** [REDISCOVERED] standard proximity-graph terminology; conventions follow [D-MB-001](../definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md) §Statement (post-correction) and [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) (labels vs positions, integer weights `q_h`).
- **Review:** unreviewed
- **Dependencies:** [D-MB-001](../definitions/D-MB-001-euclidean-tour-crossing-lens-lune.md) (terminology), [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) (rounding convention).

## Statement

Let $X\subset\mathbb R^2$ be finite, $a,b\in X$ distinct positions, $d=|ab|>0$.

**Double-disk lune** (this record's object; it is the family actually used by the
standard $\beta$-skeleton with hyperbolic reach in the *geometric* literature, and
the one the GE code implements):
$$L_\beta(a,b)=\{x:\ |ax|\le \beta d\}\cap\{x:\ |bx|\le \beta d\},\qquad \beta\ge 1 .$$
Edge $ab$ is **$\beta$-lune-empty** for $X$ if $L_\beta(a,b)\cap X=\{a,b\}$;
the indicator is $\mathrm{lune}\beta(ab)=1$ in that case. In coordinates, $x$ is in
$L_\beta(a,b)$ iff $|ax|^2\le\beta\,(x-a)\cdot(b-a)$ and the same with $a,b$
exchanged (using $|xb|^2\le\beta(b-x)\cdot(a-b)$); the GE code evaluates exactly
these two inequalities in float (features.py `_lune_closed`).

**Standard (centre-moving) lune**, the terminology fixed by D-MB-001: intersect
the two disks of radius $\beta d/2$ centred at $a+\tfrac\beta2(b-a)$ and
$b+\tfrac\beta2(a-b)$; for $1\le\beta\le2$ these are nested in $\beta$.
**The two families are different** and are not interchangeable in any monotonicity
argument: for $\beta=2$ the double-disk lune is the classic RNG lens, while the
centre-moving family at $\beta=2$ is the union-of-two-diameter-disks lens.

**Empty-lune numbers.** $\mathrm{rad}(ab)=\max\{|ax|: x\in X\setminus\{a,b\}\}$ is
the largest circumradius over triangles $abx$; then $ab$ is $\beta$-lune empty iff
$\mathrm{rad}(ab)>\beta d$. Consequently the double-disk lune indicators are
**nested in $\beta$**: $\mathrm{lune}\beta=1\Rightarrow \mathrm{lune}\beta'=1$ for
$\beta'\ge\beta$.

**Vacuum distance.** $\mathrm{vac}(ab)=\min\{\operatorname{dist}(\mathrm{sd}(ab),x):
x\in X\setminus\{a,b\}\}$ (distance from any third point to the *segment*). The
closest point of the segment to $x$ has $|ax|\ge d/2$; the tight bound is therefore
$\mathrm{lune}\beta(ab)=1\Rightarrow\mathrm{vac}(ab)>d\sqrt{\beta^2-1}$ for
$\beta\ge1$, decreasing to $0$ at $\beta\to1$ (the segment's midpoint is always in
$L_\beta$).

## Assumptions

Positions are distinct (TSPLIB EUC_2D coordinates are distinct in all GE data;
degenerate coincident positions would make $d=0$ and the definitions vacuous).
All tests are in plane float geometry, not integer weights. Labels (tour edges)
always come from integer TSPLIB weights; the geometric indicator is a *feature*,
never a proof.

## Motivation

Gives the GE route one unambiguous name per geometric object, so that the
empirical finding [E4-GE-001](../empirical-findings/E4-GE-001-lune-ordering-not-delaunay.md)
can be stated without inheriting the refuted formulas of the old D-MB-001.

## Derivation

Both double-disk conditions follow from $|ax|^2\le 2(\beta d/2)^2-|x-c_1|^2$
expanded around the ball $B(a,\beta d)$: $x\in B(a,\beta d)\iff |ax|^2\le\beta d\,|ax|$,
and $|ax|^2\le \beta(x-a)\cdot(b-a)$ is exactly $|ax|\le\beta|ax|\cos\theta$ with
$\theta$ the angle at $a$. Nesting is immediate since $L_\beta\subseteq L_{\beta'}$
for $\beta\le\beta'$. The circumradius statement is the Delaunay in-circle
criterion (a circumdisk through $a,b$ has radius $\ge d/2$, and a third point
$x$ blocks it iff $|ax|\le 2R$ for the smallest such circle; taking $R=\beta d/2$
gives the lune).

## Evidence

Implemented in `tsp/routes/r4_ge/features.py`; verified against an independent
brute-force double loop on 200 random pairs of pr1002 for $\beta\in\{1,\sqrt2,2\}$
(0 mismatches; REPORT.md R0 note).

## Counterexamples

None (definitions). The *claim* "optimal tour edges are $\beta$-lune-empty" is
false for every $\beta<\sqrt2$ per the historical M-B construction (not adopted
here; see HANDOFF) and empirically for $\beta\le2$: see
[E4-GE-002](../empirical-findings/E4-GE-002-tour-edges-not-lune-empty.md).

## Status

2026-12-02: definitions stated and code-verified; V review pending.

## Dependencies

D-MB-001 (terminology), D-MB-002 (weights).

## Implications

Every GE claim about lune indicators must state $\beta$ and the disk convention.

## Open Questions

Whether the standard centre-moving lune (the family where the sharp $\sqrt2$
statement lives) has *better* conditional separation than the double-disk family;
not tested (the GE data uses the double-disk family only).

## Review Notes

Pending V.
