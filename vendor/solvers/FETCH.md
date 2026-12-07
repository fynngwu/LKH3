# Round-8 strong-solver builds

The source trees under `vendor/solvers/src/` and the binaries under
`vendor/solvers/builds/` are intentionally **not committed** (see `.gitignore`);
they are third-party payloads and build products.  This file and
`build_all.sh` reproduce them byte-for-byte on this host.  The one exception is
`vendor/solvers/qsopt64/`, the 64-bit QSopt archive Concorde links against: the
official download has disappeared (HTTP 404 and no Wayback snapshot), so the
working copy is preserved in the repository.

## Provenance

| artifact | source | sha256 |
|---|---|---|
| LKH-2.0.12.tgz | `https://github.com/keldhelsgaun/LKH/releases/download/LKH-2.0.12/LKH-2.0.12.tgz` | `33b04c75ec2184cd72f176b9848d654cb98a161c4061e1b9f1d504e9a243cafb` |
| LKH-3.0.15.tgz | `https://github.com/keldhelsgaun/LKH/releases/download/LKH-3.0.15/LKH-3.0.15.tgz` | `5ed8b0bbd7d9fe4da667bb38c9d6d897a65b96ea4fbb547ed5053b576079071c` |
| Concorde 03.12.19 | `https://www.math.uwaterloo.ca/tsp/concorde/downloads/codes/src/co031219.tgz` | `c3650a59c8d57e0a00e81c1288b994a99c5aa03e5d96a314834c2d8f9505c724` |
| GA-EAX | `https://github.com/nagata-yuichi/GA-EAX` @ `015dfbe9f267230f78787bd244af393ffc018900` | — |
| GA-EAX-restart | `https://github.com/senshineL/GA-EAX-restart` @ `1e4b2c5ae448e600874ea39a8f89786eb86b23b3` | — |
| QSopt 1.0 (Intel 64) | `https://github.com/ashish-kb/qsopt` @ `566843d2745022ad1e5fa3288be3dc1da92a8afe`, `QSintel64/` | `qsopt.a` `52bf0703…`, `qsopt.h` `647729f1…` |

Binary hashes and the full parameter semantics are in
`research/routes/R8M1/PROVENANCE.json`.

## Build

```bash
bash vendor/solvers/build_all.sh
```

The script downloads into `vendor/solvers/src/`, verifies the tarball hashes,
builds, and installs the five binaries into `vendor/solvers/builds/bin/`.
It requires `gcc`, `g++`, `make`, `git`, `curl`.

## Notes

* LKH-2.0.12 and LKH-3.0.15 both contain `EAX.c`, `Genetic.c` and
  `MergeWithTourEAX.c`; `POPULATION_SIZE`, `CROSSOVER` and `RECOMBINATION` are
  implemented in both.  The campaign uses LKH-3.0.15 for the genetic arm.
* Concorde's QSopt archive is non-PIE; link with `LDFLAGS=-no-pie`.
* GA-EAX's evaluator requires `KEY : VALUE` headers (a space before the colon).
  The runner normalises a copy of the instance; the original file is untouched.
