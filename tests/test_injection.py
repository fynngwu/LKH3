"""Tests for oracle candidate-edge injection.

The injection machinery drives the central diagnostic experiment, so its
correctness properties are pinned here with hand-checkable examples:
  * a cycle of k nodes has exactly k distinct undirected edges;
  * injection never exceeds the requested per-node slot count;
  * the random control is reproducible from (source, ratio, seed) alone;
  * the written CANDIDATE_FILE follows LKH's documented format
    (`ReadCandidates.c:5-14`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lkhbench.injection import (  # noqa: E402
    InjectionPlan,
    edges_of_cycle,
    edges_of_routes,
    build_injection,
    write_candidate_file,
)


class _FakeInst:
    """Minimal stand-in: injection only asks the instance for distances."""

    def dist(self, i, j):
        return abs(i - j) + 1


def test_cycle_edges_are_the_cycle_itself():
    assert edges_of_cycle([1, 2, 3, 4]) == {(1, 2), (2, 3), (3, 4), (1, 4)}


def test_route_edges_include_depot_legs():
    # depot 1, two routes 2-3 and 4
    es = edges_of_routes([[2, 3], [4]], depot=1)
    assert es == {(1, 2), (2, 3), (1, 3), (1, 4)}


@pytest.mark.parametrize("ratio,expected", [(0.0, 0), (0.2, 1), (0.4, 2), (0.6, 3), (1.0, 5)])
def test_slot_count_tracks_ratio(ratio, expected):
    assert InjectionPlan(ratio=ratio, source="oracle", max_candidates=5).slots() == expected


def test_injection_respects_slot_capacity():
    nodes = list(range(1, 21))
    pool = edges_of_cycle(nodes)
    plan = InjectionPlan(ratio=0.4, source="oracle", max_candidates=5)
    inj = build_injection(_FakeInst(), nodes, pool, plan)
    assert all(len(v) <= plan.slots() for v in inj.values())
    assert sum(len(v) for v in inj.values()) <= plan.slots() * len(nodes)


def test_random_control_is_reproducible_and_quality_free():
    nodes = list(range(1, 51))
    oracle_pool = edges_of_cycle(nodes)
    all_edges = {(a, b) for a in nodes for b in nodes if a < b}
    random_pool = all_edges - oracle_pool
    plan_o = InjectionPlan(ratio=0.4, source="oracle", max_candidates=5, seed=7)
    plan_r = InjectionPlan(ratio=0.4, source="random", max_candidates=5, seed=7)
    a = build_injection(_FakeInst(), nodes, oracle_pool, plan_o)
    b = build_injection(_FakeInst(), nodes, oracle_pool, plan_o)
    assert a == b  # deterministic
    # the random control draws the same number of slots from non-tour edges
    c = build_injection(_FakeInst(), nodes, random_pool, plan_r)
    assert sum(len(v) for v in a.values()) == sum(len(v) for v in c.values())
    assert all((min(n, m), max(n, m)) not in oracle_pool for n, v in c.items() for m in v)


def test_candidate_file_format_matches_lkh_reader(tmp_path):
    """First line = dimension; then `<node> <dad> <count> <to> <alpha> ...`."""
    nodes = [1, 2, 3]
    inj = {1: [2], 2: [1], 3: []}
    p = write_candidate_file(tmp_path / "c.cand", nodes, inj, alpha=0)
    lines = p.read_text().splitlines()
    assert lines[0] == "3"
    assert lines[1] == "1 0 1 2 0"
    assert lines[3] == "3 0 0"
    for line in lines[1:]:
        toks = line.split()
        assert len(toks) == 3 + 2 * int(toks[2])
