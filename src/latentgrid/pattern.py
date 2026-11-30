"""Binary patterns on Z_n: the common object behind rhythms and pitch-class sets.

A pattern is a 0/1 vector p of length n. Its onsets are the indices where
p[t] = 1. A rhythm in a 16-step bar and a scale in the 12-semitone octave are
both patterns; only n and the vocabulary change.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .grid import even_latent, maximally_even, project, wrap


# ---------------------------------------------------------------- conversions
def as_pattern(x, n: int | None = None) -> np.ndarray:
    """Build a pattern from a string ("x..x"), a 0/1 sequence or onsets + n.

    In strings, any of ``x X 1 o *`` is an onset; any other character a rest.
    """
    if isinstance(x, str):
        s = x.replace(" ", "").replace("|", "")
        return np.array([1 if c in "xX1o*" else 0 for c in s], dtype=int)
    a = np.asarray(x, dtype=int)
    if n is None:
        if a.size and a.max() > 1:
            raise ValueError("onset list given without grid size n")
        return a.copy()
    return from_onsets(a, n)


def from_onsets(onsets, n: int) -> np.ndarray:
    p = np.zeros(n, dtype=int)
    p[np.mod(np.asarray(onsets, dtype=int), n)] = 1
    return p


def onsets(p) -> np.ndarray:
    return np.flatnonzero(np.asarray(p))


def to_string(p, on: str = "x", off: str = ".") -> str:
    return "".join(on if b else off for b in np.asarray(p))


def intervals(p) -> np.ndarray:
    """Cyclic inter-onset intervals (IOI), starting from the first onset."""
    o = onsets(p)
    if len(o) == 0:
        return np.zeros(0, dtype=int)
    n = len(p)
    return np.diff(np.append(o, o[0] + n))


# -------------------------------------------------------------- symmetries
def rotate(p, r: int) -> np.ndarray:
    """Shift every onset by +r steps (transposition or metric displacement)."""
    return np.roll(np.asarray(p), r)


def reflect(p) -> np.ndarray:
    """Map t to -t mod n (retrograde in time, inversion in pitch)."""
    p = np.asarray(p)
    return np.roll(p[::-1], 1)


def complement(p) -> np.ndarray:
    return 1 - np.asarray(p)


def rotations(p) -> list[np.ndarray]:
    return [rotate(p, -r) for r in range(len(p))]


def necklace(p) -> np.ndarray:
    """Canonical representative of the rotation class (lexicographic max)."""
    rots = rotations(p)
    return max(rots, key=lambda q: tuple(q))


def is_rotation(a, b) -> bool:
    a, b = np.asarray(a), np.asarray(b)
    return len(a) == len(b) and any(np.array_equal(a, q) for q in rotations(b))


def rotation_offset(a, b) -> int | None:
    """Smallest r >= 0 with rotate(b, r) == a, or None."""
    a, b = np.asarray(a), np.asarray(b)
    for r in range(len(b)):
        if np.array_equal(rotate(b, r), a):
            return r
    return None


# ------------------------------------------------------------------ Fourier
def dft(p) -> np.ndarray:
    """F(k) = sum_t p[t] exp(-2 i pi k t / n)."""
    return np.fft.fft(np.asarray(p, dtype=float))


def evenness(p) -> float:
    """|F(k)| / |F_ME(k)| where k is the number of onsets.

    Equals 1 exactly for maximally even patterns (Amiot's theorem: among all
    k-subsets of Z_n, |F(k)| is maximal for the maximally even ones).
    """
    p = np.asarray(p)
    n, k = len(p), int(p.sum())
    if k in (0, n):
        return 1.0
    ref = abs(dft(maximally_even(k, n))[k])
    return float(abs(dft(p)[k]) / ref)


# --------------------------------------------------------- inverse problem
@dataclass(frozen=True)
class EvenFit:
    """Best evenly spaced latent explanation of a pattern.

    The model is a_j = phase + j n / k + r_j, with the r_j of zero mean.
    """

    n: int
    k: int
    phase: float
    residual: np.ndarray  # r_j, in steps
    nearest: np.ndarray  # projection of the fitted latent (a maximally even pattern)
    displacement: np.ndarray  # integer moves from nearest to the observed pattern

    @property
    def rms(self) -> float:
        return float(np.sqrt(np.mean(self.residual**2))) if self.k else 0.0

    @property
    def swaps(self) -> int:
        """Number of single-step moves needed to reach the maximally even pattern."""
        return int(np.abs(self.displacement).sum())


def fit_even(p) -> EvenFit:
    """Fit an evenly spaced latent set to the onsets of p (least squares)."""
    p = np.asarray(p)
    n = len(p)
    a = onsets(p).astype(float)
    k = len(a)
    if k == 0:
        z = np.zeros(0)
        return EvenFit(n, 0, 0.0, z, p * 0, z.astype(int))
    grid = np.arange(k) * n / k
    d = a - grid
    phase = float(d.mean())
    r = d - phase
    proj = project(even_latent(k, n, phase), n)
    b = np.floor(phase + grid + 0.5)  # unwrapped projected positions
    return EvenFit(n, k, phase % n, r, proj.pattern, (a - b).astype(int))


# ---------------------------------------------------------------- distances
def swap_distance(a, b) -> int:
    """Minimal total onset displacement between two patterns with the same
    number of onsets (Toussaint's swap distance, cyclic version)."""
    oa, ob = onsets(a), onsets(b)
    n = len(a)
    if len(oa) != len(ob):
        raise ValueError("patterns must have the same number of onsets")
    if len(oa) == 0:
        return 0
    k = len(oa)
    best = None
    for s in range(k):
        cost = int(np.abs(wrap(oa - np.roll(ob, s), n)).sum())
        best = cost if best is None else min(best, cost)
    return best


def nearest_maximally_even(p) -> tuple[np.ndarray, int]:
    """Rotation of the maximally even pattern with the same number of onsets
    that is closest in swap distance, and that distance."""
    p = np.asarray(p)
    n, k = len(p), int(p.sum())
    me = maximally_even(k, n)
    best = None
    for r in range(n):
        q = rotate(me, r)
        d = swap_distance(p, q)
        if best is None or d < best[1]:
            best = (q, d)
    return best


# ------------------------------------------------------------- metric weight
def metric_weights(n: int, divisions: list[int] | None = None) -> np.ndarray:
    """Metrical weight of each step (0 for the downbeat, -1, -2, ... below).

    ``divisions`` lists how the cycle is split level by level, e.g. [2, 2, 2, 2]
    for 16 steps of 4/4 or [2, 3, 2] for 12 steps of 6/8 felt in two. Default:
    the prime factors of n, smallest first.
    """
    if divisions is None:
        divisions, m, f = [], n, 2
        while m > 1:
            while m % f == 0:
                divisions.append(f)
                m //= f
            f += 1
    if int(np.prod(divisions)) != n:
        raise ValueError("product of divisions must equal n")
    periods = [n]
    for d in divisions:
        periods.append(periods[-1] // d)
    w = np.zeros(n, dtype=int)
    for t in range(n):
        w[t] = -next(level for level, per in enumerate(periods) if t % per == 0)
    return w


def syncopation(p, divisions: list[int] | None = None) -> int:
    """Longuet-Higgins and Lee syncopation, cyclic version.

    Each onset followed by silence over a metrically stronger step (before the
    next onset) adds the weight difference.
    """
    p = np.asarray(p)
    n = len(p)
    w = metric_weights(n, divisions)
    o = onsets(p)
    total = 0
    for i, t in enumerate(o):
        nxt = o[(i + 1) % len(o)] + (n if i + 1 == len(o) else 0)
        gap = [(s % n) for s in range(t + 1, nxt)]
        if gap:
            strongest = max(w[s] for s in gap)
            if strongest > w[t]:
                total += strongest - w[t]
    return int(total)
