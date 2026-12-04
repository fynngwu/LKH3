"""S2 — reproduction of the DISTINCT_COUNT / MATRIX numbers from knowledge/INDEX.md.

No solver, no data outside research/. Run:  .venv/bin/python research/transfer/s2_distinct.py
Prints: live records, module-slot matrix totals, grounded cells/slots.
"""
import collections
import re

MODS = ['INIT', 'CAND', 'DECOMP', 'COMPRESS', 'COARSE', 'SUBSOLVE', 'MERGE', 'RESTORE',
        'LOCAL', 'GLOBAL', 'PERTURB', 'MEMORY', 'RESTART', 'BUDGET', 'CLASSIFY', 'SELECT']
FAM = {'B1': 'G1', 'B2': 'G2', 'B3': 'G3', 'B4': 'G4', 'B5': 'G5', 'B6': 'G6', 'B7': 'G7',
       'B8': 'G8', 'B9': 'G9', 'B10': 'G10', 'B11': 'G11', 'B12': 'G12'}
# Grounded set: MATRIX_ROUND6.md §3.2 (hand-checked; the index has no evidence column).
GROUNDED = """K6-B1-004 K6-B1-002 K6-B2-004 K6-B2-006 K6-B3-003 K6-B3-004 K6-B3-015 K6-B4-001
K6-B5-003 K6-B6-002 K6-B6-003 K6-B7-001 K6-B8-003 K6-B8-005 K6-B9-001 K6-B9-003 K6-B10-002
K6-B10-001 K6-B10-011 K6-B11-001 K6-B11-018 K6-B12-005""".split()


def main():
    recs = []
    for line in open('research/knowledge/INDEX.md', encoding='utf-8'):
        if not line.startswith('| K6-'):
            continue
        p = [x.strip() for x in line.split('|')]  # '', ID, technique, domain, mod, prio, status, ''
        recs.append(dict(id=p[1], mod=[t.strip() for t in re.split(r'[,/]', p[4])
                                       if t.strip() in MODS],
                         prio=int(p[5]), status=p[6], fam=FAM[p[1].split('-')[1]]))
    live = [r for r in recs if 'screened-out' not in r['status']]
    matrix(recs, live, LIVE := 'A')
    matrix([r for r in recs if r['id'] in GROUNDED], [r for r in recs if r['id'] in GROUNDED], 'B')


def matrix(recs, subset, tag):
    cells = collections.defaultdict(lambda: [0, 0])
    for r in subset:
        for m in r['mod']:
            c = cells[(m, r['fam'])]
            c[0] += 1
            c[1] = max(c[1], r['prio'])
    print(f'\n== Matrix {tag}: {len(subset)} records, {len(cells)} cells, '
          f'{sum(v[0] for v in cells.values())} slots')
    for m in MODS:
        row = ' '.join((f"{cells[(m, g)][0]}·{cells[(m, g)][1]}" if cells[(m, g)][0] else '—')
                       .rjust(6) for g in [f'G{i}' for i in range(1, 13)])
        print(f'{m:9s} {row}  {sum(cells[(m, g)][0] for g in FAM.values()):3d}')


if __name__ == '__main__':
    main()
