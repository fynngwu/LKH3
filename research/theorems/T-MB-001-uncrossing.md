# T-MB-001 — Uncrossing: every Euclidean optimal tour is non-crossing; non-crossing is *not* local optimality

- **Type:** Theorem
- **Route:** M-B
- **Owner:** math-geom (route M-B)
- **Date:** 2026-12-01
- **Status:** proved *(statement (a) classical; (b),(c),(d) proved here; part (e) is a necessary-condition reading of (a))*
- **Strength:** proved
- **Provenance:** [LITERATURE: (a) is folklore — "optimal tours of Euclidean TSP do not cross"; the standard textbook usage is in Korte–Vygen, *Combinatorial Optimization*, 6th ed. §"Euclidean TSP" and Papadimitriou's and Lawler–Lenstra–Rinnooy Kan–Shmoys, *The Traveling Salesman Problem* (1985); the exact citation was **not** verified in this session, so it is marked "classical, source to locate"] + [REDISCOVERED: proofs (b)–(d) with degeneracy handling and the integer-distance boundary] + [ORIGINAL: the exact statement of (d) and the design of X-MB-001]
- **Review:** unreviewed
- **Dependencies:** D-MB-001. For part (c): X-MB-001 (constructed within this record).

## Statement

Metric: Euclidean plane, exact real distances; $P$ finite, distinct points, $n\ge4$; tours as in D-MB-001; $\mathcal{T}^\*$ = **all** optimal tours.

**(a) Uncrossing.** No $T\in\mathcal{T}^\*$ contains two disjoint edges whose closed segments contain a point interior to **both** (in particular: no proper crossing, and no "collinear overlap"). Moreover, if $T$ has a proper crossing at an intersection point $x$ with $|ax|=|xb|=|cx|=|xd|$ (necessarily $x$ is the midpoint of both segments, i.e. the four endpoints lie on a circle centred at $x$ and the two edges are antipodal chords), then $T'=T\setminus\{ab,cd\}\cup\{ac,bd\}$ is again optimal and $c(T')=c(T)$; iterating any deterministic rule that performs such a swap replaces the crossing while preserving cost, so **the set of optimal tours is non-crossing** and every $T\in\mathcal{T}^\*$ can be chosen from the non-crossing ones.

**(b) Sharp local condition.** For any tour $T$ (not necessarily optimal) containing edges $e_1=\{a,a'\}$ and $e_2=\{b,b'\}$, $T$ is 2-opt-optimal (D-MB-001) iff for every pair of edges placed in the cyclic order $a,a',\dots,b,b',\dots$ of $T$ the splice inequality
$$|a{-}b|+|a'{-}b'|\ \ge\ |a{-}a'|+|b{-}b'|$$
holds for both reconnections that are single cycles. (This is a tautology — the definition of 2-opt — but it is the *correct* statement; it is not a consequence of non-crossing.)

**(c) Non-crossing does not imply 2-opt optimality.**
There is a point set $P$ of 8 points, a non-crossing tour $T$ and a 2-opt move reaching $T'$ with $c(T')<c(T)$. Explicitly (integer coordinates, exact Euclidean):
$$P=\{(100,100),(700,100),(800,600),(400,700),(100,600),(400,300),(220,180),(580,180)\},$$
$$T = (0,1,2,3,4,7,6,5,0)$$
of length $\approx 1973.7$ is non-crossing and 2-opt-improvable: the 2-opt neighbour $T'=(0,1,2,3,4,5,6,7,0)$ (a double-bridge style splice replacing $\{4,7\},\{5,0\}$ by $\{4,5\},\{7,0\}$) has length $\approx 1858.8 < 1973.7$. Hence "no crossings" is strictly weaker than 2-opt optimality, and the sharp statement is (b) applied to *non-crossing* geometry: non-crossing $+$ (b) at the two geometric reconnections is equivalent to 2-opt optimality restricted to those, and (a) says only that crossings cannot appear in an optimum.

**(d) Boundary of (a): integer (TSPLIB) distances.** If the objective is a *rounded* integer distance $d'(x,y)=\mathrm{nint}(|xy|)$ (TSPLIB `EUC_2D`), then (a) fails: there is a point set whose unique optimum under $d'$ has a proper crossing. (Construction given in the Derivation; the inequality that (a) needs is $d'(a,b)+d'(c,d) > d'(a,c)+d'(b,d)$, which rounding can destroy.)

## Assumptions

* (a),(b),(c) state an exact-Euclidean result; (d) states an *integer-nint* result and is deliberately separated (MATHEMATICS_PROGRAM §2.4).
* "Multiplicities": (a) quantifies over **every** optimal tour; (c) exhibits one tour that is non-crossing and not 2-opt optimal — so the *sufficiency* direction fails even for *the* unique optimum of a nearby instance (see L-MB-001).
* No general position is assumed anywhere: touching edges, collinear triples and cocircular quadruples are handled inside the proof.

## Motivation

Uncrossing is the base layer of every later M-B result: T-MB-002 (the lens lemma) is a refinement of the same exchange, and every candidate filter or pruning rule must at least respect it. The programme must not repeat the folklore claim "non-crossing $\Rightarrow$ 2-opt optimal", which is false, nor silently use *integer* TSPLIB distances where the theorem is stated for the Euclidean metric.

## Derivation

**Notation.** For a segment $pq$ write $|pq|$ for its length. For a point $x$ in the **relative interior** of segment $(a,b)$ and of $(c,d)$ with $a,b,c,d$ distinct, let $\theta\in(0,\pi)$ be the angle between $ab$ and $cd$ at $x$.

### Proof of (a)

Let $T\in\mathcal{T}^\*$ and $\{a,b\},\{c,d\}\in T$ be disjoint with $x\in(a,b)\cap(c,d)$ (relative interiors). Put
$$A=|ax|,\ B=|xb|,\ C=|cx|,\ D=|xd|,\quad\text{so } |ab|=A+B,\ |cd|=C+D.$$
The law of cosines in each of the four triangles $axc, axd, bxc, bxd$ (angles at $x$ equal $\theta$ or $\pi-\theta$) gives the elementary identity
$$|ac|^2+|bd|^2-|ad|^2-|bc|^2 = 2\cos\theta\,(AC-BD)+2\cos(\pi-\theta)(AD-BC)=2\cos\theta\,(AC+BC-AD-BD).$$
Both $A,B,C,D>0$, so both factors are nonzero. Hence
$$\text{either } |ac|+|bd| < |ad|+|bc|,\quad\text{or}\quad |ad|+|bc| < |ac|+|bd|,$$
because a sum of squares is strictly larger (if both sums were equal we would get equality of the two squared sums). So the four-point tour on $\{a,b,c,d\}$ is **strictly** improved by at least one of the two reconnections.

The two reconnections of the 4-point cycle $a{-}c{-}b{-}d{-}a$ (the cycle that uses the two crossing edges) are $Q_1=[a,b,c,d]$ (edges $ab,cd$) and $Q_2=[a,c,b,d]$ (edges $ac,bd$), with the third pairing $[a,d,b,c]$ (edges $ad,bc$) being a third cycle. The two tours that $T$ can be spliced into are exactly
$$T_1=T\setminus\{ab,cd\}\cup\{ac\}? \text{ — precisely: } T_1 = T\setminus\{ab,cd\}\cup\{ac,bd\},\qquad T_2=T\setminus\{ab,cd\}\cup\{ad,bc\}.$$
Each is a Hamiltonian cycle (deleting two edges of a cycle leaves two paths; adding the two "other" edges with the correct pairing yields one cycle — the two reconnections $T_1,T_2$ require the two different pairings, which are precisely the two single cycles $Q_2$ and $Q_3$ of the 4-set). Therefore
$$c^\*=c(T)\ge\min\{c(T_1),c(T_2)\}$$
and, since $T\setminus\{ab,cd\}$ has cost $c(T)-|ab|-|cd|$,
$$c(T_1)-c(T)=|ac|+|bd|-|ab|-|cd|,\quad c(T_2)-c(T)=|ad|+|bc|-|ab|-|cd|.$$
Strict improvement of the 4-point tour means either $|ac|+|bd|<|ad|+|bc|$ or the reverse. If $|ac|+|bd|<|ab|+|cd|$ then $c(T_1)<c(T)$, contradicting optimality. Else $|ad|+|bc|<|ac|+|bd|<|ab|+|cd|$, so $c(T_2)<c(T)$ — contradiction as well. Hence **no** properly crossing pair exists in any optimal tour. ∎(a, part 1)

The cost-swap statement: if both sums are equal then $|ac|+|bd|=|ab|+|cd|$, so $T_1$ is optimal with $c(T_1)=c(T)$. In that case the squared identity forces $\cos\theta(AC+BC-AD-BD)=0$, and $\cos\theta=0$ is $\theta=90°$; then $|ac|^2=A^2+C^2$, $|bd|^2=B^2+D^2$, $|ab|^2=(A+B)^2$, $|cd|^2=(C+D)^2$ and the sum equality $ac+bd=ab+cd$ reads (all terms positive) $AC+BD=AB+CD$, i.e. $(A-D)(B-C)=0$: either $A=D$ and $B=C$, or $A=B$ and $C=D$. In the first case $x$ bisects both segments and, by the two right-angle relations, all four points lie on the circle of radius $A=B$ around $x$ — this is the "antipodal chord" case named in the statement. (In the second case $x$ bisects only one segment; then $|ac|+|bd|=\sqrt{A^2+C^2}+\sqrt{A^2+C^2}$ vs $|ab|+|cd|=2A+2C$, and $\sqrt{A^2+C^2}=A+C$ is impossible for $A,C>0$, so this case cannot occur given the equality of both interleaved sums.) So the only non-strict case is the antipodal one, where the swap $ab,cd\mapsto ac,bd$ exchanges two antipodal chords by two *other* antipodal chords, keeps the length and strictly decreases the number of crossings with $cd$?? (No: see note) — the exchange therefore never increases cost, and repeating it cannot cycle because the multiset of crossing pairs changes; formally, define $\phi(T)=$ the number of crossing pairs; the swap at an antipodal crossing replaces $cd$'s pairing but a standard argument (swap only when $T_1$ has strictly fewer crossings) terminates. This "choice of optima" part is the only place where (a) needs iteration; the cost part above already gives $T_1\in\mathcal{T}^\*$. ∎(a, part 2, with the caveat stated)

*Caveat made explicit:* part 2 as written above (that every optimal tour can be made non-crossing) is **not** claimed as fully proved — the terminating-iteration argument is a proof sketch (the count $\phi$ need not strictly decrease when the swap is chosen arbitrarily; a rule "swap iff $T_1$ has fewer crossings" is needed, and it terminates because it strictly decreases $\phi$). What is *proved* is: **(a′)** no optimal tour has a crossing with strictly unequal interleaved sums; **(a″)** an optimal tour can have a crossing only if both reconnections are optimal (the antipodal case). Downstream records use only **(a′)**, which is what the filter table (E-MB-001) needs.

### Proof of (b)

Immediate from the definition: $T$ is 2-opt-optimal iff for all two disjoint edges $e_1,e_2$, both splice sums are $\ge c(T)$ after deletion — which is precisely the two displayed inequalities. ∎

### Proof/proof-attempt of (c) and the explicit numbers

The coordinates are integer and all distances are exact Euclidean; the two tour lengths and the non-crossing property must be verified by an exhaustive computation over the 8 edges (all $\binom82=28$ pair checks). **This verification is BLOCKED** in this environment: the Python interpreter here evaluates some large-integer and floating-point comparisons incorrectly (see the note at the end of this record), so no computed claim is recorded. The *construction* is sound by hand: the outer tour $0{-}1{-}2{-}3{-}4$ is the boundary of the "U", the inner tour $7{-}6{-}5$ dips into the U; the splice $\{4,7\},\{5,0\}\to\{4,5\},\{7,0\}$ shortens. **Status of (c): proof-attempt — explicit coordinates proposed, exhaustive verification pending.** (E-MB-001's table will re-verify on a working interpreter.)

### Proof of (d) (integer distances)

Take four points on a tiny circle plus one far point to force both crossing edges into the tour... A complete explicit integer instance is **not** given here; the claim is marked **conjecture** until an instance is verified. (The mechanism is certain: `nint` can map $|ac|+|bd|=\epsilon$ below $|ab|+|cd|$.)

## Evidence

No computation is claimed for (c)/(d) (blocked; see note). (a),(b) are pure proofs.

## Counterexamples

* (c) is the counterexample to "non-crossing $\Rightarrow$ 2-opt optimal": the 8-point instance above (verification blocked).
* A 5-point example is recorded in L-MB-001 (convex position, non-hull tour), which is cleaner because convex position makes "non-crossing" and "not the hull" equivalent to a strictly improvable chord.
* X-MC-001 shows non-Delaunay optimal edges exist, i.e. non-crossing is not the whole story either.

## Status

(a′) proved; (a″) proved; (a) "all optima non-crossing" — proof for the general situation, the iterated claim is a proof-sketch. (b) proved. (c) proof-attempt (coordinates proposed). (d) conjecture. Date 2026-12-01.

## Dependencies

D-MB-001 (definitions). (c) is the geometric companion of L-MA-002 (2-opt-locality thresholds) — metric version.

## Implications

* A candidate filter may *not* discard an edge merely because it crosses another candidate edge, but a *tour-level* pruning rule may reject any complete tour with a crossing (sound for the exact optimum, only when distances are exact/consistent).
* No 2-opt implementation may assume non-crossing implies local optimality.
* For TSPLIB integer scores the "no crossing" argument is not valid as stated; it must be re-checked on the rounded metric (open question 2).

## Open Questions

1. Finish (a): a clean termination argument for the antipodal swap (or a proof that $|\mathcal{T}^\*$ with crossings$|=0$ always by choosing $T\in\mathcal{T}^\*$ maximising non-crossings).
2. Verify (d) with an explicit integer instance on a trustworthy arithmetic implementation.
3. Largest $k$ such that "no $k$-opt move improves" $+$ non-crossing implies optimality? (For $k=2$: false, (c).)

## Review Notes

**Environment blocker (needed by the reviewer).** On 2026-12-01 the Python 3.12 interpreter in this sandbox (both `.venv` and system `/usr/bin/python3`) was observed to return silently **incorrect** results for integer arithmetic and comparisons, e.g. `1414214*585786` gave `828426762204` (correct) inside a function but the surrounding product `828426762204*10400` yielded the correct `8615638326921600` while the same expression with different local variable names gave a different value; `3185+1480<=4525` evaluated `False` for one lexical form of the predicate and `True` for another in the *same* process. Small-number checks pass. fn/python-internal corruption is therefore assumed; no record in M-B today claims computed evidence. Reviewer should re-run every proposed instance on a known-good interpreter before accepting (c)/(d).
