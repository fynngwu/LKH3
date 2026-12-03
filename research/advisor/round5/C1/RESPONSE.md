# C1 — Accumulate compatibility, not scalar regret

My recommendation is to separate two questions. **What first becomes impossible at a given cost budget?** The answer is an inclusion-minimal forbidden lock set. **How can one compute that impossibility without enumerating global tours?** The exact object to compose is a cost table indexed by boundary connectivity. Neither object is guaranteed small. The useful research question is when it becomes small, or when a small part of it gives a certificate.

## A hand calculation: two overlapping cuts explain the seven-city example

The matrix in [QUERY.md](<research/advisor/round5/C1/QUERY.md#L55-L76>) is realized by the following coordinates, in vertex order:

\[
(0,0),\quad (-10,0),\quad(-9,0),\quad(8,11),\quad(1,11),\quad(11,11),\quad(-9,11).
\]

Each coordinate gap of width \(w\) contributes \(w\) per crossing of its cut. Every tour crosses a nontrivial cut an even number of times, at least twice. The resulting lower bound \(2(21+11)=64\) is attained by \(1-2-0-4-3-5-6-1\). Thus each extra *pair* of crossings incurs exactly twice the gap width in excess of 64. The key cuts are \(X=\{1,2,6\}\), of width 9, and \(Y=\{0,1,2\}\), of width 11. All three locks \(e=06,f=13,g=24\) cross both. The difference cells are the singleton vertices 0 and 6; the other two cells are \(\{1,2\}\) and \(\{3,4,5\}\).

- **Why each singleton costs at least 18.** To beat 18, both cuts must have exactly two crossings. The two incidences at each of 0 and 6 already account for four crossings in the sum over both cuts (the edge 06 counts twice). An additional edge from \(\{1,2\}\) to \(\{3,4,5\}\), such as \(f\) or \(g\), is therefore impossible. With \(e\) locked, one crossing in each cut remains. The two remaining neighbors of 0 and 6 must then belong to the *same* other cell: choosing different cells would use the same cut twice. This leaves the opposite cell disconnected. The two tours below show that the lower bound is attained for all three singletons.
- **Why \(ef\) and \(eg\) cost 18 but \(fg\) costs 38.** The tours \(0-2-1-3-5-4-6-0\) and \(0-1-2-4-5-3-6-0\) each cost 82. For \(fg\), if \(Y\) is crossed just twice, the bottom path is \(1-0-2\), and the top path from 3 to 4 has two orders, \(3-5-6-4\) (33) and \(3-6-5-4\) (47). The minimum total is \(29+21+19+33=102\). If both cuts are crossed at least four times, the excess is at least \(18+22=40\). In the remaining case, \(X\) is crossed just twice, so the left path is \(1-6-2\) (23) and the right path from 3 to 4 must pass through 0 and 5, at cost at least 37. The total is then at least \(29+21+23+37=110\). **The best tour cost in the query's \(fg\) row should read 102, not 100.** Its stated loss 38 and \(\alpha=20/18\) are correct.
- **Why \(efg\) costs 40.** Three forced crossings of each cut round up to at least four. The tour \(1-6-0-2-4-5-3-1\) costs 104, attaining the resulting lower bound. At budget 38 above optimum every pair is affordable but the triple is not. The pair-only Möbius truncation gives \(54-18-18+2=20\), which even falls below the known pair loss 38; the missing third-order coefficient is \(+20\).

**Generalization (proved).** For Manhattan distances, sum the exact weighted crossing counts over coordinate gaps. More generally the same argument works for any given nonnegative cut-metric decomposition. Parity and the locks give a first lower bound on each cut; degree and connectivity in the cells of *overlapping* cuts give joint restrictions on how those lower bounds can be attained. Compare the resulting bound with a feasible completion, and subtract the true baseline optimum. The coordinate bound need not be attained in general. In this example the cuts give a mechanism: some locks use crossing slots in the same cheap completion; others leave an impossible residual connectivity requirement. An explanation based only on edge lengths or pairwise geometric proximity would miss this.

## 1. What set-function class should be tested first?

**Provable now.** Start with the threshold filtration of finite simplicial complexes (downward-closed families). At budget \(t\), let \(W_t(e)\) be the set of tours of cost at most \(\operatorname{opt}+t\) that **contain** \(e\). Then

\[
R(F)\le t \quad\Longleftrightarrow\quad \bigcap_{e\in F}W_t(e)\ne\varnothing.
\]

Equivalently, the affordable lock sets form the nerve of these witness sets, or the downward closure of the affordable tours. Its minimal nonfaces form a hypergraph of budget-dependent conflicts. For positive singleton losses \(a\le b\), the pair is in the bottleneck regime iff its witness sets overlap at \(b\); it is strictly intermediate iff they first overlap in \((b,a+b)\), and strictly super-additive iff they are still disjoint at \(a+b\). This is an exact classification given the witnesses, not an explanation of how often each case occurs. The query's language about *avoiding* edges reverses the constraint: these are containment witnesses.

There is an exact accumulable max rule if the objects are **hyperedges, not single edges**. Store each nonempty extendable \(H\) for which \(R(H)>\max_{e\in H}R(H\setminus\{e\})\), with weight \(R(H)\). Then \(R(F)\) is the largest stored weight activated by \(H\subseteq F\), with default zero. For a positive loss, take an inclusion-minimal subset of \(F\) with the same loss; it is one of the stored hyperedges. Under insertion of one lock only newly contained hyperedges can raise the maximum. The inventory can be large, but retaining any subset gives a certified lower bound.

The first informative subclass to test is **bounded rank of minimal budget conflicts** (a Helly-type condition on the witness sets). Rank at most \(k\), at all budgets and counting only extendable blockers, is equivalent to exact reconstruction on feasible lock sets by \(R(F)=\max_{H\subseteq F,\,|H|\le k}R(H)\). The cheapest exact rank-2 test is a triple whose three pairs have witnesses at the maximum pair budget but whose triple has none. The seven-city triple at budget 38 refutes rank 2. Each strict gap in the storage test above gives the exact interval \([\max_{e\in H}R(H\setminus\{e\}),R(H))\) on which \(H\) is a minimal blocker. No Möbius computation is needed.

A min-over-witnesses representation is exact with hard feasibility and an additive tour cost; a min–max rewrite allowing arbitrary witness labels or arbitrary hyperedges is essentially universal and buys nothing by itself. I would not prioritize a direct valuated-matroid or M-convex model on tour incidence vectors: no single-edge exchange can turn a tour into a different tour while preserving all degrees, so the tour domain already fails the requisite exchange axiom. This does not rule out a useful relaxation or a different projected domain.

**Reasonable conjecture.** On structured Manhattan data, a useful fraction of low-budget blockers will have small certificates formed by a few heavy gaps and connectivity constraints in their overlapping cells. Test certificate quality, not whether the tautological filtration exists. **Speculation.** The observed bimodality may come from cheap witness families persisting over a range of budgets, followed by discrete jumps when an extra crossing or different port pairing is necessary. Four examples do not prove that the intermediate interval is usually empty, even after conditioning on geometry.

## 2. What carries the interaction, and what would falsify it cheaply?

**Provable now.** The budget hypergraph is the right *global certificate*. It records which alternatives lack a common witness; it is not, by itself, a compact regional state. For a *regional carrier*, partition the edge set into scopes and keep the minimum cost of a feasible partial solution for each boundary signature: the partial degree at each shared vertex and the matching of degree-one endpoints induced by the partial paths. Require forgotten vertices to have degree two; reject closed components before final closure (a completed tour may be tracked separately). Include crossing edges in explicit scopes or as choices of a connector. Components not yet closed are paths, so the signature contains exactly the connectivity needed to tell whether joining two partial solutions creates a subtour. Matching degrees and gluing the pairings gives the parent state; costs add and one minimizes over all compatible decompositions. For a given signature a more expensive realization cannot help any exterior completion. That is the exact dominance rule underlying the composition.

This is the broader min-plus form of the two-port DP. A region with several possible ways to connect to the exterior must retain several entries; collapsing them to one scalar throws away precisely the information that produces the observed conflicts. In a complete graph, a geometric region need not have a small exact interface: the possible crossing edges must be represented or safely excluded. Nothing here promises a constant-size summary or a local-only decision for \(\alpha\).

**Cheap falsifier of a proposed compression, not of the exact construction.** On the seven-city cuts, or a small grid split, group partial path covers by the proposed reduced signature (e.g. degree vector without pairing). Look for two in the same bucket and one exterior compatible with exactly one of them. To show the reduced summary gives a wrong minimum conditional on a fixed exterior, retain the cheapest partial cover in each bucket and find an exterior that needs a discarded one. The full boundary signature predicts this test cannot distinguish two valid partial realizations with the same full signature. A regional cost table with a bounded number of useful entries is a conjecture to test, not a consequence of contraction.

The seven-city triple disproves a degree-two Möbius model and the rank-2 max model. A single triple does **not** disprove every nonlinear rule on the numerical singleton and pair data; that would require, for example, two labeled triples with identical such data but different triple losses.

## 3. When is additivity true, and what bound survives coupling?

**Provable now.** Fix scopes with disjoint edge costs, and assign each lock to its scope. Let \(s=(s_i)_i\) range over compatible boundary profiles (include a connector profile if needed). Write \(Q_i^0(s_i)\) and \(Q_i^{F_i}(s_i)\) for the unlocked and locked local minima; omit profiles with no unlocked realization. Define \(d_i(s_i)=Q_i^{F_i}(s_i)-Q_i^0(s_i)\), allowing \(+\infty\). Let \(D(s)\) be the total unlocked minimum at profile \(s\), minus the global optimum. In particular, \(D(s)\ge0\) and \(\min_s D(s)=0\). Then exactly

\[
R(F)=\min_{s\text{ compatible}}\left[D(s)+\sum_i d_i(s_i)\right].
\]

Let \(\ell_i=\min_s d_i(s_i)\) over unlocked compatible profiles (one can relax this to local profiles for a cheaper, possibly weaker bound). For any chosen unlocked-compatible profile \(\hat s\),

\[
\sum_i\ell_i\;\le\;R(F)\;\le\;D(\hat s)+\sum_i d_i(\hat s_i).
\]

For feasible locks the lower bound is attained **iff** an unlocked-optimal compatible profile attains every regional minimum increment simultaneously. At such a profile each standalone loss is also \(\ell_i\), so the joint loss is their sum. This common-profile condition is much weaker than a Cartesian product of all feasible alternatives. It is sufficient, not asserted necessary for equality with the sum of standalone losses. Coupling can break that equality in either direction: a shared alternative can charge \(D\) just once, whereas individually cheap profiles may have no common cheap locked completion. More precisely, if the standalone minima for two scopes have a common minimizing profile \(s^*\), then the joint loss is at most the sum of the standalone losses minus \(D(s^*)\).

Even the supplied rectangle has exact additivity of a pair of locks with nonproduct support. Take \(0<a<b\) and the locks \(AB,AC\). The perimeter has \(AB\) only, the \(4a+2b\) tour has both, and the \(2a+4b\) tour has \(AC\) only. No tour has neither although both bits can separately be zero. Yet \(R(AB,AC)=2a=0+2a\). This is an example of value additivity, not two positive independent penalties. The grid-chain count product proves zero-loss factorization; positive-loss additivity requires factorization of the relevant feasible *cost minima* or another certificate such as the one above. Conversely, introducing a coupling does not imply strict failure of additivity.

**Disposition of the six derivations.** (1)–(4) are dead as universal scalar laws. In (1), the rectangle refutation uses the **two diagonals**, which always occur together; not all rectangle singletons are free. In the \(a/b\) family the advertised positive pair loss applies, for \(b>a\), to an adjacent pair in the all-\(b\) cycle; an opposite pair also occurs in a cheap tour. For \(b<a\) the \(a\)-edges are not individually free. (5) is valid but incomplete: contraction is a special case of boundary-conditioned composition. (6) is a valid identity but not a justified low-degree approximation; cross-block coefficients do vanish under genuine additivity. Nonzero coefficients are not the same thing as minimal budget conflicts.

## Next actions for the executor

1. **Audit the benchmark and compute the blocker spectrum.** Correct the seven-city \(fg\) cost to 102, and confirm the 82, 102 and 104 witnesses. Using exact tour enumeration or the existing DP, compare \(R(H)\) with \(\max_{e\in H}R(H\setminus\{e\})\) on extendable triples and quadruples; record blocker rank and budget interval, and hunt for matched singleton/pair tables with unequal triple losses.
2. **Try a cut certificate before fitting a scalar rule.** In the seven-city instance and the small Manhattan cases, compute the parity bound, then add degree and no-disconnection conditions on the cells of the two heaviest relevant overlapping cuts. Compare both bounds with exact pair and triple losses. Hunt specifically for low-budget blockers that these two-cut certificates cannot see.
3. **Prove and stress-test the boundary-state gluing lemma.** Use partial path covers on one small split to compare full (degree, pairing) states with degree-only states. Find a same-degree/different-pairing collision and an exterior completing only the discarded state, or report that the chosen split has no collision.
4. **Measure what survives coupling.** In the grid chain, compute the regional increment minima and whether a baseline-optimal compatible profile attains all of them for internal locks and for one seam-coupled lock set. Report the two bounds and exact loss separately; hunt for a coupled case with two strictly positive standalone losses whose sum remains exact.
