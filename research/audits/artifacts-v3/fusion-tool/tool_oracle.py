"""Independent threshold connectivity and transition check; optional cross-test of TOOL API."""
import argparse
import ast
import json
from collections import Counter, deque
from itertools import combinations, permutations
from math import comb, factorial
from pathlib import Path

from oracle_common import components, cycle, edge, named, tours, vertex_degrees

SCOPES = ('global', 'support', 'decomposition')
DATA = Path('tsp/mathtools/tests/data')


def partitions(n, t, r):
    d = t ^ r
    four = [v for v, degree in enumerate(vertex_degrees(n, d)) if degree == 4]
    old = {v: sorted(u for u in range(n) if edge(u, v) in t-r) for v in range(n)}
    new = {v: sorted(u for u in range(n) if edge(u, v) in r-t) for v in range(n)}
    out = []
    for mask in range(2**len(four)):
        transitions = set()
        for v in range(n):
            perm = new[v][::-1] if v in four and mask & (1 << four.index(v)) else new[v]
            transitions.update((v, x, y) for x, y in zip(old[v], perm))
        links = [(edge(v, x), edge(v, y)) for v, x, y in transitions]
        out.append((frozenset(components(d, links)), transitions))
    return four, out


def scope_states(table, t, r, pieces, wanted=SCOPES):
    sets = {}
    if 'global' in wanted:
        assert table is not None
        sets['global'] = set(table)
    if 'support' in wanted:
        union = t | r
        if table is not None:
            sets['support'] = {s for s in table if s <= union}
        else:
            # Used only for the n=9 composite's independent scope; no global run.
            n = len(t)
            sets['support'] = {s for es in combinations(sorted(union), n) if
                               vertex_degrees(n, s := frozenset(es)) == [2]*n and
                               len(components(range(n), s)) == 1}
    if 'decomposition' in wanted:
        sets['decomposition'] = states = {t}
        for p in pieces:
            states.update(s ^ p for s in tuple(states))
        n = len(t)
        sets['decomposition'] = {s for s in states if len(components(range(n), s)) == 1}
    return sets


def cost(d, s):
    return sum(d[a][b] for a, b in s)


def distances(states):
    return {s: {u: len(s-u) for u in states} for s in states}


def threshold_path(states, costs, dist, t, r, k):
    # Unweighted BFS at each exact vertex-weight threshold; no minmax labels.
    for h in sorted({costs[s] for s in states if costs[s] >= max(costs[t], costs[r])}):
        active = {s for s in states if costs[s] <= h}
        todo = deque([t])
        parent = {t: None}
        while todo:
            u = todo.popleft()
            if u == r:
                walk = []
                while u is not None:
                    walk.append(u)
                    u = parent[u]
                return h, tuple(walk[::-1])
            for nxt in sorted(active - parent.keys(), key=lambda s: sorted(s)):
                if 2 <= dist[u][nxt] <= k:
                    parent[nxt] = u
                    todo.append(nxt)
    return None, None


def support_count(t, r):
    u = t | r
    deg = vertex_degrees(len(t), u)
    locks = sum(deg[a] == 2 or deg[b] == 2 for a, b in u)
    return comb(len(u)-locks, len(t)-locks)


def check_transitions(rep, data, d, t, r, cap):
    four, masks = data
    assert rep['degree4_vertices'] == four and rep['n_transition_systems'] == len(masks)
    rows = rep['per_transition']
    assert len(rows) <= cap
    reported = {}
    for row in rows:
        sets, links = set(), set()
        for text, g in zip(row['trails'], row['gains'], strict=True):
            vertices = tuple(map(int, text.split('-')))
            p = [edge(a, b) for a, b in zip(vertices, vertices[1:])]
            assert vertices[0] == vertices[-1] and len(p) >= 4 and len(p) % 2 == 0
            assert len(set(p)) == len(p) and set(p) <= t ^ r
            assert not set(p) & set().union(*sets)
            sets.add(frozenset(p))
            assert g == cost(d, set(p) & t) - cost(d, set(p) & r)
            for i, v in enumerate(vertices[:-1]):
                x, y = vertices[i-1] if i else vertices[-2], vertices[i+1]
                assert (p[i-1] in t) != (p[i] in t)
                links.add((v, x, y) if p[i-1] in t else (v, y, x))
        assert row['n_trails'] == len(sets)
        assert (frozenset(sets), links) == masks[row['mask']]
        present = reported.setdefault(row['partition_id'], frozenset(sets))
        assert present == frozenset(sets)
    assert len(set(reported.values())) == len(reported) == rep['n_decompositions_observed']
    selected = next(row for row in rows if row['mask'] == rep['selected_transition_mask'])
    assert selected['trails'] == rep['trails'] and selected['gains'] == rep['trail_gains']
    assert sum(rep['trail_gains']) == cost(d, t)-cost(d, r) == rep['gap'] == rep['total_trail_gain']
    if len(masks) <= cap:
        assert [row['mask'] for row in rows] == list(range(len(masks)))
        assert rep['transition_status'] == 'exhaustive'
        assert rep['n_decompositions'] == len({p for p, _ in masks})
    else:
        assert rep['transition_status'] == 'capped' and rep['n_decompositions'] is None


def check_path(actual, h, nstates, count, cap, k, d, t, r, states):
    assert actual['candidates_required'] == count and actual['cap'] == cap
    if count is None or count > cap:
        assert (actual['status'], actual['reason']) == ('capped', 'global_n_limit' if count is None else 'candidate_cap')
        assert actual['n_states'] is None and actual['candidates_examined'] == 0
        assert all(actual[key] is None for key in ('height', 'excess', 'profile'))
        return
    assert actual['candidates_examined'] == count and actual['n_states'] == nstates
    assert actual['height'] == h
    if h is None:
        assert actual['status'] == 'exact_unreachable'
        assert actual['excess'] is None and actual['profile'] is None
        return
    assert actual['status'] == 'exact_path'
    p = actual['profile']
    for seq in p['tours']:
        assert set(seq) == set(range(len(t))) and len(seq) == len(t)
        assert seq[0] == 0 and seq[1] < seq[-1]
    walk = [cycle(tuple(seq)) for seq in p['tours']]
    assert walk[0] == t and walk[-1] == r and set(walk) <= states
    assert len(set(walk)) == len(walk)
    values = [cost(d, s) for s in walk]
    sizes = [len(a-b) for a, b in zip(walk, walk[1:])]
    assert max(values) == h and actual['excess'] == h-max(values[0], values[-1])
    assert p['costs'] == values and p['exchange_sizes'] == sizes and all(2 <= size <= k for size in sizes)
    assert p['deltas'] == [b-a for a, b in zip(values, values[1:])]


def compare_case(d, start, end, m, k, expected, states, counts, compare, cap=4096, transcap=64, **extras):
    if compare is None:
        return None
    rep = compare(d, start, end, transition_mask=m, move_k=k, paths='all', path_cap=cap,
                  transition_cap=transcap, **extras)
    t, r = cycle(start), cycle(end)
    check_transitions(rep, partitions(len(d), t, r), d, t, r, transcap)
    assert (rep['k'], rep['size_D']) == (len(t-r), len(t^r))
    assert (rep['cost_solver'], rep['cost_ref']) == (cost(d, t), cost(d, r))
    for s in SCOPES:
        check_path(rep['paths'][s], expected.get(s), len(states.get(s, ())), counts[s],
                   cap, k, d, t, r, states.get(s))
    return rep


def metric5(compare):
    rows = (DATA/'refdiff-metric5.tsp').read_text().splitlines()
    j = rows.index('EDGE_WEIGHT_SECTION')
    d = [list(map(int, row.split())) for row in rows[j+1:j+6]]
    def endpoint(kind):
        rows = (DATA/f'refdiff-metric5-{kind}.tour').read_text().splitlines()
        return tuple(int(v)-1 for v in rows[rows.index('TOUR_SECTION')+1].split())
    start, end = endpoint('solver'), endpoint('ref')
    t, r = cycle(start), cycle(end)
    table = tours(5)
    values = {s: cost(d, s) for s in table}
    assert [s for s in table if values[s] == min(values.values())] == [r]
    assert all(d[a][b] < d[a][c] + d[c][b] for a, b, c in permutations(range(5), 3))
    four, pm = partitions(5, t, r)
    assert len(four) == 1 and len(pm) == 2 and pm[0][0] == pm[1][0] and pm[0][1] != pm[1][1]
    states = scope_states(table, t, r, pm[0][0])
    counts = dict(zip(SCOPES, (factorial(4)//2, support_count(t, r), 2**len(pm[0][0]))))
    assert counts == dict(zip(SCOPES, (12, 56, 2)))
    full_dist = distances(table)
    ans = {k: {s: threshold_path(states[s], values, full_dist, t, r, k) for s in SCOPES} for k in (2, 3, 4)}
    assert [ans[2][s][0] for s in SCOPES] == [71, 72, None]
    assert [ans[3][s][0] for s in SCOPES] == [70, 70, 70]
    assert [ans[4][s][0] for s in SCOPES] == [70, 70, 70]
    # Every candidate-cap equality/predecessor, independently of truncating transitions.
    for cap in (1, 2, 11, 12, 55, 56):
        compare_case(d, start, end, 1, 2, {s: ans[2][s][0] for s in SCOPES}, states,
                     counts, compare, cap=cap, transcap=1)
    for k in (2, 3, 4):
        for a, b in ((start, end), (end, start)):
            rep = compare_case(d, a, b, 0, k, {s: ans[k][s][0] for s in SCOPES}, states, counts, compare)
            if rep and k >= 3:
                assert rep['paths']['decomposition']['profile']['exchange_sizes'] == [3]
    return {'tour_table': [[named(seq), values[s], len(t-s), len(r-s), s in states['support']]
                           for s, seq in table.items()], 'candidates': counts,
            'states': {s: len(v) for s, v in states.items()},
            'start': named(start), 'end': named(end), 'transition_systems': len(pm), 'partitions': 1,
            'caps_checked_in_compare': [1, 2, 11, 12, 55, 56],
            'paths': {k: {s: [h, [named(table[v]) for v in path] if path else None]
                          for s, (h, path) in scopes.items()} for k, scopes in ans.items()}}


def composite9(compare):
    # Read literal fixture data only; do not import the author selftest.
    keys = {'_COMPOSITE_D', '_COMPOSITE_T', '_COMPOSITE_R'}
    tree = ast.parse(Path('tsp/mathtools/selftest.py').read_text())
    data = {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id in keys}
    d, start, end = data['_COMPOSITE_D'], tuple(data['_COMPOSITE_T']), tuple(data['_COMPOSITE_R'])
    t, r = cycle(start), cycle(end)
    four, pm = partitions(9, t, r)
    assert four == [3, 6] and len(pm) == 4 and len(pm[0][0]) == 2
    pieces = sorted(pm[0][0], key=lambda x: sorted(x))
    arithmetic = [[cost(d, t)-cost(d, t^p), sorted(named(sorted(b)) for b in components(range(9), t^p))]
                  for p in pieces]
    assert [x[0] for x in arithmetic] == [2, 3] and all(len(x[1]) == 2 for x in arithmetic)
    states = scope_states(None, t, r, pieces, SCOPES[1:])
    costs = {s: cost(d, s) for s in states['support']}
    dist = distances(costs)
    counts = dict(zip(SCOPES, (None, support_count(t, r), 4)))
    expected = [{s: threshold_path(v, costs, dist, t, r, k)[0] for s, v in states.items()} for k in (2, 4)]
    for k, checked in zip((2, 4), expected):
        rep = compare_case(d, start, end, 0, k, checked, states, counts, compare, subset_cap=int(k == 4))
        if rep:
            assert [row['structure'] for row in rep['independent']] == ['disconnected_2_factor']*2
            if k == 2:
                assert rep['joint_search']['status'] == 'capped' and rep['joint'] == []
            else:
                assert rep['joint_search']['all_sizes_exhaustive'] and [j['gain'] for j in rep['joint']] == [5]
                assert rep['paths']['decomposition']['profile']['exchange_sizes'] == [4]
    return {'costs': [costs[t], costs[r]], 'singleton_gain_and_components': arithmetic,
            'state_counts': {s: len(v) for s, v in states.items()}, 'heights_at_K2_K4': expected,
            'counts_before_filtering': counts}


def ties6(compare):
    n = 6
    d = [[0 if a == b else 10 + ((a+1)*(b+1) % 4) for b in range(n)] for a in range(n)]
    table = tours(n)
    costs = {s: cost(d, s) for s in table}
    dist = distances(table)
    pairs, longer = {}, None
    disconnected = Counter()
    for (t, start), (r, end) in permutations(table.items(), 2):
        four, pm = partitions(n, t, r)
        selected = pm[0][0]
        states = scope_states(table, t, r, selected)
        ans = {s: threshold_path(states[s], costs, dist, t, r, 2) for s in SCOPES}
        exp = {s: h for s, (h, _) in ans.items()}
        ordered = tuple(exp[s] if exp[s] is not None else float('inf') for s in SCOPES)
        assert ordered[0] <= ordered[1] <= ordered[2]
        assert pairs.get((r, t), exp) == exp
        pairs[t, r] = exp
        disconnected.update(s for s, h in exp.items() if h is None)
        counts = dict(zip(SCOPES, (60, support_count(t, r), 2**len(selected))))
        rep = compare_case(d, start, end, 0, 2, exp, states, counts, compare)
        if rep and longer is None:
            for s in SCOPES:
                h, path = ans[s]
                p = rep['paths'][s]['profile']
                if path and len(p['tours']) > len(path):
                    longer = {'scope': s, 'height': h, 'from_to': [named(start), named(end)],
                              'bfs': [named(table[q]) for q in path], 'tool': [named(q) for q in p['tours']]}
    t, r = cycle(tuple(range(n))), cycle((0, 1, 3, 5, 4, 2))
    four, pm = partitions(n, t, r)
    assert four == [2, 3] and len({p for p, _ in pm}) == 2
    data = {}
    flat = [[0 if i == j else 10 for j in range(n)] for i in range(n)]
    costs = {s: 60 for s in table}
    for m in (0, 3):
        pieces = pm[m][0]
        states = scope_states(table, t, r, pieces)
        ex = {s: threshold_path(v, costs, dist, t, r, 2)[0] for s, v in states.items()}
        counts = dict(zip(SCOPES, (60, support_count(t, r), 2**len(pieces))))
        compare_case(flat, table[t], table[r], m, 2, ex, states, counts, compare)
        data[m] = {'pieces': sorted(sorted(named(e) for e in p) for p in pieces),
                   'states': sorted(named(table[s]) for s in states['decomposition']),
                   'height': ex['decomposition']}
    assert data[0]['height'] is None and data[3]['height'] == 60 and len(data[3]['states']) == 3
    return {'tours': len(table), 'ordered_distinct_pairs': len(pairs), 'matrix': d,
            'unreachable_by_scope': {s: disconnected[s] for s in SCOPES},
            'flat_selected_mask_control': data, 'nonshortest_report_example': longer}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--compare', action='store_true', help='also check production reports against the oracle')
    opts = parser.parse_args()
    compare = None
    if opts.compare:
        from tsp.mathtools.refdiff import diff_report
        compare = diff_report
    out = {'checked_author_api': bool(compare), 'metric5': metric5(compare),
           'composite9': composite9(compare), 'ties6': ties6(compare)}
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
