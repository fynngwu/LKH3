"""RK route — data layer for the ranking/feature-evolution loop.

Splits come *only* from `research/solver-discovery/evaluation/suites.json`
(the Round-4 frozen suite).  Partition is by instance, never by edge.

Reference tours:
  * real TSPLIB tours (`data/raw/tsplib/tours/<name>.tour`) where present —
    labelled `tsplib-tour`, offline research instrument only (AGENTS.md §4);
  * otherwise an LKH long run, labelled `lkh-near-optimal` — never called
    "optimum".
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from tsp.harness import parse_tsplib, read_tour, check_tour, write_tour, Instance  # noqa: E402

SUITES = ROOT / "research" / "solver-discovery" / "evaluation" / "suites.json"
INST = ROOT / "data" / "raw" / "tsplib" / "instances"
TOURS = ROOT / "data" / "raw" / "tsplib" / "tours"
GEN = ROOT / "tsp" / "instances" / "generated"
DATA = ROOT / "tsp" / "routes" / "r4_rk" / "data"
LKH = ROOT / "vendor" / "lkh3-official" / "LKH"

KIND = {"gen-uniform": "uniform", "gen-clustered": "clustered",
        "gen-grid": "grid", "gen-mixed": "mixed"}


def suites() -> dict:
    return json.loads(SUITES.read_text())


def split(name: str) -> list[dict]:
    return suites()["splits"][name]


def _write_tsplib(path: Path, name: str, coords: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(f"NAME : {name}\nCOMMENT : generated {name}\nTYPE : TSP\n")
        f.write(f"DIMENSION : {len(coords)}\nEDGE_WEIGHT_TYPE : EUC_2D\n")
        f.write("NODE_COORD_SECTION\n")
        for i, (x, y) in enumerate(coords, 1):
            f.write(f"{i} {int(round(x))} {int(round(y))}\n")
        f.write("EOF\n")


def gen_coords(kind: str, n: int, seed: int, side: float = 100000.0) -> np.ndarray:
    """Mirror of tsp.harness.generate_coords (same rng call sequence)."""
    rng = np.random.default_rng(seed)
    if kind == "uniform":
        xy = rng.uniform(0, side, size=(n, 2))
    elif kind == "clustered":
        k = max(3, n // 50)
        centers = rng.uniform(0.05 * side, 0.95 * side, size=(k, 2))
        sigma = 0.012 * side * max(1.0, (300.0 / k) ** 0.25)
        lab = rng.integers(0, k, size=n)
        xy = centers[lab] + rng.normal(0, sigma, size=(n, 2))
    elif kind == "grid":
        d = int(math.ceil(math.sqrt(n)))
        sp = side / d
        gx, gy = np.meshgrid(np.arange(d), np.arange(d))
        base = np.stack([gx.ravel(), gy.ravel()], 1)[:n] * sp
        xy = base + rng.uniform(-0.18 * sp, 0.18 * sp, size=(n, 2))
    elif kind == "mixed":
        half = n // 2
        a = np.random.default_rng(seed).uniform(0, side, size=(half, 2))
        b = gen_coords("clustered", n - half, seed + 1, side)
        xy = np.vstack([a, b])
    else:
        raise ValueError(kind)
    return np.clip(xy, 0, side)


def load(name: str) -> Instance:
    spec = None
    for sp in ("dev", "val", "test"):
        for x in split(sp):
            if x["name"] == name:
                spec = dict(x, split=sp)
    if spec is None:
        raise KeyError(name)
    if spec["family"] in KIND:
        p = GEN / f"{name}.tsp"
        if not p.exists():
            _write_tsplib(p, name, gen_coords(KIND[spec["family"]], spec["n"], spec["seed"]))
        inst = parse_tsplib(p, optimum=spec.get("opt"))
    else:
        inst = parse_tsplib(INST / f"{name}.tsp", optimum=spec.get("opt"))
    inst.name = name
    return inst


def pair_dists(inst: Instance, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Integer TSPLIB distances between 1-based node arrays a, b (vectorised)."""
    a = np.asarray(a, np.int64) - 1
    b = np.asarray(b, np.int64) - 1
    if inst.matrix is not None:
        return inst.matrix[a, b]
    if inst.dist_type == "GEO":
        xi, yi = inst.coords[a, 0], inst.coords[a, 1]
        xj, yj = inst.coords[b, 0], inst.coords[b, 1]
        deg = np.trunc
        PI = 3.141592
        lat_i = PI * (deg(xi) + 5.0 * (xi - deg(xi)) / 3.0) / 180.0
        lon_i = PI * (deg(yi) + 5.0 * (yi - deg(yi)) / 3.0) / 180.0
        lat_j = PI * (deg(xj) + 5.0 * (xj - deg(xj)) / 3.0) / 180.0
        lon_j = PI * (deg(yj) + 5.0 * (yj - deg(yj)) / 3.0) / 180.0
        q1 = np.cos(lon_i - lon_j)
        q2 = np.cos(lat_i - lat_j)
        q3 = np.cos(lat_i + lat_j)
        arg = np.clip(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3), -1, 1)
        return np.floor(6378.388 * np.arccos(arg) + 1.0).astype(np.int64)
    p = inst.coords
    dx = p[a, 0] - p[b, 0]
    dy = p[a, 1] - p[b, 1]
    d = np.hypot(dx, dy)
    if inst.dist_type == "EUC_2D":
        return np.floor(d + 0.5).astype(np.int64)
    if inst.dist_type == "CEIL_2D":
        return np.ceil(d).astype(np.int64)
    if inst.dist_type == "ATT":
        r = np.sqrt(d * d / 10.0)
        t = np.floor(r + 0.5)
        return (t + (t < r)).astype(np.int64)
    raise ValueError(inst.dist_type)


def reference_tour(name: str, budget: float = 60.0, seed: int = 1) -> tuple[list[int], str]:
    """Return (tour_1based, label).  Real TSPLIB tour if present, else LKH run."""
    tp = TOURS / f"{name}.tour"
    inst = load(name)
    if tp.exists():
        t = read_tour(tp)
        ok, L, _ = check_tour(inst, t)
        assert ok, (name, "bad tsplib tour")
        return t, "tsplib-tour"
    out = DATA / "ref" / name
    out.mkdir(parents=True, exist_ok=True)
    tpath = out / "best.tour"
    if tpath.exists():
        t = read_tour(tpath)
        ok, L, _ = check_tour(inst, t)
        if ok:
            return t, "lkh-near-optimal"
    par = out / "lkh.par"
    par.write_text(
        f"PROBLEM_FILE = {inst.path.name if inst.path.parent != GEN else 'gen'}\n"
    )
    par.unlink()
    spec_path = inst.path
    par.write_text(
        "RUNS = 1\nSEED = %d\nTIME_LIMIT = %.1f\nTRACE_LEVEL = 0\n"
        "OUTPUT_TOUR_FILE = %s\nPROBLEM_FILE = %s\n"
        % (seed, budget, tpath, spec_path)
    )
    r = subprocess.run([str(LKH), str(par)], capture_output=True, text=True)
    if not tpath.exists():
        raise RuntimeError(f"LKH ref failed for {name}: {r.stderr[-2000:]}")
    t = read_tour(tpath)
    ok, L, _ = check_tour(inst, t)
    assert ok
    return t, "lkh-near-optimal"
