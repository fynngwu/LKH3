#!/bin/bash
# R6 probe: measure LKH-3 preprocessing decomposition (ascent vs generation vs initial tour)
# and dump LKH's own default candidate file for each dev instance.
# TRACE_LEVEL=2 + tiny TIME_LIMIT => we pay preprocessing but almost no search.
# Usage: probe_preproc.sh <cpu> <instance> [<instance> ...]
set -u
cd /home/wufy/projects/LKH3
BIN=vendor/lkh3-official/LKH
OUT=tsp/runs/r6dual/probe
mkdir -p "$OUT"
CPU=${1:?cpu}; shift
for name in "$@"; do
  case "$name" in
    u1k|c1k|g1k|u5k|c5k) INST=tsp/instances/generated/$name.tsp ;;
    *) INST=data/raw/instances/TSP-$name/$name.tsp ;;
  esac
  d=$OUT/$name; mkdir -p "$d"
  rm -f "$d/lkh_cand.txt" "$d/best.tour"
  cat > "$d/probe.par" <<EOF
PROBLEM_FILE = $PWD/$INST
OUTPUT_TOUR_FILE = $PWD/$d/best.tour
RUNS = 1
SEED = 1
TIME_LIMIT = 1
TRACE_LEVEL = 2
CANDIDATE_FILE = $PWD/$d/lkh_cand.txt
EOF
  t0=$(date +%s.%N)
  taskset -c "$CPU" $BIN "$d/probe.par" > "$d/probe.log" 2>&1
  rc=$?
  t1=$(date +%s.%N)
  wall=$(echo "$t1 - $t0" | bc)
  python3 - "$name" "$d" "$wall" "$rc" <<'PY'
import re, sys, json
name, d, wall, rc = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
text = open(d + "/probe.log", errors="replace").read()
def g(pat):
    m = re.search(pat, text)
    return float(m.group(1)) if m else None
row = dict(instance=name, rc=rc, wall_total=round(wall, 3),
           ascent_bestw=g(r"Ascent: BestW = ([0-9.]+)"),
           ascent_time=g(r"Ascent time = ([0-9.]+) sec"),
           lower_bound=g(r"Lower bound = ([0-9.]+)"),
           preproc_time=g(r"Preprocessing time = ([0-9.]+) sec"),
           time_total=g(r"Time.total = ([0-9.]+)"),
           cand_min=g(r"Cand.min = ([0-9]+)"), cand_avg=g(r"Cand.avg = ([0-9.]+)"),
           cand_max=g(r"Cand.max = ([0-9]+)"),
           n_trial_lines=len(re.findall(r"^\s*(?:\*|Run)\s+\d+:", text, re.M)),
           trace2_all_trials=len(re.findall(r"^\s+\d+: Cost =", text, re.M)),
           penalty=g(r"#?PENALTY = ([0-9.]+)"))
json.dump(row, open(d + "/probe.json", "w"), indent=1)
print(json.dumps(row))
PY
  echo "---- $name done rc=$rc wall=$wall"
done
