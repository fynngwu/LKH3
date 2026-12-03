# A8 TRANSFER — one-paragraph handoffs with the exact next computation

Route A8, Round 5, 2026-12-03. Every paragraph below names (i) the finding,
(ii) the exact record/command, (iii) the one next computation the receiving
route should run. Nothing here is advice; each item is a decidable experiment.

---

## → A1 (compression-error theory, the QEM analogue)

**Finding.** The QEM analogy is refuted at its *quadratic* half, not at its
additive half. A sum of quadratic potentials makes `R` a squared norm of a sum
of per-lock vectors, and a squared norm varies *monotonically in the vector's
length* — so it cannot produce the bottleneck regime
`R({e,f}) = max(R(e),R(f))` with `R(e)=R(f)=r>0` (the norm model's best case is
`2r`), and it cannot produce `R({e})=R({f})=0, R({e,f})=8`
(`X5-A8-001`). Measured n=7 table: `R(e,f)=18` where the quadratic-additive fit
predicts 35.4 (`a8_contrast.py`); over 5400 exact pairs at `n=6..8` the
quadratic-in-length model reproduces **0.0–0.3 %** of joint values and a
quadratic-in-`(c(e),c(f))` residual fit explains at most `R²=0.45`
(`a8_experiment.py`). The failure mechanism: `R` is the depth of a *meet of
locked classes* `Ω(F)∩Ω(G)`, a conflict structure, not a potential sum.
**Next computation (one afternoon, n ≤ 8):** take the 3 measured positive
interactions on the n=7 instance (`{f,g}` plus two more from a second instance)
and test the *regime-decider* of E5-AUX-001's next step 2 in its sharpest form:
"`R(ef) = max(R(e),R(f))` **iff** one tour attains both individual losses". For
each of the 5400 pairs in `a8_experiment.pair_table`, record the indicator and
compare — if it holds ≥ 99 %, the bottleneck regime is decidable from two
witness tours and A1 has its predictor; if not, report the exact counterexample.
Record as `E5-A1-*`; the tool is `a8_experiment.pair_table` (returns
`(e,f,R(e),R(f),R(ef),c(e),c(f))` for every feasible pair).

## → A2 (interface matrices, min-plus merge)

**Finding.** A2's merge **is** the exact discrete Schur complement, but of the
*transmission operator*, not of the interface matrix. Four checks
(`a8_schur.py`, all exact): elimination identity 48/48; `(A·B)·D = A·(B·D)` on
the A–D block 24/24 in the **undirected (mac) key**; block-locality 0/4 entries
changed; and the condensed object is **not** `Mac_{A∪B}` — 50/54 cross entries
differ, merge ≥ true on 54/54, max excess +245. Two consequences for A2's open
items: (i) L5-A2-002(B) "full-matrix associativity is open" is answered for the
undirected key — the only remaining non-associativity is the `p = x` / `q = y`
port-sharing case, i.e. the missing entrance-port state (T5-A2-001(4)), not an
algebra defect; (ii) the **directed** key is the source of the 25-vs-30 and
42-vs-38 defects: `Mac` on unordered pairs has no port-order artefact.
**Next computation:** re-run `compute s4` (L5-A2-002) and `compute s3`
(L5-A2-001) with the undirected `mac` key (`a8core.mac` + `a8core.merge`) and
check whether both defects vanish. Then, for the multi-port open question
(A2 REPORT §6): `n = 6`, two blocks of size 3, 4 ports — compare
`Multiport_{A∪B}` (brute force) against the merge-composed T-hulls on the same
port set, and report the first port pairing where they differ.

## → A3 (path-block loss tables)

**Finding.** The S1 loss is **not** a function of the block's own geometry: the
min-plus rank of `Mac_B` is `p` in general (0/16 blocks tropical rank 1, L5-A8-001),
the best two-centre (rank-2) object covers only `4p−4` of `p(p−1)` interface
entries, and the residual entries are decided by *routing* through the block,
not by its internal edge lengths. Consequence for A3's loss tables: an
"interface quality" column should be reported as two numbers, `δ(B)` (max
entrywise defect of the rank-2 propeller) and `rank(B)`, not as a scalar.
**Next computation:** on A3's existing 12-cell table (D5-AUX-001 §"Measured"),
compute `δ(B)` and the propeller coverage per block and correlate with the
measured S1 loss; report Spearman ρ. Tool:
`a8_rank2.approx_mask(G, r)` (exact propeller object for `r = 1, 2`).

## → A5 (coarse reordering census)

**Finding.** A5's `g_coarse = 0` at 17/17 2-opt optima is a **theorem-shaped**
statement, not an accident: the coarse move set is contained in S1, which is
contained in the tour move set (`E5-A8-003` Lemma), so `g_coarse < 0` at a
2-opt optimum would force `g_2opt < 0`. The 97/120 improvements on random
incumbents are consistent: containment bounds the coarse move *upward*, it does
not prevent it from improving a bad tour. The partition's quality is therefore
irrelevant to the zero — which is why A5 measured zero on all 10 instances.
**Next computation:** answer A5's own Open Question 3 directly — take a tour
that is 2-opt-optimal but not 3-opt-optimal (e.g. `c3x2_e1`, tour
`[0,2,3,1,5,4]`, `g3 = −7`) and census the coarse gain of the *3-opt-improved*
tour: if it is again 0, the containment statement is about 2-opt optima, not
about optimality; also test `n = 11, 12` on uniform instances (A5's OQ1).

## → A6 (dependency-graph census)

**Finding.** The Cook–Seymour "parent-union" optimum on a tour pair is what A6's
alternating-cycle census measures the input to. The hand case
(`a8cases.q4_merge`) shows the datum A6 should report next to the cycle count:
on a pair whose union contains one alternating 4-cycle, the parent-union optimum
equals the incumbent (25) even though the pair's excess is 12 — branching on a
single cycle finds nothing. This is A6's "the exact search is the cycle itself"
made concrete, and it says the informative statistic is not "number of cycles"
but "value of the parent-union optimum − min(c(S_i))".
**Next computation:** add one column to `tsp/routes/r5_a6/census.py`: the exact
parent-union value over the pair (enumerate tours inside the union edge set at
`n ≤ 12`), and report its excess over the better input tour. If it is 0 on all
90 instances, then *no* merging of a tour pair can help in the measured regime —
a stronger and more useful negative than the cycle count.

## → A9 (prototype / state carry)

**Finding.** Carry `(transmission, Mac)` per block, or a multi-port T-hull — not
a scalar "condensed cost". Three exact facts decide it: the transmission alone
is strictly below the S1 tour value on 5/5 instances (gaps 103–233,
`a8_transmission_only.py`), the condensed interface is a restriction that
over-prices 50/54 cross entries (`a8_schur.py` S3), and L5-A2-003's additive
error bound `Σ ε_l` applies to the *interface matrix entries*, not to `R`.
**Next computation:** in the prototype's block state, measure the state-size /
value tradeoff curve `(r, loss)` where `r` is the number of carried propeller
centres (L5-A8-001 §2): for `r = 1, 2, p` and blocks of size `p = 4, 6, 8`,
compute the exact S1 value with ports restricted to the covered entries. Report
the loss at `r = 2` as a fraction of the S1 loss — that is the price of an
`O(p)` state instead of `O(p²)`.

## → AUX / Lead (T5-AUX-001 testbed, round accounting)

**Finding.** The only exact additivity regime measured anywhere in Round 5 is
the product (`T5-AUX-001`: `N(F) = Π_b c_b(F_b)`); the RG reading is that this
is a *multiplicative* factorisation of a survival indicator, so any "additive
loss accumulator" can be exact only there. The QEM reading fails precisely
because a lock has no shared position (D5-A8-001 Lemma), while a block does
(its ports) — which is why the min-plus Schur object is the only exact
composition found this round.
**Next computation:** use the T5-AUX-001 testbed to score A2's interface-matrix
DP against the product oracle: on the product instance the DP's block state is a
`4×4` matrix (grid cycle) per block, but the true optimal block set has only
6 elements; measure `|states|` vs `6` and report whether the DP's state is
exponentially redundant there (it should be: every one of the 6 cycles is a
single path). That is the cheapest demonstration that interface states are
*not* minimal even when additivity holds.

## Cross-route caution (all routes)

Any claim of the form "the compression loss is a sum of local terms" must now
pass three exact tests that are each ≤ 1 s at `n ≤ 7`: (i) `R(e)=R(f)=0,
R(ef)>0` (`X5-A8-001`, n=4); (ii) `R(ef) = max(R(e),R(f))` with both positive
(n=7 instance, `a8_contrast.py`); (iii) `R(efg)` vs the rank-2 Moebius sum
(40 vs 20, E5-AUX-001). Any model that passes (i) cannot be a squared norm;
any model that passes (ii) cannot be additive; any model that passes (iii)
cannot be a truncated expansion.
