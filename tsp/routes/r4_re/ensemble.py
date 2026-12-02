"""Tour-ensemble analysis for route RE (Round 4).

Given a set of tours for one instance, compute

* the difference of *every pair* of tours: k-opt distance |A\\B|, number of
  degree-4 vertices z, number of alternating cycles of the **canonical** cycle
  decomposition (i.e. the decomposition into vertex-disjoint simple alternating
  cycles of the symmetric difference, which is unique whenever D is 2-regular;
  when D has degree-4 vertices we report both `n_cyc_forced` = # components of
  the support with degree 2 only, and `n_trail` from altstruct's deterministic
  transition system, and we flag `has_deg4`), and the cost gap decomposition
  into per-cycle gains;

* the **backbone**: edges present in all tours of the set (or in a fraction
  >= theta), and for pr1002-class instances where LKH is optimal the
  comparison of backbone membership with the reference optimum.

Reference tours are OFFLINE research instruments.
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tsp.mathtools import tourio   # noqa: E402


def edge_set(tour):
    n = len(tour)
    return frozenset((min(tour[i], tour[(i + 1) % n]), max(tour[i], tour[(i + 1) % n])) for i in range(n))


def diff_structure(tour_a, tour_b, D=None):
    """Structure of D = A \\ B (edges of A not in B)."""
    EA, EB = edge_set(tour_a), edge_set(tour_b)
    Da, Db = EA - EB, EB - EA
    kd = len(Da)
    # support of symmetric difference
    adj = {}
    for a, b in itertools.chain(Da, Db):
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    degs = {v: len(ns) for v, ns in adj.items()}
    z = sum(1 for v in degs if degs[v] == 4)
    # simple alternating cycles = components that are 2-regular
    seen = set()
    ncyc = 0
    cyc_sizes = []
    cyc_edge_sets = []
    for v in adj:
        if v in seen:
            continue
        stack, comp = [v], []
        seen.add(v)
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if all(degs[u] == 2 for u in comp):
            ncyc += 1
            cyc_sizes.append(len(comp))
            es = set()
            for a, b in itertools.chain(Da, Db):
                if a in set(comp):
                    es.add((min(a, b), max(a, b)))
            cyc_edge_sets.append(es)
    return {
        "k_dist": kd, "sd": len(Da) + len(Db), "z": z, "n_components": None,
        "n_cyc_simple": ncyc, "cyc_vertex_sizes": cyc_sizes,
        "cyc_edge_sets": cyc_edge_sets, "Da": Da, "Db": Db, "degs": degs,
    }


def cycle_gains(cyc_edge_sets, Da, costs):
    """Per-cycle gain = sum(b edges) - sum(a edges); sum over cycles = c(B)-c(A)."""
    out = []
    for es in cyc_edge_sets:
        g = 0
        for (a, b) in es:
            if (a, b) in Da:
                g -= costs[a, b]
            else:
                g += costs[a, b]
        out.append(g)
    return out


class Ensemble:
    """Tours for one instance: dict label -> tour (0-based)."""

    def __init__(self, inst, tours, costs=None):
        self.inst = inst
        self.tours = tours
        self.D = tourio.distance_matrix(inst) if costs is None else costs
        self.cost = {k: tourio.tour_cost(self.D, t) for k, t in tours.items()}
        self.edges = {k: edge_set(t) for k, t in tours.items()}

    def pairwise(self, labels=None):
        labs = labels or list(self.tours)
        rows = []
        for a, b in itertools.combinations(labs, 2):
            if a == b:
                continue
            st = diff_structure(self.tours[a], self.tours[b])
            g = cycle_gains(st["cyc_edge_sets"], st["Da"], self.D)
            rows.append({
                "a": a, "b": b, "k": st["k_dist"], "z": st["z"],
                "n_cyc": st["n_cyc_simple"], "cyc_sizes": st["cyc_vertex_sizes"],
                "gains": g,
                "gap": self.cost[a] - self.cost[b],
                "gain_sum": int(sum(g)),
            })
        return rows

    def backbone(self, theta=1.0, labels=None):
        """Edges present in a fraction >= theta of the tours."""
        labs = labels or list(self.tours)
        cnt = {}
        for k in labs:
            for e in self.edges[k]:
                cnt[e] = cnt.get(e, 0) + 1
        thr = theta * len(labs)
        return {e for e, c in cnt.items() if c >= thr}, cnt
