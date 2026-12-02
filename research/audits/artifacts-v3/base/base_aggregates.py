"""Read-only baseline aggregate reconciliation plus synthetic sign/censor sanity."""
import csv
import json
import sys
from collections import Counter, defaultdict
from math import isfinite, log
from pathlib import Path
from statistics import mean


def read_csv(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def dynamics(path):
    descent = read_csv(path / 'descent_stats.csv')
    trans = read_csv(path / 'transition_stats.csv')
    barriers = read_csv(path / 'barrier_stats.csv')
    groups = defaultdict(list)
    for row in descent:
        groups[row['instance']].append(row)
    assert all(len(g) == 2 and {r['op'] for r in g} == {'best', 'first'} for g in groups.values())
    uniforms = defaultdict(list)
    mass = lambda r: float(r['optimal_basin_mass'])
    for row in descent:
        if row['family'] == 'uniform' and row['op'] == 'best':
            uniforms[int(row['n'])].append(row)
    pair_rows = []
    for r in barriers:
        # Recorded mean describes finite upper-triangular pairs. When distances
        # are 1/2, count the 1s exactly by m*(2-mean), not a new BFS.
        k, d, m = int(r['K']), float(r['kickdist_mean']), int(r['n_pairs'])
        assert m <= k * (k - 1) // 2 and 1 <= d <= 2
        count = m * (2 - d)
        assert abs(count - round(count)) < 1e-7
        pair_rows.append((m, round(count)))
    return {'instances': len(groups), 'descent_rows': len(descent),
            'K_mismatches': sum(len({r['K_attractors'] for r in g}) != 1 for g in groups.values()),
            'nonzero_disconnected_basin_rows': sum(int(r['n_multi_component_basins']) != 0 for r in descent),
            'uniform_best_mean_K_mass': {n: [mean(int(r['K_attractors']) for r in g), mean(map(mass, g))]
                                         for n, g in sorted(uniforms.items())},
            'uniform_best_lowest_mass': [min(uniforms[n], key=mass)['instance'] for n in sorted(uniforms)],
            'uniform_best_lowest_mass_by_n': {n: min(map(mass, g)) for n, g in sorted(uniforms.items())},
            'transition_rows': len(trans), 'undirected_max_components': max(int(r['n_components']) for r in trans),
            'undirected_max_diameter': max(int(r['diameter']) for r in trans),
            'barrier_rows': len(barriers), 'by_n': dict(Counter(int(r['n']) for r in barriers)),
            'upper_triangle_finite_pairs_and_adjacent': [sum(x[i] for x in pair_rows) for i in (0, 1)],
            'nonconstant_distance_rows': [r['instance'] for r in barriers if float(r['kickdist_mean']) > 1],
            'finite_spearman': [[r['instance'], float(r['spearman_beta_vs_kickdist'])] for r in barriers
                                if isfinite(float(r['spearman_beta_vs_kickdist']))],
            'out_not_equal_beta_max': [r['instance'] for r in barriers
                                       if abs(float(r['opt_bottleneck_out']) - float(r['beta_max'])) > 1e-12]}


def info(path):
    runs = read_csv(path / 'haz3_runs.csv')
    traces = read_csv(path / 'haz3_traces.csv')
    per = defaultdict(list)
    for r in traces:
        per[r['run_id']].append(r)
    assert {r['run_id'] for r in runs} == set(per)
    incomplete = [r for r in runs if sorted(int(x['trial']) for x in per[r['run_id']])
                  != list(range(1, 1 + int(r['max_trials'])))]
    no_event = [r for r in runs if not any(int(x['impr']) for x in per[r['run_id']])]
    fits = json.loads((path / 'hazard_causal2.json').read_text())['cells']
    age, event_seq, obs_age = 0, (1, 0, 0, 1, 0), []
    for event in event_seq:
        obs_age.append(age)
        age = 0 if event else age + 1
    assert obs_age == [0, 0, 1, 2, 0]
    return {'tracked_haz3_runs': len(runs), 'tracked_haz3_rows': len(traces),
            'incomplete_trial_sequences': len(incomplete), 'zero_stored_events': len(no_event),
            'raw_solver_log_count_in_snapshot': len(list((path / 'logs').glob('*/*/*/solver.log'))),
            'fit_fields': {cell: {'train': f['train_seeds'], 'test': f['test_seeds'],
                                 'negatives_stored': [m for m, val in f['models'].items() if val['logloss'] < 0]}
                           for cell, f in fits.items()},
            'pretrial_age_fixture': [event_seq, obs_age],
            'event_one_log_score_p_point_9_vs_point_1': [log(.9), log(.1)]}


if __name__ == '__main__':
    top = Path(sys.argv[1]) / 'tsp/routes'
    print(json.dumps({'MD': dynamics(top / 'md_dyn/data'), 'MF': info(top / 'mf_info/data')},
                     sort_keys=True, separators=(',', ':')))
