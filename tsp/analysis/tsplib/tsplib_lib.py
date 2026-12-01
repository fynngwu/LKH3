"""Standalone TSPLIB parser / official-distance verifier for the case library.

This module is intentionally independent of tsp/harness.py (which supports only
EUC_2D / CEIL_2D / ATT and cannot parse EXPLICIT matrices).  It implements the
TSPLIB95 specification distance semantics so that reference tours can be
recomputed with the *official* objective for every edge-weight type found in
the symmetric TSPLIB collection.

Reference: Reinelt, G. "TSPLIB--A Traveling Salesman Problem Library",
ORSA Journal on Computing 3(4):376-384, 1991.  Distance formulas follow the
TSPLIB95 documentation and the reference C implementation.

No file is written by this module except via the explicit helpers at the end.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

try:  # numpy is available in the programme venv; fall back to pure python
    import numpy as np
except Exception:  # pragma: no cover
    np = None

RRR = 6378.388  # Earth radius used by TSPLIB GEO distances
PI = 3.141592


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------

_COORD_SECTIONS = {"NODE_COORD_SECTION", "DISPLAY_DATA_SECTION"}
_SECTION_NAMES = {
    "NODE_COORD_SECTION",
    "DISPLAY_DATA_SECTION",
    "EDGE_WEIGHT_SECTION",
    "DEPOT_SECTION",
    "DEMAND_SECTION",
    "FIXED_EDGES_SECTION",
    "TOUR_SECTION",
    "DISPLAY_DATA_SECTION",
    "EOF",
}


def _split_meta(line: str):
    """Split a TSPLIB metadata line. Handles 'KEY : VALUE' and 'KEY: VALUE'."""
    if ":" not in line:
        return None
    k, v = line.split(":", 1)
    k = k.strip()
    v = v.strip()
    if not k or " " in k:  # 'TYPE : TSP' -> key 'TYPE'; ignore free text
        return None
    return k, v


@dataclass
class TspInstance:
    name: str
    path: Path
    n: int
    edge_weight_type: str
    edge_weight_format: str | None
    meta: dict
    coords: list | None = None          # raw numeric coords (float), any type
    matrix: object = None               # numpy int64 (n,n) for EXPLICIT
    geo_rad: list | None = None         # converted radians for GEO
    sha256: str = ""
    parse_note: str = ""
    extra: dict = field(default_factory=dict)

    # -- distances -------------------------------------------------------
    def dist(self, i: int, j: int) -> int:
        """Official TSPLIB distance between nodes i,j (1-based)."""
        if i == j:
            return 0
        ewt = self.edge_weight_type
        c = self.coords
        xi, yi = c[i - 1]
        xj, yj = c[j - 1]
        if ewt == "EUC_2D":
            dx, dy = xi - xj, yi - yj
            return int(math.sqrt(dx * dx + dy * dy) + 0.5)
        if ewt == "CEIL_2D":
            dx, dy = xi - xj, yi - yj
            return int(math.ceil(math.sqrt(dx * dx + dy * dy)))
        if ewt == "FLOOR_2D":
            dx, dy = xi - xj, yi - yj
            return int(math.floor(math.sqrt(dx * dx + dy * dy)))
        if ewt == "ATT":
            dx, dy = xi - xj, yi - yj
            r = math.sqrt((dx * dx + dy * dy) / 10.0)
            t = int(r + 0.5)
            return t + 1 if t < r else t
        if ewt == "GEO":
            (li, bi), (lj, bj) = self.geo_rad[i - 1], self.geo_rad[j - 1]
            q1 = math.cos(li - lj)
            q2 = math.cos(bi - bj)
            q3 = math.cos(bi + bj)
            return int(RRR * math.acos(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)) + 1.0)
        if ewt == "MAN_2D":
            return int(abs(xi - xj) + abs(yi - yj) + 0.5)
        if ewt == "MAX_2D":
            return int(max(abs(xi - xj), abs(yi - yj)) + 0.5)
        if ewt == "EXPLICIT":
            return int(self.matrix[i - 1, j - 1])
        raise ValueError(f"{self.name}: unsupported EDGE_WEIGHT_TYPE {ewt}")

    # -- tour length with blas/numpy fast paths --------------------------
    def tour_length(self, tour: list[int]) -> int:
        n = self.n
        if len(tour) != n:
            raise ValueError(f"{self.name}: tour has {len(tour)} nodes, expected {n}")
        ewt = self.edge_weight_type
        if np is not None and ewt == "EXPLICIT":
            t = np.asarray(tour, dtype=np.int64) - 1
            m = self.matrix
            return int(m[t, np.roll(t, -1)].sum())
        if np is not None and ewt in ("EUC_2D", "CEIL_2D", "FLOOR_2D", "ATT", "MAN_2D", "MAX_2D"):
            pts = np.asarray(self.coords, dtype=np.float64)
            t = np.asarray(tour, dtype=np.int64) - 1
            a = pts[t]
            b = np.roll(a, -1, axis=0)
            dx = a[:, 0] - b[:, 0]
            dy = a[:, 1] - b[:, 1]
            if ewt == "EUC_2D":
                return int(np.rint(np.hypot(dx, dy)).sum())
            if ewt == "CEIL_2D":
                return int(np.ceil(np.hypot(dx, dy)).sum())
            if ewt == "FLOOR_2D":
                return int(np.floor(np.hypot(dx, dy)).sum())
            if ewt == "MAN_2D":
                return int(np.rint(np.abs(dx) + np.abs(dy)).sum())
            if ewt == "MAX_2D":
                return int(np.rint(np.maximum(np.abs(dx), np.abs(dy))).sum())
            r = np.sqrt((dx * dx + dy * dy) / 10.0)
            t = np.rint(r)
            return int((t + (t < r)).sum())
        # scalar fallback (incl. GEO)
        return sum(self.dist(tour[k], tour[(k + 1) % n]) for k in range(n))

    def checksum_ok(self) -> bool:
        """Parse-level sanity: coordinate count == DIMENSION etc."""
        if self.edge_weight_type == "EXPLICIT":
            return self.matrix is not None and tuple(self.matrix.shape) == (self.n, self.n)
        if self.coords is None:
            return False
        return len(self.coords) == self.n


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _geo_convert(x: float) -> float:
    """TSPLIB GEO coordinate (DDD.MM float) -> radians."""
    deg = int(x)
    minute = x - deg
    return PI * (deg + 5.0 * minute / 3.0) / 180.0


_FORMAT_LEN = {
    "FULL_MATRIX": lambda n: n * n,
    "UPPER_ROW": lambda n: n * (n - 1) // 2,
    "LOWER_ROW": lambda n: n * (n - 1) // 2,
    "UPPER_DIAG_ROW": lambda n: n * (n + 1) // 2,
    "LOWER_DIAG_ROW": lambda n: n * (n + 1) // 2,
    "UPPER_COL": lambda n: n * (n - 1) // 2,
    "LOWER_COL": lambda n: n * (n - 1) // 2,
    "UPPER_DIAG_COL": lambda n: n * (n + 1) // 2,
    "LOWER_DIAG_COL": lambda n: n * (n + 1) // 2,
}


def _build_matrix(vals: list[int], n: int, fmt: str):
    if np is None:  # pragma: no cover
        raise RuntimeError("numpy required for EXPLICIT instances")
    want = _FORMAT_LEN[fmt](n)
    if len(vals) != want:
        raise ValueError(f"EXPLICIT section has {len(vals)} values, format {fmt} needs {want}")
    m = np.zeros((n, n), dtype=np.int64)
    it = iter(vals)
    if fmt == "FULL_MATRIX":
        for i in range(n):
            for j in range(n):
                m[i, j] = next(it)
    elif fmt == "UPPER_ROW":
        for i in range(n):
            for j in range(i + 1, n):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "LOWER_ROW":
        for i in range(n):
            for j in range(i):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "UPPER_DIAG_ROW":
        for i in range(n):
            for j in range(i, n):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "LOWER_DIAG_ROW":
        for i in range(n):
            for j in range(i + 1):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "UPPER_COL":
        for j in range(n):
            for i in range(j):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "LOWER_COL":
        for j in range(n):
            for i in range(j + 1, n):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "UPPER_DIAG_COL":
        for j in range(n):
            for i in range(j + 1):
                m[i, j] = m[j, i] = next(it)
    elif fmt == "LOWER_DIAG_COL":
        for j in range(n):
            for i in range(j, n):
                m[i, j] = m[j, i] = next(it)
    else:
        raise ValueError(f"unsupported EDGE_WEIGHT_FORMAT {fmt}")
    return m


def parse_instance(path: str | Path) -> TspInstance:
    path = Path(path)
    meta: dict[str, str] = {}
    coords: list[tuple[float, ...]] = []
    explicit_vals: list[int] = []
    section = None
    name_from_meta = None
    with open(path, "r", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if section is None:
                if line == "EOF":
                    break
                if line in _SECTION_NAMES:
                    section = line
                    continue
                kv = _split_meta(line)
                if kv:
                    k, v = kv
                    meta[k] = v
                    if k == "NAME":
                        name_from_meta = v
                continue
            # inside a section
            if line == "EOF":
                break
            if line in _SECTION_NAMES:  # switch sections
                if line in ("TOUR_SECTION", "DEMAND_SECTION", "DEPOT_SECTION",
                            "FIXED_EDGES_SECTION"):
                    break  # not needed for TSP parsing
                section = line
                continue
            if section in _COORD_SECTIONS:
                parts = line.split()
                if len(parts) >= 3:
                    coords.append(tuple(float(x) for x in parts[1:]))
            elif section == "EDGE_WEIGHT_SECTION":
                explicit_vals.extend(int(float(x)) for x in line.split())

    ewt = meta.get("EDGE_WEIGHT_TYPE", "EUC_2D").strip()
    # remove possible trailing comments in values like 'EUC_2D ' etc.
    ewt = ewt.split()[0] if ewt else ewt
    ewf = (meta.get("EDGE_WEIGHT_FORMAT") or "").strip()
    ewf = ewf.split()[0] if ewf else (None if not ewf else ewf)
    if "DIMENSION" not in meta:
        raise ValueError(f"{path}: no DIMENSION")
    n = int(meta["DIMENSION"])
    name = (name_from_meta or path.stem).strip()
    if name.lower().endswith(".tsp"):
        name = name[:-4]

    inst = TspInstance(
        name=name,
        path=path,
        n=n,
        edge_weight_type=ewt,
        edge_weight_format=ewf,
        meta=dict(meta),
        sha256="",
        extra={},
    )

    if ewt == "EXPLICIT":
        if not ewf:
            # TSPLIB files always declare a format; default by value count
            wants = {k: f(n) for k, f in _FORMAT_LEN.items()}
            hits = [k for k, v in wants.items() if v == len(explicit_vals)]
            if len(hits) != 1:
                raise ValueError(f"{path}: EXPLICIT without format, {len(explicit_vals)} values")
            ewf = hits[0]
            inst.edge_weight_format = ewf
        inst.matrix = _build_matrix(explicit_vals, n, ewf)
    else:
        if len(coords) != n:
            raise ValueError(f"{path}: {len(coords)} coords != DIMENSION {n}")
        if ewt == "GEO":
            # TSPLIB convention (LKH SRC/Distance.c, D_GEO): the first coordinate
            # in the node line is LATITUDE (X), the second is LONGITUDE (Y);
            # both are given as DDD.MM (degrees.minutes).  We store radians as
            # (longitude, latitude) = (conv(y), conv(x)) which is what the
            # q1/q2/q3 formula below needs.
            if len(coords[0]) == 2:
                inst.coords = [(a, b) for a, b in coords]
                inst.geo_rad = [(_geo_convert(b), _geo_convert(a)) for a, b in coords]
            elif len(coords[0]) >= 3:  # DEG MIN SEC style (not used by TSPLIB95 STSP)
                inst.coords = [(a, b) for a, b, *_ in coords]
                inst.geo_rad = [(_geo_convert(b), _geo_convert(a)) for a, b in inst.coords]
            else:
                raise ValueError(f"{path}: GEO expects 2 coordinates, got {len(coords[0])}")
        else:
            if len(coords[0]) < 2:
                raise ValueError(f"{path}: bad coord line {coords[0]}")
            inst.coords = [(c[0], c[1]) for c in coords]
    inst.sha256 = _sha256(path)
    return inst


# --------------------------------------------------------------------------
# tours
# --------------------------------------------------------------------------

def read_tour(path: str | Path) -> list[int]:
    """Read a TSPLIB tour file: TOUR_SECTION lines, terminated by -1 / EOF."""
    tour: list[int] = []
    in_tour = False
    with open(path, "r", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if not in_tour:
                if line == "TOUR_SECTION":
                    in_tour = True
                continue
            if line == "-1" or line == "EOF":
                break
            for tok in line.split():
                if tok == "-1":
                    in_tour = False
                    break
                tour.append(int(tok))
    return tour


def verify_tour(inst: TspInstance, tour: list[int]) -> tuple[bool, int | None, str]:
    """Permutation check + official-length recomputation. (ok, length, note)."""
    if not tour:
        return False, None, "empty tour"
    if len(tour) != inst.n:
        return False, None, f"len {len(tour)} != {inst.n}"
    seen = bytearray(inst.n + 1)
    for v in tour:
        if v < 1 or v > inst.n:
            return False, None, f"node {v} outside 1..{inst.n}"
        if seen[v]:
            return False, None, f"node {v} repeated"
        seen[v] = 1
    try:
        length = inst.tour_length(tour)
    except Exception as e:  # pragma: no cover
        return False, None, f"length error: {e}"
    return True, length, "ok"


def canonical_tour(tour: list[int]) -> tuple[int, ...]:
    """Rotation+reflection canonical form (for dedupe of identical tours)."""
    n = len(tour)
    if n == 0:
        return tuple()
    i0 = tour.index(min(tour))
    fwd = tuple(tour[(i0 + k) % n] for k in range(n))
    rev = (tour[i0],) + tuple(tour[(i0 - k) % n] for k in range(1, n))
    return min(fwd, rev)


def write_tour(path: str | Path, inst: TspInstance, tour: list[int], length: int,
               comment: str = "") -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(f"NAME : {inst.name}.{length}.tour\n")
        if comment:
            f.write(f"COMMENT : {comment}\n")
        f.write("TYPE : TOUR\n")
        f.write(f"DIMENSION : {inst.n}\n")
        f.write("TOUR_SECTION\n")
        for k in range(0, len(tour), 25):
            f.write(" ".join(str(v) for v in tour[k:k + 25]) + "\n")
        f.write("-1\nEOF\n")


def read_lkh_tour_length_claim(path: str | Path) -> int | None:
    """LKH writes 'COMMENT : Length = <cost>' in its tour file; read it."""
    with open(path, "r", errors="replace") as f:
        head = f.read(2000)
    for line in head.splitlines():
        if line.strip().upper().startswith("COMMENT : LENGTH =") or \
           line.strip().upper().startswith("COMMENT: LENGTH ="):
            try:
                return int(line.split("=")[1].strip().split()[0])
            except Exception:
                return None
    return None


# --------------------------------------------------------------------------
# compatibility with tsp/harness.py (read-only check; we never edit harness)
# --------------------------------------------------------------------------

def harness_compat(path: str | Path) -> dict:
    """Report whether tsp.harness.parse_tsplib / check_tour can consume the file.

    We do not import harness at module import time (harness has side-effect-free
    helpers, but importing it from analysis should stay optional).
    """
    import sys
    root = str(Path(__file__).resolve().parents[3])
    if root not in sys.path:
        sys.path.insert(0, root)
    try:
        import tsp.harness as h  # noqa: WPS433
    except Exception as e:  # pragma: no cover
        return {"parse_ok": False, "usable": False, "note": f"harness import failed: {e}"}
    try:
        inst = h.parse_tsplib(path)
    except Exception as e:
        return {"parse_ok": False, "usable": False,
                "note": f"parse_tsplib raised: {type(e).__name__}: {e}"}
    dt = inst.dist_type
    if dt in ("EUC_2D", "CEIL_2D", "ATT"):
        return {"parse_ok": True, "usable": True,
                "note": f"parse_tsplib ok (n={inst.n}, dist_type={dt}); harness distance supported"}
    return {"parse_ok": True, "usable": False,
            "note": f"parse_tsplib ok (n={inst.n}) but harness.distances() does not implement {dt}"}
