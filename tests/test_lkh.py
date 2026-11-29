"""Tests for calling LKH-3 and decoding its objective.

Every expected value below is anchored to something independent of this
implementation:
  * LKH's printed ``cost_excess`` composite is documented by the reference
    build's own output (e.g. ``Cost = 55_28219``) and by ``PRECISION = 100`` in
    ReadParameters.c;
  * the TSP optimum 378032 for pr2392 is TSPLIB's published optimum;
  * the X-n101-k25 optima (27591) are from Uchoa et al. (2017).
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.instances import parse_tsp_like  # noqa: E402
from lkhbench.lkh import (  # noqa: E402
    RunSpec,
    decode_gain,
    pack,
    objective_of,
    parse_result_line,
    read_sintef_solution,
    run_lkh,
)

LKH = ROOT / "vendor" / "lkh3-official" / "LKH"
INST = ROOT / "data" / "raw" / "instances"


# --------------------------------------------------------------------------- #
# objective decoding (no solver needed)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "printed,expected",
    [
        # StatusReport.c prints `Cost = <penalty>_<cost>`; this exact string was
        # observed on X-n101-k25: excess 55 at distance 28219.
        ("55_28219", (28219, 55)),
        ("0_378032", (378032, 0)),   # feasible: zero excess
        ("20_31382", (31382, 20)),
    ],
)
def test_print_format_is_penalty_then_cost(printed, expected):
    gain, _ = parse_result_line(f"* 1: Cost = {printed}, Time = 1.0 sec. \n")
    assert decode_gain(gain) == expected


def test_pack_orders_by_penalty_before_cost():
    # any feasible solution must beat any infeasible one, however short
    assert pack(0, 10**9) < pack(1, 1)
    assert pack(2, 10**9) < pack(3, 0)


def test_parse_result_line_reads_composite_and_plain_forms():
    log = (
        "* 1: Cost = 55_28219, Time = 10.99 sec. \n"
        "  Cost = 55_28219\n"
        "Time.total = 33.50 sec.\n"
    )
    # The printed composite must win over the bare summary line.
    gain, t = parse_result_line(log)
    assert decode_gain(gain) == (28219, 55)
    assert t == 33.5


def test_read_sintef_solution_parses_routes(tmp_path):
    f = tmp_path / "s.txt"
    f.write_text(
        "Instance name : X\nSolution\nRoute 1 : 83 51 71 81 \nRoute 2 : 28 42\n"
    )
    assert read_sintef_solution(f) == [[83, 51, 71, 81], [28, 42]]


# --------------------------------------------------------------------------- #
# end-to-end invocation against the reference build
# --------------------------------------------------------------------------- #
@pytest.mark.skipif(not LKH.exists(), reason="reference LKH-3 not built")
def test_tsp_run_reaches_published_optimum(tmp_path):
    inst = parse_tsp_like(INST / "TSP-pr2392" / "pr2392.tsp")
    spec = RunSpec(lkh_binary=LKH, time_limit_s=60, runs=1, seed=1)
    res = run_lkh(inst, spec, tmp_path / "run")
    assert res.gain is not None
    cost, penalty = res.cost, res.penalty
    assert penalty == 0
    assert cost == 378032  # TSPLIB published optimum for pr2392
    # our own verifier must agree with LKH's distance
    obj, reason = objective_of(inst, res.routes)
    assert obj == pytest.approx(378032), reason


@pytest.mark.skipif(not LKH.exists(), reason="reference LKH-3 not built")
def test_cvrp_run_reports_cost_and_excess_separately(tmp_path):
    inst = parse_tsp_like(INST / "CVRP-X-n101-k25" / "X-n101-k25.vrp")
    spec = RunSpec(lkh_binary=LKH, time_limit_s=6, runs=1, seed=1)
    res = run_lkh(inst, spec, tmp_path / "run")
    assert res.gain is not None
    # An un-tuned single short run is not guaranteed feasible; what must hold is
    # that cost/penalty are decoded consistently and that our verifier agrees
    # with the solution file's routes.
    obj, reason = objective_of(inst, res.routes)
    if res.penalty == 0:
        assert reason == ""
        assert obj == pytest.approx(res.cost, rel=1e-6)
    else:
        assert reason != ""  # infeasible as LKH's penalty says


@pytest.mark.skipif(not LKH.exists(), reason="reference LKH-3 not built")
def test_run_is_reproducible_from_its_directory(tmp_path):
    """Same seed + same parameters must give the same objective."""
    inst = parse_tsp_like(INST / "TSP-eil101" / "eil101.tsp")
    a = run_lkh(inst, RunSpec(LKH, time_limit_s=60, runs=1, max_trials=10, seed=7), tmp_path / "a")
    b = run_lkh(inst, RunSpec(LKH, time_limit_s=60, runs=1, max_trials=10, seed=7), tmp_path / "b")
    assert a.gain == b.gain
    assert (tmp_path / "a" / "lkh.par").read_text() == (tmp_path / "b" / "lkh.par").read_text()


def test_extra_params_reach_the_parameter_file_and_win(tmp_path):
    """Regression: extra_params (e.g. VEHICLES) must appear in the .par, last."""
    from lkhbench.lkh import RunSpec

    spec = RunSpec(lkh_binary=Path("x"), time_limit_s=1, extra_params={"VEHICLES": "26", "SEED": "7"})
    lines = spec.parameter_lines("p.vrp", "p.sol")
    text = "\n".join(lines)
    assert "VEHICLES = 26" in lines
    assert "SEED = 7" in lines
    assert text.count("SEED =") == 1, "no duplicate keywords: the override replaces the default"
