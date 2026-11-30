"""Cyclic grids and the projection operator.

A *grid* is the cyclic group Z_n: n = 12 semitones in an octave, n = 16
sixteenth notes in a 4/4 bar, and so on. A *latent* structure is a set of real
positions on the continuous circle R/nZ. Projecting it sends every latent
position to a grid point (by default the nearest one).

The central example is the evenly spaced latent set

    x_j = phase + j * n / k,    j = 0, ..., k-1,

whose projection is a maximally even set: the Euclidean rhythms of Toussaint,
the diatonic and pentatonic scales, and the Clough-Douthett J-function when
the rule is ``floor``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

Rule = Literal["round", "floor", "ceil"]


def wrap(x, n: float) -> np.ndarray:
    """Map real values to the signed interval [-n/2, n/2) modulo n."""
    return np.mod(np.asarray(x, dtype=float) + n / 2, n) - n / 2


def quantize(x, rule: Rule = "round") -> np.ndarray:
    """Quantize real values to integers.

    ``round`` sends x to floor(x + 1/2), so ties go up. This is deterministic,
    unlike NumPy's round-half-to-even.
    """
    x = np.asarray(x, dtype=float)
    if rule == "round":
        q = np.floor(x + 0.5)
    elif rule == "floor":
        q = np.floor(x)
    elif rule == "ceil":
        q = np.ceil(x)
    else:
        raise ValueError(f"unknown rule {rule!r}")
    return q.astype(int)


@dataclass(frozen=True)
class Projection:
    """Result of projecting latent positions onto Z_n.

    Attributes
    ----------
    n : grid size.
    latent : latent positions, reduced to [0, n).
    grid : projected grid position of each latent point (may repeat).
    residual : latent - grid, wrapped to [-n/2, n/2). Its energy measures how
        far the latent structure is from the grid.
    """

    n: int
    latent: np.ndarray
    grid: np.ndarray
    residual: np.ndarray

    @property
    def onsets(self) -> np.ndarray:
        """Sorted distinct grid positions."""
        return np.unique(self.grid)

    @property
    def pattern(self) -> np.ndarray:
        """Binary vector of length n (1 where at least one point landed)."""
        p = np.zeros(self.n, dtype=int)
        p[self.grid] = 1
        return p

    @property
    def collisions(self) -> int:
        """Number of latent points lost because two landed on the same cell."""
        return len(self.grid) - len(self.onsets)

    @property
    def rms(self) -> float:
        """Root-mean-square residual, in grid steps."""
        if len(self.residual) == 0:
            return 0.0
        return float(np.sqrt(np.mean(self.residual**2)))


def project(latent, n: int, rule: Rule = "round") -> Projection:
    """Project latent positions on the circle R/nZ onto the grid Z_n."""
    x = np.mod(np.asarray(latent, dtype=float), n)
    q = np.mod(quantize(x, rule), n)
    return Projection(n=n, latent=x, grid=q, residual=wrap(x - q, n))


def even_latent(k: int, n: float, phase: float = 0.0) -> np.ndarray:
    """k evenly spaced latent positions on a circle of circumference n."""
    if k < 0:
        raise ValueError("k must be non-negative")
    return phase + np.arange(k) * n / k if k else np.zeros(0)


def maximally_even(k: int, n: int, phase: float = 0.0, rule: Rule = "round") -> np.ndarray:
    """Binary pattern obtained by projecting k evenly spaced points onto Z_n.

    With ``rule="floor"`` and ``phase=0`` this is the Clough-Douthett
    J-function floor(j n / k). Every choice of phase and rule gives a rotation
    of the same necklace when k <= n.
    """
    if not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n")
    return project(even_latent(k, n, phase), n, rule).pattern


def bjorklund(k: int, n: int) -> np.ndarray:
    """Euclidean rhythm E(k, n) computed with Bjorklund's algorithm.

    The algorithm repeatedly pairs the groups of onsets with the groups of
    rests, exactly as Euclid's algorithm repeatedly divides n by k. E(3, 8)
    gives x..x..x. (the tresillo).
    """
    if not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n")
    if k == 0:
        return np.zeros(n, dtype=int)
    groups = [[1] for _ in range(k)]
    rests = [[0] for _ in range(n - k)]
    while len(rests) > 1:
        m = min(len(groups), len(rests))
        paired = [groups[i] + rests[i] for i in range(m)]
        left = groups[m:] if len(groups) > m else rests[m:]
        groups, rests = paired, left
    return np.array([b for g in groups + rests for b in g], dtype=int)


def staircase(k: int, n: int, phi: float = 0.0) -> np.ndarray:
    """The integer sequence closest to the straight line y_t = (k/n) t + phi,
    t = 0..n (least squares or max norm, the problem is separable):

        c = argmin_{c in Z^(n+1)} sum_t (c_t - y_t)^2,   c_t = floor(y_t + 1/2).

    Its first difference is a binary pattern with k ones per period (the
    digital straight line of slope k/n)."""
    t = np.arange(n + 1)
    return quantize(k * t / n + phi, "round")


def line_pattern(k: int, n: int, phi: float = 0.0) -> np.ndarray:
    """x[m] = c[m] - c[m-1] for m = 1..n, index n identified with 0 on the circle
    (backward difference): ones at the times where the line crosses a half-integer,
    m_i = ceil(tau_i) mod n with tau_i = (i + 1/2 - phi) n / k."""
    return np.roll(np.diff(staircase(k, n, phi)).astype(int), 1)
