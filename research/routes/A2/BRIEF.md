# A2 BRIEF — Path-block interface matrices and min-plus merge algebra

**Question (Q2):** which small mathematical object represents a path block while
preserving the connection information needed to merge and restore it?

Objects: `M_S(i,j)` = cheapest Hamiltonian path of `S` from `i` to `j`;
merge under a fixed block order
`M_AB(i,j) = min_{p∈A,q∈B} [M_A(i,p) + c(p,q) + M_B(q,j)]`.

**Already verified by the Lead** (`tsp/mathtools/coarsen.py`): on the 1-D
fixture `x = (0,2,3,6)`, `A={0,1}`, `B={2,3}`, the merge equals an independent
contiguous-visit brute force on all four port pairs: `M(0,3)=6, M(0,2)=9,
M(1,3)=8, M(1,2)=11`.

**Mandatory next steps**
1. State the exact hypothesis under which the merge formula holds (A visited
   contiguously and entirely before B, exactly one crossing edge) and prove it.
   Then show by counterexample what breaks if a block is entered twice, and
   quantify the loss.
2. **Algebra:** is the merge associative when the block order is fixed
   (`(A·B)·C = A·(B·C)`)? Is it commutative? Does it distribute over
   element-wise min? Prove what holds; the answers decide whether a
   balanced merge tree is legitimate.
3. **Approximation error propagation:** suppose `M̂_S` satisfies
   `|M̂_S(i,j) − M_S(i,j)| ≤ ε_S` for all ports. Determine exactly how the error
   grows in a merge tree (additive in ε? multiplicative in ports?). Then the
   harder question: what happens if the approximation is a *low-rank min-plus*
   object, and what is the cheapest correct bound one can carry?
4. **Multi-port boundaries:** when a block has 4 (or 6) external endpoints, the
   boundary state is not a matrix but a set of pairings. Define
   `M_S^{4}(pairing)` = cheapest set of internally vertex-disjoint paths in `S`
   realising a given pairing of the 4 ports, for all 3 pairings; verify against
   brute force at n ≤ 8. Decide whether the 4-port state is closed under merge
   (does it compose exactly?) and what 6 ports would require
   (3 pairings → 15 perfect matchings; is the state still finite and small?).
5. **Structure:** which instances force multi-entry optimal tours for a given
   partition (blocked/clustered geometry)? Construct the smallest witness and
   measure the loss of the *single-entry* restriction on it. This is the honest
   limit of the block representation and belongs in a Negative Result record.

**Deliverables:** `D5-A2-*` (definitions), `L5-A2-*` (associativity, error
propagation), `T5-A2-*` (multi-port composition), `X5-A2-*` (multi-entry
witnesses), code in `tsp/routes/r5_a2/`. `REPORT.md`, `NOTES.md`, `HANDOFF.md`.
