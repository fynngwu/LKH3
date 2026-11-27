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
    CandidateSet,
    InjectionPlan,
    edges_of_cycle,
    edges_of_routes,
    inject,
    lkh_internal_dimension,
    read_candidate_file,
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


def _cs(nodes, entries):
    return CandidateSet(dimension=max(nodes), dad={n: 0 for n in nodes},
                        entries={n: list(entries.get(n, [])) for n in nodes})


def test_injection_replaces_slots_and_keeps_candidate_count_constant():
    """Every arm must leave the same number of *distinct* candidates per node.

    Replacements can collide with kept entries (LKH ignores duplicate edges), so
    the implementation tops up; without that the comparison would confound edge
    quality with candidate count.
    """
    nodes = list(range(1, 21))
    cs = _cs(nodes, {n: [(o, 100) for o in nodes if o != n][:5] for n in nodes})
    pool = edges_of_cycle(nodes)
    for ratio in (0.25, 0.5, 1.0):
        out = inject(cs, pool, InjectionPlan(ratio=ratio, source="oracle"))
        for n in nodes:
            distinct = {t for t, _ in out.entries[n]}
            assert len(distinct) == len(out.entries[n]), "duplicate candidate entry"
            assert len(distinct) == 5, (ratio, n, len(distinct))


def test_ratio_zero_is_a_true_control():
    nodes = list(range(1, 11))
    cs = _cs(nodes, {n: [(o, 7) for o in nodes if o != n][:5] for n in nodes})
    out = inject(cs, edges_of_cycle(nodes), InjectionPlan(ratio=0.0, source="oracle"))
    assert out.entries == cs.entries


def test_oracle_injection_puts_reference_edges_first():
    nodes = list(range(1, 11))
    cs = _cs(nodes, {n: [(o, 9) for o in nodes if o != n][:5] for n in nodes})
    pool = edges_of_cycle(nodes)
    out = inject(cs, pool, InjectionPlan(ratio=0.4, source="oracle"))
    slots = 2
    for n in nodes:
        # Injected (alpha 0) entries lead the list so TrimCandidateSet keeps them;
        # a node with too few distinct reference partners is topped up from its
        # own list, so we check containment of the injected ones, not that every
        # leading slot is a reference edge.
        leading = out.entries[n][:slots]
        injected = [t for t, a in leading if a == 0]
        # A node can legitimately receive nothing: if all of its reference
        # partners are already in the kept part, injection has nothing to add.
        assert all((min(n, t), max(n, t)) in pool for t in injected)
        assert set(injected) <= pool_neighbours(pool, n)
        # the count invariant still holds
        assert len({t for t, _ in out.entries[n]}) == 5


def pool_neighbours(pool, n):
    out = set()
    for a, b in pool:
        if a == n:
            out.add(b)
        elif b == n:
            out.add(a)
    return out


def test_random_control_never_uses_reference_edges():
    nodes = list(range(1, 11))
    cs = _cs(nodes, {n: [(o, 9) for o in nodes if o != n][:5] for n in nodes})
    ref = edges_of_cycle(nodes)
    non_ref = {(a, b) for a in nodes for b in nodes if a < b} - ref
    out = inject(cs, non_ref, InjectionPlan(ratio=0.4, source="random", seed=3))
    added = {e for n in nodes for t, a in out.entries[n] if a == 0 for e in [(min(n, t), max(n, t))]}
    assert added and not (added & ref)


def test_candidate_file_roundtrip_matches_lkh_reader_format(tmp_path):
    """First line = internal dimension; then `<node> <dad> <count> <to> <alpha>...`."""
    cs = _cs([1, 2, 3], {1: [(2, 0)], 2: [(1, 0)], 3: []})
    cs.dimension = 3
    p = write_candidate_file(tmp_path / "c.cand", cs)
    lines = p.read_text().splitlines()
    assert lines[0] == "3"
    assert lines[1] == "1 0 1 2 0"
    assert lines[3] == "3 0 0"
    back = read_candidate_file(p)
    assert back.entries == cs.entries and back.dimension == 3


def test_internal_dimension_matches_lkh_candidate_dump_header():
    """LKH validates a CANDIDATE_FILE's header against its *internal* dimension.

    Verified against a real dump: X-n101-k25 (101 nodes, capacity 206) is
    written with header 125 = n + S - 1, S = ceil(total demand / capacity) = 25.
    Getting this wrong makes LKH reject the file with "does not match problem",
    which we saw silently turn every injected arm into a missing result.
    """
    from lkhbench.runner import load_instance

    try:
        inst, _ = load_instance("CVRP-X-n101-k25")
    except FileNotFoundError:
        pytest.skip("instance not downloaded")
    total = sum(inst.demands.get(c, 0) for c in inst.customers)
    s = -(-total // inst.capacity)
    assert s == 25
    assert lkh_internal_dimension(inst) == 125
