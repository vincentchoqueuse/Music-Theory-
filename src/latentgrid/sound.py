"""Periodic sounds: harmonics, and a cost for two sounds heard together.

A periodic sound of frequency f is modelled by its harmonics n f, n = 1..H, with amplitudes a[n].
Two sounds of frequencies f and g = r f are compared through their line spectra.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

__all__ = ["harmonics", "pair_cost", "sound_cost", "cost_minima", "shared_fraction", "ratio_errors", "SIMPLE_RATIOS", "grid_errors",
           "grid_error", "record_grids", "grid_costs", "grid_cost", "holds_ratios", "record_costs"]


def harmonics(f: float, H: int = 6, decay: float = 1.0):
    """Frequencies n f and amplitudes 1 / n**decay, n = 1..H."""
    n = np.arange(1, H + 1)
    return f * n, 1.0 / n**decay


def pair_cost(f1, f2, a1=1.0, a2=1.0):
    """Cost of two sinusoids heard together (Plomp and Levelt 1965, as fitted by Sethares 1993).

    Zero when the frequencies are equal, maximal when they are close but distinct, small again
    when they are far apart.
    """
    f1, f2 = np.asarray(f1, float), np.asarray(f2, float)
    lo, d = np.minimum(f1, f2), np.abs(f2 - f1)
    x = 0.24 / (0.021 * lo + 19.0) * d
    return a1 * a2 * (np.exp(-3.5 * x) - np.exp(-5.75 * x))


def sound_cost(r: float, f: float = 220.0, H: int = 6, decay: float = 1.0) -> float:
    """Sum of pair_cost over every harmonic of f against every harmonic of g = r f."""
    fa, aa = harmonics(f, H, decay)
    fb, ab = harmonics(r * f, H, decay)
    return float(pair_cost(fa[:, None], fb[None, :], aa[:, None], ab[None, :]).sum())


def cost_minima(f: float = 220.0, H: int = 6, decay: float = 1.0, lo: float = 1.0, hi: float = 2.0,
                points: int = 20001):
    """Local minima of sound_cost on [lo, hi]: list of (ratio, cost)."""
    r = np.linspace(lo, hi, points)
    c = np.array([sound_cost(x, f, H, decay) for x in r])
    idx = [m for m in range(1, points - 1) if c[m] < c[m - 1] and c[m] <= c[m + 1]]
    return [(float(r[m]), float(c[m])) for m in idx]


def shared_fraction(p: int, q: int) -> Fraction:
    """For g / f = p / q in lowest terms: share of the comb of step f / q filled by the two spectra.

    Harmonics of f fill one slot in q, those of g one in p, and they coincide one slot in p q.
    """
    return Fraction(1, q) + Fraction(1, p) - Fraction(1, p * q)


def ratio_errors(points, r: float = 1.5):
    """A set of sounds in one doubling, as positions v in [0, 1) repeated at every integer.

    For each sound, signed distance (in doublings) from the sound that is exactly r above it to
    the nearest sound of the set. All zeros: the set contains the ratio r from every sound.
    """
    v = np.sort(np.mod(np.asarray(points, float), 1.0))
    target = np.mod(v + np.log2(r), 1.0)
    d = v[None, :] - target[:, None]
    d = d - np.floor(d + 0.5)                      # cyclic difference in [-1/2, 1/2)
    return v, d[np.arange(len(v)), np.abs(d).argmin(axis=1)]


def chain(K: int, r: float = 1.5):
    """K sounds linked by the ratio r, folded into one doubling: positions n log2(r) mod 1, n = 0..K-1."""
    return np.mod(np.arange(K) * np.log2(r), 1.0)


# the sounds 1 : 5/4 : 3/2 built on 1, on its 3/2 and on the sound whose 3/2 it is (4/3)
JUST_RATIOS = (1, 9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8)

SIMPLE_RATIOS = (5 / 4, 4 / 3, 3 / 2, 5 / 3)   # minima of sound_cost between 1 and 2


def grid_errors(N: int, ratios=SIMPLE_RATIOS):
    """Uniform grid of N steps per doubling: nearest step and error for each ratio.

    Returns (steps, eps): eps = N log2(ratio) - step, in steps. In thousandths of a doubling the
    error is 1000 |eps| / N; a grid is judged by the largest one over the ratios.
    """
    u = N * np.log2(np.asarray(ratios, float))
    steps = np.floor(u + 0.5).astype(int)
    return steps, u - steps


def grid_error(N: int, ratios=SIMPLE_RATIOS) -> float:
    """Largest error of the grid over the ratios, in thousandths of a doubling."""
    return float(1000 * np.abs(grid_errors(N, ratios)[1]).max() / N)


def record_grids(Nmax: int = 53, ratios=SIMPLE_RATIOS) -> list[int]:
    """Sizes N whose error is smaller than that of every smaller grid."""
    out, best = [], np.inf
    for N in range(1, Nmax + 1):
        e = grid_error(N, ratios)
        if e < best - 1e-12:
            out.append(N)
            best = e
    return out


def grid_costs(N: int, ratios=SIMPLE_RATIOS, f: float = 220.0, H: int = 6, decay: float = 1.0):
    """Cost of each ratio as the grid of N equal steps plays it.

    The ratio rho is replaced by the nearest ratio of the grid, 2 ** (n / N) with
    n = P(N log2 rho). Returns (steps n, costs c(2 ** (n / N))).
    """
    steps = grid_errors(N, ratios)[0]
    return steps, np.array([sound_cost(2.0 ** (n / N), f, H, decay) for n in steps])


def grid_cost(N: int, ratios=SIMPLE_RATIOS, f: float = 220.0, H: int = 6, decay: float = 1.0) -> float:
    """J(N): sum of the costs of the ratios as the grid plays them."""
    return float(grid_costs(N, ratios, f, H, decay)[1].sum())


def holds_ratios(N: int, ratios=SIMPLE_RATIOS) -> bool:
    """True when the ratios fall on distinct steps of the grid, none of them 0 or N."""
    steps = [int(n) for n in grid_errors(N, ratios)[0]]
    return len(set(steps)) == len(steps) and all(0 < n < N for n in steps)


def record_costs(Nmax: int = 53, ratios=SIMPLE_RATIOS, f: float = 220.0, H: int = 6, decay: float = 1.0) -> list[int]:
    """Sizes N that hold the ratios and whose cost J(N) is lower than that of every smaller such grid."""
    out, best = [], np.inf
    for N in range(1, Nmax + 1):
        if not holds_ratios(N, ratios):
            continue
        c = grid_cost(N, ratios, f, H, decay)
        if c < best - 1e-12:
            out.append(N)
            best = c
    return out

