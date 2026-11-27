# ADR 0001 — Which LKH-3 tree is "the baseline"

Status: accepted (Phase 1)

## Context

The research question ("improve large-scale LKH-3 performance without losing
cross-task generality or long-run search") only means anything relative to a
defined baseline. Three candidate sources were reachable:

1. **Keld Helsgaun's official distribution** (`webhotel4.ruc.dk`,
   `akira.ruc.dk`): TCP connection timeouts from this machine;
   `www.math.uwaterloo.ca/~keldres` returns HTTP 403. No byte-exact tarball
   could be obtained.
2. **The copy published inside NeuroLKH** (`github.com/liangxinedu/NeuroLKH`),
   whose README states it is "the 3.0.6 version". It does **not link**: NeuroLKH
   moved official globals into `LKH.h`, leaving `Dimension`, `Groups`,
   `FirstSegment`, … undefined at link time. It also contains NeuroLKH-only
   code (`FeatureGenerate.c`).
3. **c4v4/LKH3** (`github.com/c4v4/LKH3`): a self-consistent tree whose
   `SRC/Makefile` object list matches its own 154 `.c` files. It is official
   LKH-3 plus fork features, all guarded by `CAVA_*` macros.

The fork cannot serve as the baseline directly: its default (no-define) build
fails with `Penalty_CVRPTW.c: 'petalP' undeclared`, because the fork's
`#else` fallback body uses the fork's incremental term name. The fork's own
README documents turning its changes off to obtain "the original version".

## Decision

Derive the reference tree with `scripts/build_reference_lkh3.py`: copy the fork
and remove the `CAVA_*` regions, resolving each to the official `#else` body
where one exists. Then **prove** the derivation behaviourally rather than
asserting purity:

* the tree builds with zero errors and zero warnings-as-errors;
* `nm LKH | grep -ci cava` is 0 — no fork symbol survives;
* it reproduces the TSPLIB published optimum on pr2392 (378032) with
  `RUNS = 3` and with the default 10 runs;
* `tests/test_lkh.py` re-checks this through the Python harness.

## Consequences and accepted risks

* **Line citations in `docs/research/*.md` refer to the fork tree**
  (`vendor/c4v4/lkh3/`), not to the derived tree, because the fork is the
  artefact others can obtain. The derived tree differs from it only by the
  removed `CAVA_*` regions.
* The `petalP` → `P` repair applied to the fallback is **behaviourally
  neutral for our instances**: the term sits behind
  `if (Size < MTSPMinSize)` with `MTSPMinSize` defaulting to 1
  (`ReadParameters.c:523`) while `Size` starts at `-1` and is incremented
  before use, so it can only fire if a user sets `MTSP_MIN_SIZE` above the
  number of customers in a route. Every benchmark parameter file written by
  this project leaves it at the default.
* **The reference tree is a research-use derivative.** LKH's README states
  "The code is distributed for research use. The author reserves all rights to
  the code." Nothing here may be redistributed or relicensed; the derived tree
  lives only in the working directory for verification.

## Alternatives rejected

* *Use the NeuroLKH copy and patch the link errors*: it would embed a
  third party's edits into the baseline, so any measured difference would be
  confounded.
* *Use the c4v4 tree with `CAVA_*` compiled out*: does not compile, as above.
* *Download a tarball from a third-party mirror*: no mirror of the official
  tarball could be located, and an unverifiable tarball is a worse baseline
  than a derivation whose provenance is fully reproducible by a committed
  script.
