# Round 3 — an orbit certificate for tour comparisons

**Date:** 2026-12-02. **Status:** Lead derivation; requested as an additional
scoped check from V. This isolates the K5 argument proposed in the research
brief and makes one constructive extension; see the general sign-compatible
cone statement in [T-MA-001](../theorems/T-MA-001-neighbour-cone-overlay.md).

## The five exactly-three exchanges in K5

Use distinct undirected tours as edge sets, and let `T=01234`. Its chords form
the unique edge-disjoint complement `S=02413`. The rotation `i↦i+1 (mod 5)`
fixes each of these two tours as an edge set and is transitive on each of
their edge classes. Of the `4!/2=12` tours, one is `T`, one is `S`, and five
are obtained by cutting two nonadjacent edges of `T` and joining the two
remaining paths nontrivially. No tour has distance one from any other by
its degree constraints. A tour at distance four from `T` would have distance
one from the complement. The five remaining tours therefore have distance
exactly three from `T`. For their uniform average `u`, symmetry makes the
edge coordinates constant separately on `T` and `S`; the totals on those
classes are respectively 2 and 3. Thus `u=(2/5)x_T+(3/5)x_S` and

`x_S−x_T = (1/3) Σ_{U: |T\U|=3} (x_U−x_T)`.

The proposed average is correct. Non-improvement of the five exact-three
exchanges implies non-improvement of the complement. To conclude global
optimality one must also test the five two-edge exchanges, i.e. use *at-most*
3-opt. The independent base audit and [L-MA-003](../lemmas/L-MA-003-exact-thresholds-delta-star.md)
use a stronger complementary fact: the five distance-two vectors, each weighted
`1/2`, already certify this particular far tour (not all distance-three tours).

## Constructive extension to a circulant family

Let `T` be the step-1 tour on `Z_n` and `S` the step-`s` tour with
`gcd(n,s)=1` and `s∉{0,±1}`. For every `i`, delete the two edges
`{i,i+1}`, `{i+s,i+s+1}` and insert `{i,i+s}`, `{i+1,i+s+1}` (modulo `n`).
These four endpoints are distinct; the path from `i+1` to `i+s` and the
complementary path on `T` each have one endpoint in each inserted edge
pairing. The insertions join the two paths into a tour `U_i`. As `i` runs
through `Z_n`, each step-1 edge occurs twice among the deletions and each
step-`s` edge twice among insertions. The latter relies on `s ≠ −s mod n`,
which follows here from `gcd(n,s)=1` and `n≥5`. Therefore

`x_S−x_T = (1/2) Σ_i (x_{U_i}−x_T)`.

This gives a linear-size certificate with explicit coefficients for *every*
such target, without solving a conic system. It needs no triangle inequality.
It is a result for this pair structure, not a statement about all remote
competitors of a 2-opt-local tour. More generally, if a symmetry group fixes
both tours and acts transitively on each nonempty exclusive edge class, the
orbit-average of **any** nontrivial compatible neighbour is a positive
multiple of the target direction, with multiple `|T\U|/|T\S|`. This follows
from transitivity, the absence of coordinates outside the exclusive classes,
and equal numbers added and removed. If the group has several edge orbits
on a class, the same argument only reduces to a smaller orbit-level cover
system; it does not imply feasibility of the reduced system.
