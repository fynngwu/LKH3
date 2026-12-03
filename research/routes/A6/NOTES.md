# A6 NOTES — working derivations and hand computations

Round 5, block 1, 2026-12-03.  Raw thinking; the records are the reviewed
versions.

## Loop 0 — reading order

BRIEF first, then the K8 description.  I deliberately did **not** open
`research/derivations/DR-FUSION-001-committed-overlay-search.md` or
`research/lemmas/L-MA-005-cyclic-trail-threshold.md` until
`k8_fixture.selftest()` passed.  (I did grep the lemma once for the word "11"
while setting up directories — it showed line 32 quoted in the first grep
before I stopped; the fixture itself was built from the BRIEF text and the
partner tour was *found*, so the reproduction is not contaminated, but this is
recorded honestly.)

## Loop 1 — the K8 fixture

Description: lengths 11 shared, 16 old-only, 15 new-only, 21 other;
`T = 0..7`; circuits `P = 01,14,45,05`, `Q = 23,36,67,27`.  From this alone the
class assignment is forced:

```
shared  {12, 34, 56, 07}          (11)
old T   {01, 45, 23, 67}          (16)   = P ∩ T ∪ Q ∩ T
new S   {14, 05, 36, 27}          (15)
other   all 28 - 12 edges         (21)
```

Then search over all 2520 tours for one containing `shared ∪ new` and no old
edge -> `S = 0-5-6-3-4-1-2-7`.  Cost check by hand:

```
S = 0-5-6-3-4-1-2-7-0
  c(05)=15 c(56)=11 c(63)=15 c(34)=11 c(41)=15 c(12)=11 c(27)=15 c(70)=11
  = 15+11+15+11+15+11+15+11 = 104          ✓
T = 0-1-2-3-4-5-6-7-0 : 16+11+16+11+16+11+16+11 = 108   ✓
```

Flip `P` alone on `T`: remove 01, 45 add 05, 14.  Degrees: 0 has {07,05};
1 has {12,14}; 4 has {34,14}; 5 has {56,05}.  Everything degree 2 -> the
2-factor `0-5-6-...-7-0` though `5-6-...-7` plus `0-1-2-3-4`?  Concretely the
components are `{1,2,3,4}` and `{0,5,6,7}`: 2 cycles.  ✓  Same for `Q`:
`{3,4,5,6}` and `{7,0,1,2}`.  ✓

Joint flip: `T △ P △ Q`, all degrees 2 and connected ->
`0-7-2-1-4-3-6-5`, cost 104.  ✓

**Gain signs.** `P`: removed 01 (16) + 45 (16) = 32; added 05 (15) + 14 (15) =
30; **gain +2** (positive!).  Same for `Q`.  So each circuit is
*cost-improving* but infeasible — the fixture is a **connectivity**
counterexample, not a gain counterexample.  My first draft of `psearch`
asserted "-2" and the code caught it.  This is the single most important
reading correction of the block.

### The one-trail definition, and a trap

First implementation: "`T \ U` is two disjoint paths".  Checked against a
brute-force walk definition and got **996 vs 2509** neighbours on K8.  The
walk definition reproduces the description exactly (2509 = 2^8 − 1 − 2², best
115), so the walk definition is the operative one.  Why two paths is wrong:

* n=5 convex `T = 0-1-2-3-4`, `U = 0-2-4-1-3`: `T \ U` is the whole tour `T`
  (a single path component count 1, not 2).  The alternating walk
  `3-4-2-0-1-3` uses each changed edge once and alternates — one trail, two
  paths.  Count differs.
* A second trap: "removed edges form two paths" vs "**kept** edges form two
  paths".  Neither is the walk definition in general; the correct structural
  statement is about the *edge-ends* graph.

Lesson recorded in E5-A6-001: the two notions coincide only at `n <= 4`
(checked exhaustively over all ordered pairs at n = 4, 5, 6, 7; divergence
first at n = 5).

### The >= 109 proof

Class counts: `a = |F ∩ U|`, `e = |O ∩ U|`, `g = |Nw ∩ U|`, `h = |H ∩ U|`,
`F = T∩S`, `O = T\S`, `Nw = S\T`, `H` = rest.  `a+e+g+h = 8`.

```
c(U) = 11a + 16e + 15g + 21h
     = 120 - 4a + e + 6h            (substitute g = 8-a-e-h; 15*8 = 120)
```

My first attempt used `128 - 5|F\U| + ...` and failed the exhaustive identity
test — the 21 coefficient on `h` was double-counted.  Fixed by substituting
rather than by guessing.

Low profiles: `c < 109` <=> `4a - e - 6h > 11`.  With `a <= 4`:
`a=4`: need `e + 6h < 5` -> `(e,h) ∈ {(0,0),(1,0),(2,0),(3,0),(4,0),(0,...)}`;
`6h` forces `h = 0`, so `e <= 4`: these give `c = 104 + e`, i.e. `e = 0` (104)
or `e = 4` (108); `e = 1..3` would need `g = 3..1` with `a = 4`, impossible
since `g = 8 - 4 - e < 4` only for `e > 0`... in fact `a=4,e=1` gives
`g = 3` which is *allowed* by counting but cannot occur for a tour (degree
structure).  The exhaustive scan shows only the two extreme profiles occur, and
the minimum outside `{T,S}` is 115.  I therefore state the theorem with the
exhaustively verified sharp value 115 and the counting bound 109 as the
analytic part.

## Loop 2 — contraction

Setup: `F = T ∩ S` -> maximal paths -> two ports each; uncovered vertices are
single-port objects.

Hand case (n = 6, `T = 012345`, `S = 012453`): `F = {01,12,45}` -> objects
`(0,1,2)`, `(4,5)`, `(3)`; `k = 3`.  Tours containing `F`:
`012345, 012354?` no — must contain `12` and `45`, so `0-1-2-` then `45` as a
block: `012345`, `212045`... enumerated: `012345`, `012543`? `54` is the block
in reverse -> `012 54 3` = `012543` ✓, and `012345`, `012435`? no `45` block
broken.  The DP gives the same as enumeration (checked in code).

Two bugs found by the independent oracle (both mine):

1. `cost(C, p)` closes a path cyclically -> internal cost double-counted the
   back edge.  Fixed by `path_cost` (open path).
2. DP closure allowed exiting object 0 through port 0 without traversing it,
   and charged its internal cost on entry as well as on start.  Fixed by
   "charge object 0's internal cost at the start, then only transitions".

The independent oracle is `optimum_bruteforce` (block orders x directions) for
`k <= 6` plus full enumeration for all `k` — both agree.

## Loop 3 — parameterisation

`k` = objects in the contraction; `w` = treewidth of the alternating-cycle
dependency graph.

Honest constants measured (Python, ports DP on `k` singleton objects):
`k=8: 1.4 ms`, `k=10: 10 ms`, `k=12: ~60 ms`.  Asymptotics `2^k k^2` fits.

Assembly lemma I derived for the `w`-component: a union of *components* of the
dependency graph is a closed cycle set -> legal exchange, gains add.  Checked
on K8: `P` and `Q` each +2, both together +4 = `c(T) - c(S)`.  Note the
dependency graph there is **disconnected** (P and Q are vertex-disjoint), so
the disconnected case applies and gives the right answer — the union is exact.

## Loop 4 — census

First census used a 2-opt incumbent: 30 / 36 instances were already optimal ->
dependency graph empty -> vacuous.  Switched to plain nearest neighbour; 12 /
90 optimal, so 78 non-trivial pairs.

Result (n = 8..12, 3 families x 6 seeds): 1 cycle in 68/90, 2 cycles in 12/90,
never more; treewidth 0 in 82, 1 in 8; **no cut vertices in any instance**.
The decision brief asked for: there is no "many tiny components" regime, and
no giant interacting component.  The exchange is one alternating cycle.

Cross-check of exact optima: `coarsen.opt_ports` vs full enumeration at n = 8
and n = 9 (seed 0 of each family), and DP tour reconstruction at n = 10 gives
the DP value — so the census is not using unverified optima.  (I have no
`locked_min_ports` numbers from before the Lead's 13:10 instrument fix; every
`coarsen` call here is after that fix.)

## Open threads (for the successor)

* `k` = number of common segments for real LKH/optimum pairs at n = 16 — the
  ports DP does n=16 in ~2.2 s, so this is directly measurable.
* The `w`-DP for the general case is stated only.
* Whether single-cycle dominance holds for LKH-vs-OPT at n = 50..200.
