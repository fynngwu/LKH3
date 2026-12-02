"""Exact-integer fixed-price rooted 1-tree forcing with LIFO rollback.

Complete simple undirected graph, canonical edges (i, j) with i < j. Supply
transformed weights c(i,j) + pi[i] + pi[j] and offset 2*sum(pi). A force is
about membership in the *final* edge set, not a transient move or candidate.
This is a research instrument, not an LKH hook or an evaluated solver.
"""

from collections.abc import Mapping
from itertools import combinations

Edge = tuple[int, int]


class RootedForcing:
    """Maintain a minimum rooted 1-tree extending the stack of forced edges.

    Initialization sorts the complete graph. An interior push scans at most
    the maintained tree; root pushes and pops use a constant number of set
    operations. No arbitrary deletions or changes of prices/root are supported.
    """

    def __init__(self, n: int, root: int, weights: Mapping[Edge, int], offset: int):
        if n < 3 or not 0 <= root < n or type(offset) is not int:
            raise ValueError("need n >= 3, a valid root and an integer offset")
        if len(weights) != n * (n - 1) // 2 or any(
            type(weights.get(e)) is not int for e in combinations(range(n), 2)
        ):
            raise ValueError("need all canonical edges with finite integer weights")
        self._weights = dict(weights)
        self._root = root
        self._offset = offset
        self._adj: list[set[int]] = [set() for _ in range(n)]
        self._root_pair: set[Edge] = set()
        self._forced: set[Edge] = set()
        self._history: list[tuple[Edge, Edge | None]] = []
        self._cost = 0

        parent = list(range(n))
        size = [1] * n

        def find(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for e in sorted(weights, key=self._edge_key):
            if root in e:
                if len(self._root_pair) < 2:
                    self._insert(e)
            else:
                u, v = map(find, e)
                if u != v:
                    if size[u] < size[v]:
                        u, v = v, u
                    parent[v] = u
                    size[u] += size[v]
                    self._insert(e)

    @property
    def bound(self) -> int:
        return self._cost - self._offset

    @property
    def selected(self) -> frozenset[Edge]:
        """Snapshot (linear); not needed to query the scalar bound."""
        return frozenset(self._root_pair).union(
            (u, v) for u, neighbors in enumerate(self._adj) for v in neighbors if u < v
        )

    @property
    def forced(self) -> frozenset[Edge]:
        return frozenset(self._forced)

    def _edge_key(self, e: Edge) -> tuple[int, Edge]:
        return self._weights[e], e

    def _insert(self, e: Edge) -> None:
        if self._root in e:
            self._root_pair.add(e)
        else:
            u, v = e
            self._adj[u].add(v)
            self._adj[v].add(u)
        self._cost += self._weights[e]

    def _remove(self, e: Edge) -> None:
        if self._root in e:
            self._root_pair.remove(e)
        else:
            u, v = e
            self._adj[u].remove(v)
            self._adj[v].remove(u)
        self._cost -= self._weights[e]

    def _path(self, start: int, end: int):
        parent = [-1] * len(self._adj)
        todo = [start]
        parent[start] = start
        while parent[end] == -1:
            u = todo.pop()  # connected: end is reachable in the maintained tree
            for v in self._adj[u]:
                if parent[v] == -1:
                    parent[v] = u
                    todo.append(v)
        while end != start:
            u = parent[end]
            yield (u, end) if u < end else (end, u)
            end = u

    def push(self, e: Edge) -> bool:
        """Force a new edge; on infeasibility return False and leave state intact."""
        if e not in self._weights or e in self._forced:
            raise ValueError("expected a canonical edge not already forced")
        u, v = e
        at_root = self._root in e
        present = e in self._root_pair if at_root else v in self._adj[u]
        dropped = None
        if not present:
            possible = self._root_pair if at_root else self._path(u, v)
            dropped = max(
                (g for g in possible if g not in self._forced),
                key=self._edge_key,
                default=None,
            )
            if dropped is None:
                return False
            self._remove(dropped)
            self._insert(e)
        self._forced.add(e)
        self._history.append((e, dropped))
        return True

    def pop(self) -> Edge:
        """Restore the precise prior minimum 1-tree and return the undone force."""
        e, dropped = self._history.pop()
        self._forced.remove(e)
        if dropped is not None:
            self._remove(e)
            self._insert(dropped)
        return e
