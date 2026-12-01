#!/usr/bin/env bash
# Build the vendored GA-EAX-restart baseline.
#
# Deterministic: fixed compiler, fixed flags (no -march=native), sources are
# immutable copies from the upstream commit recorded in NOTES.md.  Writes the
# binary to build/GA-EAX-restart and records compiler / flags / source hashes in
# build/build-info.txt.
#
# Usage:  ./build.sh [output-dir]
#   output-dir defaults to ./build
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTDIR="${1:-$HERE/bin}"
mkdir -p "$OUTDIR"

CXX="${CXX:-g++}"
CXXFLAGS="${CXXFLAGS:--O3}"
SOURCES=(main.cpp environment.cpp cross.cpp evaluator.cpp indi.cpp randomize.cpp kopt.cpp sort.cpp)

cd "$HERE/src"
"$CXX" $CXXFLAGS -o "$OUTDIR/GA-EAX-restart" "${SOURCES[@]}"

{
    echo "build_date_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "host: $(uname -srm)"
    echo "compiler: $("$CXX" --version | head -1)"
    echo "cxx: $CXX"
    echo "cxxflags: $CXXFLAGS"
    echo "sources: ${SOURCES[*]}"
    echo "source_sha256:"
    sha256sum "${SOURCES[@]}" *.h
    echo "binary_sha256: $(sha256sum "$OUTDIR/GA-EAX-restart" | cut -d' ' -f1)"
} > "$OUTDIR/build-info.txt"

echo "built $OUTDIR/GA-EAX-restart"
cat "$OUTDIR/build-info.txt"
