"""Offline comparison of two completed symmetric TSP tours (EXT1-09).

Research only: never import this from a solver or a selection rule, or feed the
reference tour or length to an evaluated solver. A reference is a specified
endpoint, not necessarily a proved optimum. See README.md for scope and caps.
"""

from __future__ import annotations

import heapq
import itertools
import math
import operator
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                         # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import altstruct, tourio  # noqa: E402

__all__ = [
    "diff_report", "independent_replacements", "joint_replacements",
    "gain_combinations", "verify_diff_report", "trail_gains",
]

_MAX_SUBSET_DEFAULT = 4
_TRANSITION_CAP = 64
_SUBSET_CAP = 4096
_PATH_CAP = 4096
_GLOBAL_N_LIMIT = 8
_CLI_N_LIMIT = 1000
_SCOPES = ("global", "support", "decomposition")


def _integer(value, name, low, high=None):
    if not isinstance(value, (bool, np.bool_)):
        try:
            i = operator.index(value)
            if i >= low and (high is None or i <= high):
                return i
        except TypeError:
            pass
    limit = f"{low}..{high}" if high is not None else f">= {low}"
    raise ValueError(f"{name} must be an integer {limit}")


def _tour(values, n, label):
    try:
        t = [_integer(v, "vertex", 0, n - 1) for v in values]
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{label} must be a permutation of integer vertices 0..{n - 1}") from exc
    if len(t) != n or len(set(t)) != n:
        raise ValueError(f"{label} must be a permutation of integer vertices 0..{n - 1}")
    return tuple(tourio.canonical_tour(t))


def _prepare(D, T, R):
    D = np.asarray(D)
    if D.ndim != 2 or D.shape[0] != D.shape[1] or D.shape[0] < 3:
        raise ValueError("cost matrix must be square with dimension >= 3")
    if D.dtype.kind not in "iu" or not np.array_equal(D, D.T) or np.any(D.diagonal()):
        raise ValueError("cost matrix must be integer, symmetric, and zero-diagonal")
    n = D.shape[0]
    return D, _tour(T, n, "solver tour"), _tour(R, n, "reference tour")


def _cost(D, T):
    # Python-int totals: no int64 summation overflow or floating-point ties.
    return sum(int(D[T[i - 1], v]) for i, v in enumerate(T))


def _pairs(D, ET, trails):
    def gain(trail):
        return sum((1 if e in ET else -1) * int(D[tuple(e)]) for e in trail.edges)
    return [(tr, gain(tr)) for tr in trails]


def trail_gains(D, T, Tref, transition_choice: int = 0):
    """``([(trail, gain), ...], cost(T) - cost(Tref))``. Positive is cheaper."""
    D, T, Tref = _prepare(D, T, Tref)
    trails = altstruct.decompose_alternating_trails(T, Tref, transition_choice=transition_choice)
    return _pairs(D, tourio.edges(T), trails), _cost(D, T) - _cost(D, Tref)


def _flip(ET, trails):
    edges = set(ET)
    for tr in trails:
        edges.symmetric_difference_update(tr.edges)
    return edges


def independent_replacements(D, T, Tref, transition_choice: int = 0):
    """``[([trail], gain, is_tour), ...]`` for all singleton flips."""
    D, T, Tref = _prepare(D, T, Tref)
    ET = tourio.edges(T)
    trails = altstruct.decompose_alternating_trails(T, Tref, transition_choice=transition_choice)
    return [([tr], g, tourio.tour_from_edges(_flip(ET, [tr]), n=len(T)) is not None)
            for tr, g in _pairs(D, ET, trails)]


def _joint(n, ET, pairs, singles, max_subset, cap):
    """Visit subsets by cardinality, so even a capped prefix is sound."""
    t = len(pairs)
    size_limit = min(max_subset, t)
    required = sum(math.comb(t, r) for r in range(2, size_limit + 1))
    candidates = itertools.chain.from_iterable(
        itertools.combinations(range(t), r) for r in range(2, size_limit + 1))
    minimal = []
    out = []
    for ids in itertools.islice(candidates, cap):
        if any(singles[i] for i in ids):
            continue
        mask = sum(1 << i for i in ids)
        if any(sub & mask == sub for sub in minimal):
            continue
        group = [pairs[i][0] for i in ids]
        if tourio.tour_from_edges(_flip(ET, group), n=n) is not None:
            minimal.append(mask)
            out.append((group, sum(pairs[i][1] for i in ids)))
    return out, {
        "max_subset_size": max_subset, "cap": cap,
        "candidates_required": required, "candidates_examined": min(cap, required),
        "status": "exhaustive_within_size_limit" if required <= cap else "capped",
        "all_sizes_exhaustive": required <= cap and max(1, size_limit) >= t,
    }


def joint_replacements(D, T, Tref, transition_choice: int = 0,
                       max_subset: int = _MAX_SUBSET_DEFAULT):
    """Inclusion-minimal feasible groups of size 2..max_subset (legacy list).

    Raise if the compound scan would exceed its work cap; use diff_report
    for a labelled partial prefix instead.
    """
    max_subset = _integer(max_subset, "max_subset", 0)
    D, T, Tref = _prepare(D, T, Tref)
    ET = tourio.edges(T)
    trails = altstruct.decompose_alternating_trails(T, Tref, transition_choice=transition_choice)
    pairs = _pairs(D, ET, trails)
    singles = [tourio.tour_from_edges(_flip(ET, [tr]), n=len(T)) is not None for tr in trails]
    out, details = _joint(len(T), ET, pairs, singles, max_subset, _SUBSET_CAP)
    if details["status"] == "capped":
        raise ValueError("joint scan exceeded the subset cap; use diff_report to see the partial result")
    return out


def gain_combinations(D, T, Tref, transition_choice: int = 0,
                      max_subset: int = _MAX_SUBSET_DEFAULT):
    """Legacy query (always empty): nonpositive additive gains cannot sum > 0."""
    _prepare(D, T, Tref)
    _integer(max_subset, "max_subset", 0)
    return []


def _transition_reports(T, R, D, ET, SD, total, selected, cap, legacy_choices):
    if total <= cap:
        masks = range(total)
    else:
        # Preserve the requested mask, then sample the legacy uniform choices
        # when space allows. No claim about unexamined systems.
        wanted = {selected}
        for choice in legacy_choices:
            if len(wanted) >= min(cap, 3):
                break
            wanted.add(total - 1 if choice % 2 else 0)
        masks = sorted(wanted)
    partitions, rows = {}, []
    for mask in masks:
        trails = altstruct.decompose_alternating_trails(T, R, SD, transition_mask=mask)
        if mask == selected:
            selected_trails = trails
        if not altstruct.verify_decomposition(T, SD, trails):
            raise RuntimeError("constructed an invalid alternating decomposition")
        signature = frozenset(frozenset(tr.edges) for tr in trails)
        partition_id = partitions.setdefault(signature, len(partitions))
        rows.append({
            "mask": mask, "partition_id": partition_id,
            "choice": 0 if mask == 0 else (1 if mask == total - 1 else None),
            "n_trails": len(trails), "trails": altstruct.trails_as_strings(trails),
            "gains": [g for _, g in _pairs(D, ET, trails)],
        })
    return selected_trails, rows, len(partitions)


def _path_candidates(scope, n, ET, ER, trails, cap):
    """Return (candidate count before filtering, iterator or None if capped)."""
    if scope == "global":
        if n > _GLOBAL_N_LIMIT:
            return None, None
        count = math.factorial(n - 1) // 2
        return count, ((0,) + p for p in itertools.permutations(range(1, n))
                       if p[0] < p[-1]) if count <= cap else None
    if scope == "support":
        union = ET | ER
        deg = altstruct.degrees(union)
        # Both edges at a degree-2 vertex are forced in every supported tour.
        forced = frozenset(e for e in union if any(deg[v] == 2 for v in e))
        optional = sorted(union - forced, key=lambda e: sorted(e))
        take = n - len(forced)
        count = math.comb(len(optional), take)
        return count, (tourio.tour_from_edges(forced.union(es), n=n)
                       for es in itertools.combinations(optional, take)) if count <= cap else None
    count = 1 << len(trails)
    return count, (tourio.tour_from_edges(_flip(ET, (tr for i, tr in enumerate(trails)
                                                    if mask & (1 << i))), n=n)
                   for mask in range(count)) if count <= cap else None


def _path_report(D, T, R, ET, ER, trails, scope, cap, k):
    count, candidates = _path_candidates(scope, len(T), ET, ER, trails, cap)
    result = {
        "cap": cap, "candidates_required": count, "candidates_examined": 0,
        "n_states": None, "height": None, "excess": None, "profile": None,
    }
    if candidates is None:
        return dict(result, status="capped", reason="global_n_limit" if count is None else "candidate_cap")
    # Candidate edge sets and canonical permutations are each generated at most
    # once. None is an infeasible candidate and never becomes a graph vertex.
    tours = sorted(tuple(t) for t in candidates if t is not None)
    weights = [_cost(D, t) for t in tours]
    start, end = tours.index(T), tours.index(R)
    result.update(candidates_examined=count, n_states=len(tours))
    edge_space = ET | ER if scope != "global" else (
        frozenset(e) for e in itertools.combinations(range(len(T)), 2))
    bits = {e: 1 << i for i, e in enumerate(sorted(edge_space, key=lambda e: sorted(e)))}
    codes = [sum(bits[e] for e in tourio.edges(t)) for t in tours]

    best = [None] * len(tours)
    parent = [-1] * len(tours)
    best[start] = weights[start]
    queue = [(weights[start], start)]
    while queue:
        h, i = heapq.heappop(queue)
        if h != best[i]:
            continue
        if i == end:
            walk = [i]
            while parent[i] != -1:
                i = parent[i]
                walk.append(i)
            walk.reverse()
            costs = [weights[i] for i in walk]
            profile = {
                "tours": [tours[i] for i in walk], "costs": costs,
                "deltas": [b - a for a, b in zip(costs, costs[1:])],
                "exchange_sizes": [(codes[a] ^ codes[b]).bit_count() // 2
                                   for a, b in zip(walk, walk[1:])],
            }
            return dict(result, status="exact_path", height=h,
                        excess=h - max(weights[start], weights[end]), profile=profile)
        for j, code in enumerate(codes):
            new = max(h, weights[j])
            if best[j] is not None and new >= best[j]:
                continue
            if 4 <= (codes[i] ^ code).bit_count() <= 2 * k:
                best[j] = new
                parent[j] = i
                heapq.heappush(queue, (new, j))
    return dict(result, status="exact_unreachable")


def diff_report(D, T_solver, T_ref, max_subset: int = _MAX_SUBSET_DEFAULT,
                transition_choices=(0, 1), *, transition_mask: int = 0,
                transition_cap: int = _TRANSITION_CAP, subset_cap: int = _SUBSET_CAP,
                paths: str | None = None, path_cap: int = _PATH_CAP,
                move_k: int = 2) -> dict:
    """Compare completed tours; optionally find exact bounded minmax paths.

    ``paths`` is None, global, support, decomposition, or all. The move rule
    is the same in every scope: distinct Hamiltonian tours with at most
    ``move_k`` removed edges. The decomposition scope uses just the selected
    transition mask's partition, with reversible subset toggles. See README.
    """
    D, T, R = _prepare(D, T_solver, T_ref)
    max_subset = _integer(max_subset, "max_subset", 0)
    transition_cap = _integer(transition_cap, "transition_cap", 1, 256)
    subset_cap = _integer(subset_cap, "subset_cap", 0, _SUBSET_CAP)
    path_cap = _integer(path_cap, "path_cap", 1, _PATH_CAP)
    move_k = _integer(move_k, "move_k", 2)
    if paths not in (None, "all", *_SCOPES):
        raise ValueError(f"unknown path scope {paths!r}")
    ET, ER = tourio.edges(T), tourio.edges(R)
    SD = ET ^ ER
    deg = dict(sorted(altstruct.degrees(SD).items()))
    four = [v for v, d in deg.items() if d == 4]
    total = 1 << len(four)
    transition_mask = _integer(transition_mask, "transition_mask", 0, total - 1)
    trails, rows, observed = _transition_reports(T, R, D, ET, SD, total, transition_mask,
                                                  transition_cap, transition_choices)
    pairs = _pairs(D, ET, trails)
    cost_t, cost_r = _cost(D, T), _cost(D, R)
    gap = cost_t - cost_r
    singles = [tourio.tour_from_edges(_flip(ET, [tr]), n=len(T)) is not None for tr in trails]
    independent = [dict(trail=str(tr), gain=g, is_tour=ok, flipped_cost=cost_t - g,
                        structure="tour" if ok else "disconnected_2_factor")
                   for (tr, g), ok in zip(pairs, singles)]
    joint, joint_search = _joint(len(T), ET, pairs, singles, max_subset, subset_cap)
    scopes = _SCOPES if paths == "all" else (paths,) if paths is not None else ()
    return {
        "k": len(ET - ER), "size_D": len(SD), "degrees": deg,
        "formula_ok": all(deg.get(v, 0) == d for v, d in altstruct.degree_formula(T, R).items()),
        "tour_solver": T, "tour_ref": R, "cost_solver": cost_t, "cost_ref": cost_r, "gap": gap,
        "degree4_vertices": four, "n_transition_systems": total,
        "n_decompositions": observed if len(rows) == total else None,
        "n_decompositions_observed": observed, "transition_cap": transition_cap,
        "transition_status": "exhaustive" if len(rows) == total else "capped",
        "per_transition": rows, "selected_transition_mask": transition_mask,
        "n_trails": len(trails), "trails": altstruct.trails_as_strings(trails),
        "trail_gains": [g for _, g in pairs], "total_trail_gain": sum(g for _, g in pairs),
        "decomposition_ok": True,   # all examined rows explicitly checked above
        "independent": independent,
        "independent_improving": [{"trail": e["trail"], "gain": e["gain"]}
                                  for e in independent if e["is_tour"] and e["gain"] > 0],
        "joint": [{"trails": altstruct.trails_as_strings(group), "gain": gain} for group, gain in joint],
        "joint_search": joint_search,
        "combining": [],            # impossible under additive gains
        "move_k": move_k,
        "paths": {scope: _path_report(D, T, R, ET, ER, trails, scope, path_cap, move_k) for scope in scopes},
    }


def verify_diff_report(rep: dict, D) -> bool:
    """Self-consistency and feasibility check, not a bottleneck certificate."""
    try:
        D, T, R = _prepare(D, rep["tour_solver"], rep["tour_ref"])
        ct, cr = _cost(D, T), _cost(D, R)
        if (ct, cr, ct - cr) != (rep["cost_solver"], rep["cost_ref"], rep["gap"]):
            return False
        ET, ER = tourio.edges(T), tourio.edges(R)
        if (not rep["formula_ok"] or not rep["decomposition_ok"]
                or rep["k"] != len(ET - ER) or rep["size_D"] != len(ET ^ ER)
                or not rep["n_trails"] == len(rep["trails"]) == len(rep["trail_gains"])
                or not sum(rep["trail_gains"]) == rep["total_trail_gain"] == ct - cr):
            return False
        for row in rep["per_transition"]:
            if len(row["trails"]) != len(row["gains"]) or sum(row["gains"]) != ct - cr:
                return False
        for scope, result in rep["paths"].items():
            p = result["profile"]
            if result["status"] != "exact_path":
                if p is not None or result["height"] is not None or result["excess"] is not None:
                    return False
                continue
            walk = [_tour(t, len(T), "path tour") for t in p["tours"]]
            if not walk or walk[0] != T or walk[-1] != R:
                return False
            costs = [_cost(D, t) for t in walk]
            edges = [tourio.edges(t) for t in walk]
            sizes = [len(a - b) for a, b in zip(edges, edges[1:])]
            if (costs != p["costs"] or p["deltas"] != [b - a for a, b in zip(costs, costs[1:])]
                    or p["exchange_sizes"] != sizes or not all(2 <= s <= rep["move_k"] for s in sizes)
                    or result["height"] != max(costs) or result["excess"] != max(costs) - max(ct, cr)):
                return False
            if scope != "global" and not all(e <= edges[0] | edges[-1] for e in edges):
                return False
            if scope == "decomposition":
                pieces = altstruct.decompose_alternating_trails(T, R,
                                                               transition_mask=rep["selected_transition_mask"])
                union = frozenset().union(*(tr.edges for tr in pieces))
                for e in edges:
                    delta = e ^ edges[0]
                    if not delta <= union or any(0 < len(delta.intersection(tr.edges)) < len(tr)
                                                 for tr in pieces):
                        return False
        return True
    except (IndexError, KeyError, TypeError, ValueError):
        return False


def _read_tour(path: Path, n: int) -> list[int]:
    """Read one TSPLIB TOUR_SECTION; do not trust reported costs or size."""
    started = terminated = eof = False
    checked = set()
    vertices = []
    with path.open(encoding="utf-8") as stream:
        for raw in stream:
            line = raw.strip()
            if not line:
                continue
            if eof:
                raise ValueError(f"{path}: data after EOF")
            if not started:
                if line == "TOUR_SECTION":
                    started = True
                elif line == "EOF":
                    break
                else:
                    key, _, value = line.partition(":")
                    key = key.strip().upper()
                    if key in ("DIMENSION", "TYPE"):
                        if key in checked:
                            raise ValueError(f"{path}: duplicate {key}")
                        checked.add(key)
                        if key == "DIMENSION" and (not value.strip().isdecimal() or int(value) != n):
                            raise ValueError(f"{path}: DIMENSION does not match instance ({n})")
                        if key == "TYPE" and value.strip().upper() != "TOUR":
                            raise ValueError(f"{path}: TYPE must be TOUR")
                continue
            if line == "EOF":
                terminated = eof = True
                continue
            for token in line.split():
                if terminated:
                    raise ValueError(f"{path}: data after tour terminator")
                if token == "-1":
                    terminated = True
                    continue
                if not token.isdecimal():
                    raise ValueError(f"{path}: invalid vertex token {token!r}")
                vertices.append(int(token) - 1)
                if len(vertices) > n:
                    raise ValueError(f"{path}: more than {n} vertices")
    if not started or not terminated:
        raise ValueError(f"{path}: expected TOUR_SECTION terminated by -1 or EOF")
    if len(vertices) != n or set(vertices) != set(range(n)):
        raise ValueError(f"{path}: tour must be a permutation of one-based vertices 1..{n}")
    return vertices


def _load_instance(name):
    path = tourio.resolve_instance_path(name)
    # Check before the shared parser allocates or converts weights/labels.
    dim = section = None
    node = 1
    with path.open(encoding="utf-8") as stream:
        for raw in stream:
            line = raw.strip()
            if not line:
                continue
            if line == "EOF":
                break
            if line.endswith("_SECTION") and len(line.split()) == 1:
                if dim is None:
                    raise ValueError(f"{path}: missing DIMENSION before data")
                if line not in ("NODE_COORD_SECTION", "DISPLAY_DATA_SECTION", "EDGE_WEIGHT_SECTION"):
                    raise ValueError(f"{path}: unsupported section {line}")
                section = line
                continue
            if section == "EDGE_WEIGHT_SECTION":
                # Shared harness uses int(float(token)); disallow truncation or
                # loss of low bits ahead of that conversion.
                try:
                    safe = all(abs(int(token)) <= 2**53 for token in line.split())
                except ValueError:
                    safe = False
                if not safe:
                    raise ValueError(f"{path}: expected exact EXPLICIT integer weights in [-2^53, 2^53]")
                continue
            if section == "NODE_COORD_SECTION":
                fields = line.split()
                if (len(fields) != 3 or int(fields[0]) != node
                        or not all(math.isfinite(float(x)) for x in fields[1:])):
                    raise ValueError(f"{path}: expected finite 2D coordinates for node {node} in label order")
                node += 1
                continue
            if section is not None:
                continue  # only display data
            key, _, value = line.partition(":")
            key = key.strip().upper()
            if key == "TYPE" and value.strip().upper() != "TSP":
                raise ValueError(f"{path}: expected symmetric TYPE TSP")
            if key == "DIMENSION":
                if dim is not None:
                    raise ValueError(f"{path}: duplicate DIMENSION")
                dim = _integer(int(value), "instance DIMENSION", 3, _CLI_N_LIMIT)
    if dim is None:
        raise ValueError(f"{path}: missing DIMENSION")
    return tourio.load_instance(path)


def _main(argv: list[str]) -> int:
    import argparse
    import json

    ap = argparse.ArgumentParser(description="Offline TSP tour comparison (research only; never a solver input)")
    ap.add_argument("instance")
    ap.add_argument("--solver-tour", required=True, help="completed TSPLIB TOUR file")
    ap.add_argument("--ref-tour", help="explicit TOUR endpoint (default: look up a repository reference)")
    ap.add_argument("--max-subset", type=int, default=_MAX_SUBSET_DEFAULT,
                    help="maximum cardinality for compound joint flips (default 4)")
    ap.add_argument("--subset-cap", type=int, default=_SUBSET_CAP,
                    help="work cap for compound flip candidates (0..4096)")
    ap.add_argument("--transition-mask", type=int, default=0, help="selected degree-4 bit mask (default 0)")
    ap.add_argument("--transition-cap", type=int, default=_TRANSITION_CAP,
                    help="transition-system enumeration threshold (default 64; 1..256)")
    ap.add_argument("--paths", choices=(*_SCOPES, "all"), help="optional exact minmax search scope")
    ap.add_argument("--path-cap", type=int, default=_PATH_CAP, help="per-scope candidate limit (1..4096)")
    ap.add_argument("--move-k", type=int, default=2, help="maximum edges removed per path arc (default 2)")
    a = ap.parse_args(argv)
    try:
        inst = _load_instance(a.instance)
        Ts = _read_tour(Path(a.solver_tour), inst.n)
        p = Path(a.ref_tour) if a.ref_tour else tourio.find_reference_tour(inst)
        if p is None:
            raise ValueError("no reference tour on disk; pass --ref-tour")
        Tr = _read_tour(p, inst.n)
        with np.errstate(over="raise", invalid="raise"):
            D = tourio.instance_matrix(inst)
        rep = diff_report(D, Ts, Tr, a.max_subset, transition_mask=a.transition_mask,
                          transition_cap=a.transition_cap, subset_cap=a.subset_cap, paths=a.paths,
                          path_cap=a.path_cap, move_k=a.move_k)
        matches = None if inst.optimum is None else rep["cost_ref"] == inst.optimum
        if not a.ref_tour and matches is False:
            raise ValueError("repository reference does not match published optimum; pass --ref-tour explicitly")
    except (OSError, ValueError, OverflowError, FloatingPointError) as exc:
        ap.error(str(exc))
    rep["reference"] = {"source": "explicit" if a.ref_tour else "repository_lookup",
                        "published_optimum": inst.optimum, "matches_published_optimum": matches}
    rep["consistent"] = verify_diff_report(rep, D)
    print(json.dumps(rep, indent=1))
    return 0 if rep["consistent"] else 1


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
