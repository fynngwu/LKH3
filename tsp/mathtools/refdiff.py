"""refdiff — structural difference between a reference optimal tour and a solver tour.

EXT1-09 instrument.  **Research use only:** no evaluated algorithm may read
reference tours or optimal values (`research/algorithm_eval_protocol.md`).
This module is for *analysis after the fact*; it must never be imported by a
solver or a selection rule.

What it computes
----------------
Given ``T*`` (reference optimal tour) and ``T`` (suboptimal solver tour):

* ``k = |T \\ T*|`` — how many edges the solver got wrong (the 2-opt distance).
* the symmetric difference ``D = T △ T*``, its degrees ``4 − 2m(v) ∈ {0,2,4}``,
  and its decomposition into alternating closed trails (transition-system form,
  via :mod:`altstruct`; both transition choices available).
* for each trail, its **gain** ``g(C) = c(C ∩ T) − c(C ∩ T*)`` — the cost
  improvement obtained by flipping exactly that trail.  ``Σ g(C) = c(T) − c(T*)``.
* **independent replacements**: trails that, flipped *alone*, still give a
  tour (``T △ C`` is a tour) and are improving (``g > 0``).
* **joint replacements**: minimal sets of trails whose union must be flipped
  together to stay Hamiltonian — i.e. ``T △ (C_1 ∪ … ∪ C_j)`` is a tour though no
  single ``C_i`` is.
* **moves that raise the cost individually but combine to a gain**: subsets
  whose member gains are individually ``≤ 0`` but whose sum is ``> 0``.

Determinism: everything is enumerated in trail order from the (deterministic)
transition-system decomposition; ties are not broken randomly.

Complexity: ``O(n)`` for the difference; trails ``O(n)``; enumeration of trail
subsets is ``O(2^t)`` with ``t`` = number of trails (``t ≤ n/2``), so cap with
``max_subset``; in practice ``t`` is small (0 for a single 2-opt error).

Public API
----------
diff_report(D, T_solver, T_ref, max_subset=4)  -> dict (one call, everything)
independent_replacements(...)                  -> list of (trails, gain, ok)
joint_replacements(...)                        -> list of (trails, gain)
gain_combinations(...)                         -> list of (trails, gains, total)
verify_diff_report(report, D)                  -> bool (self-consistency)
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                       # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp.mathtools import altstruct, tourio  # noqa: E402

__all__ = [
    "diff_report", "independent_replacements", "joint_replacements",
    "gain_combinations", "verify_diff_report", "trail_gains",
]

_MAX_SUBSET_DEFAULT = 4


def trail_gains(D, T, Tref, transition_choice: int = 0):
    """``([(trail, gain), ...], total_gain)`` where ``total_gain == c(T) − c(T*)``."""
    Dm = np.asarray(D)
    trails = altstruct.decompose_alternating_trails(T, Tref, transition_choice=transition_choice)
    ET = tourio.edges(T)
    out = []
    for tr in trails:
        g = 0
        for e in tr.edges:
            a, b = tuple(e)
            g += int(Dm[a, b]) if e in ET else -int(Dm[a, b])
        out.append((tr, g))
    total = int(tourio.tour_cost(Dm, T)) - int(tourio.tour_cost(Dm, Tref))
    return out, total


def _flip(T, trails):
    """``T △ (union of trails)`` as a tour or ``None``."""
    E = tourio.edges(T)
    for tr in trails:
        for e in tr.edges:
            E = E ^ {e}
    return tourio.tour_from_edges(E)


def independent_replacements(D, T, Tref, transition_choice: int = 0):
    """Trails that can be flipped alone and keep a tour; ``[(trails, gain, is_tour)]``."""
    pairs, _ = trail_gains(D, T, Tref, transition_choice)
    out = []
    for tr, g in pairs:
        out.append(([tr], g, _flip(T, [tr]) is not None))
    return out


def joint_replacements(D, T, Tref, transition_choice: int = 0, max_subset: int = _MAX_SUBSET_DEFAULT):
    """Minimal subsets of trails that must be flipped together to stay a tour.

    Returns ``[([trails], gain)]`` for every subset of size ``2..max_subset``
    whose flip is a tour while no proper non-empty subset of it flips to a tour.
    """
    pairs, _ = trail_gains(D, T, Tref, transition_choice)
    trails = [tr for tr, _ in pairs]
    gains = [g for _, g in pairs]
    tour_ok = [(_flip(T, [tr]) is not None) for tr in trails]
    out = []
    t = len(trails)
    for r in range(2, min(max_subset, t) + 1):
        for idx in itertools.combinations(range(t), r):
            if any(tour_ok[i] for i in idx):
                continue                                  # a proper subset works
            sub = [trails[i] for i in idx]
            if _flip(T, sub) is None:
                continue
            out.append((sub, sum(gains[i] for i in idx)))
    return out


def gain_combinations(D, T, Tref, transition_choice: int = 0,
                      max_subset: int = _MAX_SUBSET_DEFAULT):
    """Subsets whose member gains are each ``≤ 0`` but whose total is ``> 0``.

    These are the "single moves cost more but combine to a lower cost" cases of
    EXT1-09.  Returns ``[(trails, gains, total, flip_is_tour)]`` sorted by
    ``-total``.
    """
    pairs, _ = trail_gains(D, T, Tref, transition_choice)
    trails = [tr for tr, _ in pairs]
    gains = [g for _, g in pairs]
    out = []
    t = len(trails)
    for r in range(2, min(max_subset, t) + 1):
        for idx in itertools.combinations(range(t), r):
            gs = [gains[i] for i in idx]
            if any(g > 0 for g in gs):
                continue
            tot = sum(gs)
            if tot <= 0:
                continue
            sub = [trails[i] for i in idx]
            out.append((sub, gs, tot, _flip(T, sub) is not None))
    out.sort(key=lambda x: -x[2])
    return out


def diff_report(D, T_solver, T_ref, max_subset: int = _MAX_SUBSET_DEFAULT,
                transition_choices=(0, 1)) -> dict:
    """Everything EXT1-09 asks for, for one ``(solver tour, reference tour)`` pair.

    Keys: ``k``, ``cost_solver``, ``cost_ref``, ``gap``, ``size_D``, ``degrees``,
    ``formula_ok``, ``n_trails``, ``n_decompositions``, ``trails`` (strings),
    ``trail_gains``, ``total_trail_gain``, ``per_transition`` (for each choice:
    trail strings + gains), ``independent``, ``joint``, ``combining``,
    ``decomposition_ok``.
    """
    Dm = np.asarray(D)
    n = Dm.shape[0]
    if not (tourio.is_tour(T_solver, n) and tourio.is_tour(T_ref, n)):
        raise ValueError("both tours must be tours on D's vertex set")
    ET, ER = tourio.edges(T_solver), tourio.edges(T_ref)
    SD = ET ^ ER
    deg = altstruct.degrees(SD)
    rep = {
        "k": len(ET - ER),
        "cost_solver": int(tourio.tour_cost(Dm, T_solver)),
        "cost_ref": int(tourio.tour_cost(Dm, T_ref)),
        "gap": int(tourio.tour_cost(Dm, T_solver)) - int(tourio.tour_cost(Dm, T_ref)),
        "size_D": len(SD),
        "degrees": dict(sorted(deg.items())),
        "formula_ok": all(d in (0, 2, 4) for d in deg.values()),
        "n_decompositions": altstruct.count_decompositions(SD),
        "per_transition": [],
    }
    pairs, total = trail_gains(Dm, T_solver, T_ref, transition_choice=0)
    trails = [tr for tr, _ in pairs]
    rep["n_trails"] = len(trails)
    rep["trails"] = altstruct.trails_as_strings(trails)
    rep["trail_gains"] = [g for _, g in pairs]
    rep["total_trail_gain"] = total
    rep["decomposition_ok"] = altstruct.verify_decomposition(T_solver, SD, trails)
    for ch in transition_choices:
        p, _ = trail_gains(Dm, T_solver, T_ref, transition_choice=ch)
        rep["per_transition"].append({
            "choice": ch,
            "trails": altstruct.trails_as_strings([tr for tr, _ in p]),
            "gains": [g for _, g in p],
            "n_trails": len(p),
        })
    ind = independent_replacements(Dm, T_solver, T_ref)
    rep["independent"] = [{"trail": str(tr[0]), "gain": g, "is_tour": ok} for tr, g, ok in ind]
    rep["independent_improving"] = [{"trail": str(tr[0]), "gain": g}
                                    for tr, g, ok in ind if ok and g > 0]
    rep["joint"] = [{"trails": [str(x) for x in sub], "gain": g}
                    for sub, g in joint_replacements(Dm, T_solver, T_ref, max_subset=max_subset)]
    rep["combining"] = [{"trails": [str(x) for x in sub], "gains": gs, "total": tot,
                         "is_tour": ok}
                        for sub, gs, tot, ok in gain_combinations(Dm, T_solver, T_ref,
                                                                  max_subset=max_subset)]
    return rep


def verify_diff_report(rep: dict, D) -> bool:
    """Self-consistency: sum of trail gains == gap, and k == |T\\T*| == |D|/2."""
    Dm = np.asarray(D)
    if sum(rep["trail_gains"]) != rep["gap"]:
        return False
    if rep["size_D"] != 2 * rep["k"]:
        return False
    if rep["n_trails"] != len(rep["trails"]):
        return False
    for ch in rep["per_transition"]:
        if len(ch["trails"]) != len(ch["gains"]):
            return False
        if sum(ch["gains"]) != rep["gap"]:
            return False
    return True


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _read_tour(path: Path, n: int) -> list[int]:
    """Read one TSPLIB TOUR_SECTION; do not trust reported costs or size."""
    started = terminated = eof = False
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
                else:
                    key, _, value = line.partition(":")
                    if key.strip().upper() == "DIMENSION" and int(value) != n:
                        raise ValueError(f"{path}: DIMENSION does not match instance ({n})")
                    if key.strip().upper() == "TYPE" and value.strip().upper() != "TOUR":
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
                try:
                    vertices.append(int(token) - 1)
                except ValueError as exc:
                    raise ValueError(f"{path}: invalid vertex token {token!r}") from exc
                if len(vertices) > n:
                    raise ValueError(f"{path}: more than {n} vertices")
    if not started or not terminated:
        raise ValueError(f"{path}: expected TOUR_SECTION terminated by -1 or EOF")
    if len(vertices) != n or set(vertices) != set(range(n)):
        raise ValueError(f"{path}: tour must be a permutation of one-based vertices 1..{n}")
    return vertices


def _main(argv: list[str]) -> int:
    import argparse
    import json
    ap = argparse.ArgumentParser(description="reference-optimum vs solver-tour difference (research only)")
    ap.add_argument("instance")
    ap.add_argument("--solver-tour", required=True, help="TSPLIB .tour file of the solver")
    ap.add_argument("--ref-tour", default=None, help="reference tour (default: the verified one on disk)")
    ap.add_argument("--max-subset", type=int, default=4)
    a = ap.parse_args(argv)
    try:
        inst = tourio.load_instance(a.instance)
        Ts = _read_tour(Path(a.solver_tour), inst.n)
        p = Path(a.ref_tour) if a.ref_tour else tourio.find_reference_tour(inst)
        if p is None:
            raise ValueError("no reference tour on disk; pass --ref-tour")
        Tr = _read_tour(p, inst.n)
        D = tourio.instance_matrix(inst)
        rep = diff_report(D, Ts, Tr, max_subset=a.max_subset)
    except (OSError, ValueError, OverflowError) as exc:
        ap.error(str(exc))
    rep["consistent"] = verify_diff_report(rep, D)
    print(json.dumps(rep, indent=1))
    return 0 if rep["consistent"] else 1


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
