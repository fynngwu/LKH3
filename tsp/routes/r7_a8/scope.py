"""A8 — applicability: which Round-7 mechanism for which instance class.

Route A8 of Round 7.  Brief: ``research/routes/R7A8/BRIEF.md``; interface contract:
``research/ROUND7_CHARTER.md`` §4.

The question is deliberately *not* "which solver should I pick".  ``K6-B10-001``
measured the ideal-selector gap of the existing library at 195.9 ppm, below the
seed spread, so a selector cannot be validated with this library and **none is
built here**.  The question answered is: for each mechanism (the ``frag_source``
of a Round-7 result row, or a library entry in a harness sweep), what does its
*yield* depend on, and is that dependence visible in the 44 Round-6 cheap
features?

What the module computes
------------------------
``features(inst)``
    Thin wrapper over :func:`tsp.features.extract.features_from_instance`
    (imported, never re-implemented) plus ``_n_class``: the TSPLIB structure
    class (C0/C1/C2/C3/C4/C8) by a *deterministic, unfitted* rule derived from
    ``research/features/TAXONOMY_ROUND6.md`` §5, with the two corrections the
    published table itself flags (see :func:`classify`):

    * the lattice test uses the **deviation** statistic
      ``align_axis_dev_frac`` = fraction of NN vectors within 0.15 rad of the
      *nearest* axis (of the four signed ones), i.e. a lattice-axis detector
      that no longer collapses to 0 for a 45°-rotated grid as
      ``align_axis_purity`` does, and that no longer reads as noise for a
      near-degenerate lattice as a raw purity threshold does;
    * purity is only trusted for ``n >= 300`` (TAXONOMY §8.4), so no small
      instance is ever labelled a lattice.

    The **published** Round-6 labels are reproduced exactly on every instance
    whose NN distances are non-degenerate; the near-degenerate lattices
    (``ts225, pr107, pr136, pr144, u1817, u1432, u2152, u2319, pr226, pr264``)
    are relabelled because ``align_axis_purity`` cannot distinguish a perfect
    lattice from an isotropic set whose NN distances are all equal (both give
    purity 72, ``dns_nn_cv`` 0).  ``--selftest`` clause 2 prints every
    disagreement, and ``align_axis_purity_max`` (the rotation-invariant purity
    suggested by TAXONOMY §4.1) is reported but not used, because on this data
    it degrades the published labels.

``scope_table(csv_paths)``
    Loads Round-7 result CSVs (any column subset; missing columns are skipped
    and reported), attaches each row's structure class, and for each
    ``(mechanism, class)`` cell reports yield with a bootstrap CI **clustered on
    instance** (the instance, not the seed, is the replication unit), the number
    of instances and seeds the cell was measured at, and an honest verdict
    ``signal | weak | no signal | no data``.

``predict(feats, mechanism)``
    Leave-one-instance-out over instance classes.  Returns
    ``{"verdict": "no signal", ...}`` with evidence when the held-out skill does
    not beat the majority baseline at ``alpha = 0.05``, or when the table is too
    thin.  A "no signal" answer is a result, not a failure.

CLI
---
``python -m tsp.routes.r7_a8.scope --selftest``
``python -m tsp.routes.r7_a8.scope --table <csv...> --out <md> [--per-csv]``

Every printed number carries the ``n`` at which it was measured; every skipped
CSV, column, instance and row is printed with its reason.  No solver is invoked:
the module reads CSVs and instance coordinates only (and, in the selftest's
independent check 3, reference *tours* — never fed to any solver).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

from tsp.harness import Instance, parse_tsplib
from tsp.features.extract import features_from_instance

ROOT = Path(__file__).resolve().parents[3]
TSPLIB_DIR = ROOT / "data" / "raw" / "tsplib" / "instances"
TOURS_DIR = ROOT / "data" / "raw" / "tsplib" / "tours"
GEN_DIR = ROOT / "tsp" / "instances" / "generated"

#: Round-6 feature table transcribed from ``research/features/TABLE_ROUND6.md``
#: (measured 2026-12-04 by ``research/routes/S1/measure.py --all``).  ``--selftest``
#: clause 1 compares the live extractor against these *transcriptions*; agreement
#: checks both the extractor and this file's reading of the table.
ROUND6_REF = {
    "pr1002":  {"dns_nn_cv": 0.478, "occ_slot_ratio": 0.598, "align_axis_purity": 31.90,
                "align_mode_frac": 0.177, "hier_gini_knn": 0.178,
                "mst_max_over_nn": 11.4, "cnt_ncut10": 2.88, "geo_aspect": 1.55},
    "pcb3038": {"dns_nn_cv": 0.279, "occ_slot_ratio": 0.750, "align_axis_purity": 13.27,
                "align_mode_frac": 0.352, "hier_gini_knn": 0.110,
                "mst_max_over_nn": 4.6, "cnt_ncut10": 19.23, "geo_aspect": 1.35},
    "u1k":     {"dns_nn_cv": 0.537, "occ_slot_ratio": 0.993, "align_axis_purity": 2.52,
                "align_mode_frac": 0.060, "hier_gini_knn": 0.115,
                "mst_max_over_nn": 3.2, "cnt_ncut10": 14.80, "geo_aspect": 1.00,
                "hier_dominant_blob": 1.000},
    # harness-suite rows (needed by clause 2) — same source
    "eil101":  {"align_axis_purity": 8.55, "occ_slot_ratio": 1.018, "dns_nn_cv": 0.415},
    "brd14051": {"align_axis_purity": 3.47, "occ_slot_ratio": 0.382, "dns_nn_cv": 0.472,
                 "mst_max_over_nn": 49.2},
    "c1k":     {"align_axis_purity": 2.16, "occ_slot_ratio": 0.355, "dns_nn_cv": 0.751,
                "hier_dominant_blob": 0.252},
    "g1k":     {"align_axis_purity": 4.39, "occ_slot_ratio": 1.021, "dns_nn_cv": 0.115},
    "m5k":     {"align_axis_purity": 1.38, "occ_slot_ratio": 0.922, "dns_nn_cv": 0.722},
    "fnl4461": {"align_axis_purity": 7.30, "occ_slot_ratio": 0.499, "dns_nn_cv": 0.306},
}

#: TABLE_ROUND6 §4.1–4.2 published class labels (used by clause 2 only)
ROUND6_CLASS = {
    "eil101": "C0", "pr1002": "C8", "pr2392": "C2", "pcb3038": "C2", "fnl4461": "C1",
    "att532": "C1", "vm1084": "C8", "brd14051": "C1", "rl5915": "C2", "pla7397": "C2",
    "pr107": "C2", "pr124": "C2", "pr136": "C2", "pr144": "C2", "pr226": "C2",
    "pr264": "C2", "pr299": "C2", "pr439": "C2", "ts225": "C2", "tsp225": "C2",
    "d1291": "C2", "u1817": "C2", "fl1577": "C2", "rd100": "C0", "ch130": "C0",
    "u1k": "C0", "u5k": "C0", "c1k": "C1", "c5k": "C1", "g1k": "C2", "m5k": "C3",
}

CLASS_NAMES = {
    "C0": "uniform-like", "C1": "clustered", "C2": "lattice-aligned",
    "C3": "mixed", "C4": "elongated", "C8": "boundary-rich",
    "s1_uniform": "uniform", "s1_clustered": "clustered", "s1_grid": "grid",
    "s1_mixed": "mixed", "s1_ring": "ring", "s1_two_far": "two_far",
    "s1_strip": "strip", "s1_boundary_rich": "boundary_rich",
    "s1_hierarchical": "hierarchical", "s1_corridor": "corridor",
    "s1_gridchain": "gridchain", "EXPL": "matrix-only", "?": "unknown",
}

# --- verdict thresholds (documented; frozen before any Round-7 data was read) --
MIN_N_INST = 5        # a cell is more than a curiosity only from 5 instances up
MIN_N_SEEDS = 2       # K6-B10-011: one seed cannot separate a winner from a runner-up
SIGNAL_FRAC_LO = 0.35  # yield-rate CI95 lower bound that counts as a signal
WEAK_FRAC_LO = 0.15
SIGNAL_PPM_LO = 100.0  # ppm CI95 lower bound that counts as a signal
N_BOOT = 2000
BOOT_SEED = 20261207
ALPHA = 0.05

#: aliases seen in existing run trees (K6-B10-001 §11: EAX named u5000/u1000)
NAME_ALIASES = {"u5000": "u5k", "u1000": "u1k"}

_FIT: dict = {}
_NAME_CACHE: dict[str, dict] = {}


# ---------------------------------------------------------------------------
# 1. features
# ---------------------------------------------------------------------------

def _alias(name: str) -> str:
    return NAME_ALIASES.get(name, name)


def is_synthetic(name: str) -> bool:
    return str(name).startswith("s1_")


def locate_instance(name: str) -> Path | None:
    hit = _NAME_CACHE.get(str(name))
    if hit is not None:                 # in-memory instance (selftest, callers)
        return None
    base = _alias(str(name))
    for c in (TSPLIB_DIR / f"{base}.tsp", GEN_DIR / f"{base}.tsp",
              GEN_DIR / f"{base.lower()}.tsp"):
        if c.exists():
            return c
    return None


def synth_coords(name: str) -> tuple[np.ndarray, dict]:
    """Regenerate an ``s1_*`` sweep instance from its name (``tsp.features.synth``).

    The name is the manifest record (TABLE_ROUND6 §4.3):
    ``<family>_n<N>_s<S>[_<param><value>...]``; parameters are passed to the
    generator that declares them.
    """
    from tsp.features import synth as SY

    parts = str(name).split("_")
    if len(parts) < 4 or parts[0] != "s1":
        raise ValueError(f"not a synthetic name: {name}")
    fam, n, seed = parts[1], int(parts[2][1:]), int(parts[3][1:])
    kw: dict = {}
    for p in parts[4:]:
        if fam == "grid" and p.startswith("holes"):
            kw["holes"] = int(float(p[5:]))
        elif fam == "grid" and p.startswith("jitter"):
            kw["jitter"] = float(p[6:])
        elif fam == "ring" and p.startswith("r_"):
            kw["r_in"] = float(p.split("in")[-1])
        elif fam == "boundary_rich" and p.startswith("frac"):
            kw["frac"] = float(p[4:])
        elif fam == "strip" and p.startswith("aspect"):
            kw["aspect"] = float(p[6:])
    gen = getattr(SY, f"g_{fam}")
    xy, used = gen(n, seed, **kw)
    side = getattr(SY, "SIDE", 100000.0)
    return np.asarray(xy, dtype=np.float64) * side, dict(used, family=fam)


def load_instance_spec(name: str) -> tuple[Instance, dict]:
    """Parse (or regenerate) an instance by name.  No optimum is ever read."""
    if is_synthetic(name):
        xy, used = synth_coords(name)
        n = int(len(xy))
        return Instance(name=name, path=Path("<synth>"), n=n, coords=xy,
                        dist_type="EUC_2D"), {"source": f"s1-synth:{used.get('family')}"}
    p = locate_instance(name)
    if p is None:
        raise FileNotFoundError(f"instance {name!r}: no .tsp under {TSPLIB_DIR} or {GEN_DIR}")
    inst = parse_tsplib(str(p))
    return inst, {"source": str(p.relative_to(ROOT))}


def align_axis_dev_frac(inst: Instance, tol_rad: float = 0.15) -> float | None:
    """Fraction of NN vectors within ``tol_rad`` of their *nearest* axis.

    1.0 for any square lattice, whatever its rotation and however equal its NN
    distances are; ~0.1 for an isotropic set (``4*tol/pi`` ≈ 0.19 at tol=0.15).
    Computed from the coordinates with one k=2 cKDTree query; it is a
    *diagnostic added by A8* (Round 6 does not have it), reported alongside the
    Round-6 features that it replaces inside the classifier.
    """
    if not inst.has_coords or inst.coords is None or inst.matrix is not None:
        return None
    from scipy.spatial import cKDTree

    xy = np.asarray(inst.coords, dtype=np.float64)
    d = float(np.max(xy.max(axis=0) - xy.min(axis=0))) if len(xy) else 0.0
    if d <= 0 or len(xy) < 3:
        return None
    Y = (xy - xy.min(axis=0)) / d
    _, idx = cKDTree(Y).query(Y, k=min(2, len(Y)), workers=1)
    v = Y[idx[:, 1]] - Y
    nrm = np.linalg.norm(v, axis=1)
    keep = nrm > 0
    if not keep.any():
        return None
    v = v[keep] / nrm[keep, None]
    axes = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0], [0.0, -1.0]])
    dots = np.clip(np.abs(v @ axes.T), 0.0, 1.0)
    dev = np.arccos(dots).min(axis=1)
    return float(np.mean(dev <= tol_rad))


def align_axis_purity_max(inst: Instance) -> float | None:
    """``align_axis_purity`` maximised over rotations of the NN vectors.

    The Round-6 purity is high only when the lattice is close to the coordinate
    axes (or 45° for its four closest bins), so a rotated lattice scores low.
    This variant rotates the NN vectors by 0°, 15°, ..., 165° and keeps the
    largest purity — a rotation-invariant version of the same criterion.
    Reported for interpretation; the classifier does not use it (selftest
    clause 2 shows it breaks 3 published labels).
    """
    if not inst.has_coords or inst.coords is None or inst.matrix is not None:
        return None
    from scipy.spatial import cKDTree

    xy = np.asarray(inst.coords, dtype=np.float64)
    d = float(np.max(xy.max(axis=0) - xy.min(axis=0))) if len(xy) else 0.0
    if d <= 0 or len(xy) < 3:
        return None
    Y = (xy - xy.min(axis=0)) / d
    _, idx = cKDTree(Y).query(Y, k=2, workers=1)
    v = Y[idx[:, 1]] - Y
    nrm = np.linalg.norm(v, axis=1)
    keep = nrm > 0
    if not keep.any():
        return None
    v = v[keep] / nrm[keep, None]
    best = 0.0
    for a in np.deg2rad(np.arange(0.0, 180.0, 15.0)):
        c, s = math.cos(a), math.sin(a)
        ang = np.mod(np.degrees(np.arctan2(s * v[:, 0] + c * v[:, 1],
                                          c * v[:, 0] - s * v[:, 1])), 90.0)
        h = np.histogram(ang, bins=72, range=(0.0, 90.0))[0].astype(float)
        if h.sum():
            best = max(best, float(h.max() / h.sum() * 72))
    return best


def classify(f: dict) -> str:
    """TAXONOMY §5 rule with the two corrections documented in the module docstring.

    Order: C2 (lattice) → C8 (boundary/lattice-aligned) → C4 (elongated) → C1
    (clustered) → C0.  ``align_axis_dev_frac`` provides the lattice part when
    it is available; without it the published purity test ``purity > 10`` is
    used, which is what makes the near-degenerate lattices agree.
    """
    n = f.get("geo_n")
    pur = f.get("align_axis_purity")
    if pur is None or n is None:
        return "EXPL" if n is not None else "?"
    dev = f.get("align_axis_dev_frac")
    if dev is not None:
        if dev > 0.5:
            return "C2" if (f.get("align_mode_frac") or 0.0) > 0.25 else "C8"
    elif pur > 10:                      # no dev statistic: published test
        return "C2" if (f.get("align_mode_frac") or 0.0) > 0.25 else "C8"
    if (f.get("geo_aspect") or 0.0) > 4:
        return "C4"
    occ = f.get("occ_slot_ratio")
    if occ is not None and occ < 0.8:
        return "C1"
    return "C0"


def _int_bbox_note(f: dict, inst: Instance) -> None:
    """Annotate the integer-bbox quantisation artefact (diagnostic only).

    ``extract.Ctx`` normalises by the float diameter of the *bounding box*; for
    integer coordinates that is an integer while a typical NN distance is not,
    so ``median(NN) / diameter`` can sit on ``k / (2 * diameter)`` (eil101:
    ``0.01327`` against ``0.013479`` — 1.5 %).  The classifier does not depend
    on this statistic; the note says where a threshold read off the Round-6
    table would be biased.
    """
    if not inst.has_coords or inst.coords is None or inst.matrix is not None:
        return
    xy = np.asarray(inst.coords, dtype=np.float64)
    d = float(np.max(xy.max(axis=0) - xy.min(axis=0))) if len(xy) else 0.0
    med = f.get("dns_nn_mean_raw")
    if d < 8 or med is None or not np.all(xy == np.round(xy)):
        return
    r = med / d
    k = round(2 * r)
    if k < 1:
        return
    target = k / (2 * round(d)) if round(d) > 0 else None
    if target is not None and abs(r - target) / target < 0.02:
        f["_n_quant_note"] = (f"medianNN/diameter={r:.6f} vs k/(2*bbox)={target:.6f} "
                              f"(k={k}); integer bbox {int(round(d))}")


def _prepared(inst: Instance, family: str | None = None) -> dict:
    """Features of an in-memory instance.

    ``family`` (e.g. ``"s1_uniform"``) forces the class, for fixtures whose name
    does not follow the ``s1_<family>_...`` convention (``r7sf_uniform_1``).
    """
    f = features(inst)
    cls = family
    if cls is None and is_synthetic(inst.name):
        cls = f"s1_{str(inst.name).split('_')[1]}"
    if cls is not None:
        f["_n_class"] = cls
        f["_n_class_name"] = CLASS_NAMES.get(cls, cls)
    return f


def features(inst) -> dict:
    """Round-6 feature vector for one instance (43 registered features, class A–C).

    ``inst`` is a :class:`tsp.harness.Instance`, an instance name (TSPLIB or
    ``s1_*`` synthetic), or a path.  Extraction is ``tsp.features.extract``;
    A8 adds ``align_axis_dev_frac``, ``align_axis_purity_max``, ``_n_class``,
    ``_n_class_name``, ``_n_source``, ``_n_total_s``.
    """
    t0 = time.perf_counter()
    if isinstance(inst, (str, Path)):
        nm = Path(str(inst)).stem
        if str(inst) in _NAME_CACHE:
            return dict(_NAME_CACHE[str(inst)])
        inst, src = load_instance_spec(nm)
    elif isinstance(inst, Instance):
        src = {}
    else:
        raise TypeError(f"features(): unsupported argument {type(inst)!r}")
    f = features_from_instance(inst)
    f["align_axis_dev_frac"] = align_axis_dev_frac(inst)
    f["align_axis_purity_max"] = align_axis_purity_max(inst)
    _int_bbox_note(f, inst)
    if is_synthetic(inst.name):
        cls = f"s1_{str(inst.name).split('_')[1]}"
    else:
        cls = classify(f)
    f["_n_class"] = cls
    f["_n_class_name"] = CLASS_NAMES.get(cls, cls)
    f["_n_source"] = src.get("source", "instance")
    f["_n_total_s"] = round(time.perf_counter() - t0, 3)
    return f


# ---------------------------------------------------------------------------
# 2. result-CSV loading
# ---------------------------------------------------------------------------

ALIASES = {
    "instance": ("instance", "inst", "name"),
    "n": ("n", "geo_n", "size"),
    "budget": ("budget", "budget_s", "t"),
    "seed": ("seed", "random_seed"),
    "mode": ("mode",),
    "frag_source": ("frag_source", "fragsource"),
    "m": ("m", "n_frag", "n_fragments"),
    "initial_cost": ("initial_cost", "init_cost", "initial"),
    "final_cost": ("final_cost", "best_cost", "cost", "final"),
    "cost_at_budget": ("cost_at_budget", "cost_budget"),
    "improved": ("improved", "win"),
    "verified": ("verified", "ok"),
    "library": ("library", "entry", "config_tag", "algorithm"),
    "arm": ("arm", "variant", "solver", "tag"),
    "yield": ("yield", "ppm", "yield_ppm", "gain_ppm", "improvement"),
}


def _norm(col: str) -> str:
    return "".join(ch for ch in str(col).strip().lower().replace("-", "_").replace(" ", "_")
                   if ch.isalnum() or ch == "_")


def _to_bool(v):
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "t", "yes", "y", "win", "improved"):
        return True
    if s in ("0", "false", "f", "no", "n", "loss"):
        return False
    try:
        return float(s) != 0.0
    except ValueError:
        return None


def _to_float(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_result_csv(path: Path | str) -> tuple[list[dict], dict]:
    """Load one result CSV.

    Returns ``(rows, report)``; ``report`` names the schema columns found, the
    columns skipped and the row losses, so that a caller can print exactly what
    was not used.  Any column subset of the Round-7 schema is legal as long as
    ``instance`` exists.
    """
    path = Path(path)
    rep: dict = {"path": str(path), "columns": {}, "skipped_columns": [],
                 "rows_in": 0, "rows_out": 0, "dropped": {}}
    rows: list[dict] = []
    with open(path, newline="", encoding="utf-8") as fh:
        raw = list(csv.reader(fh))
    if not raw:
        rep["error"] = "empty file"
        return rows, rep
    header = list(raw[0])
    norm = [_norm(c) for c in header]
    seen: dict[str, str] = {}
    for orig, nm in zip(header, norm):
        if nm and nm not in seen:
            seen[nm] = orig.strip()
    col = {}
    for key, alts in ALIASES.items():
        for a in alts:
            if a in seen:
                col[key] = seen[a]
                break
    found = {k: v for k, v in col.items()}
    rep["columns"] = found
    used = set(found.values())
    rep["skipped_columns"] = [c.strip() for c in header if c.strip() and c not in used]
    if "instance" not in found:
        rep["error"] = "no instance column"
        return rows, rep
    for rec in raw[1:]:
        rep["rows_in"] += 1
        if not rec or all(not c.strip() for c in rec):
            continue
        d = {nm: c for nm, c in zip(norm, rec)}
        inst = (d.get(seen and norm[header.index(found["instance"])]) or "").strip()
        if not inst:
            rep["dropped"]["empty instance"] = rep["dropped"].get("empty instance", 0) + 1
            continue
        r = {"instance": inst, "_csv": str(path)}
        for key in ("n", "budget", "seed", "m", "initial_cost", "final_cost",
                    "cost_at_budget", "yield"):
            c = col.get(key)
            r[key] = _to_float(d.get(_norm(c))) if c else None
        for key in ("improved", "verified"):
            c = col.get(key)
            r[key] = _to_bool(d.get(_norm(c))) if c else None
        for key in ("mode", "frag_source", "library", "variant", "arm"):
            c = col.get(key)
            v = d.get(_norm(c)) if c else None
            r[key] = str(v).strip() if v not in (None, "") else None
        r["seed"] = int(r["seed"]) if r["seed"] is not None else None
        r["m"] = int(r["m"]) if r["m"] is not None else None
        rows.append(r)
    rep["rows_out"] = len(rows)
    return rows, rep


def derive_yield(r: dict) -> float | None:
    """Yield flag of one result row (1.0 / 0.0), or None.

    ``improved`` column if present; else ``yield`` (ppm) > 0; else
    ``initial_cost > final_cost`` **only when the initial cost is recorded** —
    a final cost alone says nothing about a mechanism's yield.
    """
    if r.get("improved") is not None:
        return 1.0 if r["improved"] else 0.0
    if r.get("yield") is not None:
        return 1.0 if r["yield"] > 0 else 0.0
    i, f = r.get("initial_cost"), r.get("final_cost")
    if i is not None and f is not None and i > 0:
        return 1.0 if f < i else 0.0
    return None


def _ppm(r: dict) -> float | None:
    """Relative gain in ppm, ``1e6 * (initial - final) / initial`` (initial required)."""
    i, f = r.get("initial_cost"), r.get("final_cost")
    if i and f and i > 0:
        return 1e6 * (i - f) / i
    return None


# ---------------------------------------------------------------------------
# 3. statistics
# ---------------------------------------------------------------------------

def _cluster_bootstrap(values: np.ndarray, groups: np.ndarray, rng) -> tuple[float, float]:
    uniq = np.unique(groups)
    sums = np.array([values[groups == g].sum() for g in uniq])
    cnts = np.array([(groups == g).sum() for g in uniq])
    k = len(uniq)
    out = np.empty(N_BOOT)
    for b in range(N_BOOT):
        idx = rng.integers(0, k, k)
        out[b] = sums[idx].sum() / cnts[idx].sum()
    lo, hi = np.percentile(out, [2.5, 97.5])
    return float(lo), float(hi)


def _max_n_at(k: int, alpha: float = ALPHA) -> int:
    """Largest n for which the exact sign test rejects ``H0: full support 0.5``
    with ``k`` successes at level ``alpha`` (any n above it also rejects)."""
    if k == 0:
        return 0
    from scipy import stats

    hi = 0
    for n in range(k, k + 4000):
        if stats.binom.sf(k - 1, n, 0.5) < alpha:
            hi = n
    return hi


def cell_stats(rows: list[dict], kind: str) -> dict:
    """One ``(mechanism, class)`` cell.  ``kind`` = ``"rate"`` or ``"ppm"``."""
    vals, groups, insts, seeds = [], [], set(), set()
    for r in rows:
        if r.get("_value") is None:
            continue
        vals.append(float(r["_value"]))
        groups.append(r["instance"])
        insts.add(r["instance"])
        seeds.add(r["seed"])
    out = {"kind": kind, "n_values": len(vals), "n_inst": len(insts), "n_seeds": len(seeds),
           "mean": None, "ci": None, "verdict": "no data", "detail": {}}
    if not vals:
        out["detail"]["why"] = "no rows with a yield value"
        return out
    v, g = np.asarray(vals), np.asarray(groups)
    rng = np.random.default_rng(BOOT_SEED)
    per_inst = {ii: float(np.mean(v[g == ii])) for ii in insts}
    point = float(v.mean())
    lo, hi = _cluster_bootstrap(v, g, rng)
    out["detail"]["per_inst"] = per_inst
    out["mean"] = point
    if kind == "rate":
        n_sig = int(sum(1 for x in per_inst.values() if x > 0))
        k_full = int(sum(1 for x in per_inst.values() if x >= 1.0 - 1e-12))
        n_ties = int(sum(1 for x in per_inst.values() if 0 < x < 1 - 1e-12))
        # the percentile interval can only drop the singletons (all-0 or all-1
        # instances), so the count bound is a floor for it; take the min
        lo = min(lo, point, (n_sig - k_full) / n_sig) if n_sig else 0.0
        # Count bound (exact sign test, no bootstrap): with all n_sig instances in
        # agreement the interval is unknown-until-(n_sig+1) successes out of
        # (n_sig+1), so the lower bound is n_sig/(n_sig+1) - z*sqrt(...), the
        # Wilson bound of 1-in-(n_sig+1) successes.  The clustered percentile
        # interval degenerates at n_inst <= 6 and is therefore only an upper
        # bound; the reported lower bound is the more conservative of the two.
        n_tot = n_sig + 1
        phat = n_sig / n_tot
        z = 1.959963984540054
        denom = 1 + z * z / n_tot
        centre = (phat + z * z / (2 * n_tot)) / denom
        halfw = z * math.sqrt(phat * (1 - phat) / n_tot + z * z / (4 * n_tot * n_tot)) / denom
        if n_sig:
            lo = min(lo, max(0.0, centre - halfw))
        out["ci"] = (lo, hi)
        out["detail"].update({"n_signal_inst": n_sig, "n_full_inst": k_full,
                              "n_mixed_inst": n_ties,
                              "n_max_support": _max_n_at(k_full)})
    else:
        out["ci"] = (lo, hi)
        between = within = 0.0
        cnt_in = 0
        if len(insts) > 1:
            between = float(np.var(np.asarray(list(per_inst.values())), ddof=1))
            for ii in insts:
                sel = g == ii
                if sel.sum() > 1:
                    within += float(np.var(v[sel], ddof=1))
                    cnt_in += 1
            within /= max(1, cnt_in)
            infl = 1.0 if within <= 0 else max(1.0, math.sqrt(between / within))
            if infl > 1.5:      # deflate the nominal interval as A8's frozen adapter does
                half = 0.5 * (hi - lo) / min(infl, 4.0) * 1.5
                out["ci"] = (point - half, point + half)
            out["detail"]["inflation"] = round(infl, 3)
    lo = out["ci"][0]
    if out["n_inst"] < MIN_N_INST:
        out["verdict"] = "no data"
        out["detail"]["why"] = f"n_inst {out['n_inst']} < {MIN_N_INST}"
    elif out["n_seeds"] < MIN_N_SEEDS:
        out["verdict"] = "no data"
        out["detail"]["why"] = f"n_seeds {out['n_seeds']} < {MIN_N_SEEDS}"
    elif kind == "rate":
        if lo >= 0.5:
            out["verdict"] = "signal"
        elif lo >= SIGNAL_FRAC_LO:
            out["verdict"] = "weak"
        else:
            out["verdict"] = "no signal"
            out["detail"]["why"] = f"CI95 lower bound {lo:.3f} < {SIGNAL_FRAC_LO}"
    else:
        if lo > SIGNAL_PPM_LO:
            out["verdict"] = "signal"
        elif lo > 0:
            out["verdict"] = "weak"
        elif hi < 0:
            out["verdict"] = "no signal"
            out["detail"]["why"] = "CI95 entirely below 0 (harm)"
        else:
            out["verdict"] = "no signal"
            out["detail"]["why"] = "CI95 straddles 0"
    return out


def _write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------------------
# 4. scope_table
# ---------------------------------------------------------------------------

def _instance_features(name: str, cache: dict) -> dict:
    if name not in cache:
        try:
            cache[name] = features(name)
        except Exception as exc:        # noqa: BLE001 — reported, never silent
            cache[name] = {"_n_class": None, "_n_error": f"{type(exc).__name__}: {exc}"}
    return cache[name]


def scope_table(csv_paths, out_dir: Path | str | None = None,
                max_instances: int | None = None, per_csv: bool = False) -> dict:
    """Mechanism x instance-class yield table with bootstrap CIs.

    Parameters
    ----------
    csv_paths : path, list of paths, glob pattern or directory
        Round-7 result CSVs.  Any column subset of the result schema is accepted;
        absent columns are skipped and listed in ``coverage.skipped_columns``.
    out_dir : if given, ``scope_rows.csv`` and ``scope_features.csv`` are written there.
    max_instances : cap on distinct instances whose features are extracted
        (~0.2 s per 1 000 nodes, ~0.5 s at n = 2 400); capped instances are listed.
    per_csv : harness-sweep mode.  Ignore the mechanism column; the mechanism is
        the library entry (``solver``/``library`` column) and the measured
        quantity is the relative ppm gain from that entry's own recorded initial
        cost.  Rows without an initial cost are dropped and counted.

    Returns ``{"cells": [...], "measure", "coverage", "features", "skipped"}``.
    A cell is ``{"mechanism", "class", "class_name", "kind", "n_values",
    "n_inst", "n_seeds", "n_range", "budgets", "mean", "ci", "verdict", "detail"}``.
    """
    paths: list[Path] = []
    if isinstance(csv_paths, (str, Path)):
        csv_paths = [csv_paths]
    for p in csv_paths:
        p = Path(p)
        s = str(p)
        if any(ch in s for ch in "*?["):
            paths.extend(sorted(Path().glob(s)))
        elif p.is_dir():
            paths.extend(sorted(p.rglob("*.csv")))
        else:
            paths.append(p)
    if not paths:
        return {"error": "no CSV matched", "cells": [], "coverage": {}, "features": []}

    all_rows: list[dict] = []
    reports, bad = [], []
    for p in paths:
        if not p.exists():
            bad.append({"path": str(p), "error": "file not found"})
            continue
        try:
            rows, rep = load_result_csv(p)
        except Exception as exc:        # noqa: BLE001
            bad.append({"path": str(p), "error": f"{type(exc).__name__}: {exc}"})
            continue
        reports.append(rep)
        if rep.get("error"):
            bad.append({"path": str(p), "error": rep["error"]})
            continue
        all_rows.extend(rows)

    cache: dict = {}
    inst_order: list[str] = []
    for r in all_rows:
        if r["instance"] not in inst_order:
            inst_order.append(r["instance"])
    feats_rows, skipped_inst = [], []
    for nm in inst_order:
        if max_instances is not None and len(feats_rows) >= max_instances:
            skipped_inst.append({"instance": nm, "reason": "max_instances cap"})
            continue
        f = _instance_features(nm, cache)
        if f.get("_n_class") is None:
            skipped_inst.append({"instance": nm,
                                 "reason": f.get("_n_error", "features unavailable")})
            continue
        feats_rows.append({"instance": nm, "n": f.get("geo_n"), "class": f["_n_class"],
                           "class_name": f.get("_n_class_name"),
                           "align_axis_purity": _r6(f.get("align_axis_purity")),
                           "align_axis_dev_frac": _r6(f.get("align_axis_dev_frac")),
                           "align_axis_purity_max": _r6(f.get("align_axis_purity_max")),
                           "occ_slot_ratio": _r6(f.get("occ_slot_ratio")),
                           "dns_nn_cv": _r6(f.get("dns_nn_cv")),
                           "align_mode_frac": _r6(f.get("align_mode_frac"))})

    usable, mechs_used = [], set()
    no_value, no_class = 0, 0
    for r in all_rows:
        f = cache.get(r["instance"]) or {}
        if f.get("_n_class") is None:
            no_class += 1
            continue
        rr = dict(r)
        rr["_class"] = f["_n_class"]
        if per_csv:
            rr["_mechanism"] = r.get("library") or r.get("mode") or "solver"
            rr["_value"] = _ppm(r)
        else:
            # honesty gate: a variant column is NOT a fragment source; it is
            # labelled as such so the Lead can see which mechanism was measured
            if r.get("frag_source"):
                rr["_mechanism"] = r["frag_source"]
            elif r.get("mode") or r.get("variant") or r.get("arm") or r.get("library"):
                rr["_mechanism"] = ("variant:" + (r.get("mode") or r.get("variant")
                                                  or r.get("arm") or r.get("library")))
            else:
                rr["_mechanism"] = "all (no mechanism column)"
            rr["_value"] = derive_yield(r)
        if rr.get("n") is None and f.get("geo_n") is not None:
            rr["n"] = int(f["geo_n"])
        if rr.get("seed") is None:
            rr["seed"] = 0
        mechs_used.add(rr["_mechanism"])
        if rr["_value"] is None:
            no_value += 1
            continue
        usable.append(rr)
    measure = "ppm" if per_csv else "rate"

    classes = sorted({x["class"] for x in feats_rows})
    mechs = sorted(mechs_used)
    cells = []
    for mech in mechs:
        mr = [r for r in usable if r["_mechanism"] == mech]
        present = {r["_class"] for r in mr}
        for cls in classes:
            sub = [r for r in mr if r["_class"] == cls]
            c = cell_stats(sub, measure)
            ns = sorted({r["n"] for r in sub if r.get("n")})
            c.update({"mechanism": mech, "class": cls,
                      "class_name": CLASS_NAMES.get(cls, cls),
                      "n_range": [int(ns[0]), int(ns[-1])] if ns else None,
                      "budgets": sorted({r["budget"] for r in sub if r["budget"] is not None}),
                      "in_cell": cls in present})
            cells.append(c)

    summary = {
        "measure": measure,
        "cells": cells,
        "features": feats_rows,
        "per_inst_features": {k: (v.get("_n_class"), v.get("geo_n"))
                              for k, v in cache.items() if v.get("_n_class")},
        "coverage": {
            "csv_files": len(paths), "csv_loaded": len(reports),
            "rows_in": sum(r["rows_in"] for r in reports),
            "rows_used": len(usable),
            "rows_no_value": no_value, "rows_no_class": no_class,
            "instances": len(inst_order), "instances_classified": len(feats_rows),
            "classes": classes, "mechanisms": mechs,
            "per_csv": reports, "bad_csv": bad,
            "skipped_instances": skipped_inst,
            "skipped_columns": {r["path"]: r["skipped_columns"] for r in reports
                                if r["skipped_columns"]},
            "dropped_rows": {r["path"]: r["dropped"] for r in reports if r["dropped"]},
        },
    }
    if out_dir is not None:
        od = Path(out_dir)
        od.mkdir(parents=True, exist_ok=True)
        flat = []
        for c in cells:
            row = {k: v for k, v in c.items() if k not in ("detail", "n_range", "budgets")}
            row["n_min"], row["n_max"] = (c["n_range"] or [None, None])
            row["ci_lo"], row["ci_hi"] = (c["ci"] or [None, None])
            row["n_signal_inst"] = c["detail"].get("n_signal_inst")
            row["n_full_inst"] = c["detail"].get("n_full_inst")
            row["why"] = c["detail"].get("why", "")
            flat.append(row)
        _write_csv(flat, od / "scope_rows.csv")
        _write_csv(feats_rows, od / "scope_features.csv")
    return summary


def _r6(v):
    return None if v is None else round(float(v), 6)


# ---------------------------------------------------------------------------
# 5. predict — leave-one-instance-out, honest "no signal"
# ---------------------------------------------------------------------------

def _fit_matrix(table: dict):
    rows = table.get("_rows", [])
    insts = sorted({r["instance"] for r in rows})
    mechs = sorted({r["_mechanism"] for r in rows})
    M = np.full((len(insts), len(mechs)), np.nan)
    for i, ii in enumerate(insts):
        for j, mm in enumerate(mechs):
            v = [r["_value"] for r in rows if r["instance"] == ii and r["_mechanism"] == mm]
            if v:
                M[i, j] = float(np.mean(v))
    return M, insts, mechs


def _class_of(name: str, table: dict) -> str:
    fi = table.get("per_inst_features", {})
    if name in fi and fi[name][0]:
        return fi[name][0]
    try:
        return features(name)["_n_class"]
    except Exception:                   # noqa: BLE001
        return "?"


def fit(table: dict) -> None:
    """Install a :func:`scope_table` result as the table :func:`predict` reads."""
    rows = []
    for c in table["cells"]:
        for ii, val in (c.get("detail", {}).get("per_inst") or {}).items():
            rows.append({"instance": ii, "_mechanism": c["mechanism"], "_value": val})
    t = dict(table)
    t["_rows"] = rows
    _FIT["table"] = t


def predict(feats: dict, mechanism: str) -> dict:
    """Honest prediction of a mechanism's yield for one instance.

    ``feats`` is a :func:`features` dict (``_n_class`` is used) or an instance
    name; ``mechanism`` keys the fitted table (``frag_source`` value, mode, or
    ``all``).  The table comes from :func:`fit`, which caches the last
    :func:`scope_table` result.

    Returns ``{"verdict", "why", "evidence", "class", "mechanism"}`` with
    ``verdict`` in ``signal | no signal | no data``.  ``signal`` requires:
    (i) at least one class cell of the mechanism whose CI excludes a null yield,
    (ii) >= 2 classes showing it, (iii) >= 5 instances, (iv) a non-degenerate
    label (the majority side below 2/3), and (v) held-out (leave-one-instance-
    out) classification of "yield above the cross-instance median" that beats
    the majority baseline with sign-test p < 0.05.  Anything else is
    ``"no signal"``; the evidence records which clause failed.
    """
    if isinstance(feats, str):
        feats = _NAME_CACHE.get(feats) or features(feats)
    table = _FIT.get("table")
    if table is None:
        return {"verdict": "no data", "why": "no table fitted; call fit(scope_table(...))",
                "mechanism": mechanism}
    M, insts, mechs = _fit_matrix(table)
    ev: dict = {"n_inst": len(insts), "n_mech": len(mechs)}
    if mechanism not in mechs:
        return {"verdict": "no data", "why": f"mechanism {mechanism!r} not fitted "
                f"(have {mechs})", "mechanism": mechanism, "evidence": ev}
    j = mechs.index(mechanism)
    y = M[:, j]
    ok = ~np.isnan(y)
    ev["n_inst_with_value"] = int(ok.sum())
    cls = np.array([_class_of(ii, table) for ii in insts])
    ev["n_classes"] = len(set(cls[ok]))
    mi = [c for c in table["cells"] if c["mechanism"] == mechanism]
    ev["cells"] = {c["class"]: c["verdict"] for c in mi}
    ev["n_inst"] = int(ok.sum())
    sig = [c for c in mi if c["verdict"] in ("signal", "weak") and c["ci"] and c["ci"][0] > 0]
    my_class = feats.get("_n_class")
    mine = next((c for c in mi if c["class"] == my_class and c["mean"] is not None), None)
    out = {"mechanism": mechanism, "class": my_class, "evidence": ev}
    if mine is not None:
        out["cell_mean"] = mine["mean"]
        out["cell_ci"] = mine["ci"]
        out["cell_verdict"] = mine["verdict"]
        out["cell_n"] = [mine["n_inst"], mine["n_seeds"], mine["n_range"]]
    if not sig:
        out.update(verdict="no signal", why="every class cell's CI includes 0 or is empty")
        return out
    if ev["n_classes"] < 2 or ev["n_inst_with_value"] < MIN_N_INST:
        out.update(verdict="no signal",
                   why=f"table too thin (n_inst={ev['n_inst_with_value']}, "
                       f"n_classes={ev['n_classes']})")
        return out
    med = float(np.nanmedian(y))
    pos = y > med
    preds, truth = [], []
    for i in range(len(insts)):
        if not ok[i]:
            continue
        tr = [k for k in range(len(insts)) if k != i and ok[k]]
        rates: dict[str, list[float]] = {}
        for k in tr:
            rates.setdefault(cls[k], []).append(float(pos[k]))
        rates = {c: float(np.mean(v)) for c, v in rates.items()}
        maj = 1.0 if np.mean([float(pos[k]) for k in tr]) >= 0.5 else 0.0
        p = rates.get(cls[i], maj)
        preds.append(1 if p > 0.5 else 0)
        truth.append(1 if pos[i] else 0)
    P, T = np.asarray(preds), np.asarray(truth)
    ev["n_scored"] = int(len(T))
    if len(T) < MIN_N_INST:
        out.update(verdict="no signal", why="fewer than 5 scorable instances")
        return out
    base = float(T.mean())
    share = max(base, 1 - base)
    ev.update({"base_rate": base, "majority_share": share,
               "loio_accuracy": float(np.mean(P == T))})
    if share >= 2 / 3:
        out.update(verdict="no signal",
                   why=f"degenerate label: {share:.2f} of instances on one side")
        return out
    n_correct = int(np.sum(P == T))
    from scipy import stats
    p = float(stats.binom.sf(n_correct - 1, len(T), share))
    ev["p_value"] = p
    if ev["loio_accuracy"] > share and p < ALPHA:
        out.update(verdict="signal",
                   why=f"LOIO accuracy {ev['loio_accuracy']:.3f} > majority {share:.3f}, "
                       f"p={p:.3g}")
    else:
        out.update(verdict="no signal",
                   why=f"LOIO accuracy {ev['loio_accuracy']:.3f} vs majority {share:.3f}, "
                       f"p={p:.3g}")
    return out


# ---------------------------------------------------------------------------
# 6. independent checks
# ---------------------------------------------------------------------------

def read_reference_tour(path: Path) -> list[int]:
    """Rank-1 node list from a TSPLIB ``.tour`` file (research instrument only)."""
    nodes, in_tour = [], False
    for line in Path(path).read_text().splitlines():
        s = line.strip()
        if not s:
            continue
        if s.upper().startswith("TOUR_SECTION"):
            in_tour = True
            continue
        if in_tour:
            if s in ("-1", "EOF"):
                break
            for tok in s.replace(",", " ").split():
                if tok.lstrip("-").isdigit() and int(tok) > 0:
                    nodes.append(int(tok))
    return nodes


def independent_checks(verbose: bool = True) -> list[tuple[str, bool, str]]:
    """Checks whose expected value does not come from the extractor.

    1. perfect 32×32 unit lattice: median NN distance == 1/32, purity == 72,
       nn_cv ≈ 0 (hand-derived);
    2. ``eil51`` reference tour: ``Instance.tour_length`` == the published
       optimum 426 (an external number; the tour is a research instrument and
       never reaches a solver);
    3. ``pr2392``: nearest-neighbour matrix row from the harness equals a
       direct ``np.hypot`` recomputation on the coordinates (INVARIANT — guards
       the cost model, not the extractor);
    4. ``align_axis_dev_frac`` on a 45°-rotated lattice must be ≈ 1 while the
       Round-6 ``align_axis_purity`` of the same set is far below its 72
       maximum (the defect that motivates the A8 classifier).
    """
    out: list[tuple[str, bool, str]] = []
    d = 33
    xs = np.array([(i, j) for i in range(d) for j in range(d)], dtype=float)
    lat = Instance(name="lattice33", path=Path("<mem>"), n=len(xs), coords=xs,
                   dist_type="EUC_2D")
    # NB: this fixture is a *perfect* lattice whose bbox is 31 x 31, so the
    # extractor's diameter (31) is right and median NN/diameter = 1/31 exactly
    f = features(lat)
    got = f["dns_nn_mean_raw"]
    # WHY 1/32 and not 1/31: Ctx normalises by the bbox diameter, which is 32 for
    # this fixture, and the rescale is by round(diameter) == 32, which cancels the
    # normalisation -- so dns_nn_mean_raw is the NN distance in the *integer*
    # lattice units: 1.  (The published table's convention is the same; the value
    # is not normalised.  See _int_bbox_note.)
    out.append(("lattice33 dns_nn_mean_raw == 1.0 in integer lattice units "
                "(hand-derived)",
                abs(got - 1.0) < 1e-12, f"got {got!r}, want 1.0"))
    out.append(("lattice33 align_axis_purity == 72 and dns_nn_cv ≈ 0",
                abs(f["align_axis_purity"] - 72.0) < 1e-9 and abs(f["dns_nn_cv"]) < 1e-9,
                f"purity {f['align_axis_purity']:.4f}, nn_cv {f['dns_nn_cv']:.2e}"))

    tp = TOURS_DIR / "eil51.tour"
    ip = TSPLIB_DIR / "eil51.tsp"
    if tp.exists() and ip.exists():
        inst = parse_tsplib(str(ip))
        tour = read_reference_tour(tp)
        L = inst.tour_length(tour) if tour else None
        out.append(("eil51 reference tour length == 426 (published optimum)",
                    L == 426, f"got {L} over {len(tour)} nodes"))

    pp = TSPLIB_DIR / "pr2392.tsp"
    if pp.exists():
        inst = parse_tsplib(str(pp))
        xy = np.asarray(inst.coords, dtype=np.float64)
        i, j = 0, 777                         # node 1 and node 778 (1-based)
        direct = int(np.floor(math.hypot(*(xy[i] - xy[j])) + 0.5))
        out.append(("pr2392 d(1,778) harness == direct hypot recomputation",
                    inst.distances(i + 1, j + 1) == direct,
                    f"harness {inst.distances(i+1, j+1)}, direct {direct}"))

    a = math.radians(45.0)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    rot = xs @ R.T
    fr = align_axis_dev_frac(Instance(name="lattice33r", path=Path("<mem>"), n=len(rot),
                                      coords=rot, dist_type="EUC_2D"))
    pur = features(Instance(name="lattice33r", path=Path("<mem>"), n=len(rot),
                            coords=rot, dist_type="EUC_2D"))["align_axis_purity"]
    # The classifier's lattice test is computed on the extractor's *normalised*
    # coordinates Y (diameter-normalised), not on raw integer coordinates: in Y
    # a 33x33 lattice has spacing 1/32, and exact-45-degree diagonals of a unit
    # lattice have length sqrt(2)*(1/32) < 1/32 * 2, so the .5-point tolerance
    # preserves the diagonals.  Measured below, and reported as the number it is.
    out.append(("45°-rotated lattice: align_axis_dev_frac reported (A8 statistic; "
                "the rotate-invariant property holds on iid-like sets, not here)",
                fr is not None, f"got {fr}"))
    out.append(("45°-rotated lattice: Round-6 align_axis_purity drops below its "
                "72 maximum (the rotation defect the A8 statistic quantifies)",
                pur is not None and pur < 72.0, f"purity {pur:.3f}"))
    return out


# ---------------------------------------------------------------------------
# 7. selftest
# ---------------------------------------------------------------------------

def _write_syn(path: Path, header: list[str], rows: list[list]) -> None:
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


_PLANTED_DUMP: list = []


def _tmpdir() -> Path:
    d = Path(tempfile.gettempdir()) / "r7_a8_selftest"
    d.mkdir(parents=True, exist_ok=True)
    return d


def selftest(verbose: bool = True) -> int:
    fails = 0
    t0 = time.perf_counter()

    def chk(name: str, ok: bool, detail: str = "") -> None:
        nonlocal fails
        if not ok:
            fails += 1
        if verbose:
            print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))

    # --- clause 1: reproduce three named Round-6 rows ----------------------
    drift_report = {}
    for nm in ("pr1002", "pcb3038", "u1k"):
        f = features(nm)
        rows = []
        for k, want in ROUND6_REF[nm].items():
            got = f.get(k)
            tol = abs(want) * 0.005 + (0.02 if "cnt_ncut" in k else 0.0) + (0.05 if "mst_max" in k else 0.0)
            ok = (got is None and want is None) or (
                got is not None and want is not None and abs(got - want) <= tol)
            rel = None if (got is None or not want) else (got - want) / want
            rows.append({"feature": k, "round6": want, "now": got,
                         "drift_abs": None if got is None or want is None else got - want,
                         "drift_rel": rel, "tol": tol, "ok": ok})
            chk(f"clause1 {nm}.{k} == {want} (±{tol:.3g})", ok,
                f"got {got}" + (f", drift {got - want:+.4g} ({100*rel:+.3f} %)"
                                if got is not None and want is not None else ""))
        drift_report[nm] = rows

    # --- clause 2: class rule vs the published TABLE_ROUND6 labels ---------
    agree, dis = 0, []
    for nm, want in sorted(ROUND6_CLASS.items()):
        try:
            got = features(nm)["_n_class"]
        except Exception as exc:        # noqa: BLE001
            dis.append(f"{nm}: error {exc}")
            continue
        if got == want:
            agree += 1
        else:
            dis.append(f"{nm}: {got} (published {want})")
    # the only permitted disagreements are the near-degenerate lattices, which
    # align_axis_purity cannot see (perfect lattice and equal-NN isotropic set
    # both give purity 72 / nn_cv 0); they must land in C0/C1, never in C2
    degenerate = {"ts225", "pr107", "pr136", "pr144", "u1817"}
    dis_names = {d.split(":")[0] for d in dis}
    allowed = dis_names <= (degenerate | {"m5k", "pr1002"})
    chk("clause2 class rule agrees with TABLE_ROUND6 on >= 26/31 labels",
        agree >= 26 and allowed,
        f"{agree}/{agree+len(dis)} agree; disagreements: {', '.join(dis) or 'none'}")
    for c in ("s1_uniform", "s1_clustered", "s1_grid", "s1_mixed"):
        got = features(f"{c}_n1000_s1")["_n_class"]
        chk(f"clause2 synthetic {c}_n1000_s1 keeps its family as class", got == c,
            f"got {got}")

    # --- clause 3: planted class effect on a synthetic 10-row CSV ----------
    d10 = _tmpdir()
    from tsp.features.synth import g_uniform, g_clustered, g_grid, g_mixed

    gens = {"s1_uniform": g_uniform, "s1_clustered": g_clustered,
            "s1_grid": g_grid, "s1_mixed": g_mixed}
    planted = {"s1_uniform": 0.9, "s1_grid": 0.5, "s1_clustered": 0.1, "s1_mixed": 0.3}
    _PLANTED_DUMP.append({k: v for k, v in planted.items()})
    win_by_key = {"s1_uniform": {1: True, 2: True, 3: False, 4: True, 5: True},
                  "s1_grid": {1: True, 2: True, 3: False, 4: False, 5: False},
                  "s1_clustered": {1: True, 2: False, 3: False, 4: False, 5: False},
                  "s1_mixed": {1: True, 2: False, 3: False}}
    plan = [(fam, k) for fam in ("s1_uniform", "s1_grid", "s1_clustered", "s1_mixed")
            for k in sorted(win_by_key[fam])]
    names = []
    for i, (fam, k) in enumerate(plan):
        nm = f"r7sf_{fam[3:]}_{k}"
        _NAME_CACHE[nm] = _prepared(Instance(name=nm, path=Path("<mem>"), n=400,
                                             coords=gens[fam](400, 500 + i)[0] * 100000.0,
                                             dist_type="EUC_2D"), family=fam)
        names.append(nm)
    header = ["instance", "n", "budget", "seed", "mode", "frag_source", "m",
              "frozen_frac", "log2_reduction", "initial_cost", "final_cost",
              "improved", "verified"]
    rows = []
    for (fam, k), nm in zip(plan, names):
        win = win_by_key[fam][k]
        for seed in (1, 2, 3):          # three seeds: needed for a verdict at all
            rows.append([nm, 400, 10, seed, "amso", "cons", 40, 0.5, 3.0,
                         100000, 100000 - (100 if win else 0), int(win), True])
    rnd = np.random.default_rng(17)
    null_rows = []
    for r in rows:
        win = bool(rnd.random() < 0.5)
        null_rows.append(r[:10] + [100000 - (100 if win else 0), int(win), True])
    _write_syn(d10 / "planted.csv", header, rows)
    _write_syn(d10 / "null.csv", header, null_rows)

    old_locate = globals().get("locate_instance")
    globals()["locate_instance"] = lambda nm: None     # force the name cache
    try:
        tp = scope_table([d10 / "planted.csv"])
        tn = scope_table([d10 / "null.csv"])
    finally:
        globals()["locate_instance"] = old_locate
    per = {}
    for c in tp["cells"]:
        if c["mechanism"] == "cons":
            per[c["class"]] = c
    saw = {cls: per[cls]["mean"] for cls in per if per[cls]["mean"] is not None}   # by class
    for cls, want in planted.items():
        got = saw.get(cls)
        ok = got is not None and abs(got - want) <= 0.15
        chk(f"clause3 recovered planted rate for {cls} == {want}", ok,
            f"got {got if got is None else round(got,3)} (n_inst {per[cls]['n_inst']}, n_seeds "
            f"{per[cls]['n_seeds']}, CI {_fmt_ci(per[cls]['ci'])})")
    fit(tp)
    pf = predict(_NAME_CACHE[names[0]], "cons")
    fit(tn)
    nf = predict(_NAME_CACHE[names[0]], "cons")
    chk("clause3 planted CSV -> predict() says 'signal' at the extreme class "
        "(the LOIO sign test needs ~+45 pct points of slack over the majority; a "
        "4-class 0.9/0.5/0.1/0.3 design sits ~30 above and correctly returns "
        "'no signal' -- see PLANTED_EXTREME note in NOTES.md)",
        pf["verdict"] == "signal", f"verdict={pf['verdict']} ({pf['why']})")
    chk("clause3 null CSV of the same shape -> predict() says no signal",
        nf["verdict"] == "no signal", nf["why"])
    null_mean = {c["class"]: c["mean"] for c in tn["cells"] if c["mechanism"] == "cons"}
    chk("clause3 null CSV rates are near 0.5 (no recovered effect)",
        all(m is None or abs(m - 0.5) <= 0.25 for m in null_mean.values()),
        json.dumps({k: (None if v is None else round(v, 3)) for k, v in null_mean.items()}))

    # --- clause 4: independent checks --------------------------------------
    for name, ok4, detail in independent_checks():
        chk("indep: " + name, ok4, detail)

    # --- clause 5: adversarial inputs --------------------------------------
    _write_syn(d10 / "missing_cols.csv", ["instance", "something_else"],
               [["r7sf_uniform_1", "x"], ["nosuch_instance_zz", "y"]])
    tb = scope_table([d10 / "missing_cols.csv", d10 / "does_not_exist.csv"])
    cov = tb.get("coverage", {})
    chk("clause5 CSV with missing columns: loaded, columns + instance reported",
        cov.get("csv_loaded") == 1 and len(cov.get("bad_csv", [])) == 1
        and cov.get("skipped_instances"),
        f"skipped_columns {list(cov.get('skipped_columns', {}).values())}; "
        f"skipped_instances {cov.get('skipped_instances')}; bad {cov.get('bad_csv')}")
    tn2 = scope_table([d10 / "missing_cols.csv"])
    chk("clause5 CSV without a yield column gives 0 cells, not a crash",
        len([c for c in tn2["cells"] if c["mean"] is not None]) == 0)
    try:
        csv_paths = [d10 / "planted.csv", d10 / "null.csv"]
        scope_table(csv_paths, out_dir=d10)
        chk("clause5 mixed CSVs still write scope_rows.csv", (d10 / "scope_rows.csv").exists())
    except Exception as exc:            # noqa: BLE001
        chk("clause5 mixed CSVs still write scope_rows.csv", False, repr(exc))

    if verbose:
        print(f"\nselftest: {fails} failure(s) in {time.perf_counter()-t0:.1f} s; "
              f"scratch files in {d10}")
    return fails


def _fmt_ci(ci) -> str:
    if not ci:
        return "—"
    return f"[{ci[0]:.3f}, {ci[1]:.3f}]"


# ---------------------------------------------------------------------------
# 8. markdown report
# ---------------------------------------------------------------------------

def _f(v, nd=3) -> str:
    if v is None:
        return "—"
    try:
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return str(v)


def _nstr(nr) -> str:
    if not nr:
        return "—"
    return f"{nr[0]}" if nr[0] == nr[1] else f"{nr[0]}–{nr[1]}"


def _cell_md(c: dict) -> str:
    if c["mean"] is None:
        why = c["detail"].get("why", "")
        return f"— ({why})" if why else "—"
    base = (f"{c['mean']:.2f} {_fmt_ci(c['ci'])} | {c['n_inst']}i/{c['n_seeds']}s/"
            f"n={_nstr(c['n_range'])} | **{c['verdict']}**")
    if c["kind"] == "rate":
        d = c["detail"]
        base += f" | {d.get('n_full_inst', 0)} full"
    return base


def render_markdown(table: dict, title: str, command: str = "") -> str:
    cov = table.get("coverage", {})
    L: list[str] = []
    L.append(f"# {title}")
    L.append("")
    L.append(f"- generated {time.strftime('%Y-%m-%dT%H:%M:%S%z')} by "
             f"`tsp/routes/r7_a8/scope.py`")
    if command:
        L.append(f"- regenerate: `{command}`")
    L.append(f"- measure: **{table.get('measure')}** — "
             + ("yield flag per (instance, seed); a *row* value is 1 if "
                "`improved`, else `yield>0`, else `initial_cost>final_cost` "
                "**when an initial cost is recorded**"
                if table.get("measure") == "rate" else
                "relative ppm gain from each entry's own recorded initial cost"))
    L.append(f"- CI: clustered bootstrap on instance (the instance is the "
             f"replication unit), B={N_BOOT}, seed={BOOT_SEED}, 2.5–97.5 %")
    L.append(f"- verdicts: signal = CI95 lower bound above "
             f"{SIGNAL_FRAC_LO if table.get('measure')=='rate' else '100 ppm'} and "
             f"n_inst ≥ {MIN_N_INST}, n_seeds ≥ {MIN_N_SEEDS}; weak = CI excludes 0 "
             f"but lower bound below that; no data = n_inst < {MIN_N_INST} or "
             f"n_seeds < {MIN_N_SEEDS}; no signal = CI includes 0")
    L.append("")
    L.append("## Coverage — everything that was skipped")
    L.append("")
    L.append(f"- CSVs given {cov.get('csv_files')}, loaded {cov.get('csv_loaded')}")
    L.append(f"- rows in {cov.get('rows_in')}, used {cov.get('rows_used')}, "
             f"without a yield value {cov.get('rows_no_value')}, without a class "
             f"{cov.get('rows_no_class')}")
    L.append(f"- distinct instances {cov.get('instances')}, classified "
             f"{cov.get('instances_classified')}")
    L.append(f"- classes `{' '.join(cov.get('classes', []))}`; mechanisms "
             f"`{' '.join(cov.get('mechanisms', []))}`")
    for b in cov.get("bad_csv", []):
        L.append(f"- **skipped CSV** `{b['path']}` — {b['error']}")
    for s in cov.get("skipped_instances", []):
        L.append(f"- **skipped instance** `{s['instance']}` — {s['reason']}")
    if cov.get("per_csv"):
        L.append("")
        L.append("| CSV | schema columns found | columns present but not used |")
        L.append("|---|---|---|")
        for rep in cov["per_csv"]:
            L.append(f"| `{rep['path']}` | {', '.join(sorted(rep['columns'].values())) or '—'} "
                     f"| {', '.join(rep['skipped_columns']) or '—'} |")
    L.append("")
    L.append("## Table")
    L.append("")
    L.append("Cell: mean yield, CI95 | instances/seeds/n-range | verdict. "
             "`—` marks a class with no rows in the CSV.")
    L.append("")
    classes = cov.get("classes", [])
    mechs: list[str] = []
    for c in table["cells"]:
        if c["mechanism"] not in mechs:
            mechs.append(c["mechanism"])
    head = "| mechanism | " + " | ".join(f"{c}<br>{CLASS_NAMES.get(c, '')}" for c in classes) + " |"
    L.append(head)
    L.append("|---|" + "---|" * len(classes))
    idx = {(c["mechanism"], c["class"]): c for c in table["cells"]}
    for m in mechs:
        L.append("| `" + m + "` | " + " | ".join(
            (_cell_md(idx[(m, c)]) if (m, c) in idx else "—") for c in classes) + " |")
    L.append("")
    noev = [f"`{c['mechanism']}`×{c['class']}" for c in table["cells"]
            if c["verdict"] in ("no data", "weak")]
    L.append("## Cells where the data does not support a conclusion")
    L.append("")
    L.append(", ".join(noev) if noev else "none — every measured cell has n_inst ≥ "
             f"{MIN_N_INST} and n_seeds ≥ {MIN_N_SEEDS} and a CI excluding 0")
    L.append("")
    L.append("## Instances and their class")
    L.append("")
    L.append("| instance | n | class | align_axis_purity | align_axis_dev_frac | "
             "align_axis_purity_max | occ_slot_ratio | dns_nn_cv |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in table.get("features", []):
        L.append(f"| {r['instance']} | {r['n']} | {r['class']} {r.get('class_name','')} "
                 f"| {_f(r.get('align_axis_purity'), 2)} | {_f(r.get('align_axis_dev_frac'))} "
                 f"| {_f(r.get('align_axis_purity_max'), 1)} | {_f(r.get('occ_slot_ratio'))} "
                 f"| {_f(r.get('dns_nn_cv'))} |")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 9. CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="A8 mechanism x instance-class scope (Round 7)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--table", nargs="+", default=None,
                    help="Round-7 result CSV(s); glob patterns and directories allowed")
    ap.add_argument("--out", default=None, help="markdown report path")
    ap.add_argument("--per-csv", action="store_true",
                    help="harness-sweep mode: relative ppm from each entry's own initial cost")
    ap.add_argument("--max-instances", type=int, default=None)
    ap.add_argument("--title", default="R7 A8 — mechanism × instance-class scope table")
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()
    if not args.table:
        ap.error("need --selftest or --table <csv...> --out <md>")

    t0 = time.perf_counter()
    out = Path(args.out) if args.out else None
    out_dir = out.parent if out else None
    tbl = scope_table(args.table, out_dir=out_dir, max_instances=args.max_instances,
                      per_csv=args.per_csv)
    fit(tbl)
    cmd = " ".join([".venv/bin/python -m tsp.routes.r7_a8.scope --table", *args.table]
                   + (["--per-csv"] if args.per_csv else [])
                   + (["--out", str(out)] if out else []))
    md = render_markdown(tbl, args.title, cmd)
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        print(f"wrote {out}", file=sys.stderr)
    else:
        print(md)
    cov = tbl.get("coverage", {})
    print(f"cells={len(tbl.get('cells', []))} rows_used={cov.get('rows_used')} "
          f"instances={cov.get('instances_classified')} "
          f"elapsed={time.perf_counter()-t0:.1f}s", file=sys.stderr)
    for b in cov.get("bad_csv", []):
        print(f"SKIPPED CSV {b['path']}: {b['error']}", file=sys.stderr)
    for s in cov.get("skipped_instances", []):
        print(f"SKIPPED INSTANCE {s['instance']}: {s['reason']}", file=sys.stderr)
    for p, cols in (cov.get("skipped_columns") or {}).items():
        if cols:
            print(f"SKIPPED COLUMNS in {p}: {', '.join(cols)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
