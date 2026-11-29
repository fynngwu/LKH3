#!/usr/bin/env bash
# Compact feedback loop for Gate 0: run one CVRP instance at a fixed trial
# budget with several vehicle counts, in parallel, one directory each.
#
#   scripts/screen_vehicles.sh <instance.vrp> <max_trials> <veh|auto> [...]
#
# Prints every improving solution line: vehicle count, trial, (penalty, cost).
set -u
SRC=$(readlink -f "${1:?usage: screen_vehicles.sh <instance.vrp> <trials> <veh|auto>...}")
TRIALS=${2:?}
shift 2
LKH=$(readlink -f "${LKH:-$(dirname "$0")/../vendor/lkh3-official/LKH}")
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
for V in "$@"; do
  mkdir -p "$WORK/$V"
  cp "$SRC" "$WORK/$V/prob.vrp"
  {
    echo "PROBLEM_FILE = prob.vrp"
    echo "SINTEF_SOLUTION_FILE = lkh.solution"
    echo "RUNS = 1"
    echo "MAX_TRIALS = $TRIALS"
    echo "SEED = ${SEED:-1}"
    echo "TIME_LIMIT = ${TIME_LIMIT:-7200}"
    echo "TRACE_LEVEL = 1"
    [ "$V" != auto ] && echo "VEHICLES = $V"
  } > "$WORK/$V/lkh.par"
  ( cd "$WORK/$V" && s=$(date +%s%N) && timeout ${LIMIT:-7200} "$LKH" lkh.par > log.txt 2>&1
    echo "scale=2; ($(date +%s%N) - $s)/1000000000" | bc > wall.txt; echo $? > rc.txt ) &
done
wait
printf "veh\ttrial\tpenalty\tcost\tsearch_s\twall_s\n"
for V in "$@"; do
  d="$WORK/$V"
  while IFS=$'\t' read -r tr pen c st; do printf "%s\t%s\t%s\t%s\t%s\t\n" "$V" "$tr" "$pen" "$c" "$st"; done < <(
    grep -E '^\* [0-9]+:' "$d/log.txt" | sed -E 's/^\* ([0-9]+): Cost = ([0-9]+)_([0-9]+), Time = ([0-9.]+) sec\./\1\t\2\t\3\t\4/'
    grep -E '^Run 1:' "$d/log.txt" | sed -E 's/^Run 1: Cost = ([0-9]+)_([0-9]+), Time = ([0-9.]+) sec\./final\t\1\t\2\t\3/'
    grep -E '^\* [0-9]+: Cost = ([0-9]+),' "$d/log.txt" | sed -E 's/^\* ([0-9]+): Cost = ([0-9]+), Time = ([0-9.]+) sec\./\1\t0\t\2\t\3/')
  printf "%s\twall\t\t\t\t%s\t%s\n" "$V" "$(cat "$d/wall.txt" 2>/dev/null || echo NA)" "$(tr -d '\n' < "$d/rc.txt" 2>/dev/null)"
  [ -s "$d/log.txt" ] || { echo "  $V failed: $( [ -f "$d/prob.vrp" ] && cp "$d"/prob.vrp /tmp/lkh_fail_$V.vrp; ) "; }
done
