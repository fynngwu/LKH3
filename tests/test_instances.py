"""Tests for instance parsing, distance semantics and independent verification.

Expected values come from independent sources of truth, never recomputed the
way the implementation does:
  * TSPLIB95 specification text for nint / ATT formulas
  * published best-known costs shipped with each instance
  * hand-computed route costs on tiny synthetic instances
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.instances import (  # noqa: E402
    Instance,
    dist_att,
    dist_euc_2d,
    evaluate_routes,
    nint,
    parse_tsp_like,
    read_sol,
    verify_bks,
)

INST = ROOT / "data" / "raw" / "instances"


# --------------------------------------------------------------------------- #
# distance semantics (spec-derived, hand-checked)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "x,expected",
    [
        (0.4, 0), (0.5, 1), (0.6, 1), (1.49, 1), (1.5, 2), (2.5, 3), (-1.5, -1),
    ],
)
def test_nint_rounds_halves_up(x, expected):
    # TSPLIB95 spec: "the nearest integer, with x.5 rounded up"
    assert nint(x) == expected


def test_euc_2d_is_pythagoras_nearest_int():
    # 3-4-5 triangle is exact: no rounding ambiguity
    assert dist_euc_2d(0, 0, 3, 4) == 5
    # (0,0)-(1,1): sqrt(2)=1.4142 -> 1
    assert dist_euc_2d(0, 0, 1, 1) == 1
    assert dist_euc_2d(0, 0, 2, 2) == 3  # sqrt(8)=2.828 -> 3


def test_att_pseudo_euclidean_worked_example():
    """TSPLIB95 spec section 2.5, transcribed literally:
    r=sqrt((xd^2+yd^2)/10); t=nint(r); d = t+1 if t<r else t."""
    # dx=dy=10 -> r = sqrt(200/10) = sqrt(20) = 4.4721 ; nint -> 4 ; 4 < r -> 5
    assert dist_att(0, 0, 10, 10) == 5
    # r = sqrt(1/10) = 0.3162 ; nint -> 0 ; 0 < r -> 1
    assert dist_att(0, 0, 1, 0) == 1
    # r = sqrt(400/10) = 6.3246 ; nint -> 6 ; 6 < r -> 7
    assert dist_att(0, 0, 20, 0) == 7
    # exact integer distance: dx=dy=0 -> r=0, t=0, t>=r -> 0
    assert dist_att(5, 5, 5, 5) == 0


# --------------------------------------------------------------------------- #
# parsing real files
# --------------------------------------------------------------------------- #
def test_parse_tsp_pr2392():
    p = INST / "TSP-pr2392" / "pr2392.tsp"
    if not p.exists():
        pytest.skip("instance not downloaded")
    inst = parse_tsp_like(p)
    assert inst.problem_type == "TSP"
    assert inst.n == 2392
    assert inst.edge_weight_type == "EUC_2D"
    assert inst.capacity is None


def test_parse_cvrp_x_n101():
    p = INST / "CVRP-X-n101-k25" / "X-n101-k25.vrp"
    if not p.exists():
        pytest.skip("instance not downloaded")
    inst = parse_tsp_like(p)
    assert inst.problem_type == "CVRP"
    assert inst.n == 101
    assert inst.capacity == 206
    assert inst.depots == [1]
    assert inst.demands[1] == 0
    assert sum(inst.demands.values()) > 0


def test_parse_vrptw_homberger():
    p = INST / "VRPTW-GH_C1_2_1" / "C1_2_1.vrp"
    if not p.exists():
        pytest.skip("instance not downloaded")
    inst = parse_tsp_like(p)
    assert inst.problem_type == "CVRPTW"
    assert inst.n == 201
    assert inst.service_time[1] == 90 or inst.service(2) == 90
    tw = inst.time_windows[2]
    assert tw[0] < tw[1]


def test_cvrp_and_vrptw_bks_match_publisher_tables():
    """The manifest's BKS must equal CVRPLIB's published best-known value.

    This is the authority-of-record check: a manifest value that disagrees with
    the publisher is a data-entry bug, not a modelling choice.
    """
    manifest = json.loads((ROOT / "experiments" / "instances.json").read_text())
    tables = {}
    for fname in ("cvrplib_cvrp_bks.json", "cvrplib_vrptw_bks.json"):
        p = ROOT / "data" / "raw" / fname
        if not p.exists():
            pytest.skip(f"{fname} not fetched")
        tables.update(json.loads(p.read_text()))
    checked = 0
    for e in manifest["instances"]:
        if e["dataset"] == "TSPLIB":
            continue
        pub = tables.get(e["name"])
        assert pub is not None, f"{e['id']} missing from CVRPLIB tables"
        assert math.isclose(float(pub["bks"]), float(e["bks"]), rel_tol=1e-9), (
            f"{e['id']}: manifest {e['bks']} vs CVRPLIB {pub['bks']}"
        )
        checked += 1
    assert checked == 9


def test_shipped_reference_solutions_are_feasible_and_near_publisher_bks():
    """The `.sol` shipped with each routing instance must be feasible under our
    own evaluator, and its cost must be consistent with the publisher BKS.

    CVRP: the shipped solutions are a snapshot of the best-known set and may be
    slightly *worse* than the current publisher value (a newer BKS was found
    after the snapshot), so we require 0 <= local - published <= 0.2%.
    VRPTW: the published convention truncates distances to one decimal while
    LKH-3 (and this evaluator) use integer distances, so costs differ by a few
    units in either direction; we require |local - published| <= 0.5%.
    """
    manifest = json.loads((ROOT / "experiments" / "instances.json").read_text())
    checked = 0
    for e in manifest["instances"]:
        sol = e.get("files", {}).get("solution")
        if not sol:
            continue
        inst = parse_tsp_like(ROOT / e["files"]["instance"])
        res = verify_bks(inst, ROOT / sol)
        assert res.valid, f"{e['id']}: shipped solution infeasible: {res.reason}"
        rel = (res.cost - e["bks"]) / e["bks"]
        if e["family"] == "CVRP":
            assert -1e-9 <= rel <= 0.002, f"{e['id']}: local {res.cost} vs BKS {e['bks']} ({rel:+.4%})"
        else:
            assert abs(rel) <= 0.005, f"{e['id']}: local {res.cost} vs BKS {e['bks']} ({rel:+.4%})"
        checked += 1
    assert checked == 9


# --------------------------------------------------------------------------- #
# tiny synthetic cases: hand-computed expectations
# --------------------------------------------------------------------------- #
def _tiny_cvrp() -> Instance:
    # depot (0,0); customers at (0,3),(4,0),(0,-3) ; demands 1,1,1 ; cap 2
    return Instance(
        name="tiny",
        problem_type="CVRP",
        edge_weight_type="EUC_2D",
        coords={1: (0, 0), 2: (0, 3), 3: (4, 0), 4: (0, -3)},
        demands={1: 0, 2: 1, 3: 1, 4: 1},
        capacity=2,
        depots=[1],
    )


def test_evaluate_routes_feasible_cost_is_sum_of_legs():
    inst = _tiny_cvrp()
    # 1->2->3->1 : 3 + 5 + 4 = 12 ; 1->4->1 : 3+3 = 6  => 18
    cost, reason = evaluate_routes(inst, [[2, 3], [4]])
    assert reason == ""
    assert cost == 18


def test_evaluate_routes_detects_capacity_violation():
    inst = _tiny_cvrp()
    _, reason = evaluate_routes(inst, [[2, 3, 4]])
    assert "overloaded" in reason


def test_evaluate_routes_detects_missing_customer():
    inst = _tiny_cvrp()
    _, reason = evaluate_routes(inst, [[2], [3]])
    assert "not visited" in reason


def test_evaluate_routes_detects_duplicate_customer():
    inst = _tiny_cvrp()
    _, reason = evaluate_routes(inst, [[2, 3], [4, 3]])
    assert "more than once" in reason


def test_read_sol_parses_route_and_cost_lines(tmp_path):
    p = tmp_path / "x.sol"
    p.write_text("Route #1: 31 46 35\nRoute #2: 15\nCost 27591\n")
    routes, cost = read_sol(p)
    assert routes == [[31, 46, 35], [15]]
    assert cost == 27591
