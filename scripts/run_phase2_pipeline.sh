#!/usr/bin/env bash
# Phase 2 experiment pipeline, strictly serial (timing measurements).
# Each stage is resumable: completed cells are skipped.
#
#   scripts/run_phase2_pipeline.sh [stage ...]
#
# stages: diag_a b1 b1long b2 c_a c_b c_c
set -u
cd "$(dirname "$0")/.."
PY=.venv/bin/python
LOG=data/analysis
mkdir -p "$LOG"
stages=${*:-diag_a b1 c_a c_b c_c b1long b2 c_c}
for s in $stages; do
  case $s in
    diag_a) $PY experiments/diag_ascent.py > "$LOG/phase2_diag_a.log" 2>&1 ;;
    b1)     $PY -m experiments.exp_b_constraint builds --trials 3 > "$LOG/phase2_b_builds_t3.log" 2>&1 ;;
    b1long) $PY -m experiments.exp_b_constraint builds --trials 30 \
              --instances CVRP-X-n101-k25 CVRP-X-n513-k21 CVRP-X-n1001-k43 \
                          VRPTW-GH_R1_4_1 VRPTW-GH_RC2_8_1 > "$LOG/phase2_b_builds_t30.log" 2>&1 ;;
    b2)     $PY -m experiments.exp_b_constraint contract --trials 3 \
              --instances CVRP-X-n101-k25 CVRP-X-n513-k21 CVRP-X-n1001-k43 \
                          VRPTW-GH_R1_4_1 VRPTW-GH_RC2_8_1 > "$LOG/phase2_b_contract.log" 2>&1 ;;
    c_a)    $PY -m experiments.exp_c_initial --task A --seeds 1 2 3 > "$LOG/phase2_c_a.log" 2>&1 ;;
    c_b)    $PY -m experiments.exp_c_initial --task B --seeds 1 2 3 > "$LOG/phase2_c_b.log" 2>&1 ;;
    c_c)    $PY -m experiments.exp_c_initial --task C --seeds 1 2 --times 60 300 \
              --instances CVRP-X-n513-k21 > "$LOG/phase2_c_c.log" 2>&1 ;;
  esac
  echo "[$(date +%H:%M)] stage $s done rc=$?" >> "$LOG/phase2_pipeline.log"
done
