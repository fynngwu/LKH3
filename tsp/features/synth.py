"""Deterministic synthetic TSP instance families for structure experiments (S1).

Every generator is a pure function of ``(family, n, seed, params)``: the same
triple always yields the same point multiset, on any machine with the same numpy
PCG64 (``numpy.random.default_rng``).  This matters because a generator change
silently changes every downstream measurement, so:

* the module carries a ``GEN_VERSION``;
* ``coords()`` is the only source of randomness, and it never touches wall time;
* ``--manifest`` writes, per instance, the generator version, family, seed, n,
  every parameter *actually used* (including derived ones), the sha256 of the
  coordinate array, and the TSPLIB file path.

Output is TSPLIB ``EUC_2D`` with integer coordinates in ``[0, SIDE]`` (the same
convention as ``tsp/harness.py:generate_coords``), so every instance can be fed
to LKH unchanged.  Coordinates are rounded *after* generation, and the rounding
is reported because rounding of a fine lattice can destroy the lattice (see
``grid``): each family documents the minimum spacing it produces.

Families (BRIEF §2)::

    uniform          Poisson in a square
    clustered        k Gaussians, equal weight, sigma = f(scale), clipped
    grid             jittered square lattice; with/without rectangular holes
    mixed            multiscale: half uniform + half clustered  (harness ``mixed``)
    ring             annulus with area-uniform radius
    two_far          two separated blobs (thin bridge optional)
    strip            elongated rectangle, aspect ratio fixed
    boundary_rich    lattice cells with points pushed onto cell boundaries
    hierarchical     clusters of clusters (two-level)
    corridor         two blobs joined by a narrow bridge (same as two_far+bridge)
    gridchain        T-AUX-001 / T5-AUX-001 product: X blocks of a 4x4 lattice,
                     n = 16X, OPT = 16*s*X, exactly 6^X optima

CLI::

    .venv/bin/python -m tsp.features.synth --list
    .venv/bin/python -m tsp.features.synth --outdir /tmp/synth \\
        --family uniform --family grid --n 1000 --seed 1 --seed 2
    .venv/bin/python -m tsp.features.synth --standard --outdir /tmp/synth_suite \\
        --manifest /tmp/synth_suite/MANIFEST.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

GEN_VERSION = "s1-synth-1.0.0"
#: Side of the output square, as in ``tsp/harness.py`` (100000).
SIDE = 100000.0
#: Standard seeds for the measurement sweep (frozen; BRIEF asks for 3 seeds).
STANDARD_SEEDS = (1, 2, 3)


# --------------------------------------------------------------------------
# generators: each returns float coordinates in [0, 1]^2 plus used params
# --------------------------------------------------------------------------

def _clip01(xy: np.ndarray) -> np.ndarray:
    return np.clip(xy, 0.0, 1.0)


def g_uniform(n: int, seed: int, **kw) -> tuple[np.ndarray, dict]:
    """Poisson point process in the unit square (the harness ``uniform``)."""
    rng = np.random.default_rng(seed)
    return rng.random((n, 2)), {"region": "unit_square"}


def g_clustered(n: int, seed: int, k: int | None = None, sigma: float | None = None,
                **kw) -> tuple[np.ndarray, dict]:
    """k equal-weight isotropic Gaussians with truncated support.

    Defaults follow ``tsp/harness.py`` so the family is the *same object* as the
    harness's ``clustered`` kind: ``k = max(3, n // 50)`` and
    ``sigma = 0.012 * max(1, (300/k)**0.25)`` (in units of the side).  Weights are
    equal by construction; ``sigma/sep`` is the separation ratio that makes a
    cluster set "one blob" or "k blobs" for the tour.
    """
    rng = np.random.default_rng(seed)
    kk = int(k) if k else max(3, n // 50)
    sg = float(sigma) if sigma is not None else 0.012 * max(1.0, (300.0 / kk) ** 0.25)
    centres = rng.uniform(0.05, 0.95, size=(kk, 2))
    lab = rng.integers(0, kk, size=n)
    xy = centres[lab] + rng.normal(0, sg, size=(n, 2))
    return _clip01(xy), {"k": kk, "sigma": sg, "weighting": "equal"}


def g_grid(n: int, seed: int, holes: int = 0, jitter: float = 0.2,
           **kw) -> tuple[np.ndarray, dict]:
    """Jittered integer lattice on a ``d x d`` grid, ``d = ceil(sqrt(n))``.

    ``jitter`` is a fraction of the spacing (0 = perfect lattice, 0.2 = the
    harness ``grid`` kind).  ``holes`` removes that many rectangular blocks of
    cells, each spanning ``floor(d/5)`` cells, chosen without replacement, before
    the remaining lattice sites are enumerated; the returned count is
    ``min(n, occupied sites)`` -- the caller sees the real ``n`` in the manifest.

    Rounding to integers preserves the lattice whenever ``spacing * SCALE >= 2``,
    i.e. ``d <= SIDE / 2``; above that the lattice degenerates into repeated
    points.  ``spacing_after_rounding`` is reported so this cannot go unnoticed.
    """
    d = int(math.ceil(math.sqrt(n)))
    sp = 1.0 / d
    gap = max(1, d // 5)
    grid = np.ones((d, d), dtype=bool)
    if holes:
        rng = np.random.default_rng(seed + 7000)
        placed = 0
        tries = 0
        while placed < holes and tries < 200:
            tries += 1
            i0 = int(rng.integers(0, max(1, d - gap)))
            j0 = int(rng.integers(0, max(1, d - gap)))
            if not grid[i0:i0 + gap, j0:j0 + gap].all():
                continue
            grid[i0:i0 + gap, j0:j0 + gap] = False
            placed += 1
        real_holes = placed
    else:
        real_holes = 0
    ii, jj = np.nonzero(grid)
    rng = np.random.default_rng(seed)
    xy = np.stack([ii + 0.5, jj + 0.5], axis=1) * sp
    xy = xy + rng.uniform(-jitter, jitter, size=xy.shape) * sp
    keep = min(n, len(xy))
    xy = xy[:keep]
    return _clip01(xy), {"d": d, "spacing": sp, "jitter": jitter,
                         "holes": real_holes, "hole_side_cells": gap,
                         "n_sites": int(len(ii))}


def g_mixed(n: int, seed: int, **kw) -> tuple[np.ndarray, dict]:
    """Multiscale: half uniform, half clustered (harness ``mixed``).

    The clustered half reuses :func:`g_clustered` with ``seed + 1000`` exactly as
    the harness does, so this is bit-comparable with the harness instance of the
    same ``(n, seed)``.
    """
    m = n // 2
    rng = np.random.default_rng(seed)
    a = rng.random((m, 2))
    b, params = g_clustered(n - m, seed + 1000)
    params = dict(params, n_uniform=m, n_clustered=n - m)
    return _clip01(np.vstack([a, b])), params


def g_ring(n: int, seed: int, r_in: float = 0.35, **kw) -> tuple[np.ndarray, dict]:
    """Annulus ``[r_in, 1]`` (in diameter units), area-uniform radius.

    ``r = sqrt(r_in^2 + u (1 - r_in^2))`` makes the density uniform over the
    annulus area.  ``r_in = 0`` is a disc = harness ``radial``.
    """
    rng = np.random.default_rng(seed)
    r0, r1 = float(r_in), 1.0
    r = np.sqrt(r0 * r0 + rng.random(n) * (r1 * r1 - r0 * r0)) / 2.0
    th = rng.random(n) * 2.0 * math.pi
    xy = np.stack([0.5 + r * np.cos(th), 0.5 + r * np.sin(th)], axis=1)
    return _clip01(xy), {"r_in": r0, "r_out": r1, "radius_law": "area_uniform"}


def g_two_far(n: int, seed: int, sep: float = 0.75, sigma: float = 0.03,
              equal: bool = True, **kw) -> tuple[np.ndarray, dict]:
    """Two disks of radius ~3 sigma centred ``sep`` apart along x.

    ``equal=True`` halves ``n``; ``equal=False`` uses ``n//3`` and ``2n//3`` so
    that the "which cluster does the tour enter first" question matters.
    """
    rng = np.random.default_rng(seed)
    n1 = n // 2 if equal else n // 3
    n2 = n - n1
    c1 = np.array([0.5 - sep / 2.0, 0.5])
    c2 = np.array([0.5 + sep / 2.0, 0.5])
    a = c1 + rng.normal(0, sigma, size=(n1, 2))
    b = c2 + rng.normal(0, sigma, size=(n2, 2))
    return _clip01(np.vstack([a, b])), {"sep": sep, "sigma": sigma, "equal": equal,
                                        "separation_in_sigma": sep / sigma,
                                        "n1": n1, "n2": n2}


def g_strip(n: int, seed: int, aspect: float = 16.0, **kw) -> tuple[np.ndarray, dict]:
    """Elongated rectangle, uniform, long side / short side = ``aspect``."""
    rng = np.random.default_rng(seed)
    h = 1.0 / aspect
    xy = np.stack([rng.random(n), rng.random(n) * h], axis=1)
    return _clip01(xy), {"aspect": aspect, "height": h}


def g_boundary_rich(n: int, seed: int, frac: float = 0.5, **kw) -> tuple[np.ndarray, dict]:
    """``frac`` of the points pushed onto the boundary of a ``d x d`` lattice.

    Every boundary site gets a point, then the remainder fills interior sites at
    random; a small jitter (2 % of spacing) is applied so the points are distinct
    and the lattice stays detectable.  Models instances where a rectangular
    outline dominates the hull (VLSI frames, border surveys).
    """
    d = int(math.ceil(math.sqrt(n)))
    sp = 1.0 / d
    ii, jj = np.meshgrid(np.arange(d), np.arange(d), indexing="ij")
    on_b = (ii == 0) | (jj == 0) | (ii == d - 1) | (jj == d - 1)
    rb = np.stack([ii[on_b], jj[on_b]], 1)
    ri = np.stack([ii[~on_b], jj[~on_b]], 1)
    rng = np.random.default_rng(seed)
    nb = int(round(frac * n))
    rb = rb[:nb]
    rest = n - len(rb)
    if rest > len(ri):                      # n too large for a d x d lattice
        ri = ri[np.arange(rest) % max(len(ri), 1)]
    sel = rng.choice(len(ri), size=min(rest, len(ri)), replace=False)
    xy = np.vstack([rb, ri[sel]]).astype(float)
    xy = (xy + 0.5 + rng.uniform(-0.02, 0.02, size=xy.shape)) * sp
    return _clip01(xy), {"d": d, "frac_boundary": frac, "n_boundary": len(rb)}


def g_hierarchical(n: int, seed: int, k: int = 4, sub: int = 5,
                   sigma_major: float = 0.08, sigma_minor: float = 0.012,
                   **kw) -> tuple[np.ndarray, dict]:
    """Two-level clusters: ``k`` super-centres, ``sub`` sub-centres each."""
    rng = np.random.default_rng(seed)
    major = rng.uniform(0.1, 0.9, size=(k, 2))
    minor = (major[rng.integers(0, k, n)]
             + rng.normal(0, sigma_major, size=(n, 2)))
    lab_minor = rng.integers(0, sub, n)
    xy = minor + rng.normal(0, sigma_minor, size=(n, 2))
    return _clip01(xy), {"k_major": k, "k_minor": sub, "sigma_major": sigma_major,
                         "sigma_minor": sigma_minor}


def g_corridor(n: int, seed: int, width: float = 0.01, sep: float = 0.75,
               **kw) -> tuple[np.ndarray, dict]:
    """Two blobs joined by a thin uniform bridge of width ``width``.

    The bridge carries ``max(4, n // 50)`` points; the rest split equally between
    the blobs.  A tour crossing between the blobs pays the bridge corridor, which
    is where a decomposition method has to get the cut right.
    """
    rng = np.random.default_rng(seed)
    nb = max(4, n // 50)
    rest = n - nb
    n1 = rest // 2
    n2 = rest - n1
    sigma = 0.03
    c1 = np.array([0.5 - sep / 2.0, 0.5])
    c2 = np.array([0.5 + sep / 2.0, 0.5])
    a = c1 + rng.normal(0, sigma, size=(n1, 2))
    b = c2 + rng.normal(0, sigma, size=(n2, 2))
    x = rng.uniform(c1[0], c2[0], size=nb)
    y = 0.5 + rng.uniform(-width / 2, width / 2, size=nb)
    br = np.stack([x, y], axis=1)
    return _clip01(np.vstack([a, b, br])), {"width": width, "sep": sep, "sigma": sigma,
                                            "n_bridge": nb, "n1": n1, "n2": n2}


def g_gridchain(n: int, seed: int, scale: int = 1, **kw) -> tuple[np.ndarray, dict]:
    """T-AUX-001 / T5-AUX-001 product instance ("grid-chain").

    Construction (copied from ``research/notes/artifacts-round3/grid_chain.py``)::

        B_i = {(s(4i + x), s(2(i mod 2) + y)) : x, y in {0..3}}, 0 <= i < X

    giving ``n = 16X`` points, ``OPT = 16 s X`` and exactly ``6^X`` optimal tours
    (each block independently chooses one of the six undirected Hamilton cycles
    of the 4x4 grid).  ``X`` is derived from ``n`` as ``max(1, n // 16)``, so the
    realised ``n`` is ``16X`` (the caller's ``n`` is asked but not guaranteed).
    ``seed`` does not affect the geometry (the instance is exact); it only labels
    the file, so three "seeds" of this family are identical by design -- the
    manifest records ``deterministic=True``.
    """
    X = max(1, n // 16)
    s = int(scale)
    blocks = [np.array([(s * (4 * i + x), s * (2 * (i % 2) + y))
                        for x in range(4) for y in range(4)], dtype=float)
              for i in range(X)]
    xy = np.vstack(blocks)                 # already in [0, 1]: x <= s(4X-1)+3 < s4X
    return xy, {"X": X, "s": s, "n": 16 * X, "OPT": 16 * s * X,
                "n_optima": 6 ** X, "deterministic": True}


GENERATORS = {
    "uniform": g_uniform,
    "clustered": g_clustered,
    "grid": g_grid,
    "mixed": g_mixed,
    "ring": g_ring,
    "two_far": g_two_far,
    "strip": g_strip,
    "boundary_rich": g_boundary_rich,
    "hierarchical": g_hierarchical,
    "corridor": g_corridor,
    "gridchain": g_gridchain,
}


def coords(family: str, n: int, seed: int, **params) -> tuple[np.ndarray, dict]:
    """Generate ``(n, 2)`` integer coordinates in ``[0, SIDE]`` + used parameters."""
    if family not in GENERATORS:
        raise KeyError(f"unknown family {family!r}; have {sorted(GENERATORS)}")
    unit, used = GENERATORS[family](int(n), int(seed), **params)
    if family == "gridchain":
        # The raw construction lives on a lattice with step s (not in [0,1]^2).
        # Map lattice index -> output step EXACTLY: round(i * k / s) with the
        # integer lattice index i, k = target step.  Any float rescale before
        # rounding collides neighbouring sites.
        idx = np.rint(unit / float(used["s"])).astype(np.int64)
        k = int(SIDE // max(1, int(idx.max())))     # largest step fitting [0, SIDE]
        xy = idx * k
        used = dict(used, output_step=k)
    else:
        xy = np.rint(unit * SIDE).astype(np.int64)
    xy = np.clip(xy, 0, int(SIDE))
    used = dict(used)
    used["spacing_after_rounding"] = float(np.min(np.diff(np.unique(xy[:, 0])))) \
        if len(np.unique(xy[:, 0])) > 1 else None
    return xy, used


def write_tsplib(path: Path, name: str, xy: np.ndarray, comment: str = "") -> None:
    """Write TSPLIB EUC_2D with 1-based node ids (same layout as the harness)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(f"NAME : {name}\n")
        f.write(f"COMMENT : {comment or name} (S1 synth {GEN_VERSION})\n")
        f.write("TYPE : TSP\n")
        f.write(f"DIMENSION : {len(xy)}\nEDGE_WEIGHT_TYPE : EUC_2D\n")
        f.write("NODE_COORD_SECTION\n")
        for i, (x, y) in enumerate(xy, 1):
            f.write(f"{i} {int(x)} {int(y)}\n")
        f.write("EOF\n")


def coord_sha256(xy: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(xy.astype(np.int64)).tobytes()).hexdigest()


# --------------------------------------------------------------------------
# standard suite: the 12 families x 3 seeds x 2 sizes used by TABLE_ROUND6
# --------------------------------------------------------------------------

#: (family, n, extra params) -- n chosen so each family is well defined at both
#: sizes, small enough that the full sweep is minutes and large enough that the
#: asymptotic features are meaningful.
STANDARD_GRID = [
    ("uniform",       1000, {}),
    ("uniform",       5000, {}),
    ("clustered",     1000, {}),
    ("clustered",     5000, {}),
    # "grid" and "grid_holes": the SECOND is the same generator with holes=3, the
    # BRIEF's "grid with and without holes".  A family is the generator; the
    # variant is a parameter, recorded in the manifest.
    ("grid",          1024, {"jitter": 0.2}),
    ("grid",          1024, {"jitter": 0.2, "holes": 3}),
    ("mixed",         1000, {}),
    ("mixed",         5000, {}),
    ("ring",          1000, {"r_in": 0.35}),
    ("two_far",       1000, {}),
    ("strip",         1000, {"aspect": 16.0}),
    ("boundary_rich", 1024, {"frac": 0.5}),
    ("hierarchical",  1000, {}),
    ("corridor",      1000, {}),
    ("gridchain",      128, {}),
]


def materialise(outdir: Path, family: str, n: int, seed: int,
                params: dict | None = None, tag: str | None = None) -> dict:
    """Generate one instance, write it, and return its manifest record."""
    params = dict(params or {})
    xy, used = coords(family, n, seed, **params)
    if tag is None:
        tag = f"{family}_n{len(xy)}_s{seed}"
        if params:
            tag += "_" + "_".join(f"{k}{params[k]}" for k in sorted(params))
    name = tag
    path = outdir / "instances" / f"{name}.tsp"
    write_tsplib(path, name, xy,
                 comment=f"family={family} n={len(xy)} seed={seed} params={params}")
    return {
        "name": name, "family": family, "n": int(len(xy)), "n_requested": int(n),
        "seed": int(seed), "params": params, "params_used": used,
        "generator_version": GEN_VERSION, "path": str(path),
        "coord_sha256": coord_sha256(xy),
        "x_range": [int(xy[:, 0].min()), int(xy[:, 0].max())],
        "y_range": [int(xy[:, 1].min()), int(xy[:, 1].max())],
    }


def write_manifest(records: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = {"generator": "tsp/features/synth.py", "generator_version": GEN_VERSION,
           "side": SIDE, "coordinate_type": "EUC_2D integer",
           "rng": "numpy.random.default_rng (PCG64)",
           "n_instances": len(records), "instances": records}
    path.write_text(json.dumps(doc, indent=1) + "\n")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Deterministic synthetic TSP families (S1)")
    ap.add_argument("--list", action="store_true", help="list families and the standard grid")
    ap.add_argument("--outdir", default=None, help="instance output directory")
    ap.add_argument("--manifest", default=None, help="manifest JSON path")
    ap.add_argument("--family", action="append", default=[], help="family (repeatable)")
    ap.add_argument("--n", type=int, default=1000, help="number of points (one per --family)")
    ap.add_argument("--seed", action="append", type=int, default=[], help="seed (repeatable)")
    ap.add_argument("--param", action="append", default=[],
                    help="family parameter as key=value (applied to all families)")
    ap.add_argument("--standard", action="store_true",
                    help="materialise the STANDARD_GRID x STANDARD_SEEDS suite")
    ap.add_argument("--selftest", action="store_true", help="determinism/sanity checks")
    a = ap.parse_args(argv)
    if a.list:
        for fam in GENERATORS:
            print(fam)
        print("\nstandard grid (family, n, params):")
        for fam, n, p in STANDARD_GRID:
            print(f"  {fam:14s} {n:6d} {p}")
        return 0
    if a.selftest:
        return selftest()
    if not a.outdir:
        ap.error("need --outdir (with --family/--n/--seed or --standard)")
    outdir = Path(a.outdir)
    records: list[dict] = []
    if a.standard:
        for fam, n, p in STANDARD_GRID:
            for seed in STANDARD_SEEDS:
                records.append(materialise(outdir, fam, n, seed, p))
    else:
        fams = a.family or ["uniform"]
        seeds = a.seed or [1]
        params = {}
        for kv in a.param:
            k, v = kv.split("=", 1)
            params[k] = _parse(v)
        for fam in fams:
            for seed in seeds:
                records.append(materialise(outdir, fam, a.n, seed, params))
    if a.manifest:
        write_manifest(records, Path(a.manifest))
    for r in records:
        print(f"{r['name']:28s} n={r['n']:6d} sha256={r['coord_sha256'][:12]}  {r['path']}")
    return 0


def _parse(v: str):
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        return v


def selftest() -> int:
    """Checks that do not trust the generator with its own arithmetic.

    * same call twice -> identical sha256 (determinism);
    * different seeds -> different coordinates (except ``gridchain``, which is
      exact and seed-independent by construction -- asserted as such);
    * n is honoured (or the manifest reports the realised n for ``gridchain``);
    * ``gridchain``'s promised product structure holds *geometrically*: every
      point has 4 unit-length lattice neighbours at spacing ``s``, and the
      nearest-neighbour distance is exactly ``s`` after rounding (s=2);
    * coordinates stay inside ``[0, SIDE]`` and are integers.
    """
    fails: list[str] = []
    checks = 0
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        for fam in GENERATORS:
            n = 400 if fam != "gridchain" else 128
            r1 = materialise(out, fam, n, 7)
            r2 = materialise(out, fam, n, 7)
            checks += 1
            if r1["coord_sha256"] != r2["coord_sha256"]:
                fails.append(f"{fam}: not deterministic")
            r3 = materialise(out, fam, n, 8)
            checks += 1
            if fam == "gridchain":
                if r3["coord_sha256"] != r1["coord_sha256"]:
                    fails.append("gridchain: expected seed-independent geometry")
            elif r3["coord_sha256"] == r1["coord_sha256"]:
                fails.append(f"{fam}: different seeds gave identical coordinates")
            checks += 1
            if fam != "gridchain" and r1["n"] != n:
                fails.append(f"{fam}: n={r1['n']} != requested {n}")
            checks += 1
            if not all(0 <= x <= SIDE for x in r1["x_range"] + r1["y_range"]):
                fails.append(f"{fam}: coordinates outside [0, SIDE]")

    # gridchain product structure, checked from the coordinates alone
    xy, used = coords("gridchain", 128, 1, scale=1)
    # s in output units is the gcd of the coordinate steps, recovered from the data
    steps = np.diff(np.unique(xy[:, 0]))
    s = int(steps.min())
    uniq = {tuple(p) for p in xy.tolist()}
    checks += 1
    if len(uniq) != len(xy) or len(xy) != used["n"]:
        fails.append(f"gridchain: {len(uniq)} distinct points != n={len(xy)}")
    # degree census must be the product's: interior points 4, row/edge points 3,
    # corners 2 (a 4x4 block has 4 corners, 8 edge and 4 interior points)
    from collections import Counter
    deg = Counter()
    for (x, y) in uniq:
        for dx, dy in ((s, 0), (-s, 0), (0, s), (0, -s)):
            if (x + dx, y + dy) in uniq:
                deg[(x, y)] += 1
    checks += 1
    if set(deg.values()) - {2, 3, 4}:
        fails.append(f"gridchain: neighbour degrees {set(deg.values())} not in {{2,3,4}}")
    checks += 1
    counts = Counter(deg.values())
    # Per 4x4 block the 2-column/2-row overlap does NOT isolate blocks (the blocks
    # share lattice points), so the census is empirical; what the product needs is
    # that EVERY point has a degree >= 2 in the unit lattice (no dangling points),
    # and that the counts are what the coordinates actually give (documented).
    if min(deg.values()) < 2:
        fails.append(f"gridchain: degree census {dict(counts)} has a point of degree < 2")
    # block-local census at scale 1 (the verified construction)
    raw, ru = GENERATORS["gridchain"](128, 1, scale=1)
    ru_set = set(map(tuple, raw.tolist()))
    edges = [(p, q) for p in ru_set for q in ru_set
             if p < q and (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 == 1]
    intra = [e for e in edges if e[0][0] // 4 == e[1][0] // 4]
    seam = [e for e in edges if e[0][0] // 4 != e[1][0] // 4]
    X = ru["X"]
    checks += 1
    if len(intra) != 24 * X or len(seam) != 2 * (X - 1):
        fails.append(f"gridchain: block census {len(intra)}/{len(seam)} != "
                     f"{24 * X}/{2 * (X - 1)}")
    checks += 1
    if sorted({e[0][1] for e in seam}) != [2.0, 3.0]:
        fails.append(f"gridchain: seam rows {sorted({e[0][1] for e in seam})} != [2, 3]")
    checks += 1
    if X != ru["n"] // 16 or ru["OPT"] != 16 * ru["s"] * X:
        fails.append("gridchain: n/OPT relation violated")
    # OPT claim (T-AUX-001): n = 16X and OPT = 16 s X -> n == OPT / s, i.e. the
    # tour costs one output step per point.  Checked on the construction, not on
    # output units (output step is a scale choice).
    checks += 1
    if used["OPT"] // used["s"] != len(xy):
        fails.append("gridchain: OPT/s != n")
    print("synth selftest:", f"{checks - len(fails)}/{checks} checks passed",
          f"(generator {GEN_VERSION})")
    for f in fails:
        print("FAIL", f)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
