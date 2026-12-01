#!/bin/bash
# R6 probe 2: preprocessing cost + LKH lower bound for candidate/dual building variants.
# Variants:
#   default       : SUBGRADIENT=YES, INITIAL_PERIOD default, CANDIDATE_SET_TYPE=ALPHA
#   nosub         : SUBGRADIENT=NO   (Pi stays 0 -> candidates from plain alpha-nearness)
#   quadrant      : CANDIDATE_SET_TYPE=QUADRANT (no ascent at all, geometric candidates)
#   period100/250 : SUBGRADIENT=YES, INITIAL_PERIOD fixed (cheap partial ascent)
# Also dumps LKH's CANDIDATE_FILE (and PI_FILE for ascent variants) for later injection.
# Usage: probe_variants.sh <cpu> "<variant> ..." <instance> ...
set -u
cd /home/wufy/projects/LKH3
BIN=vendor/lkh3-official/LKH
OUT=tsp/runs/r6dual/probe2
mkdir -p "$OUT"
CPU=$1; shift
VARIANTS=$1; shift
for name in "$@"; do
  case "$name" in
    u1k|c1k|g1k|u5k|c5k) INST=tsp/instances/generated/$name.tsp ;;
    *) INST=data/raw/instances/TSP-$name/$name.tsp ;;
  esac
  for v in $VARIANTS; do
    d=$OUT/${name}_${v}; mkdir -p "$d"
    rm -f "$d/cand.txt" "$d/pi.txt" "$d/best.tour"
    {
      echo "PROBLEM_FILE = $PWD/$INST"
      echo "OUTPUT_TOUR_FILE = $PWD/$d/best.tour"
      echo "RUNS = 1"
      echo "SEED = 1"
      echo "TIME_LIMIT = 1"
      echo "TRACE_LEVEL = 2"
    } > "$d/probe.par"
    case "$v" in
      default) echo "CANDIDATE_FILE = $PWD/$d/cand.txt" >> "$d/probe.par"
               echo "PI_FILE = $PWD/$d/pi.txt" >> "$d/probe.par" ;;
      nosub)   echo "SUBGRADIENT = NO" >> "$d/probe.par"
               echo "CANDIDATE_FILE = $PWD/$d/cand.txt" >> "$d/probe.par"
               echo "PI_FILE = $PWD/$d/pi.txt" >> "$d/probe.par" ;;
      quadrant) echo "CANDIDATE_SET_TYPE = QUADRANT" >> "$d/probe.par"
               echo "CANDIDATE_FILE = $PWD/$d/cand.txt" >> "$d/probe.par" ;;
      period100) echo "INITIAL_PERIOD = 100" >> "$d/probe.par"
               echo "CANDIDATE_FILE = $PWD/$d/cand.txt" >> "$d/probe.par"
               echo "PI_FILE = $PWD/$d/pi.txt" >> "$d/probe.par" ;;
      period250) echo "INITIAL_PERIOD = 250" >> "$d/probe.par"
               echo "CANDIDATE_FILE = $PWD/$d/cand.txt" >> "$d/probe.par"
               echo "PI_FILE = $PWD/$d/pi.txt" >> "$d/probe.par" ;;
      *) echo "unknown variant $v" >&2; exit 1 ;;
    esac
    t0=$(date +%s.%N)
    taskset -c "$CPU" $BIN "$d/probe.par" > "$d/probe.log" 2>&1
    rc=$?
    t1=$(date +%s.%N)
    wall=$(echo "$t1 - $t0" | bc)
    .venv/bin/python - "$name" "$v" "$d" "$wall" "$rc" <<'PY'
import re, sys, json
name, v, d, wall, rc = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
text = open(d + "/probe.log", errors="replace").read()
def g(pat, cast=float):
    m = re.search(pat, text)
    return cast(m.group(1)) if m else None
row = dict(instance=name, variant=v, rc=rc, wall=round(wall, 2),
           ascent_bestw=g(r"Ascent: BestW = ([0-9.]+)"),
           preproc=g(r"Preprocessing time = ([0-9.]+) sec"),
           cand_min=g(r"Cand.min = ([0-9]+)", int), cand_avg=g(r"Cand.avg = ([0-9.]+)"),
           cand_max=g(r"Cand.max = ([0-9]+)", int),
           time_total=g(r"Time.total = ([0-9.]+)"),
           wrote_cand=g(r"(Writing CANDIDATE_FILE)"),
           wrote_pi=g(r"(Writing PI_FILE)"))
json.dump(row, open(d + "/probe.json", "w"), indent=1)
print(json.dumps(row), flush=True)
PY
  done
done
