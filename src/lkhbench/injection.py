"""Inject candidate edges into LKH-3, correctly.

Why this module exists (Phase 1, diagnostic experiment)
------------------------------------------------------
LKH-3 only ever considers candidate edges during local search, so if α-nearness
misses the edges of an optimal tour then no amount of search recovers them.

**Critical mechanism (found the hard way).** Supplying `CANDIDATE_FILE` alone
does *not* inject edges on the default path. `CreateCandidateSet` reads the
file, then runs `Ascent()` and finally `GenerateCandidates()`, which rebuilds
each node's list from the α-values — silently discarding everything read
(`CreateCandidateSet.c:74-84,143-148`). Our first injection experiment was
therefore a no-op for both TSP and CVRP: every arm, including a deliberately
pathological one, returned byte-identical objectives and timings.

The supported injection path is:

1. run once with `PI_FILE` pointing at a *new* file, which makes LKH write its
   ascent penalties (α-scaled Pi values);
2. run again with that `PI_FILE` present **and** a `CANDIDATE_FILE`.  LKH then
   skips the ascent (`ReadPenalties()` succeeds) and takes the branch
   `else if ((CandidatesRead = ReadCandidates(...)) ...) { AddTourCandidates();
   ...; goto End_CreateCandidateSet; }` (`CreateCandidateSet.c:85-91`), so the
   candidate set that reaches local search is exactly the file's content.

Because step 2 skips the ascent, *both* arms (baseline and injected) must go
through `PI_FILE`, otherwise the comparison would confound injection with
skipping the ascent.

Two sources of injected edges:
  * ``oracle``  — edges of a reference (best-known) solution.  Diagnostic upper
    bound only: it uses information a real solver would not have.
  * ``random``  — size-matched edges drawn from non-reference pairs, so that any
    oracle advantage is attributable to edge *quality*, not to set size.

File formats (documented in the reference source):
  * CANDIDATE_FILE (`ReadCandidates.c:5-14`): first line = LKH's **internal**
    dimension (routing: ``n + S - 1``); then
    ``<node> <dad> <count> <to> <alpha> ...``.  α is scaled by 100000; injected
    edges use α = 0 so they sort first and survive `TrimCandidateSet`, which
    keeps the first `MAX_CANDIDATES` entries.
  * PI_FILE (`ReadParameters.c:276-289`): ``<dimension>`` then
    ``<node> <pi>`` lines, terminated by ``-1`` / ``EOF``.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

ALPHA_SCALE = 100_000


@dataclass(frozen=True)
class InjectionPlan:
    """How many candidate slots per node are replaced, and from which pool."""

    ratio: float
    source: str          # "oracle" | "random"
    max_candidates: int = 5
    seed: int = 0

    def slots(self) -> int:
        return int(round(self.ratio * self.max_candidates))


@dataclass
class CandidateSet:
    """LKH's per-node candidate list, preserving entry order (= α order)."""

    dimension: int
    dad: dict[int, int]
    entries: dict[int, list[tuple[int, int]]]   # node -> [(to, alpha)]

    def as_undirected(self) -> set[tuple[int, int]]:
        return {(min(a, b), max(a, b)) for a, nbs in self.entries.items() for b, _ in nbs}


def read_candidate_file(path: Path) -> CandidateSet:
    raw = [t for t in Path(path).read_text().split()]
    dim, i = int(raw[0]), 1
    dad: dict[int, int] = {}
    entries: dict[int, list[tuple[int, int]]] = {}
    while i + 2 < len(raw):
        try:
            node, d, cnt = int(raw[i]), int(raw[i + 1]), int(raw[i + 2])
        except ValueError:
            break
        i += 3
        nbs = []
        for _ in range(cnt):
            nbs.append((int(raw[i]), int(raw[i + 1])))
            i += 2
        dad[node] = d
        entries[node] = nbs
    return CandidateSet(dim, dad, entries)


def write_candidate_file(path: Path, cs: CandidateSet) -> Path:
    lines = [str(cs.dimension)]
    for node in sorted(cs.entries):
        nbs = cs.entries[node]
        body = " ".join(f"{t} {a}" for t, a in nbs)
        lines.append(f"{node} {cs.dad.get(node, 0)} {len(nbs)} {body}".rstrip())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    return path


def inject(cs: CandidateSet, pool: set[tuple[int, int]], plan: InjectionPlan,
           nodes: list[int] | None = None) -> CandidateSet:
    """Replace the first ``slots`` entries of each node's list with ``pool`` edges.

    For ``source="random"`` the pool must already exclude reference edges.
    Replacement (not appending) keeps the per-node count at ``MAX_CANDIDATES``,
    so the comparison isolates edge *quality* at constant candidate count.
    """
    rng = random.Random(plan.seed)
    slots = plan.slots()
    out = CandidateSet(cs.dimension, dict(cs.dad), {n: list(v) for n, v in cs.entries.items()})
    if slots == 0:
        return out
    pairs = sorted(pool)
    if plan.source == "random":
        rng.shuffle(pairs)
    incident: dict[int, list[int]] = {n: [] for n in out.entries}
    for a, b in pairs:
        incident.setdefault(a, []).append(b)
        incident.setdefault(b, []).append(a)
    for n, inc in incident.items():
        if n not in out.entries or not inc:
            continue
        old = out.entries[n]
        keep = old[slots:]
        # An injected edge is only *usable* if its partner is not already in the
        # kept part (LKH's AddCandidate ignores duplicates), and a routing
        # reference solution provides few distinct partners per node.  To keep
        # the comparison at constant candidate count, top up from the replaced
        # entries until the list is back to its original length.
        ref_added: list[tuple[int, int]] = []
        seen = {t for t, _ in keep}
        for t in inc:
            if len(ref_added) == slots:
                break
            if t not in seen:
                ref_added.append((t, 0))
                seen.add(t)
        topup: list[tuple[int, int]] = []
        if len(ref_added) < slots:
            taken_seen = set(seen)
            for entry in old:
                if len(ref_added) + len(topup) == slots:
                    break
                if entry[0] not in taken_seen:
                    topup.append(entry)
                    taken_seen.add(entry[0])
        added = ref_added + topup
        # Order matters: TrimCandidateSet keeps the first entries, so the
        # reference edges must lead.  Top-up entries (used only when a node has
        # fewer distinct reference partners than slots) follow them, keeping
        # their original alpha.
        taken = {t for t, _ in added}
        out.entries[n] = added + [e for e in keep if e[0] not in taken]
    return out


def edges_of_cycle(tour: list[int]) -> set[tuple[int, int]]:
    es: set[tuple[int, int]] = set()
    seq = list(tour) + [tour[0]]
    for a, b in zip(seq, seq[1:]):
        if a != b:
            es.add((min(a, b), max(a, b)))
    return es


def edges_of_routes(routes: list[list[int]], depot: int) -> set[tuple[int, int]]:
    es: set[tuple[int, int]] = set()
    for r in routes:
        if not r:
            continue
        seq = [depot] + list(r) + [depot]
        for a, b in zip(seq, seq[1:]):
            if a != b:
                es.add((min(a, b), max(a, b)))
    return es


def lkh_internal_dimension(inst, salesmen: int | None = None) -> int:
    """The dimension LKH validates a CANDIDATE_FILE header against.

    Routing problems add depot copies: with ``S = max(1, ceil(total_demand /
    capacity))`` the observed dump header is ``n + S - 1`` (125 for X-n101-k25).
    """
    if inst.problem_type == "TSP":
        return inst.n
    s = salesmen
    if s is None:
        total = sum(inst.demands.get(c, 0) for c in inst.customers)
        cap = inst.capacity or 1
        s = max(1, -(-total // cap))
    return inst.n + s - 1
