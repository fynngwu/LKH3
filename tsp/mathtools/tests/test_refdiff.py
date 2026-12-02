"""Offline refdiff contract checks. Invoke with unittest discover from the root."""

import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


DATA = Path(__file__).parent / "data"
INSTANCE = DATA / "refdiff-metric5.tsp"
SOLVER = DATA / "refdiff-metric5-solver.tour"
REFERENCE = DATA / "refdiff-metric5-ref.tour"


def run_cli(*args, solver=SOLVER, reference=REFERENCE):
    return subprocess.run(
        [sys.executable, "-m", "tsp.mathtools.refdiff", str(INSTANCE),
         "--solver-tour", str(solver), "--ref-tour", str(reference), *args],
        capture_output=True, text=True, timeout=10,
    )


class CliTests(unittest.TestCase):
    def test_rejects_tour_header_mismatch_without_json_or_traceback(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "wrong-dimension.tour"
            path.write_text(SOLVER.read_text().replace("DIMENSION : 5", "DIMENSION : 6"))
            proc = run_cli(solver=path)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertIn("DIMENSION", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_valid_tours_give_recomputed_costs(self):
        proc = run_cli()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rep = json.loads(proc.stdout)
        self.assertEqual((rep["cost_solver"], rep["cost_ref"], rep["gap"]), (70, 69, 1))
        self.assertTrue(rep["consistent"])

    def test_exact_paths_match_independent_threshold_enumeration(self):
        proc = run_cli("--paths", "all")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rep = json.loads(proc.stdout)
        self.assertTrue(rep["consistent"])

        # Brute-force oracle: enumerate undirected tours, then sweep thresholds
        # using BFS. No toolkit IO, transition tracing, or minimax relaxations.
        lines = INSTANCE.read_text().splitlines()
        matrix = [list(map(int, row.split())) for row in lines[7:12]]
        start, target = (0, 2, 1, 4, 3), (0, 1, 3, 4, 2)
        tours = [(0,) + p for p in itertools.permutations(range(1, 5)) if p[0] < p[-1]]
        edges = {t: {tuple(sorted(e)) for e in zip(t, t[1:] + t[:1])} for t in tours}
        costs = {t: sum(matrix[i][j] for i, j in edges[t]) for t in tours}
        self.assertTrue(all(matrix[i][k] <= matrix[i][j] + matrix[j][k]
                            for i, j, k in itertools.permutations(range(5), 3)))
        self.assertEqual([t for t in tours if costs[t] == min(costs.values())], [target])
        self.assertEqual(sorted(costs[t] for t in tours if len(edges[start] - edges[t]) == 2),
                         [71, 72, 72, 74, 81])
        support = edges[start] | edges[target]
        # The difference has 6 edges; every cyclically alternating trail has
        # even length >= 4, so there is a single piece and only two masks/states.
        self.assertEqual(len(edges[start] ^ edges[target]), 6)
        self.assertEqual((rep["n_transition_systems"], rep["n_decompositions"]), (2, 1))
        allowed = {"global": tours, "support": [t for t in tours if edges[t] <= support],
                   "decomposition": [start, target]}
        expected = {"global": (12, 71), "support": (4, 72), "decomposition": (2, None)}
        for scope, states in allowed.items():
            with self.subTest(scope=scope):
                height = None
                for threshold in sorted({costs[t] for t in states if costs[t] >= costs[start]}):
                    seen, queue = {start}, [start]
                    for u in queue:
                        for v in states:
                            if v not in seen and costs[v] <= threshold and len(edges[u] - edges[v]) == 2:
                                queue.append(v)
                                seen.add(v)
                    if target in seen:
                        height = threshold
                        break
                self.assertEqual((len(states), height), expected[scope])
                result = rep["paths"][scope]
                self.assertEqual((result["n_states"], result["height"]), (len(states), height))
                if height is None:
                    self.assertEqual(result["status"], "exact_unreachable")
                    self.assertIsNone(result["profile"])
                    continue
                self.assertEqual(result["status"], "exact_path")
                self.assertEqual(result["excess"], height - 70)
                walk = [tuple(t) for t in result["profile"]["tours"]]
                self.assertEqual((walk[0], walk[-1]), (start, target))
                self.assertTrue(all(t in states for t in walk))
                self.assertTrue(all(len(edges[u] - edges[v]) == 2 for u, v in zip(walk, walk[1:])))
                profile = [costs[t] for t in walk]
                self.assertEqual(result["profile"]["costs"], profile)
                self.assertEqual(result["profile"]["deltas"], [v - u for u, v in zip(profile, profile[1:])])
                self.assertEqual(max(profile), height)
