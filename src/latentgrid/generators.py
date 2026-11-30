"""Event generators: decision rules that turn a continuous latent s(t) into events.

Two families.

* Decide in continuous time, then project. The rule emits real event times
  tau_i (level crossings, local maxima, integrate and fire); each one is then projected onto the
  grid, P(tau_i), leaving a residual eps_i = tau_i - P(tau_i).
* Sample on the grid, then decide. The rule acts on the samples s[n]
  (K largest, threshold, random draw); the events are on the grid by
  construction and there is no residual in time.

None of these rules is "the" model: the choice of the rule and of its
parameter (level, K, slope) is a calibration left to the user.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

import numpy as np

from .grid import Projection, project

Signal = Callable[[np.ndarray], np.ndarray]


def sinusoids(n: int, comps: Sequence[tuple[float, float, float]]) -> Signal:
    """s(t) = sum_c a_c cos(2 pi (m_c t / n - phi_c)), comps = [(m, a, phi), ...]."""

    def s(t):
        t = np.asarray(t, dtype=float)
        out = np.zeros_like(t)
        for m, a, phi in comps:
            out = out + a * np.cos(2 * np.pi * (m * t / n - phi))
        return out

    return s


def _dense(s: Signal, n: int, oversample: int) -> tuple[np.ndarray, np.ndarray]:
    t = np.arange(n * oversample + 1) / oversample
    return t, s(t)


def crossing_times(s: Signal, n: int, level: float = 0.0, oversample: int = 256) -> np.ndarray:
    """Times in [0, n) where s(t) crosses `level` upwards (linear interpolation)."""
    t, v = _dense(s, n, oversample)
    d = v - level
    idx = np.flatnonzero((d[:-1] < 0) & (d[1:] >= 0))
    frac = -d[idx] / (d[idx + 1] - d[idx])
    return np.mod(t[idx] + frac / oversample, n)


def peak_times(s: Signal, n: int, level: float = -np.inf, oversample: int = 256) -> np.ndarray:
    """Times in [0, n) of the local maxima of s(t) that reach `level`, s periodic.

    A maximum is a downward zero crossing of s'(t); the threshold on s decides
    which maxima count. The time of an event does not depend on the level: the
    latent fixes *when*, the level fixes *how many*. A sum of sinusoids of
    frequency at most m has at most m maxima per period, so K <= m.
    """
    _, v = _dense(s, n, oversample)
    v = v[:-1]
    prev, nxt = np.roll(v, 1), np.roll(v, -1)
    idx = np.flatnonzero((v > prev) & (v >= nxt) & (v >= level))
    den = prev[idx] - 2 * v[idx] + nxt[idx]
    shift = np.where(den != 0, 0.5 * (prev[idx] - nxt[idx]) / np.where(den != 0, den, 1), 0.0)
    return np.mod((idx + shift) / oversample, n)


def fire_times(s: Signal, n: int, k: int, level: float = 0.0, oversample: int = 256) -> np.ndarray:
    """Integrate and fire: k times that split the area of r(t) = max(0, s(t) - level) evenly.

    The rate r(t) is integrated; an event is emitted each time the integral
    gains total / k (first event after half a quantum). A constant rate gives
    k evenly spaced times, so the projection is E(k, n): this is a first-order
    sigma-delta modulator, or an integrate-and-fire neuron, read in continuous time.
    """
    t, v = _dense(s, n, oversample)
    r = np.maximum(0.0, v - level)
    c = np.concatenate([[0.0], np.cumsum(0.5 * (r[1:] + r[:-1]) / oversample)])
    if k <= 0 or c[-1] <= 0:
        return np.zeros(0)
    targets = (np.arange(k) + 0.5) * c[-1] / k
    return np.interp(targets, c, t)


def top_k_pattern(samples, k: int) -> np.ndarray:
    """Indicator of the k largest samples (ties broken by the smallest index)."""
    samples = np.asarray(samples, dtype=float)
    out = np.zeros(len(samples), dtype=int)
    out[np.argsort(-samples, kind="stable")[: max(0, k)]] = 1
    return out


def threshold_pattern(samples, level: float = 0.0) -> np.ndarray:
    """Indicator of the samples at or above `level`."""
    return (np.asarray(samples, dtype=float) >= level).astype(int)


def firing_probability(samples, level: float = 0.0, slope: float = 4.0) -> np.ndarray:
    """p[n] = 1 / (1 + exp(-slope (s[n] - level))): a soft threshold."""
    return 1.0 / (1.0 + np.exp(-slope * (np.asarray(samples, dtype=float) - level)))


def random_pattern(samples, level: float = 0.0, slope: float = 4.0, rng=None) -> np.ndarray:
    """One Bernoulli draw per step with probability `firing_probability`."""
    rng = np.random.default_rng(rng)
    p = firing_probability(samples, level, slope)
    return (rng.random(len(p)) < p).astype(int)


@dataclass(frozen=True)
class Events:
    """Output of a generator: the pattern, and the projection when the rule is continuous."""

    method: str
    pattern: np.ndarray
    projection: Projection | None = None   # None when the decision is taken on the grid

    @property
    def times(self) -> np.ndarray | None:
        return None if self.projection is None else self.projection.latent

    @property
    def count(self) -> int:
        return int(self.pattern.sum())


METHODS = ("crossing", "peaks", "fire", "top_k", "threshold", "random")


def generate(s: Signal, n: int, method: str = "crossing", level: float = 0.0, k: int | None = None,
             slope: float = 4.0, rng=None) -> Events:
    """Apply one event generator to the latent s(t) over one period of n steps."""
    if method in ("crossing", "peaks", "fire"):
        if method == "fire":
            if k is None:
                raise ValueError("fire needs k")
            tau = fire_times(s, n, k, level)
        else:
            tau = crossing_times(s, n, level) if method == "crossing" else peak_times(s, n, level)
        proj = project(np.sort(tau), n)
        return Events(method, proj.pattern, proj)
    samples = s(np.arange(n))
    if method == "top_k":
        if k is None:
            raise ValueError("top_k needs k")
        return Events(method, top_k_pattern(samples, k))
    if method == "threshold":
        return Events(method, threshold_pattern(samples, level))
    if method == "random":
        return Events(method, random_pattern(samples, level, slope, rng))
    raise ValueError(f"unknown method {method!r}; choose from {METHODS}")
