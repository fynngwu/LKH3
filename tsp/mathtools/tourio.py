"""tourio — instance loading, tour IO, canonical tours, edge sets, LKH runs.

Conventions used by every module in ``tsp/mathtools``
-----------------------------------------------------
* **Vertices are 0-based** internally (``0 .. n-1``).  TSPLIB files are
  1-based; conversion happens only at the IO boundary.
* **A tour is a ``list[int]``** of all vertices, understood cyclically
  (no repeated start vertex at the end).
* **An edge set is a ``frozenset[frozenset[int]]``** of 2-element frozensets,
  so it is hashable and orientation-free.
* **Distances are ``np.int64``** matrices of shape ``(n, n)`` with zero
  diagonal; the matrices are symmetric for symmetric instances.

Everything here is a thin layer over :mod:`tsp.harness` — TSPLIB parsing,
tour writing and tour checking are *reused*, never re-implemented.

Standalone::

    .venv/bin/python -m tsp.mathtools.tourio eil51
    .venv/bin/python -m tsp.mathtools.tourio --file data/raw/tsplib/instances/eil51.tsp
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

import numpy as np

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:                      # allow standalone execution
    sys.path.insert(0, str(_ROOT))

from tsp import harness  # noqa: E402  (TSPLIB IO is reused, not rewritten)

TSPLIB_DIR = _ROOT / "data" / "raw" / "tsplib"
INSTANCE_DIRS = (TSPLIB_DIR / "instances", TSPLIB_DIR, _ROOT / "tsp" / "instances" / "generated")


# ---------------------------------------------------------------------------
# instance loading
# ---------------------------------------------------------------------------

def resolve_instance_path(name_or_path: str | os.PathLike) -> Path:
    """Map an instance name (``"eil51"``), a stem or a path to a ``.tsp`` file.

    Complexity O(number of candidate paths).  Raises ``FileNotFoundError``.
    """
    p = Path(name_or_path)
    if p.is_file():
        return p
    name = str(name_or_path)
    if name.endswith(".tsp"):
        name = name[:-4]
    for d in INSTANCE_DIRS:
        for cand in (d / f"{name}.tsp", d / Path(name).name):
            if cand.is_file():
                return cand
    raise FileNotFoundError(f"instance {name_or_path!r} not found in {[str(d) for d in INSTANCE_DIRS]}")


def load_instance(name_or_path: str | os.PathLike):
    """Parse a TSPLIB instance by name or path; returns ``tsp.harness.Instance``.

    Complexity O(n^2) only for EXPLICIT instances (matrix already in the file);
    otherwise O(file size).  An optimum is attached if a
    ``data/raw/tsplib/published_optima.json`` entry exists (best effort).
    """
    path = resolve_instance_path(name_or_path)
    inst = harness.parse_tsplib(path)
    opt = published_optimum(inst.name)
    if opt is not None:
        inst.optimum = opt
    return inst


_OPT_CACHE: dict | None = None


def published_optimum(name: str) -> int | None:
    """Look up a published optimum in ``data/raw/tsplib/published_optima.json``."""
    global _OPT_CACHE
    if _OPT_CACHE is None:
        _OPT_CACHE = {}
        p = TSPLIB_DIR / "published_optima.json"
        if p.is_file():
            import json
            data = json.loads(p.read_text())
            vals = data.get("values", data) if isinstance(data, dict) else {}
            for k, v in vals.items():
                if isinstance(v, dict):
                    v = v.get("_plain", v.get("plain", v.get("optimum", v.get("opt"))))
                try:
                    _OPT_CACHE[str(k)] = int(v)
                except (TypeError, ValueError):
                    pass
    return _OPT_CACHE.get(name)


def distance_matrix(name_or_path: str | os.PathLike) -> np.ndarray:
    """Return the instance's ``int64`` distance matrix, shape ``(n, n)``.

    Complexity O(n^2); memory 8·n² bytes.  Uses ``Instance.matrix`` for
    EXPLICIT instances and an O(n²) numpy vectorisation of ``Instance.distances``
    otherwise (bit-identical to ``Instance.tour_length`` by construction:
    vectorised distances are rounded once, then integer-summed, exactly as
    ``tour_length`` does).
    """
    return instance_matrix(load_instance(name_or_path))


def instance_matrix(inst) -> np.ndarray:
    """``int64`` distance matrix of an already parsed ``harness.Instance``."""
    n = inst.n
    if inst.matrix is not None:
        m = np.asarray(inst.matrix, dtype=np.int64)
        if m.shape == (n, n):
            return m.copy()
    if inst.dist_type == "GEO":
        return _geo_matrix(inst)
    c = np.asarray(inst.coords, dtype=np.float64)
    dx = c[:, 0][:, None] - c[:, 0][None, :]
    dy = c[:, 1][:, None] - c[:, 1][None, :]
    d = np.sqrt(dx * dx + dy * dy)                      # same arithmetic as harness
    if inst.dist_type == "EUC_2D":
        m = np.floor(d + 0.5)
    elif inst.dist_type == "CEIL_2D":
        m = np.ceil(d)
    elif inst.dist_type == "ATT":
        r = np.sqrt(d * d / 10.0)
        t = np.floor(r + 0.5)
        m = t + (t < r)
    else:
        raise ValueError(f"unsupported EDGE_WEIGHT_TYPE {inst.dist_type}")
    m = m.astype(np.int64)
    np.fill_diagonal(m, 0)
    return m


def _geo_matrix(inst) -> np.ndarray:
    """GEO (TSPLIB PI/geographic) distances, computed with the harness formula."""
    n = inst.n
    lat = harness._geo_radians(inst.coords[:, 0])
    lon = harness._geo_radians(inst.coords[:, 1])
    q1 = np.cos(lon[:, None] - lon[None, :])
    q2 = np.cos(lat[:, None] - lat[None, :])
    q3 = np.cos(lat[:, None] + lat[None, :])
    arg = np.clip(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3), -1.0, 1.0)
    m = (harness._GEO_RRR * np.arccos(arg) + 1.0).astype(np.int64)
    np.fill_diagonal(m, 0)
    return m


# ---------------------------------------------------------------------------
# tour basics
# ---------------------------------------------------------------------------

def tour_cost(D: np.ndarray, tour) -> int:
    """Cyclic length of a 0-based tour.  O(n)."""
    t = np.asarray(tour, dtype=np.int64)
    return int(D[t, np.roll(t, -1)].sum())


def edges(tour) -> frozenset:
    """Edge set ``{{tour[i], tour[i+1]}}`` (orientation-free).  O(n)."""
    t = list(tour)
    n = len(t)
    return frozenset(frozenset((t[i], t[(i + 1) % n])) for i in range(n))


def is_tour(tour, n: int | None = None) -> bool:
    """True iff ``tour`` is a permutation of ``0..n-1`` (``n`` inferred if None).  O(n)."""
    t = list(tour)
    n = len(t) if n is None else n
    return len(t) == n and sorted(t) == list(range(n))


def tour_from_edges(E, n: int | None = None) -> list[int] | None:
    """Convert an edge set into a 0-based tour, or ``None`` if it is not a single cycle.

    Deterministic: the walk starts at 0 and takes, at every step, the neighbour
    other than the one just used; among two candidates the smaller vertex is
    visited *second* (so the result equals :func:`canonical_tour`).  O(n).
    """
    try:
        adj: dict[int, list[int]] = {}
        for e in E:
            a, b = tuple(e)
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
    except (TypeError, ValueError):
        return None
    n = len(adj) if n is None else n
    if any(len(v) != 2 for v in adj.values()):
        return None
    if n and 0 not in adj:
        return None
    if n == 0:
        return []
    tour = [0]
    prev, cur = None, 0
    for _ in range(n - 1):
        a, b = sorted(adj[cur])
        nxt = b if prev == a else a      # prefer the smaller neighbour first
        if nxt == prev:
            return None
        tour.append(nxt)
        prev, cur = cur, nxt
    if 0 not in adj[cur] or len(set(tour)) != n:
        return None
    return tour


def reverse_tour(tour) -> list[int]:
    """Reversed traversal: ``[t0, t_{n-1}, ..., t1]``.  O(n)."""
    t = list(tour)
    return [t[0]] + t[:0:-1]


def canonical_tour(tour) -> list[int]:
    """Canonical representative of a tour's dihedral class.

    Rotate so that vertex 0 comes first, then choose between the two
    orientations the one whose second vertex is smaller.  The result is
    invariant under rotation and reversal and equals ``tour_from_edges(edges(t))``.
    Ties (``n <= 2``) cannot occur for ``n >= 3``.  O(n).
    """
    t = list(tour)
    n = len(t)
    if n <= 2:
        return [0] + [x for x in t if x != 0]
    i = t.index(0)
    r = t[i:] + t[:i]
    if r[1] > r[-1]:
        r = [r[0]] + r[:0:-1]
    return r


def same_tour(t, s) -> bool:
    """Same cyclic traversal (same edge set).  O(n)."""
    return edges(t) == edges(s)


def edges_difference(t, s) -> tuple[int, frozenset]:
    """``(|T \\ T'|, T △ T')``.  O(n)."""
    et, es = edges(t), edges(s)
    return len(et - es), et ^ es


# ---------------------------------------------------------------------------
# TSPLIB IO (delegates to harness)
# ---------------------------------------------------------------------------

def read_tour_file(path: str | os.PathLike) -> list[int]:
    """Read a TSPLIB tour file (``TOUR_SECTION``) and return a **0-based** list."""
    return [v - 1 for v in harness.read_tour(path)]


def write_tour_file(path: str | os.PathLike, inst, tour, cost: int | None = None,
                    D: np.ndarray | None = None) -> int:
    """Write a 0-based tour as a TSPLIB ``.tour`` file (ranks 1-based).

    ``cost`` defaults to ``tour_cost(D, tour)`` when ``D`` is given, else is
    computed from ``inst``.  Uses ``harness.write_tour``; verifies the written
    file round-trips.  Returns the cost written.  O(n).
    """
    if cost is None:
        cost = tour_cost(D, tour) if D is not None else inst.tour_length([v + 1 for v in tour])
    harness.write_tour(path, inst, [v + 1 for v in tour], cost)
    return cost


def check_tour_0based(inst, tour) -> tuple[bool, int | None, str]:
    """``harness.check_tour`` on a 0-based tour.  Returns (ok, length, note)."""
    return harness.check_tour(inst, [v + 1 for v in tour])


def find_reference_tour(inst_or_name, tour_dirs=None) -> Path | None:
    """Locate a verified tour for an instance in ``data/raw/tsplib/tours/``.

    Matches ``NAME : <inst>.<cost>.tour`` first, then ``<inst>.tour``.
    """
    inst = load_instance(inst_or_name) if isinstance(inst_or_name, (str, os.PathLike)) else inst_or_name
    dirs = [Path(d) for d in (tour_dirs or [TSPLIB_DIR / "tours"])]
    hits: list[tuple[int, Path]] = []
    for d in dirs:
        for p in sorted(d.glob(f"{inst.name}.*.tour")) + sorted(d.glob(f"{inst.name}.tour")):
            try:
                t = read_tour_file(p)
            except Exception:
                continue
            ok, length, _ = check_tour_0based(inst, t)
            if ok:
                hits.append((length, p))
    if not hits:
        return None
    hits.sort()
    return hits[0][1]


# ---------------------------------------------------------------------------
# LKH helper
# ---------------------------------------------------------------------------

def run_lkh(inst_path, budget: float = 5.0, seed: int = 1, **kw):
    """Short LKH run on ``inst_path`` (delegates to ``harness.run_lkh``).

    ``budget`` is a wall-clock seconds limit (TIME_LIMIT).  Writes into
    ``tsp/runs/`` via the harness — that is the harness's own run directory
    convention, not data written by this module.  Returns
    ``(tour0, cost)`` with a 0-based tour, or ``(None, None)`` on failure.
    """
    if isinstance(inst_path, (str, os.PathLike)) and not Path(inst_path).is_file():
        inst_path = resolve_instance_path(inst_path)
    res = harness.run_lkh(Path(inst_path), budget=budget, seed=seed, **kw)
    if res.final_cost is None:
        return None, None
    tour = read_tour_file(Path(res.run_dir) / "tour.tsp")
    return tour, int(res.final_cost)


def tsp_file_for_matrix(D: np.ndarray, name: str = "gen", tmpdir: str | os.PathLike | None = None) -> Path:
    """Write an int64 matrix as an EXPLICIT FULL_MATRIX TSPLIB file (for LKH).

    Only works for non-negative symmetric integer matrices.  Returns the path.
    """
    D = np.asarray(D, dtype=np.int64)
    n = D.shape[0]
    tmpdir = Path(tmpdir or tempfile.gettempdir())
    tmpdir.mkdir(parents=True, exist_ok=True)
    p = tmpdir / f"{name}.tsp"
    with open(p, "w") as f:
        f.write(f"NAME : {name}\nTYPE : TSP\nDIMENSION : {n}\n")
        f.write("EDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_FORMAT : FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")
        for i in range(n):
            f.write(" ".join(str(int(x)) for x in D[i]) + "\n")
        f.write("EOF\n")
    return p


# ---------------------------------------------------------------------------
# CLI: independent verification of a reference tour
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="load an instance, print size/optimum, verify its reference tour")
    ap.add_argument("instance", nargs="?", default="eil51")
    ap.add_argument("--file", default=None)
    a = ap.parse_args(argv)
    inst = load_instance(a.file or a.instance)
    D = instance_matrix(inst)
    print(f"{inst.name}: n={inst.n} type={inst.dist_type} optimum={inst.optimum} int64={D.dtype}")
    tp = find_reference_tour(inst)
    if tp is None:
        print("no reference tour")
        return 0
    t = read_tour_file(tp)
    ok, length, note = check_tour_0based(inst, t)
    print(f"{tp.name}: ok={ok} length={length} note={note} matrix_cost={tour_cost(D, t)} "
          f"canon={canonical_tour(t)[:6]}...")
    return 0 if ok and length == tour_cost(D, t) else 1


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
