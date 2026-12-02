# T-MB-006 — Sharp nearest-rounding margins for planar 2-opt uncrossing

- **Type:** Theorem
- **Route:** M-B
- **Owner:** math-geom (Round 3)
- **Date:** 2026-12-02
- **Status:** proved
- **Strength:** proved
- **Provenance:** [REDISCOVERED] Elementary quantization and triangle-deficit bounds; integer-lattice sharpness construction derived in this block, no priority claim. Nearest rounding convention: [official TSPLIB FAQ](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/TSPFAQ.html).
- **Review:** reviewed-by-AUD-V-003 (PASS, mathematical statement)
- **Dependencies:** [D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) (rounding/2-opt), [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md) (deficit decomposition).

## Statement

Let $G$ be the exact removed-minus-inserted gain of the **one admissible** 2-opt matching, and $G_h$ its gain when each distance is rounded half up to a multiple of $h>0$. Then $|G_h-G|<2h$ and:

- $G>0$ implies $G_h\ge-h$;
- $G\ge h$ implies $G_h\ge0$ (non-worsening);
- $G\ge 2h$ implies $G_h\ge h$ (strictly improving, so the given tour is not rounded 2-opt-local).

Both positive margin thresholds are sharp from below, even for four distinct integer-coordinate points with $h=1$ (or points in $h\mathbb Z^2$ in general). There are properly crossing pairs with $G\uparrow h$, $G_h=-h$, and pairs with $G\uparrow 2h$, $G_h=0$; one can use a unique rounded crossing optimum in the first case and a crossing rounded optimum tied with the hull in the second.

A sufficient **geometric** certificate uses $\rho$, the minimum of the four distances from the proper intersection to the segment endpoints, and $\phi\in(0,\pi/2]$, the smaller angle between the supporting lines. For either geometric pairing,

$$G\ \ge\ 4\rho(1-\cos(\phi/2)).$$

For fixed $\rho,\phi$ this lower bound is attainable by an admissible pairing with all four arms of length $\rho$. In particular any properly crossing pair in a rounded 2-opt-local tour must have $4\rho(1-\cos(\phi/2))<2h$.

## Assumptions

Complete undirected graph, planar Euclidean placements. The rounding estimate is independent of the geometry and applies to any two-out/two-in exchange. The angular estimate is only for proper crossings of two nonzero segments. No triangle inequality for rounded weights is assumed. Applies to mathematical half-up nearest rounding, not a guarantee for finite-precision implementations near their rounding thresholds, and not for a different weight convention such as `CEIL_2D`.

## Motivation

Replace unconditional integer-cost uncrossing by a certificate with explicit units, and distinguish loss of strict improvement from a genuine reversal. The sharpness question asks about the worst case, not the prevalence of near-parallel crossings in TSPLIB data.

## Derivation

**Rounding.** Each edge error $q_h(r)-r$ belongs to $(-h/2,h/2]$. The difference of two removed and two inserted errors is strictly between $-2h$ and $2h$, and $G_h$ is a multiple of $h$. Thus $G_h>G-2h$, giving the three stated discrete implications, including at the threshold endpoints. E.g. for the improving collinear matching of [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md), $G=2L$ so $L\ge h$ suffices for rounded strict improvement **if** that matching is admissible.

**Angle.** Let $\theta\in(0,\pi)$ be the angle between the rays from the crossing to the two endpoints of one inserted edge. The other inserted edge has the same angle (both rays reversed). For rays at fixed angle, the deficit from joining endpoints at distances $u,v$ is $u+v-|uv|_{\theta}$. Increasing $u$ by $z\ge0$ increases the new distance by at most $z$ by the triangle inequality, so the deficit is nondecreasing in $u$ and likewise in $v$. Setting both to the lower bound $\rho$ gives deficit at least $2\rho(1-\sin(\theta/2))$, since the chord length for equal radii is $2\rho\sin(\theta/2)$. Now $\theta\in\{\phi,\pi-\phi\}$, so $\sin(\theta/2)\le\cos(\phi/2)$. Sum the two deficits. Equality is obtained by taking different diameters of a circle of radius $\rho$ on the two lines and choosing the cyclic order with $\theta=\pi-\phi$ for the admissible matching. The exact gain is strictly positive there as well.

**Sharpness on the lattice.** Set $h=1$, $\alpha=\sqrt2$ and use integer $m>s>0$ with labels in order $p_0=(0,m),p_1=(s,m),p_2=(m,0),p_3=(m,s)$. The crossing tour `0-1-2-3-0` and hull `0-1-3-2-0` share edges $01,23$ of length $s$. Edges $03,12$ meet at parameters $m/(2m-s),(m-s)/(2m-s)\in(0,1)$. Their common length is $d=\sqrt{m^2+(m-s)^2}$; the hull replacements have lengths $\alpha m,\alpha(m-s)$. The exact gain as a function of $m$ is

$$G=\alpha\bigl(\sqrt{(2m-s)^2+s^2}-(2m-s)\bigr),\qquad
m(G)=\frac{s}{2}+\frac{\alpha s^2}{4G}-\frac{G}{4\alpha}.$$

Fix $t\in\{1,2\}$ and $0<\varepsilon<1/4$. Choose $s$ arbitrarily large with $\alpha s=k+\eta$, $k\equiv t\pmod 2$, $0<\eta<\varepsilon/100$. This uses density of multiples of $\alpha/2$ modulo $1$. For each such $s$, the $m$ interval giving $t-\varepsilon<G<t-\varepsilon/2$ grows in length as a positive constant times $s^2$, by the inverse formula; both ends grow like $s^2$, so $m>s$. Choose an integer $m$ in it with $\alpha m=b+1/2+\xi$, $b$ integer, $\varepsilon/20<\xi<\varepsilon/10$. The latter choice is possible in every sufficiently long integer interval: for irrational $\gamma$, pigeonholing fractional parts of multiples of $\gamma$ gives a positive integer $p$ with $0<\|p\gamma\|$ arbitrarily small (distance to the nearest integer). The points $j p\gamma$ modulo $1$ for $0\le j\le\lfloor1/\|p\gamma\|\rfloor$ have circular gaps at most $\|p\gamma\|$, in either direction. A translate of this finite set hits any fixed wider open interval, proving the bounded-gap property used for both $s$ and $m$.

The two replacements round to $b+1,b-k+1$ because $\xi>\eta>0$. Their exact sum is $2b-k+1+2\xi-\eta$. Therefore the removed pair length $2d$ is strictly below the odd integer $J=2b-k+1+t$ by $t-G-2\xi+\eta\in(0,\varepsilon)$. Each $d$ rounds down from just below $J/2$, so the rounded removed pair has sum $J-1$ and $G_1=(J-1)-(2b-k+2)=t-2$. The third tour uses both long matchings instead of the short matching of rounded weight $2s$, so for sufficiently large $s$ it costs strictly more than both (the long weights are of order $m$). Taking $\varepsilon\to0$ proves sharpness from below with the stated optimality/tie. Multiplying all coordinates by $h$ scales both gains by $h$.

## Evidence

The asymptotic claims follow from the construction, not a numerical search. The [verifier](../../tsp/routes/mb_geom/verify_round3.py) checks the $n=4$ near-threshold fixtures below by exhaustive enumeration of all three cycle edge sets, exact segment intersection and integer square-root bounds; the [compact output](../routes/MB/artifacts/round3-uncrossing.json) also contains the small reversal. No reference tour or randomness is used.

| $m,s$ | Exact $G$ enclosure | $G_1$ | Rounded optima |
|---|---|---:|---|
| $59584,408$ | $[0.991137385557,0.991137385561]$ | $-1$ | unique crossing |
| $10293,239$ | $[1.985022526004,1.985022526008]$ | $0$ | crossing and hull tied |

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 taskset -c 9 python3 -B tsp/routes/mb_geom/verify_round3.py
```

## Counterexamples

[X-MB-002](../counterexamples/X-MB-002-rounded-unique-crossing.md) is the hand-checkable $m=4,s=2$ reversal. The two displayed larger integer fixtures lie near the limits, but only the analytic construction supplies arbitrary closeness.

## Status

`proved` (2026-12-02), scoped by [AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md). Rounding endpoints, angular bound, and the lattice sharpness construction.

## Dependencies

[D-MB-002](../definitions/D-MB-002-embedded-tours-and-admissible-two-opt.md) and [T-MB-005](T-MB-005-exact-uncrossing-and-contacts.md), elementary triangle inequality, and the explicit irrational-rotation argument above. No lune/Delaunay hypothesis.

## Implications

Use $2h$ for a universal strict improvement test based only on the **admissible** exact gain, not $h$ or $0$. To exclude an unordered pair without knowing the cyclic order, require the margin for both matchings or use the uniform angular bound. The angular test may miss crossings with large imbalance in arm lengths. None of this certifies an individual edge exclusion or a performance gain.

## Open Questions

V should check the parity in the sharpness construction and reproduce the two integer fixtures with independent arithmetic. Next quantitative test: with fixed unit lattice and coordinate box $[0,M]^2$, can one bound how close the worst reversal gets to $G=1$ as a function of $M$? Exhaust $n=4$ first and derive a lower bound on the shortfall using separation between $\sqrt{s}$ and half-integers for squared integer lengths $s$.

## Review Notes

[AUD-V-003](../audits/AUD-V-003-round-3-geometry-ensembles-and-faces.md) independently accepted: Rounding endpoints, angular bound, and the lattice sharpness construction.
