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

    def test_rejects_malformed_tour_bodies(self):
        original = SOLVER.read_text()
        malformed = (
            original.replace("1 3 2 5 4", "1 3 2 5 3"),  # duplicate
            original.replace("1 3 2 5 4", "0 3 2 5 4"),  # TSPLIB is one-based
            original.replace("1 3 2 5 4", "1 3 2 5 4 1"),  # repeated start
            original.replace("TOUR_SECTION", "WRONG_SECTION"),
            original.replace("-1\nEOF\n", "-1\n7\nEOF\n"),
            original.replace("-1\nEOF\n", ""),
        )
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.tour"
            for body in malformed:
                with self.subTest(body=body):
                    path.write_text(body)
                    proc = run_cli(reference=path)
                    self.assertEqual(proc.returncode, 2)
                    self.assertEqual(proc.stdout, "")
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
        section = lines.index("EDGE_WEIGHT_SECTION")
        matrix = [list(map(int, row.split())) for row in lines[section + 1:section + 6]]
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

    def test_caps_are_not_nonexistence_and_three_edge_move_is_atomic(self):
        proc = run_cli("--paths", "all", "--transition-cap", "1", "--path-cap", "2")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rep = json.loads(proc.stdout)
        self.assertEqual(rep["transition_status"], "capped")
        self.assertEqual(rep["n_transition_systems"], 2)
        self.assertEqual(rep["n_decompositions_observed"], 1)
        self.assertIsNone(rep["n_decompositions"])
        for scope in ("global", "support"):
            self.assertEqual(rep["paths"][scope]["status"], "capped")
            self.assertEqual(rep["paths"][scope]["candidates_examined"], 0)
            self.assertIsNone(rep["paths"][scope]["height"])
        self.assertEqual(rep["paths"]["decomposition"]["status"], "exact_unreachable")
        proc = run_cli("--paths", "decomposition", "--move-k", "3")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        path = json.loads(proc.stdout)["paths"]["decomposition"]
        self.assertEqual(path["status"], "exact_path")
        self.assertEqual(path["profile"]["costs"], [70, 69])
        self.assertEqual(path["profile"]["exchange_sizes"], [3])


class ReportTests(unittest.TestCase):
    def test_selected_mask_keeps_a_disconnected_cover_out_of_path_states(self):
        from tsp.mathtools.refdiff import diff_report

        start, target = list(range(6)), [0, 1, 3, 5, 4, 2]
        matrix = [[0 if i == j else 10 for j in start] for i in start]
        rep = diff_report(matrix, start, target, transition_mask=3, paths="decomposition")
        self.assertEqual(rep["degree4_vertices"], [2, 3])
        self.assertEqual([row["mask"] for row in rep["per_transition"]], [0, 1, 2, 3])
        self.assertEqual(rep["n_decompositions"], 2)
        # The only possible split is {02,05,23,35} and {12,13,24,34};
        # the first singleton produces two triangles, 012 and 345.
        self.assertEqual([row["structure"] for row in rep["independent"]],
                         ["disconnected_2_factor", "tour"])
        path = rep["paths"]["decomposition"]
        self.assertEqual((path["candidates_examined"], path["n_states"]), (4, 3))
        self.assertEqual(path["profile"]["costs"], [60, 60, 60])
        self.assertEqual(path["profile"]["exchange_sizes"], [2, 2])
        other = diff_report(matrix, start, target, transition_mask=0, paths="decomposition")
        self.assertEqual(other["paths"]["decomposition"]["status"], "exact_unreachable")
        rotated = diff_report(matrix, start[::-1], target[2:] + target[:2],
                              transition_mask=3, paths="decomposition")
        self.assertEqual(rep, rotated)

    def test_joint_non_hamiltonian_parts_and_subset_cap(self):
        from tsp.mathtools.refdiff import diff_report
        from tsp.mathtools.selftest import _COMPOSITE_D, _COMPOSITE_R, _COMPOSITE_T

        args = (_COMPOSITE_D, _COMPOSITE_T, _COMPOSITE_R)
        rep = diff_report(*args, paths="all", move_k=4)
        self.assertEqual(rep["joint"][0]["gain"], 5)
        self.assertEqual([row["structure"] for row in rep["independent"]],
                         ["disconnected_2_factor"] * 2)
        self.assertTrue(rep["joint_search"]["all_sizes_exhaustive"])
        self.assertEqual(rep["paths"]["global"]["reason"], "global_n_limit")
        self.assertEqual(rep["paths"]["decomposition"]["profile"]["exchange_sizes"], [4])
        capped = diff_report(*args, subset_cap=0, paths="decomposition")
        self.assertEqual(capped["joint"], [])
        self.assertEqual(capped["joint_search"]["status"], "capped")
        self.assertEqual(capped["paths"]["decomposition"]["status"], "exact_unreachable")
        self.assertEqual(rep["combining"], [])

    def test_rejects_invalid_matrix_and_tour_and_keeps_large_costs_exact(self):
        from tsp.mathtools.refdiff import diff_report, verify_diff_report

        big = 1 << 62
        matrix = [[0, big, big], [big, 0, big], [big, big, 0]]
        t = [0, 1, 2]
        for bad in ([0, 1, 1], [0.0, 1, 2], [False, 1, 2], [0, 1], [1, 2, 3]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                diff_report(matrix, t, bad)
        for bad in ([[0, 1, 2]], [[0, 1, 1], [0, 0, 1], [1, 1, 0]],
                    [[0.0, 1., 1.], [1., 0., 1.], [1., 1., 0.]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                diff_report(bad, t, t)
        rep = diff_report(matrix, t, [2, 1, 0], paths="all")
        self.assertTrue(verify_diff_report(rep, matrix))
        self.assertEqual(rep["cost_solver"], 3 * big)
        self.assertEqual(rep["k"], 0)
        self.assertEqual(rep["n_transition_systems"], 1)
        self.assertEqual(rep["n_decompositions"], 1)
        for p in rep["paths"].values():
            self.assertEqual(p["profile"]["costs"], [3 * big])
            self.assertEqual(p["excess"], 0)
