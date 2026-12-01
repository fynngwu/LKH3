"""R3 (struct-stats): python wrapper for the exact fixed-endpoint segment DP
(binary compiled from segdp.c) so that R2/R3 experiments share one exact tool.

A segment is an ordered list of vertex indices v0..v_{m-1}.  The endpoints v0 and
v_{m-1} are FIXED (their incident tour edges are unchanged); the m-2 interior
vertices may be permuted arbitrarily.  Returns the current path cost, the
optimal cost, the number of distinct optimal orderings (saturated) and one
optimal ordering.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np

BIN = Path("/tmp/r3/bin/segdp")
SOURCE = Path(__file__).resolve().parent / "segdp.c"


@dataclass
class SegResult:
    m: int
    cur: int
    opt: int
    n_opt: int
    perm: list[int]

    @property
    def gain(self) -> int:
        return self.cur - self.opt


def ensure_bin() -> Path:
    if not BIN.exists():
        BIN.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["cc", "-O2", "-o", str(BIN), str(SOURCE)], check=True)
    return BIN


def int_distances(P: np.ndarray) -> np.ndarray:
    """TSPLIB EUC_2D nint distance matrix for coordinates P (m,2)."""
    d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
    return np.rint(d).astype(np.int64)


def solve_segments(D: np.ndarray, segments: list[list[int]]) -> list[SegResult]:
    """D: full integer distance matrix (n,n); segments: list of vertex lists."""
    ensure_bin()
    parts = [str(len(segments))]
    for seg in segments:
        m = len(seg)
        parts.append(str(m))
        sub = D[np.ix_(seg, seg)]
        parts.append("\n".join(" ".join(map(str, row)) for row in sub))
    return _run(parts, segments)


def solve_segments_coords(P: np.ndarray, segments: list[list[int]]) -> list[SegResult]:
    """Memory-light variant: only the m*m segment distances are built."""
    ensure_bin()
    parts = [str(len(segments))]
    for seg in segments:
        m = len(seg)
        parts.append(str(m))
        sub = int_distances(P[np.asarray(seg)])
        parts.append("\n".join(" ".join(map(str, row)) for row in sub))
    return _run(parts, segments)


def _run(parts, segments) -> list[SegResult]:
    inp = "\n".join(parts) + "\n"
    out = subprocess.run([str(BIN)], input=inp, capture_output=True, text=True,
                         check=True).stdout
    res = []
    for line in out.splitlines():
        p = list(map(int, line.split()))
        m, cur, opt, nopt = p[0], p[1], p[2], p[3]
        perm = p[4:4 + m]
        res.append(SegResult(m, cur, opt, nopt, perm))
    assert len(res) == len(segments)
    return res
