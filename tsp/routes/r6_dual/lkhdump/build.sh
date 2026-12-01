#!/bin/bash
# Build the M-E instrumented LKH (alpha/tree dumps) in an out-of-tree directory.
# vendor/ is NEVER modified: we copy vendor/lkh3-official/SRC to $BUILD/SRC,
# apply patch_alpha.py, and compile there.
#
#   lkhdump/build.sh [build_dir]     default build_dir = ${TMPDIR:-/tmp}/lkhdump_me
# Output: <build_dir>/LKH            (use as `binary=` in common.run_lkh)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../../.." && pwd)
BUILD=${1:-${TMPDIR:-/tmp}/lkhdump_me}
rm -rf "$BUILD"
mkdir -p "$BUILD"
cp -r "$ROOT/vendor/lkh3-official/SRC" "$BUILD/SRC"
cp -r "$ROOT/vendor/lkh3-official/Makefile" "$BUILD/"
rm -rf "$BUILD/SRC/OBJ"
mkdir -p "$BUILD/SRC/OBJ"
python3 "$HERE/patch_alpha.py" "$BUILD/SRC"
make -C "$BUILD/SRC" -j4 > "$BUILD/build.log" 2>&1 || { tail -30 "$BUILD/build.log"; exit 1; }
test -x "$BUILD/LKH"
echo "built $BUILD/LKH"
