"""Neutral-start control for probe_kick_locality.py (audit AUD-V-6-001).

A nearest-neighbour tour from node 0 -- self-contained, no RNG, no reference
tour.  Deliberately NOT run through a descent step before kicking: the
controlled variable is the *cover* of the tour construction, not its quality
(see the NN rows of data/probe_kick_locality_nn.tsv).
"""
import numpy as np


def nn_tour(D):
    n = D.shape[0]
    unvisited = np.ones(n, dtype=bool)
    tour = [0]
    unvisited[0] = False
    for _ in range(n - 1):
        last = tour[-1]
        row = np.where(unvisited, D[last], np.iinfo(np.int64).max)
        nxt = int(np.argmin(row))
        tour.append(nxt)
        unvisited[nxt] = False
    return tour
