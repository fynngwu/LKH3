"""Candidate-set landscapes: 3-opt moves restricted to edges joining a city to
one of its `k` nearest neighbours (the LKH DESIGNS/LK variant).

Neighbour list: for each city, the `k` nearest cities (ties by index).  A 3-opt
move is *enumerated by cut shape* and kept only if all three new edges are in
the candidate set; the original cut edges must not be required to be candidates
(LKH's alpha-nearness list is not symmetric-complete, and requiring it would make
the move set a subset of a directed restriction).
"""
import engine3 as E


def knn_lists(D, k):
    n = len(D)
    out = []
    for i in range(n):
        order = sorted([j for j in range(n) if j != i], key=lambda j: (D[i][j], j))
        out.append(order[:k])
    return out


def cand_edge_lists(seq, shape, rb, rc, sw):
    """The three new edges of the reconnection, as unordered pairs."""
    n = len(seq)
    i, j, k = shape
    lenA, lenB = j - i, k - j
    lenC = i + n - k
    # positions of the four cut points on the *reading*
    # arcs: A (len lenA), B (len lenB, maybe reversed), C (len lenC, maybe reversed)
    # reading start offsets
    if sw:
        starts = (0, lenA, lenA + lenC)
        lens = (lenA, lenC, lenB)
        flips = (0, 1 if rc else 0, 1 if rb else 0)
    else:
        starts = (0, lenA, lenA + lenB)
        lens = (lenA, lenB, lenC)
        flips = (0, 1 if rb else 0, 1 if rc else 0)
    # end points of each arc in the reading
    ends = [starts[q] + lens[q] - 1 for q in range(3)]
    def pos2vert(p):
        for arc in range(3):
            if starts[arc] <= p <= ends[arc]:
                off = p - starts[arc]
                if flips[arc]:
                    off = lens[arc] - 1 - off
                # arc source start in the original cycle
                base = (i, j, k)[arc]
                return seq[(base + off) % n]
        raise RuntimeError("bad position")
    edges = []
    # joins at the arc boundaries: (end of arc in reading, start of next)
    for arc in range(3):
        nxt = (arc + 1) % 3
        a = pos2vert(ends[arc])
        b = pos2vert(starts[nxt])
        edges.append((a, b) if a <= b else (b, a))
    # closing edge from the end of the last arc to the start of the first
    a = pos2vert(ends[2])
    b = pos2vert(starts[0])
    edges.append((a, b) if a <= b else (b, a))
    return edges[1:4]


def allowed_keys(tour, klist, k):
    n = len(tour)
    ok = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in klist[i]:
            ok[i][j] = 1
            ok[j][i] = 1
    out = {}
    for shape in E.cut_shapes(n):
        for fi in range(len(E.REST)):
            rb, rc, sw = E.REST[fi]
            nw = cand_edge_lists(tour, shape, rb, rc, sw)
            good = 1
            for (a, b) in nw:
                if not ok[a][b]:
                    good = 0
            if good:
                out[E.reconnection_key(tour, shape, rb, rc, sw)] = 1
    return out
