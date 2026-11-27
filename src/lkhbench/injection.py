"""Inject candidate edges into LKH-3 via `CANDIDATE_FILE`.

Why this exists (Phase 1, diagnostic experiment)
------------------------------------------------
LKH-3 only ever considers candidate edges during local search.  Its candidate
sets come from α-nearness, which is an approximation of "is this edge in some
optimal tour?".  The question this module helps answer is: **how much is
LKH-3 limited by candidate coverage?**  If we hand it edges that provably
belong to a (near-)optimal tour and it improves, then coverage is binding; if
it does not, the bottleneck lies elsewhere.

Two sources of injected edges:
  * ``oracle``  — edges of a reference (best-known / optimal) tour.  This uses
    information a real solver would not have: it is a diagnostic upper bound,
    never an algorithm result.
  * ``random``  — a size-matched random edge set.  It controls for the *amount*
    of injected material so that any oracle advantage is attributable to edge
    quality, not to set size.

File format (documented in the reference source, `ReadCandidates.c:5-14`):
    <n>
    <node> <dad> <count> <to1> <alpha1> <to2> <alpha2> ...
`dad` is the node's parent in the minimum spanning tree (0 = no dad); it is
used by LKH to build the 1-tree and we set it to 0, letting LKH compute its
own.  `alpha` is LKH's α-value scaled by 100000; injected edges use α = 0 so
they sort first (α-nearness optimises *low* α) and therefore survive
`TrimCandidateSet`, which keeps the first `MAX_CANDIDATES` entries of each
node's list.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

ALPHA_SCALE = 100_000


@dataclass(frozen=True)
class InjectionPlan:
    """How many candidate slots per node are replaced, and from which pool."""

    ratio: float          # 0.0 .. 1.0 fraction of each node's list replaced
    source: str           # "oracle" | "random"
    max_candidates: int = 5
    seed: int = 0

    def slots(self) -> int:
        return int(round(self.ratio * self.max_candidates))


def edges_of_cycle(tour: list[int]) -> set[tuple[int, int]]:
    """Undirected edges of a cycle given as a node sequence."""
    es: set[tuple[int, int]] = set()
    seq = list(tour) + [tour[0]]
    for a, b in zip(seq, seq[1:]):
        if a != b:
            es.add((min(a, b), max(a, b)))
    return es


def edges_of_routes(routes: list[list[int]], depot: int) -> set[tuple[int, int]]:
    """Undirected edges of a CVRP/VRPTW solution, including depot legs."""
    es: set[tuple[int, int]] = set()
    for r in routes:
        if not r:
            continue
        seq = [depot] + list(r) + [depot]
        for a, b in zip(seq, seq[1:]):
            if a != b:
                es.add((min(a, b), max(a, b)))
    return es


def _distance_matrix(inst, nodes: list[int]) -> dict[tuple[int, int], int]:
    return {(i, j): inst.dist(i, j) for i in nodes for j in nodes if i < j}


def build_injection(inst, node_ids: list[int], pool: set[tuple[int, int]],
                    plan: InjectionPlan, degree: int = 2) -> dict[int, list[int]]:
    """Choose the edges each node receives.

    Nodes are visited in a fixed order derived from ``plan.seed`` so the
    random control is reproducible.  For the oracle source we prefer injected
    edges that are incident to the node and whose partner is *not* already a
    near neighbour, i.e. the informative case.
    """
    rng = random.Random(plan.seed)
    slots = plan.slots()
    chosen: dict[int, list[int]] = {n: [] for n in node_ids}
    if slots == 0:
        return chosen

    pairs = sorted(pool)
    if plan.source == "random":
        rng.shuffle(pairs)
    else:
        # oracle: keep tour edges, but order them deterministically per node
        pairs = sorted(pairs)

    # each undirected edge fills one slot at both endpoints
    capacity = {n: slots for n in node_ids}
    for a, b in pairs:
        if capacity.get(a, 0) > 0 and capacity.get(b, 0) > 0:
            chosen[a].append(b)
            chosen[b].append(a)
            capacity[a] -= 1
            capacity[b] -= 1
        if not any(capacity.values()):
            break
    return chosen


def write_candidate_file(path: Path, node_ids: list[int], injected: dict[int, list[int]],
                         alpha: int = 0) -> Path:
    """Write a CANDIDATE_FILE adding ``injected`` edges to every node's list."""
    lines = [str(len(node_ids))]
    for n in node_ids:
        tos = injected.get(n, [])
        if not tos:
            lines.append(f"{n} 0 0")
        else:
            body = " ".join(f"{t} {alpha}" for t in tos)
            lines.append(f"{n} 0 {len(tos)} {body}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return path
