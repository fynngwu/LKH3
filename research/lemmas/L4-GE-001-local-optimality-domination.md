# L4-GE-001 — No constant-rank reach bound for optimal-tour edges (with explicit refutation)

- **Type:** Lemma / negative result
- **Route:** GE
- **Owner:** ge (Round 4)
- **Date:** 2026-12-02
- **Status:** refuted (the intended domination claim); the surviving statement is
  elementary and proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] classical 2-opt exchange and triple bypass;
  [ORIGINAL] the negative formulation, which the GE data forced.
- **Review:** unreviewed
- **Dependencies:** [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md)
  (tour, admissible 2-opt matching, $q_h$ rounding and its per-edge error bound);
  [T-MB-005](../theorems/T-MB-005-exact-uncrossing-and-contacts.md) (gain identity).

## Statement

Let $X$ be a finite Euclidean placement (or $h$-rounding as in D-MB-002) and $T$
an optimal tour.

1. **(Proved, elementary.)** The triple-bypass move on a path $x-a-b-y$ — remove
   the tour edges $xa$ and $by$, insert $xb$ and $ay$ — is an admissible 2-opt
   move with exact gain
   $$g = w(x,a)+w(b,y)-w(x,b)-w(a,y).$$
   Consequently an optimal (hence 2-opt-local) tour has $g\le0$ for every such
   path. No statement about a *third* vertex $u$ not on the path follows.
2. **(Refuted.)** The claim
   > "every edge $ab$ of an optimal tour has $w(a,b)\le d_2(a)$ and
   >  $w(a,b)\le d_2(b)$, where $d_m$ is the $m$-th NN distance"
   is **false for every constant $m$**, even $m=\Theta(n)$: the GE data contain
   reference-tour edges whose endpoint has $\ge8$ closer vertices (counts in
   [E4-GE-002](../empirical-findings/E4-GE-002-tour-edges-not-lune-empty.md)),
   and the classical construction below gives a family.
3. **(Surviving sound direction.)** A *necessary* condition is the degree
   structure only: at every vertex $v$ the two tour edges are *a* matching
   choice, so no per-edge length bound below the second-longest edge of any
   better matching can be excluded. In particular, no predicate of the form
   "edge longer than $c\cdot d_1$ is not in the optimum" is sound for any
   constant $c$.

## Assumptions

Symmetric weights; complete graph for the exchange argument; positions distinct
(else zero-length edges, D-MB-002 handles them and the argument degenerates).

## Motivation

The natural candidate-set design "$k$-nearest-neighbour graph contains the
optimum for $k$ large enough" and the screening "$w\le7d_1$" both rest on a reach
bound. Stating precisely what is and is not provable prevents repeating it as
a theorem, and it is the reason the GE route treats rank as a *feature*, not a
*filter*.

## Derivation

**(1)** Feasibility: deleting $xa,by$ from $x-a-b-y$ leaves the path $x\ldots y$
plus the single vertex $a,b$ chain as one path; inserting $xb,ay$ closes one
cycle (D-MB-002, admissible matching for order $x,a,b,y$). Gain is removed minus
inserted = $w(x,a)+w(b,y)-w(x,b)-w(a,y)$. No third point enters.

**(2) Explicit family.** Take $a=(0,0)$, $b=(L,0)$ with $L$ huge, and $m$ points
$q_1,\dots,q_m$ in a tiny disk of radius $\varepsilon$ around $(L/2,\varepsilon')$
just above the middle of $ab$; take $c=(-L,0)$ and $d=(2L,0)$, and the rest of the
tour far away. Any tour that replaces $ab$ must connect the $a$-side to the
$b$-side, and every such connection pays at least $\min_i(|aq_i|+|q_ib|) \ge L$,
so $ab$ is optimal by the cut argument while $|aq_i|\approx L/2$, i.e. $m$ closer
vertices. (In the GE data the same situation appears as long hull/chain edges in
circle instances — a systematic geometry, not an exotic construction.)

**(3)** Follows: a sound filter of the considered shape cannot exist, independent
of any computation.

## Evidence

Tour-edge rank distribution from the GE dev suite (`make_dataset.py`), fraction
of reference-tour edges with `knn_rank_min` $\ge3$ (i.e. not inside the
2-nearest-neighbour reach of the worse endpoint):

| instance | tour edges | rank>=3 | rank>=8 | rank>=16 |
|---|---|---|---|---|
| pr1002 | 1002 | 17.0 % | 8 | 3 |
| d1291 | 1288 | 10.6 % | 34 | 3 |
| nrw1379 | 1379 | 13.9 % | 2 | 0 |
| fl1400 | 1397 | 27.6 % | 19 | 6 |
| d1655 | 1654 | 11.2 % | 6 | 0 |
| pr2392 | 2392 | 14.6 % | 19 | 3 |
| u1k | 1000 | 18.0 % | 5 | 0 |
| c1k | 999 | 17.2 % | 14 | 8 |
| g1k | 1000 | 13.3 % | 0 | 0 |

So a $d_2$ reach filter drops 10–28 % of tour edges, and no constant $m$ bound
holds; for $m=16$ (the 10NN ternary candidate reach of LKH's quadrant steps)
isolated violations remain in 5 of 9 instances. Raw:
`tsp/routes/r4_ge/data/ds_*.npz` (git-ignored).

## Counterexamples

The family in (2); the data in Evidence. The *intended* proof attempt via "2-opt
with a tour neighbour $u$ of $a$" fails because the relevant gain is
$w(a,u)+w(b,y)-w(u,b)-w(a,y)$, which the triangle inequality does not sign.

## Status

2026-12-02: statement (2) refuted, (1)/(3) elementary and proved. V review pending.

## Dependencies

D-MB-002, T-MB-005.

## Implications

(i) Candidate generation may be *statistical*, not sound; a "completeness" claim
for a geometric candidate set is a research programme, not a lemma.
(ii) Rank-band data (rank 1–2 edges are 84–94 % tour edges; rank $\ge8$ edges are
0.1–4 % tour edges) are the correct input for a learned candidate score.

## Open Questions

The classical random-instance degree bound (tour neighbours within the
$k$-th nearest, $k=O(\log n)$ in probability) — literature pass needed; and
whether a *provable* with-high-probability statement exists for TSPLIB-like
geometries.

## Review Notes

Pending V.
