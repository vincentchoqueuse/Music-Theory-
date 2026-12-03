"""A rhythm section as banks of damped oscillators driven by the events, read by a gate.

State of one part, one complex number per frequency k of the grid (k periods per cycle of N steps):

    z_k[n] = rho e^{j 2 pi k / N} z_k[n-1] + x[n]

a rotation (the state of a sinusoid), damped (rho < 1) and kicked by every event x[n] in {0, 1}. Its
forecast for the next step is f_k[n] = Re(e^{j 2 pi k / N} z_k[n-1]). The decision is a gate with noise,

    P(x_p[n] = 1) = 1 / (1 + exp(-u_p[n])),
    u_p[n] = a_p[w(n)] + sum_k g_pk f_pk[n] + r_p1 x_p[n-1] + r_p2 x_p[n-2] + sum_q c_pq x_q[...]

with a_p the clock (one number per metric weight of the step), the oscillators, the recovery of the limb,
and the coupling with the other parts (the parts before p in the list may be read at the same step).
One oscillator, no damping and no feedback is the gate on one sinusoid; a few oscillators are a projection
onto a few sinusoids followed by the gate.

The model is a logistic autoregression (a point-process GLM, a discrete Hawkes model) whose memory is
written in a basis of oscillators. Related work: Tomic & Janata (2008), Pillow et al. (2008), Scheirer (1998).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from .pattern import metric_weights


def forecasts(x, n: int = 16, rho: float = 1.0, ks=None) -> np.ndarray:
    """f_k[t] for every step t of the sequence x, one column per frequency of `ks` (default 0..n/2).

    Only the events before t are used: column k at row t is Re(e^{j 2 pi k / n} z_k[t-1]).
    """
    ks = np.arange(n // 2 + 1) if ks is None else np.asarray(ks)
    turn = np.exp(2j * np.pi * ks / n)
    z = np.zeros(len(ks), complex)
    out = np.zeros((len(x), len(ks)))
    for t, v in enumerate(np.asarray(x, dtype=float)):
        out[t] = (turn * z).real
        z = rho * turn * z + v
    return out


def _lag(x: np.ndarray, d: int) -> np.ndarray:
    out = np.zeros_like(x)
    if d == 0:
        return x.copy()
    out[d:] = x[:-d]
    return out


@dataclass
class OscillatorModel:
    """Clock + oscillators + recovery + coupling, for sequences of shape (steps, parts) with 0/1 entries."""

    n: int = 16
    half_life_bars: float = 2.0  # the memory of an oscillator halves in this many bars
    recovery: bool = True
    coupling: bool = True
    coef: list[np.ndarray] = field(default_factory=list)

    @property
    def rho(self) -> float:
        return 0.5 ** (1 / (self.half_life_bars * self.n))

    @property
    def ks(self) -> np.ndarray:
        return np.arange(self.n // 2 + 1)

    def _weights(self) -> np.ndarray:
        return (-metric_weights(self.n)).astype(int)

    def design(self, X: np.ndarray, part: int, mask=None) -> np.ndarray:
        """Regression matrix of one part: clock, oscillators (times `mask` if given), recovery, coupling."""
        X = np.asarray(X, dtype=float)
        w = self._weights()
        pos = np.arange(len(X)) % self.n
        cols = [(w[pos] == v).astype(float) for v in range(int(w.max()) + 1)]
        f = forecasts(X[:, part], self.n, self.rho)
        if mask is not None:
            f = f * np.asarray(mask, dtype=float)[None, :]
        cols += list(f.T)
        if self.recovery:
            cols += [_lag(X[:, part], 1), _lag(X[:, part], 2)]
        if self.coupling:
            for q in range(X.shape[1]):
                if q != part:
                    cols += [_lag(X[:, q], d) for d in (0, 1, 2) if not (d == 0 and q > part)]
        return np.array(cols).T

    def fit(self, sequences, ridge: float = 1e-3) -> "OscillatorModel":
        """Maximum likelihood on a list of sequences (steps, parts)."""
        parts = np.asarray(sequences[0]).shape[1]
        self.coef = []
        for p in range(parts):
            A = np.concatenate([self.design(X, p) for X in sequences])
            y = np.concatenate([np.asarray(X, dtype=float)[:, p] for X in sequences])

            def loss(b):
                z = A @ b
                return np.logaddexp(0, z).sum() - y @ z + ridge * b @ b, A.T @ (expit(z) - y) + 2 * ridge * b

            self.coef.append(minimize(loss, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 500}).x)
        return self

    def code_length(self, sequences) -> np.ndarray:
        """Bits per cycle (bar) and per part: -log2 of the probability the model gives to the sequences."""
        parts = len(self.coef)
        bits, bars = np.zeros(parts), 0
        for X in sequences:
            X = np.asarray(X, dtype=float)
            bars += len(X) // self.n
            for p in range(parts):
                z = self.design(X, p) @ self.coef[p]
                bits[p] += (np.logaddexp(0, z).sum() - X[:, p] @ z) / math.log(2)
        return bits / bars

    def run(self, seed, bars: int, hard: bool = True, temperature: float = 1.0, rng=None, masks=None) -> np.ndarray:
        """Play `seed` (steps, parts) to the model, then let it run alone for `bars` cycles; returns the new steps.

        hard: an event when the probability exceeds 1/2 (no randomness). Otherwise events are drawn, with the
        drive divided by `temperature`. masks: per part, which oscillators are kept (0/1 per frequency).
        """
        seed = np.asarray(seed, dtype=float)
        parts = len(self.coef)
        rng = np.random.default_rng() if rng is None else rng
        w = self._weights()
        nw = int(w.max()) + 1
        turn = np.exp(2j * np.pi * self.ks / self.n)
        z = np.zeros((parts, len(self.ks)), complex)
        hist = np.zeros((2, parts))
        out = []
        for t in range(len(seed) + bars * self.n):
            x = np.zeros(parts)
            for p in range(parts):
                fc = (turn * z[p]).real
                if masks is not None:
                    fc = fc * np.asarray(masks[p], dtype=float)
                f = [float(w[t % self.n] == v) for v in range(nw)] + list(fc)
                if self.recovery:
                    f += [hist[0, p], hist[1, p]]
                if self.coupling:
                    for q in range(parts):
                        if q != p:
                            f += ([x[q]] if q < p else []) + [hist[0, q], hist[1, q]]
                u = float(np.dot(self.coef[p], f))
                if t < len(seed):
                    x[p] = seed[t, p]
                elif hard:
                    x[p] = float(u > 0)
                else:
                    x[p] = float(rng.random() < expit(u / temperature))
            z = self.rho * turn[None, :] * z + x[:, None]
            hist = np.array([x, hist[0]])
            if t >= len(seed):
                out.append(x)
        return np.array(out)

    def holds(self, bar, heard: int = 4, alone: int = 8, masks=None) -> np.ndarray:
        """Per part: does the machine (hard gate) still play `bar` (n, parts) after `alone` cycles on its own?"""
        bar = np.asarray(bar, dtype=float)
        last = self.run(np.tile(bar, (heard, 1)), alone, masks=masks)[-self.n:]
        return (last == bar).all(0)


# ---------------------------------------------------------------------------------------------------
# The machine without any fitted number (chapter 6): oscillators that listen, and a gate at one half.


def half_life(n: int, bars: float = 2.0) -> float:
    """rho such that the memory of an oscillator halves in `bars` cycles of n steps."""
    return 0.5 ** (1 / (bars * n))


def drive(x, n: int = 16, rho: float | None = None, ks=None) -> np.ndarray:
    """u[t]: what the oscillators `ks` expect at step t, from the events before t; between 0 and 1 at best.

    Each frequency k = 1 .. n/2 - 1 counts twice (k and n - k turn the same way on the samples). With all
    the frequencies, u[t] = (1 - rho^n) (x[t - n] + rho^n x[t - 2n] + ...): the same step in the cycles before,
    the recent ones first; it tends to 1 on the events of a pattern that repeats, and stays 0 elsewhere.
    """
    rho = half_life(n) if rho is None else rho
    ks = np.arange(n // 2 + 1) if ks is None else np.asarray(sorted(ks), dtype=int)
    weight = np.where((ks == 0) | (2 * ks == n), 1.0, 2.0)
    gain = (1 - rho ** n) / (n * rho ** (n - 1))
    return gain * forecasts(x, n, rho, ks) @ weight if len(ks) else np.zeros(len(x))


def play(pattern, ks=None, heard: int = 4, alone: int = 4, rho: float | None = None, level: float = 0.5) -> np.ndarray:
    """The machine hears `pattern` (one cycle of 0/1) `heard` times, then plays alone: x[t] = 1 if u[t] >= level.

    Returns the `alone` cycles it plays, as one array of 0/1.
    """
    pattern = np.asarray(pattern, dtype=float)
    n = len(pattern)
    rho = half_life(n) if rho is None else rho
    ks = np.arange(n // 2 + 1) if ks is None else np.asarray(sorted(ks), dtype=int)
    weight = np.where((ks == 0) | (2 * ks == n), 1.0, 2.0)
    gain = (1 - rho ** n) / (n * rho ** (n - 1))
    turn = np.exp(2j * np.pi * ks / n)
    z = np.zeros(len(ks), complex)
    out = []
    for t in range((heard + alone) * n):
        u = gain * float((turn * z).real @ weight)
        x = pattern[t % n] if t < heard * n else float(u >= level - 1e-9)
        z = rho * turn * z + x
        if t >= heard * n:
            out.append(x)
    return np.array(out, dtype=int)


def holds_pattern(pattern, ks=None, heard: int = 4, alone: int = 8, rho: float | None = None) -> bool:
    """True if the machine still plays exactly `pattern` in its last cycle alone."""
    pattern = np.asarray(pattern, dtype=int)
    return bool(np.array_equal(play(pattern, ks, heard, alone, rho)[-len(pattern):], pattern))


def fewest_oscillators(pattern, heard: int = 4, alone: int = 8, rho: float | None = None):
    """Smallest set of frequencies with which the machine holds the pattern (ties: the lowest frequencies)."""
    from itertools import combinations

    n = len(pattern)
    for m in range(1, n // 2 + 2):
        for ks in combinations(range(n // 2 + 1), m):
            if holds_pattern(pattern, ks, heard, alone, rho):
                return ks
    return None
