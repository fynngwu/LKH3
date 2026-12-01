"""R3 (struct-stats): TSPLIB parsing, tour I/O and exact length recomputation.

Independent of tsp/harness.py (which we must not modify); conventions copied
from the programme protocol: EUC_2D = nint(sqrt), CEIL_2D = ceil(sqrt),
ATT = pseudo-Euclidean.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
INST_GEN = ROOT / "tsp" / "instances" / "generated"
INST_TSPLIB = ROOT / "data" / "raw" / "instances"

# dev-split instance registry (never touch test split here)
DEV = {
    "eil101":  INST_TSPLIB / "TSP-eil101" / "eil101.tsp",
    "u1k":     INST_GEN / "u1k.tsp",
    "c1k":     INST_GEN / "c1k.tsp",
    "g1k":     INST_GEN / "g1k.tsp",
    "pr1002":  INST_TSPLIB / "TSP-pr1002" / "pr1002.tsp",
    "u5k":     INST_GEN / "u5k.tsp",
    "c5k":     INST_GEN / "c5k.tsp",
    "pr2392":  INST_TSPLIB / "TSP-pr2392" / "pr2392.tsp",
    "pcb3038": INST_TSPLIB / "TSP-pcb3038" / "pcb3038.tsp",
    "fnl4461": INST_TSPLIB / "TSP-fnl4461" / "fnl4461.tsp",
}
# published optima (TSPLIB) - reporting only
OPTIMUM = {"eil101": 629, "pr1002": 259045, "pr2392": 378032,
           "pcb3038": 137694, "fnl4461": 182566}

WORK = Path("/tmp/r3")


@dataclass
class Instance:
    name: str
    path: Path
    n: int
    coords: np.ndarray          # (n,2) float64; index i = node i (0-based)
    dist_type: str
    optimum: int | None = None

    # ---- distances -------------------------------------------------------
    def pair_int(self, i: int, j: int) -> int:
        (xi, yi), (xj, yj) = self.coords[i], self.coords[j]
        dx, dy = float(xi) - float(xj), float(yi) - float(yj)
        r = math.hypot(dx, dy)
        if self.dist_type == "EUC_2D":
            return int(r + 0.5)
        if self.dist_type == "CEIL_2D":
            return int(math.ceil(r))
        if self.dist_type == "ATT":
            rr = math.sqrt((dx * dx + dy * dy) / 10.0)
            t = int(rr + 0.5)
            return t + 1 if t < rr else t
        raise ValueError(self.dist_type)

    def dist_matrix_int(self, idx: np.ndarray | None = None) -> np.ndarray:
        """Integer TSPLIB distance matrix (numpy, exact same rounding)."""
        c = self.coords if idx is None else self.coords[idx]
        d = np.hypot(c[:, None, 0] - c[None, :, 0], c[:, None, 1] - c[None, :, 1])
        if self.dist_type == "EUC_2D":
            return np.rint(d).astype(np.int64)
        if self.dist_type == "CEIL_2D":
            return np.ceil(d).astype(np.int64)
        if self.dist_type == "ATT":
            r = np.sqrt(d * d / 10.0)
            t = np.rint(r).astype(np.int64)
            return np.where(t < r, t + 1, t).astype(np.int64)
        raise ValueError(self.dist_type)

    def euclid_matrix(self, idx: np.ndarray | None = None) -> np.ndarray:
        c = self.coords if idx is None else self.coords[idx]
        return np.hypot(c[:, None, 0] - c[None, :, 0],
                        c[:, None, 1] - c[None, :, 1])

    # ---- tours -----------------------------------------------------------
    def tour_length(self, tour: list[int]) -> int:
        """tour = 0-based node ids in visiting order (closed tour)."""
        t = np.asarray(tour, dtype=np.int64)
        assert t.min() >= 0 and t.max() < self.n and len(np.unique(t)) == self.n
        nxt = np.roll(t, -1)
        return int(sum(self.pair_int(int(a), int(b)) for a, b in zip(t, nxt)))

    def tour_edges(self, tour: list[int]) -> list[tuple[int, int, int]]:
        """list of (u, v, d) with u<v normalised and integer TSPLIB length."""
        t = list(tour)
        out = []
        for a, b in zip(t, t[1:] + t[:1]):
            u, v = (a, b) if a < b else (b, a)
            out.append((u, v, self.pair_int(a, b)))
        return out


def parse_instance(name: str, path: Path | None = None) -> Instance:
    path = Path(path) if path is not None else DEV[name]
    txt = path.read_text(errors="replace")
    n = dist = None
    coords: list[tuple[float, float]] = []
    in_coords = False
    for line in txt.splitlines():
        s = line.strip()
        if not s:
            continue
        u = s.upper()
        if u.startswith("DIMENSION"):
            n = int(s.split(":")[1])
        elif u.startswith("EDGE_WEIGHT_TYPE"):
            dist = s.split(":")[1].strip()
        elif u.startswith("NODE_COORD_SECTION"):
            in_coords = True
        elif u.startswith("EOF"):
            break
        elif in_coords:
            parts = s.split()
            if len(parts) >= 3:
                coords.append((float(parts[1]), float(parts[2])))
    assert n is not None and len(coords) == n, (name, n, len(coords))
    assert dist in ("EUC_2D", "CEIL_2D", "ATT"), (name, dist)
    return Instance(name=name, path=path, n=n,
                    coords=np.asarray(coords, dtype=np.float64),
                    dist_type=dist, optimum=OPTIMUM.get(name))


def read_lkh_tour(path: Path, n: int) -> list[int]:
    """Parse LKH OUTPUT_TOUR_FILE -> 0-based tour order."""
    nums: list[int] = []
    in_section = False
    for line in Path(path).read_text(errors="replace").splitlines():
        s = line.strip()
        if not s:
            continue
        u = s.upper()
        if u.startswith("TOUR_SECTION"):
            in_section = True
            continue
        if u.startswith("EOF"):
            break
        if in_section:
            for tok in s.split():
                v = int(tok)
                if v == -1:
                    in_section = False
                    break
                nums.append(v - 1)
    assert len(nums) == n, (path, len(nums), n)
    assert sorted(nums) == list(range(n)), f"{path}: not a permutation"
    return nums
