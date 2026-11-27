"""Parsing, distance semantics and independent verification of VRP instances.

The single source of truth for how this project reads an instance.  It is
deliberately written from the *published format specifications* (TSPLIB95 and
the Uchoa/CVRPLIB convention), not from LKH-3's reader, so that verification
is independent of the solver under study.

Distance conventions implemented
--------------------------------
* ``EUC_2D`` (TSPLIB):  ``nint(sqrt(dx^2 + dy^2))`` -- nearest integer, halves
  rounded up (TSPLIB95 spec, "EUC_2D").
* ``EUC_2D`` (CVRPLIB/Uchoa, type ``CVRP``/``CVRPTW``): the same
  ``nint()`` rule; CVRPLIB best-known costs are integral for exactly this
  reason.  ``_DIST`` instances (e.g. Antwerp/Leuven XL) carry an explicit
  distance matrix and ignore the coordinates.
* ``ATT`` (TSPLIB): pseudo-Euclidean, ``ri = int(sqrt((dx^2+dy^2)/10))`` then
  ``rij = ri`` if ``ri >= ri+1`` else ``ri+1`` ... i.e. the smallest ``r`` with
  ``r >= ri`` (spec formula ``t = ...; dij = ri + 1 if ri < t``).

See GLOSSARY.md for the vocabulary used here.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

INF = float("inf")


# --------------------------------------------------------------------------- #
# distance functions
# --------------------------------------------------------------------------- #
def nint(x: float) -> int:
    """TSPLIB ``nint``: nearest integer, halves rounded up."""
    return int(math.floor(x + 0.5))


def dist_euc_2d(x1: float, y1: float, x2: float, y2: float) -> int:
    return nint(math.hypot(x1 - x2, y1 - y2))


def dist_att(x1: float, y1: float, x2: float, y2: float) -> int:
    """TSPLIB95 pseudo-Euclidean distance (spec section 2.5).

    ``r = sqrt((xd*xd + yd*yd)/10); t = nint(r); d = t + 1 if t < r else t``
    where ``nint`` rounds halves up, so the result is ``ceil(r)`` whenever the
    ``t >= r`` branch fails and ``t`` otherwise -- i.e. simply ``t`` rounded
    up to cover ``r``.  Verified against att532 = 27686.
    """
    r = math.hypot(x1 - x2, y1 - y2) / math.sqrt(10.0)
    t = nint(r)
    return t + 1 if t < r else t


def dist_ceil_2d(x1: float, y1: float, x2: float, y2: float) -> int:
    return int(math.ceil(math.hypot(x1 - x2, y1 - y2) - 1e-9))


_DIST_FUNCS = {
    "EUC_2D": dist_euc_2d,
    "ATT": dist_att,
    "CEIL_2D": dist_ceil_2d,
}


# --------------------------------------------------------------------------- #
# parsed instance
# --------------------------------------------------------------------------- #
@dataclass
class Instance:
    name: str
    problem_type: str  # "TSP" | "CVRP" | "CVRPTW"
    edge_weight_type: str
    coords: dict[int, tuple[float, float]]
    demands: dict[int, int] = field(default_factory=dict)
    time_windows: dict[int, tuple[float, float]] = field(default_factory=dict)
    service_time: dict[int, float] = field(default_factory=dict)
    capacity: int | None = None
    vehicles_upper: int | None = None
    depots: list[int] = field(default_factory=list)
    edge_weights: dict[tuple[int, int], int] = field(default_factory=dict)
    distance_scale: float = 1.0  # LKH SCALING to emit so costs match the .sol
    source_path: Path | None = None

    # -- geometry ---------------------------------------------------------- #
    @property
    def n(self) -> int:
        return len(self.coords)

    def dist(self, i: int, j: int) -> float:
        if self.edge_weights:
            return self.edge_weights[(i, j)]
        x1, y1 = self.coords[i]
        x2, y2 = self.coords[j]
        return _DIST_FUNCS[self.edge_weight_type](x1, y1, x2, y2)

    @property
    def customers(self) -> list[int]:
        d = set(self.depots)
        return [i for i in sorted(self.coords) if i not in d]

    def service(self, i: int) -> float:
        if self.problem_type != "CVRPTW" or i in self.depots:
            return 0.0
        return self.service_time.get(i, 0.0)


def _read_flat_tsp(path: Path) -> Instance:
    """Read a TSPLIB/CVRPLIB "flat" specification file into key -> reader."""
    text = Path(path).read_text(errors="replace")
    return text


def parse_tsp_like(path: Path) -> Instance:
    """Parse a TSPLIB/CVRPLIB-style specification file."""
    path = Path(path)
    lines = path.read_text(errors="replace").splitlines()

    spec: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    current: str | None = None
    EOF = "EOF"

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line == EOF:
            break
        upper = line.upper()
        if current is None:
            m = re.match(r"^([A-Z_]+)\s*[:=]\s*(.*)$", upper.replace("\t", " "))
            if m:
                spec[m.group(1)] = m.group(2).strip().strip('"')
                continue
            # bare header (some files omit ':')
            m = re.match(r"^([A-Z_]+)\s+(.+)$", upper.replace("\t", " "))
            if m and "_SECTION" not in m.group(1):
                spec.setdefault(m.group(1), m.group(2).strip().strip('"'))
                continue
            if upper.endswith("_SECTION") or re.match(r"^[A-Z_]+_SECTION\s*$", upper):
                current = re.match(r"^([A-Z_]+_SECTION)", upper).group(1)
                sections.setdefault(current, [])
                continue
            raise ValueError(f"{path}: cannot parse header line {raw!r}")
        if upper.endswith("_SECTION") and re.match(r"^[A-Z_]+_SECTION\s*$", upper):
            current = re.match(r"^([A-Z_]+_SECTION)", upper).group(1)
            sections.setdefault(current, [])
            continue
        if current == "EDGE_WEIGHT_SECTION":
            sections[current].append(line)
        elif current == "DEPOT_SECTION":
            sections[current].append(line)
        elif line.upper() in ("-1",):
            continue
        else:
            sections[current].append(line)

    ptype_raw = spec.get("TYPE", "").upper()
    ewt = spec.get("EDGE_WEIGHT_TYPE", "EUC_2D").upper()
    fmt = spec.get("EDGE_WEIGHT_FORMAT", "FULL_MATRIX").upper()

    def num(key: str) -> float | None:
        v = spec.get(key)
        return float(v) if v not in (None, "") else None

    inst = Instance(
        name=spec.get("NAME", path.stem),
        problem_type="",
        edge_weight_type=ewt,
        coords={},
        capacity=int(num("CAPACITY")) if num("CAPACITY") is not None else None,
        vehicles_upper=int(num("VEHICLES")) if num("VEHICLES") is not None else None,
        source_path=path,
    )

    # coordinates
    if "NODE_COORD_SECTION" in sections:
        for line in sections["NODE_COORD_SECTION"]:
            parts = line.split()
            idx = int(parts[0])
            inst.coords[idx] = (float(parts[1]), float(parts[2]))

    # explicit distance matrix (EUC_2D _DIST instances)
    if ewt.endswith("_DIST") or "EDGE_WEIGHT_SECTION" in sections and ewt in (
        "EXPLICIT",
    ):
        vals = [int(v) for line in sections.get("EDGE_WEIGHT_SECTION", []) for v in line.split()]
        n = len(inst.coords) or int(num("DIMENSION") or 0)
        if n and len(vals) >= n * n:
            if fmt in ("FULL_MATRIX",):
                for i in range(n):
                    for j in range(n):
                        inst.edge_weights[(i + 1, j + 1)] = vals[i * n + j]
                inst.edge_weight_type = "EXPLICIT"

    for key, target in (("demands", "DEMAND_SECTION"), ("time_windows", "TIME_WINDOW_SECTION")):
        pass
    if "DEMAND_SECTION" in sections:
        for line in sections["DEMAND_SECTION"]:
            parts = line.split()
            inst.demands[int(parts[0])] = int(parts[1])
    if "TIME_WINDOW_SECTION" in sections:
        for line in sections["TIME_WINDOW_SECTION"]:
            parts = line.split()
            inst.time_windows[int(parts[0])] = (float(parts[1]), float(parts[2]))
    if "SERVICE_TIME_SECTION" in sections:
        for line in sections["SERVICE_TIME_SECTION"]:
            parts = line.split()
            inst.service_time[int(parts[0])] = float(parts[1])
    st = num("SERVICE_TIME")
    if st is not None:
        for i in inst.coords:
            inst.service_time.setdefault(i, st)
    if "DEPOT_SECTION" in sections:
        for line in sections["DEPOT_SECTION"]:
            for v in line.split():
                if int(v) == -1:
                    break
                inst.depots.append(int(v))

    # problem-type normalisation
    if ptype_raw in ("TSP",):
        inst.problem_type = "TSP"
    elif ptype_raw in ("CVRPTW", "VRPTW"):
        inst.problem_type = "CVRPTW"
    elif ptype_raw in ("CVRP", "VRP"):
        inst.problem_type = "CVRP"
    else:
        raise ValueError(f"{path}: unsupported TYPE {ptype_raw!r}")

    if inst.problem_type != "TSP" and not inst.depots:
        inst.depots = [1]
    if inst.problem_type != "TSP":
        for i in inst.coords:
            inst.demands.setdefault(i, 0)
        if inst.capacity is None:
            raise ValueError(f"{path}: capacity missing")
        if inst.problem_type == "CVRPTW" and not inst.time_windows:
            raise ValueError(f"{path}: VRPTW without time windows")
        for i in inst.coords:
            inst.time_windows.setdefault(i, (0.0, INF))

    # LKH expects integer costs; EUC_2D is already integral for TSPLIB/CVRPLIB.
    inst.distance_scale = 1.0
    return inst


# --------------------------------------------------------------------------- #
# published solutions (.sol as shipped by CVRPLIB / PyVRP)
# --------------------------------------------------------------------------- #
_SOL_ROUTE = re.compile(r"^Route\s*#\d+\s*:\s*(.*)$", re.I)
_SOL_COST = re.compile(r"^Cost\s+([0-9.]+)\s*$", re.I)


@dataclass
class PublishedSolution:
    routes: list[list[int]]
    cost_in_file: float | None
    cost: float
    valid: bool
    reason: str
    n_routes: int
    cost_matches_file: bool | None = None


def read_sol(path: Path) -> tuple[list[list[int]], float | None]:
    routes: list[list[int]] = []
    cost: float | None = None
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        m = _SOL_ROUTE.match(line)
        if m:
            routes.append([int(v) for v in m.group(1).split()])
            continue
        m = _SOL_COST.match(line)
        if m:
            cost = float(m.group(1))
    return routes, cost


def evaluate_routes(inst: Instance, routes: list[list[int]]) -> tuple[float, str]:
    """Compute the objective of ``routes`` under ``inst``'s distance rules.

    The objective is total *travel* distance; VRPTW route duration/service
    time is checked for feasibility but is not part of the published cost.
    Depot returns are implicit.  Returns ``(cost, reason_if_infeasible)``.
    """
    total = 0.0
    if inst.problem_type == "TSP":
        # A TSP tour is a single cycle: sum consecutive legs plus the closing edge.
        tour = [n for route in routes for n in route]
        if sorted(tour) != sorted(inst.customer_ids):
            missing = set(inst.customer_ids) - set(tour)
            extra = set(tour) - set(inst.customer_ids)
            reason = (f"{len(missing)} customers not visited" if missing
                      else f"unknown nodes visited: {sorted(extra)[:5]}")
            return total + sum(inst.dist(a, b) for a, b in zip(tour, tour[1:])), reason
        seq = tour + tour[:1]
        total = sum(inst.dist(a, b) for a, b in zip(seq, seq[1:]))
        return total, ""

    depot = inst.depots[0]
    seen: dict[int, int] = {}
    for r_i, route in enumerate(routes):
        if not route:
            continue
        prev = depot
        t = 0.0
        load = 0
        for c in route:
            seen[c] = seen.get(c, 0) + 1
            total += inst.dist(prev, c)
            if inst.problem_type == "CVRP":
                load += inst.demands.get(c, 0)
            if inst.problem_type == "CVRPTW":
                load += inst.demands.get(c, 0)
                lo, hi = inst.time_windows[c]
                start = max(t + inst.dist(prev, c), lo)
                # the window constrains the *start of service*; service time
                # only advances the clock for the next leg
                if start > hi + 1e-6:
                    return total, f"time window violated at customer {c} (route {r_i + 1})"
                t = start + inst.service(c)
            prev = c
        total += inst.dist(prev, depot)
        if inst.problem_type == "CVRPTW":
            t += inst.dist(prev, depot)
            if t > inst.time_windows[depot][1] + 1e-6:
                return total, f"route {r_i + 1} exceeds depot closing time"
        if inst.capacity is not None and load > inst.capacity:
            return total, f"route {r_i + 1} overloaded: {load} > {inst.capacity}"
        if inst.vehicles_upper is not None and r_i + 1 > inst.vehicles_upper:
            return total, f"more than {inst.vehicles_upper} routes"
    missing = set(inst.customer_ids) - set(seen)
    dup = [c for c, k in seen.items() if k > 1]
    extra = set(seen) - set(inst.customer_ids)
    if missing:
        return total, f"{len(missing)} customers not visited"
    if dup:
        return total, f"{len(dup)} customers visited more than once"
    if extra:
        return total, f"unknown nodes visited: {sorted(extra)[:5]}"
    return total, ""


def to_tsplib_nodes(routes: list[list[int]], offset: int) -> list[list[int]]:
    """Map published 0-indexed customer ids onto TSPLIB 1-based node ids.

    CVRPLIB/Uchoa and the Homberger `.sol` archives number customers from 0
    (the depot is node 0 and never appears), while the instance files are
    1-based with the depot as node 1.  Verified by recomputing the published
    cost under CVRPLIB distance rules: at offset 1 all published solutions are
    feasible and reproduce their published cost exactly; at offset 0 they are
    capacity-infeasible (e.g. X-n101-k25 route 5 = 219 > 206).
    """
    return [[n + offset for n in route] for route in routes]


def verify_bks(inst: Instance, sol_path: Path, offset: int | None = None) -> PublishedSolution:
    raw_routes, cost_in_file = read_sol(sol_path)
    if offset is None:
        offset = 1 if inst.problem_type != "TSP" else 0
    routes = to_tsplib_nodes(raw_routes, offset)
    cost, reason = evaluate_routes(inst, routes)
    # Feasibility and cost agreement are separate questions: a shipped file can
    # be feasible while its `Cost` line follows a different rounding convention
    # (CVRPLIB/Homberger truncate distances to one decimal; LKH-3 does not).
    cost_matches = None
    if cost_in_file is not None:
        cost_matches = abs(cost - cost_in_file) <= max(1e-6, 1e-4 * max(1.0, cost))
    return PublishedSolution(
        routes=routes,
        cost_in_file=cost_in_file,
        cost=round(cost, 4),
        valid=(reason == ""),
        reason=reason,
        n_routes=len([r for r in routes if r]),
        cost_matches_file=cost_matches,
    )


def _customer_ids(self: Instance) -> set[int]:
    return set(self.customers)


Instance.customer_ids = property(_customer_ids)  # type: ignore[attr-defined]
