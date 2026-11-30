"""Chord progressions as trajectories of a latent phase.

Model
-----
A scale of n = 7 degrees is fixed (itself the projection of 7 even points onto
Z_12). A chord of k = 3 notes is the projection onto the degrees Z_7 of k
evenly spaced latent points,

    X(theta) = { floor(theta + j * 7/3 + 1/2) mod 7 : j = 0, 1, 2 }.

Shifting theta by 7/3 permutes the points, so X lives on the circle
theta in R / (7/3) Z. Over one period the three points cross 3 * 7/3 = 7
half-integers; the circle is cut into 7 cells, indexed by

    c(theta) = floor(3 theta + 3/2) mod 7          (c = 0: the chord {0, 2, 4})

and the chord of cell c is built in scale-thirds on the root degree

    r(c) = 5 c mod 7,       c(r) = 3 r mod 7.

Crossing one cell boundary changes one element of X by one degree.

A progression is a sequence of cells c_0, ..., c_m. Its steps are the
representatives Delta c in {-3, ..., 3} of c_{i+1} - c_i, its lift the
partial sums, and its winding number w = (sum of steps) / 7.

The cells split into three arcs, A = {6, 0, 1}, B = {2, 3}, C = {4, 5}; a path
that visits A, B, C and returns to A in the + direction has w = +1.

Traditional reading (see the "dictionary" at the end of the website chapter):
cell c <-> Roman numeral of root r(c); |Delta c| = 1, 2, 3 <-> root motion by a
third, a fifth, a second; arcs A, B, C <-> tonic, subdominant, dominant.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .grid import even_latent, project

N_DEG = 7
ARCS = {6: "A", 0: "A", 1: "A", 2: "B", 3: "B", 4: "C", 5: "C"}
# dictionary to traditional music theory (major key), indexed by ROOT degree
ROMAN_MAJOR = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
FUNCTION_NAME = {"A": "tonic", "B": "subdominant", "C": "dominant"}


def chord(theta: float, k: int = 3, n: int = N_DEG) -> list[int]:
    """X(theta): the degrees hit by k evenly spaced latent points of phase theta."""
    return sorted(project(even_latent(k, n, theta), n).grid.tolist())


def cell(theta: float) -> int:
    """Cell index of a triad's latent phase (k = 3, n = 7)."""
    return int(np.floor(3 * theta + 1.5)) % N_DEG


def cell_centre(c: float) -> float:
    """theta at the centre of cell c (c may be a lifted integer)."""
    return (c - 1) / 3


def root_of_cell(c: int) -> int:
    return (5 * c) % N_DEG


def cell_of_root(r: int) -> int:
    return (3 * r) % N_DEG


def stacked_root(degrees, n: int = N_DEG) -> int | None:
    """Root of a set built in stacked scale-thirds, or None."""
    ds = set(degrees)
    k = len(ds)
    for r in ds:
        if ds == {(r + 2 * j) % n for j in range(k)}:
            return r
    return None


def chord_cycle(k: int = 3, n: int = N_DEG) -> list[tuple[int, ...]]:
    """Distinct chords met as theta increases over one period n/k (exact:
    the chord changes only when a latent point crosses a half-integer)."""
    period = n / k
    events = sorted({(m + 0.5 - j * n / k) % period for j in range(k) for m in range(n)})
    probes = [(a + b) / 2 for a, b in zip(events, events[1:] + [events[0] + period])]
    seq: list[tuple[int, ...]] = []
    for th in probes:
        s = tuple(chord(th, k, n))
        if not seq or seq[-1] != s:
            seq.append(s)
    if len(seq) > 1 and seq[0] == seq[-1]:
        seq.pop()
    return seq


@dataclass
class Trajectory:
    cells: list[int]  # c_i in Z_7
    steps: list[int]  # Delta c in {-3..3}

    @property
    def lift(self) -> list[int]:
        out = [self.cells[0]]
        for s in self.steps:
            out.append(out[-1] + s)
        return out

    @property
    def winding(self) -> float:
        return sum(self.steps) / N_DEG

    @property
    def arcs(self) -> list[str]:
        return [ARCS[c] for c in self.cells]

    # ---- dictionary to traditional music theory
    @property
    def roots(self) -> list[int]:
        return [root_of_cell(c) for c in self.cells]

    @property
    def roman(self) -> list[str]:
        return [ROMAN_MAJOR[r] for r in self.roots]

    @property
    def functions(self) -> list[str]:
        """Traditional names of the arcs: T (tonic), S (subdominant), D (dominant)."""
        return [{"A": "T", "B": "S", "C": "D"}[a] for a in self.arcs]


def steps_of(cells) -> list[int]:
    out = []
    for a, b in zip(cells, cells[1:]):
        d = (b - a) % N_DEG
        out.append(d - N_DEG if d > N_DEG / 2 else d)
    return out


def trajectory_cells(cells) -> Trajectory:
    cells = [int(c) % N_DEG for c in cells]
    return Trajectory(cells, steps_of(cells))


def trajectory(chords) -> Trajectory:
    """Trajectory from root degrees (0 = tonic) or major-key Roman numerals
    (the traditional input, translated to cells)."""
    roots = [ROMAN_MAJOR.index(c) if isinstance(c, str) else int(c) % N_DEG for c in chords]
    return trajectory_cells([cell_of_root(r) for r in roots])


def latent_path(traj: Trajectory, samples_per_chord: int = 32) -> np.ndarray:
    """Continuous theta(t) through the centres of the successive cells (linear
    moves on the lift): transformations happen in the latent, the projection
    (which chord sounds) is taken at the end."""
    th = [cell_centre(c) for c in traj.lift]
    out = []
    for a, b in zip(th, th[1:]):
        out.extend(np.linspace(a, b, samples_per_chord, endpoint=False))
    out.append(th[-1])
    return np.array(out)
