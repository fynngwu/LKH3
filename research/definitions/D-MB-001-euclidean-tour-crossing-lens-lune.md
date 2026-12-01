# D-MB-001 — Euclidean tour, crossing, 2-opt, lens/lune objects

- **Type:** Definition
- **Route:** M-B
- **Owner:** math-geom (route M-B)
- **Date:** 2026-12-01
- **Status:** proved *(a definition is not "true"; status records that the entry is unambiguous and every concept below is used in a later M-B record)*
- **Strength:** proved
- **Provenance:** [REDISCOVERED] (standard objects of Euclidean TSP geometry; the specific named quantities `Λ`, `cross`, `T_2opt` are [ORIGINAL] notation introduced by M-B for exact statement reuse)
- **Review:** unreviewed
- **Dependencies:** none (self-contained). Later: T-MB-001, T-MB-002, L-MB-004, T-MB-003, T-MB-004, E-MB-001.

## Statement

**Setting.** Let $P=\{p_1,\dots,p_n\}\subset\mathbb{R}^2$, $n\ge 3$, with all points distinct. Write $|xy|$ for the Euclidean distance, and for a set $S$ let

$$c(S)=\sum_{\{x,y\}\in S}|xy| .$$

**Tours.** A tour is a Hamiltonian cycle on $P$, taken as the set $T\subset\binom{P}{2}$ of its $n$ edges (undirected, unoriented). $\mathcal{T}$ = set of all tours, $c^\*= \min_T c(T)$, $\mathcal{T}^\*=\{T:c(T)=c^\*\}$ (all optima; $\mathcal{T}^\*$ may have $>1$ element). For a metric $d'$ other than Euclidean, $c_{d'}$, $\mathcal{T}^\*_{d'}$ are defined verbatim with $d'$.

**Crossings.** For $\{a,b\},\{c,d\}\in\binom{P}{2}$ write $\operatorname{cross}(\{a,b\},\{c,d\})$ iff $\{a,b\}\cap\{c,d\}=\emptyset$ ("disjoint") and the open segments $(a,b)$, $(c,d)$ meet. Two disjoint edges are **properly crossing** iff their closed segments meet in exactly one point interior to both. (Intersections at endpoints are impossible for disjoint edges; "touching" means the two segments are collinear and overlap or meet at an interior point of both — for *touching* edges both endpoints of one lie on the line of the other.)

**2-opt.** The 2-opt neighbourhood of $T$ consists of all $T'$ obtained by deleting two edges $\{a,a'\},\{b,b'\}$ of $T$ (with $a,a',b,b'$ the four distinct vertices in cyclic tour order) and reconnecting as $\{a,b\},\{a',b'\}$ or $\{a,b'\},\{a',b\}$, the reconnect that is a single cycle being "the" 2-opt move for that pair of edges when the other reconnect is guaranteed to be two cycles. $T$ is **2-opt optimal under $d'$** iff $c_{d'}(T')\ge c_{d'}(T)$ for every 2-opt neighbour $T'$.

**The three geometric neighbourhoods** (metric: Euclidean, $|ab|$; degeneracy: closed sets, all inequalities non-strict).

1. *Gabriel lens* $L(a,b)= B(a,|ab|)\cap B(b,|ab|)$ where $B(x,r)$ is the closed disk. Algebraically, for $x\notin\{a,b\}$:
 $$x\in L(a,b)\iff |ax|^2+|xb|^2\le |ab|^2 \iff \angle axb \ge 90^\circ .$$
 (Pythagoras; equality $\angle axb=90^\circ=\angle xab=\angle abx$?? No: equality is $\angle axb=90^\circ$ and $x$ on the circle with diameter $ab$.)
 Hence every point of the open lens other than $a,b$ has $\angle axb>90^\circ$; the two lens boundary arcs are the closed semicircles with diameter $ab$.

2. *$\beta$-lune*, for a real $\beta\in(0,2]$: let $u=b-a$ and
 $$A_\beta=\Big(1-\tfrac{\beta}{2}\Big)a+\tfrac{\beta}{2}b,\quad B_\beta=\tfrac{\beta}{2}a+\Big(1-\tfrac{\beta}{2}\Big)b,$$
 $$L_\beta(a,b)= B\Big(A_\beta,\beta|ab|\Big)\cap B\Big(B_\beta,\beta|ab|\Big).$$
 For $\beta=1$ this is the Gabriel lens (the midpoint $A_1=B_1$); for $\beta=2$ it is $B(b,2|ab|)\cap B(a,2|ab|)$, the *second-order* lune (see the remarks below). $x\in L_\beta(a,b)$ (with $u=b-a$, $d=|u|^2$, $w=x-a$, $e=|w|^2$, $r=w\cdot u$) iff both of
 $$4\,d\,e - 4\beta\, d\, r - 3\beta^2 d^2 \le 0 \ \ (\ast_1)$$
 and the same inequality with $\beta$ replaced by $(2-\beta)$  $(\ast_2)$. Derivation of $(\ast_1)$: $|x-A_\beta|^2 = e - \beta r + \tfrac{\beta^2}{4}d$, so $|x-A_\beta|^2\le\beta^2 d$ becomes $e-\beta r+\tfrac{\beta^2}{4}d\le\beta^2 d$, i.e. $4e-4\beta r-3\beta^2 d\le 0$, and multiplying by $d>0$ gives $(\ast_1)$. $(\ast_2)$ is the same computation with $A_\beta$ replaced by $B_\beta=a+(1-\tfrac\beta2)(b-a)$, i.e. $\beta\mapsto2-\beta$ (both directions of the segment are covered, since $\beta\le2$). Both inequalities define disks in $x$, hence $L_\beta$ is an intersection of two disks: **convex**, closed and bounded, i.e. compact.

3. *$\beta$-skeleton* $\mathcal{G}_\beta=\big\{\{a,b\}\in\binom{P}{2} : L_\beta(a,b)\cap P=\emptyset \text{ or } = \{a,b\}\big\}$ — i.e. no third point in the closed lune. $\mathcal{G}_1$ is the Gabriel graph, $\mathcal{G}_2$ is the relative neighbourhood graph (RNG); for $\beta>2$ the lune contains the segment $[a,b]$, so $\mathcal{G}_\beta$ keeps no pair at all and is useless (only $\beta\le2$ is used).

**Definition of the lune density.** For an edge set $S$ and $x\in P$: $\deg_S(x)$; for an instance $P$ and $\beta$: $\kappa_\beta=\#\{\{a,b\}:\ L_\beta(a,b)\cap P\ne\emptyset,\ne\{a,b\}\}$ … (not used further).

## Assumptions

* Euclidean plane $\mathbb{R}^2$, exact real distances. Statements about TSPLIB "EUC_2D integers" instances are a **different** metric (TSPLIB's rounded integer distance, which is *not* a metric on the plane — it fails the triangle inequality in general) and are always labelled as such.
* $n\ge3$, distinct points; duplicate coordinates are treated as distinct vertices at distance $0$ (only relevant to the integer-distance discussion, never used in a geometric proof).
* Multiplicities of optima: every statement about "the optimal tour" is read as "every $T\in\mathcal{T}^\*$" unless stated.
* Closed neighbourhoods: "empty lens" always means "contains no point of $P\setminus\{a,b\}$". The *open* variants are only used where explicitly said.

## Motivation

Every M-B record refers to these objects. The programme's audit rule (MATHEMATICS_PROGRAM §2.4) forces an explicit metric and a "one optimum vs all optima" convention; both are fixed here once.

## Derivation

Definition only. The algebraic equivalences are one-line identities, stated so that later proofs can cite them:
* $|ax|^2+|xb|^2-|ab|^2 = |(x-a)-(x-b)|^2 - 2\,(x-a)\cdot(x-b)$ expanded gives $2(x-a)\cdot(b-x)$; and $\cos\angle axb=\frac{(a-x)\cdot(b-x)}{|ax||xb|}$, so $x\in L(a,b)\iff \angle axb\ge90^\circ$ (Thales).
* $\beta=2$: $A_2=b$, $B_2=a$, so $L_2(a,b)=B(b,2|ab|)\cap B(a,2|ab|)$, a convex region of width $2\sqrt3\,|ab|$ at its waist — *not* the segment. ($L_\beta$ is **not** monotone in $\beta$; in particular $L_1\subsetneq L_{1.5}$ can fail: the disks' centres move. Consequence recorded in T-MB-002: the skeletons $\mathcal{G}_\beta$ are not nested.)
* **Radial bound (exact, used by every filter implementation).** For $\beta\in(0,2]$ and $x\in L_\beta(a,b)$:
  $|x-A_\beta|\le\beta|ab|$ and $|A_\beta-a|=\tfrac{\beta}{2}|ab|$, hence $|ax|\le\tfrac{3\beta}{2}|ab|$; symmetrically
  $|bx|\le\tfrac{3\beta}{2}|ab|$. So **every lune member is within $\tfrac{3\beta}{2}|ab|$ ($\le3|ab|$) of each endpoint**,
  and for $\beta\le\sqrt2$ within $2.13\,|ab|$. A lune search therefore never needs points farther than
  $\tfrac{3\beta}{2}|ab|$ from $a$ or $b$. (A tighter bound may hold — not claimed here; this one is proved in one line
  and is what implementations use.)

## Evidence

No computation needed.

## Counterexamples

Not applicable. **Note.** A predecessor implementation in `tsp/routes/mb_geom/mbgeom.py` used the two inequalities
`(2-β)|ac|² + β|bc|² ≤ β(2-β)|ab|²` *and its symmetric swap*, calling the result the "β-lune". That set is a **petal of a weighted ellipsoidal pseudo-distance** (its bisector is an Apollonius circle), not the intersection of two equal disks, and it can be empty of any point (e.g. it excludes *every* third point for β=√2 under that formula). That object is recorded separately as D-MB-003 and is **not** used by any M-B theorem.

## Status

Definition, 2026-12-01.

## Dependencies

None. Used by T-MB-001, T-MB-002, L-MB-001, L-MB-003, L-MB-004, T-MB-003, T-MB-004, E-MB-001.

## Implications

Fixes the vocabulary so that "lens", "lune", "crossing" cannot drift between records; makes the metric and multiplicity conventions auditable.

## Open Questions

1. A single named inclusion chain $\mathcal{G}_2\subseteq\dots\subseteq\mathcal{G}_1\subseteq\mathcal{G}_0=$DT is stated in L-MB-003; the chain $\mathcal{G}_{\beta'}\subseteq\mathcal{G}_\beta$ for $\beta'\ge\beta$ (a lune monotonicity claim) is **false** in general (the endpoints move), so no such chain exists except at $\beta=2$.

## Review Notes

(unreviewed)
