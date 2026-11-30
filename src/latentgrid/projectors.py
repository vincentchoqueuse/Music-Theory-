"""The receiver's view: orthogonal projectors and decisions.

Two kinds of projection appear throughout the library.

1. Linear orthogonal projection onto a subspace S = span(U) of R^n:
       P = U (U^T U)^{-1} U^T,   P^2 = P,   P^T = P,
   the residual (I - P) x is orthogonal to S and ||x||^2 = ||Px||^2 + ||(I-P)x||^2.
   Examples: the harmonic subspaces of the DFT, an oscillator bank, a chord
   template, the constant vector (mean removal).

2. Metric projection onto a discrete set D (a decision, or slicer):
       Q(x) = argmin_{d in D} ||x - d||,
   non-linear, piecewise constant on Voronoi cells. Examples: rounding a phase
   to the grid Z_n (an n-PSK hard decision), keeping the k largest samples
   (the closest binary vector with k ones, a constant-weight decision).

A "receiver" chains the two: project onto a signal subspace, then decide.
"""

from __future__ import annotations

import numpy as np


# ---------------------------------------------------------------- subspaces
def fourier_basis(n: int, harmonics, dc: bool = False) -> np.ndarray:
    """Real orthogonal basis (columns) of the span of the given harmonics on Z_n:
    cos and sin for each m (sin omitted at m = n/2, where it vanishes)."""
    t = np.arange(n)
    cols = [np.ones(n)] if dc else []
    for m in harmonics:
        cols.append(np.cos(2 * np.pi * m * t / n))
        if 2 * m != n:
            cols.append(np.sin(2 * np.pi * m * t / n))
    return np.array(cols).T if cols else np.zeros((n, 0))


def projector(U: np.ndarray) -> np.ndarray:
    """Orthogonal projector onto span(U) (U may be rank deficient)."""
    if U.size == 0:
        return np.zeros((U.shape[0], U.shape[0]))
    Q, R = np.linalg.qr(U)
    rank = int(np.sum(np.abs(np.diag(R)) > 1e-10 * max(1.0, np.abs(R).max())))
    Q = Q[:, :rank]
    return Q @ Q.T


def centre(p) -> np.ndarray:
    """(I - P_1) p: projection onto the orthogonal complement of the constants."""
    p = np.asarray(p, dtype=float)
    return p - p.mean()


def energy_split(x, P) -> tuple[float, float]:
    """(||Px||^2, ||(I-P)x||^2): Pythagoras."""
    x = np.asarray(x, dtype=float)
    y = P @ x
    return float(y @ y), float((x - y) @ (x - y))


# ---------------------------------------------------------------- decisions
def slice_topk(s, k: int) -> np.ndarray:
    """The binary vector with k ones closest to s (Euclidean distance): ones on
    the k largest samples. Ties are resolved by index."""
    s = np.asarray(s, dtype=float)
    out = np.zeros(len(s), dtype=int)
    out[np.argsort(-s, kind="stable")[:k]] = 1
    return out


def psk_decision(phases, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Hard decision of unit-circle points exp(2 i pi x / n) onto the n-PSK
    constellation: returns the symbol index and the phase error (in steps)."""
    x = np.asarray(phases, dtype=float)
    q = np.floor(x + 0.5).astype(int) % n
    err = (x - q + n / 2) % n - n / 2
    return q, err


def evm(phase_error_steps, n: int) -> float:
    """Error vector magnitude (RMS distance on the unit circle) of phase errors given in steps."""
    e = np.asarray(phase_error_steps, dtype=float)
    return float(np.sqrt(np.mean(np.abs(np.exp(2j * np.pi * e / n) - 1) ** 2)))


# ---------------------------------------------------------------- receivers
def harmonic_receiver(p, harmonics) -> np.ndarray:
    """Project the centred pattern onto the harmonic subspace, then decide with
    the known number of onsets. Equal to the top-k of spectral.latent_signal."""
    p = np.asarray(p)
    P = projector(fourier_basis(len(p), harmonics))
    return slice_topk(P @ centre(p), int(p.sum()))


def bank_receiver(p, U: np.ndarray) -> np.ndarray:
    """Least-squares (orthogonal) readout of a pattern on an oscillator bank,
    U of shape (n, J): s = P_U (p - mean), then top-k decision."""
    p = np.asarray(p)
    P = projector(U)
    return slice_topk(P @ centre(p), int(p.sum()))


def fit_bank_projector(voices: dict, candidates, max_size: int = 6):
    """Smallest bank (subset of candidate oscillators, columns of shape (n,))
    for which the orthogonal receiver reproduces every voice exactly.
    Exhaustive by size; returns the list of candidate indices, or None."""
    from itertools import combinations
    V = {k: np.asarray(v) for k, v in voices.items()}
    n = len(next(iter(V.values())))
    active = [p for p in V.values() if 0 < p.sum() < n]
    if not active:
        return []
    C = [np.asarray(c, dtype=float) for c in candidates]
    for size in range(1, max_size + 1):
        for idx in combinations(range(len(C)), size):
            U = np.array([C[i] for i in idx]).T
            if all(np.array_equal(bank_receiver(p, U), p) for p in active):
                return list(idx)
    return None
