"""Fleet-size semantics for CVRP / VRPTW.

What LKH-3 actually does (ReadProblem.c, official 3.0.6 and the ProvideQ copy
agree to the byte on this function):

* ``VEHICLES : K`` in the instance file, or ``VEHICLES = K`` / ``SALESMEN = K``
  in the parameter file, fixes the number of routes **for the whole search**.
  The value is turned into a multiple-TSP tour of ``n + K - 1`` nodes before
  local search starts (``MTSP2TSP``), and no move can change ``K``.  The
  parameter file wins over the instance file (ReadParameters overrides what
  ReadProblem stored).
* If no vehicle count is given, LKH sets ``Salesmen = ceil(TotalDemand /
  Capacity)`` -- the *minimum* fleet -- and then errors out if that is
  impossible (ReadProblem.c:513-534).
* The CVRP excess penalty is a **sum of demand overflows**, per route:
  ``P += DemandSum - Capacity`` when ``DemandSum > Capacity``
  (Penalty_CVRP.c).  It is not the number of overloaded routes.

Consequence, and the Phase 2 Gate 0 finding: an instance whose demand is an
exact multiple of the capacity is *tight* at ``K_min``.  At that fleet size the
penalty can only reach zero if every route is packed perfectly, which is far
harder than routing.  The Uchoa X instances are generated to be tight at the
number of vehicles in their name (X-n101-**k25**), so ``K_min`` is the floor,
not the fleet size to optimise with.

This module makes the choice explicit and records it in every parameter file.
"""
from __future__ import annotations

import math

from .instances import Instance

# Target capacity slack on top of the minimum fleet, as a fraction of the total
# capacity.  Phase 2 Gate 0 calibration (reports/phase2-gate0.md §3.5): every
# published best-known Uchoa solution leaves 2.6-4.3 % slack over its own fleet,
# and the benchmark's own solutions use K_min or K_min + 1.  At zero slack a
# tight instance (X-n101-k25 has 3/5356 units) needs a perfect bin packing
# first.  A 5 % target reaches the benchmark's own operating point on every
# instance we measured, differs from LKH's default inference on 4 of the 7
# routing instances, and is recorded per cell so a result can never be read
# without its fleet.
DEFAULT_SLACK_FRACTION = 0.05


def customer_demand(inst: Instance) -> int:
    """Total demand of the customers (depots excluded by definition)."""
    depots = set(inst.depots)
    return sum(int(inst.demands.get(i, 0)) for i in inst.coords if i not in depots)


def min_vehicles(total_demand: int, capacity: int) -> int:
    """Smallest fleet that can serve ``total_demand``: ``ceil(demand/capacity)``."""
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    return math.ceil(total_demand / capacity)


def vehicle_count(total_demand: int, capacity: int,
                  slack_fraction: float = DEFAULT_SLACK_FRACTION) -> int:
    """Fleet size to hand to LKH-3: the smallest fleet whose slack is at least
    ``slack_fraction`` of its total capacity (never below ``min_vehicles``)."""
    k_min = min_vehicles(total_demand, capacity)
    if k_min == 0:
        return 0
    k = k_min
    while k * capacity - total_demand < slack_fraction * k * capacity:
        k += 1
    return k


def demand_lower_bound_capacity(inst: Instance, k: int) -> int:
    """Total capacity available with ``k`` vehicles -- slack is the difference
    between this and the total customer demand."""
    return k * int(inst.capacity)


def slack(inst: Instance, k: int) -> int:
    """Capacity units unused when ``k`` vehicles carry all demand."""
    return demand_lower_bound_capacity(inst, k) - customer_demand(inst)


def fleet_for(inst: Instance, slack_fraction: float | None = None) -> int | None:
    """Fleet size the harness should request for ``inst`` (``None`` for TSP)."""
    if inst.capacity is None or inst.problem_type == "TSP":
        return None
    frac = DEFAULT_SLACK_FRACTION if slack_fraction is None else slack_fraction
    return vehicle_count(customer_demand(inst), inst.capacity, frac)


def describe(inst: Instance, k: int | None) -> dict:
    """Auditable record of the fleet decision, stored next to every routing cell."""
    if k is None or inst.capacity is None:
        return {"vehicles": None}
    total = customer_demand(inst)
    return {
        "vehicles": k,
        "capacity": inst.capacity,
        "total_customer_demand": total,
        "min_vehicles": min_vehicles(total, inst.capacity),
        "capacity_slack": demand_lower_bound_capacity(inst, k) - total,
        "slack_fraction": (demand_lower_bound_capacity(inst, k) - total)
        / max(1, demand_lower_bound_capacity(inst, k)),
        "rule": f"slack >= {DEFAULT_SLACK_FRACTION:.0%} of total capacity",
    }
