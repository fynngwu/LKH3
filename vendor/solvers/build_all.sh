#!/usr/bin/env bash
# Reproduce the Round-8 strong-solver builds.  See FETCH.md for provenance.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SRC="$ROOT/vendor/solvers/src"
BIN="$ROOT/vendor/solvers/builds/bin"
mkdir -p "$SRC" "$BIN"

fetch() {  # url dest sha256
  local url="$1" dest="$2" want="$3"
  if [[ ! -f "$dest" ]]; then curl -sSL -o "$dest" "$url"; fi
  echo "$want  $dest" | sha256sum -c -
}

fetch "https://github.com/keldhelsgaun/LKH/releases/download/LKH-2.0.12/LKH-2.0.12.tgz" \
      "$SRC/LKH-2.0.12.tgz" "33b04c75ec2184cd72f176b9848d654cb98a161c4061e1b9f1d504e9a243cafb"
fetch "https://github.com/keldhelsgaun/LKH/releases/download/LKH-3.0.15/LKH-3.0.15.tgz" \
      "$SRC/LKH-3.0.15.tgz" "5ed8b0bbd7d9fe4da667bb38c9d6d897a65b96ea4fbb547ed5053b576079071c"
fetch "https://www.math.uwaterloo.ca/tsp/concorde/downloads/codes/src/co031219.tgz" \
      "$SRC/concorde-03.12.19.tgz" "c3650a59c8d57e0a00e81c1288b994a99c5aa03e5d96a314834c2d8f9505c724"

cd "$SRC"
[[ -d LKH-2.0.12 ]] || tar xzf LKH-2.0.12.tgz
[[ -d LKH-3.0.15 ]] || tar xzf LKH-3.0.15.tgz
[[ -d concorde ]] || tar xzf concorde-03.12.19.tgz

make -C LKH-2.0.12/SRC -j8
make -C LKH-3.0.15/SRC -j8
cp LKH-2.0.12/LKH "$BIN/lkh2"
cp LKH-3.0.15/LKH "$BIN/lkh3"

if [[ ! -d GA-EAX ]]; then
  git clone https://github.com/nagata-yuichi/GA-EAX.git
fi
git -C GA-EAX checkout 015dfbe9f267230f78787bd244af393ffc018900
g++ -o "$SRC/GA-EAX/GA_EAX_1.0/Normal/jikken" -O3 \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/main.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/env.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/cross.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/evaluator.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/indi.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/rand.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/kopt.cpp" \
  "$SRC/GA-EAX/GA_EAX_1.0/Normal/sort.cpp" -lm
cp "$SRC/GA-EAX/GA_EAX_1.0/Normal/jikken" "$BIN/ga-eax-original"

if [[ ! -d GA-EAX-restart ]]; then
  git clone https://github.com/senshineL/GA-EAX-restart.git
fi
git -C GA-EAX-restart checkout 1e4b2c5ae448e600874ea39a8f89786eb86b23b3
(
  cd GA-EAX-restart/src
  mkdir -p ../bin
  g++ -o ../bin/GA-EAX-restart -O3 main.cpp environment.cpp cross.cpp \
    evaluator.cpp indi.cpp randomize.cpp kopt.cpp sort.cpp
)
cp GA-EAX-restart/bin/GA-EAX-restart "$BIN/ga-eax-restart"

(
  cd concorde
  make clean >/dev/null 2>&1 || true
  ./configure --with-qsopt="$ROOT/vendor/solvers/qsopt64"
  make -j8 LDFLAGS=-no-pie
)
cp concorde/TSP/concorde "$BIN/concorde"

sha256sum "$BIN"/*
