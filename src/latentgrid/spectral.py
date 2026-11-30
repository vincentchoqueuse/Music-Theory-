"""Spectral sparse coding of patterns and ensembles.

The representation
------------------
A pattern p with k onsets on Z_n is coded as the k largest samples of a
band-limited latent signal

    s(t) = sum_{m in H} Re( c_m exp(2 i pi m t / n) ),   H subset of {1, ..., n/2},

where c_m = F_p(m) are the pattern's own Fourier coefficients. The projection
is "keep the k largest samples" (top-k thresholding). The code is (k, H, c_H),
and its sparsity is |H|: the number of harmonics needed for exact recovery.

Why this generalises Euclidean rhythms: for a single harmonic m = k, the
largest sample of each period of cos(2 pi k t / n - phi) is the grid point
nearest to the crest, so top-k thresholding of one sinusoid is exactly the
projection of k evenly spaced points. Euclidean rhythms are the 1-sparse
patterns of frequency k.

Ensembles
---------
Several voices are coded on one shared set of harmonics H (each voice keeps
its own coefficients). Interactions are then read as relations between the
coefficients of different voices on the same harmonic: relative phase (time
offset of the two components), in particular phase opposition (alternation).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import comb, log2

import numpy as np

from .pattern import evenness, onsets


def harmonics(n: int) -> list[int]:
    return list(range(1, n // 2 + 1))


def latent_signal(p, H) -> np.ndarray:
    """Band-limited part of p on the harmonics H (real signal on Z_n)."""
    p = np.asarray(p, dtype=float)
    n = len(p)
    F = np.fft.fft(p)
    t = np.arange(n)
    s = np.zeros(n)
    for m in H:
        w = 1.0 if 2 * m == n else 2.0  # m and n - m together, except Nyquist
        s += w * np.real(F[m] * np.exp(2j * np.pi * m * t / n)) / n
    return s


def top_k(s, k: int, margin: float = 1e-9) -> np.ndarray | None:
    """Indicator of the k largest samples, or None if the k-th and (k+1)-th tie."""
    s = np.asarray(s, dtype=float)
    n = len(s)
    if k in (0, n):
        return np.full(n, 1 if k else 0)
    order = np.argsort(-s, kind="stable")
    if s[order[k - 1]] - s[order[k]] <= margin:
        return None
    out = np.zeros(n, dtype=int)
    out[order[:k]] = 1
    return out


def reconstructs(p, H) -> bool:
    p = np.asarray(p)
    r = top_k(latent_signal(p, H), int(p.sum()))
    return r is not None and np.array_equal(r, p)


@dataclass(frozen=True)
class SpectralCode:
    n: int
    k: int
    H: tuple[int, ...]

    @property
    def sparsity(self) -> int:
        return len(self.H)


def sparse_code(p) -> SpectralCode:
    """Smallest harmonic set H (exhaustive search) such that top-k of the
    band-limited signal gives back p exactly."""
    p = np.asarray(p)
    n, k = len(p), int(p.sum())
    if k in (0, n):
        return SpectralCode(n, k, ())
    hs = harmonics(n)
    for size in range(1, len(hs) + 1):
        best = None
        for H in combinations(hs, size):
            if reconstructs(p, H):
                # among minimal sets prefer the one carrying the most energy
                e = sum(abs(np.fft.fft(p)[m]) for m in H)
                if best is None or e > best[0]:
                    best = (e, H)
        if best:
            return SpectralCode(n, k, best[1])
    raise RuntimeError("unreachable: all harmonics always reconstruct")


def ensemble_code(voices: dict) -> tuple[int, ...]:
    """Smallest harmonic set shared by all voices that reconstructs each one."""
    ps = [np.asarray(p) for p in voices.values()]
    n = len(ps[0])
    active = [p for p in ps if 0 < p.sum() < n]
    if not active:
        return ()
    hs = harmonics(n)
    for size in range(1, len(hs) + 1):
        best = None
        for H in combinations(hs, size):
            if all(reconstructs(p, H) for p in active):
                e = sum(abs(np.fft.fft(p)[m]) for p in active for m in H)
                if best is None or e > best[0]:
                    best = (e, H)
        if best:
            return best[1]
    return tuple(hs)


def code_within(p, H) -> tuple[int, ...] | None:
    """Smallest subset of H that reconstructs p (None if H is not enough)."""
    p = np.asarray(p)
    if p.sum() in (0, len(p)):
        return ()
    for size in range(1, len(H) + 1):
        for sub in combinations(H, size):
            if reconstructs(p, sub):
                return sub
    return None


# ------------------------------------------------------------- description length
def bits_raw(n: int) -> float:
    return float(n)


def bits_subset(n: int, k: int) -> float:
    """Cost of an arbitrary k-subset: log2(n + 1) for k, log2 C(n, k) for the set."""
    return log2(n + 1) + log2(comb(n, k))


def bits_spectral(n: int, k: int, H, phase_bits: int = 4, amp_bits: int = 3,
                  index_bits: float | None = None) -> float:
    """Cost of a spectral code: k, which harmonics are used, a quantised phase
    per harmonic and a quantised amplitude ratio per harmonic beyond the first.
    ``index_bits`` overrides the cost of naming the harmonics (a mask over a
    shared set in an ensemble code). The quantisation is a bookkeeping
    assumption; exact recovery is checked with unquantised coefficients."""
    h = len(H)
    idx = h * log2(max(2, n // 2)) if index_bits is None else index_bits
    return log2(n + 1) + idx + h * phase_bits + max(0, h - 1) * amp_bits


def bits_ensemble(voices: dict, H) -> float:
    """Shared harmonic set named once, then per voice a mask over it and the
    coefficients of the harmonics that voice actually uses."""
    n = len(next(iter(voices.values())))
    total = len(H) * log2(max(2, n // 2))
    for p in voices.values():
        sub = code_within(p, H) or ()
        total += bits_spectral(n, int(np.asarray(p).sum()), sub, index_bits=len(H))
    return total


# ------------------------------------------------------------------ interactions
def relative_phase(a, b, m: int) -> float | None:
    """Time offset (in steps) of b's m-th component relative to a's, in
    (-n/2m, n/2m]. None when either component is negligible."""
    Fa, Fb = np.fft.fft(np.asarray(a, float))[m], np.fft.fft(np.asarray(b, float))[m]
    if abs(Fa) < 0.25 * np.asarray(a).sum() or abs(Fb) < 0.25 * np.asarray(b).sum():
        return None
    n = len(a)
    dphi = np.angle(Fb / Fa)  # F(m) = sum exp(-2 i pi m t / n): delay -> negative angle
    shift = -dphi * n / (2 * np.pi * m)
    per = n / m
    return float((shift + per / 2) % per - per / 2) if abs(abs(shift) - per / 2) > 1e-9 else per / 2


def interactions(voices: dict) -> list[dict]:
    """Pairwise relations: coincidence, evenness of the union, and the
    harmonics on which the two voices are in phase opposition."""
    names = list(voices)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pa, pb = np.asarray(voices[a]), np.asarray(voices[b])
            ka, kb = int(pa.sum()), int(pb.sum())
            if not ka or not kb:
                continue
            n = len(pa)
            both = int((pa & pb).sum())
            opp = []
            for m in harmonics(n):
                d = relative_phase(pa, pb, m)
                if d is not None and abs(abs(d) - n / (2 * m)) < 0.26:
                    opp.append(m)
            union = pa | pb
            out.append({
                "pair": f"{a} / {b}",
                "coincidence": round(both / min(ka, kb), 2),
                "union_evenness": round(evenness(union), 3),
                "union_k": int(union.sum()),
                "opposition_harmonics": opp,
            })
    return out


# ------------------------------------------------------------------ orthogonality
def centered_inner(a, b) -> float:
    """<a - k_a/n, b - k_b/n> = coincidences - k_a k_b / n (expected by chance)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(((a - a.mean()) * (b - b.mean())).sum())


def correlation(a, b) -> float:
    """Normalised centred inner product (Pearson correlation of two patterns):
    -1 perfect complementarity, 0 orthogonal, +1 identical."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    da, db = a - a.mean(), b - b.mean()
    den = np.sqrt((da ** 2).sum() * (db ** 2).sum())
    return float((da * db).sum() / den) if den else 0.0


def cross_spectrum(a, b) -> dict[int, float]:
    """Contribution of each harmonic m to <a~, b~> (Parseval):
    w_m |F_a(m)| |F_b(m)| cos(phi_a - phi_b) / n, with w_m = 2 except at n/2.
    The contributions add up to centered_inner(a, b). Negative: the two voices
    are in opposition at that frequency; zero: orthogonal (no shared energy, or
    quadrature); positive: they agree."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = len(a)
    Fa, Fb = np.fft.fft(a), np.fft.fft(b)
    out = {}
    for m in harmonics(n):
        w = 1.0 if 2 * m == n else 2.0
        out[m] = float(w * np.real(Fa[m] * np.conj(Fb[m])) / n)
    return out


# ------------------------------------------------------------------ warped carrier
def warp_code(p, rates=(1, 2, 3), max_disp: float = 1.5, margin: float = 0.02):
    """Code p as a Euclidean carrier whose latent is warped by a slow sinusoid:

        p = top_k( cos(2 pi m (t - off) / n - beta sin(2 pi r t / n - psi)) ),

    with m = k (one crest per onset; m = n - k and the rests for dense
    patterns). beta = D 2 pi m / n, where D is the largest crest displacement
    in steps. Returns (r, off, D, psi) with the smallest D found on a grid
    search, or None. D = 0 means p is Euclidean.
    """
    p = np.asarray(p)
    n, k = len(p), int(p.sum())
    if k in (0, n):
        return None
    target, kk = (p, k) if k <= n // 2 else (1 - p, n - k)
    m = kk
    t = np.arange(n)
    disps = np.arange(0.0, max_disp + 1e-9, 0.01)
    psis = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    best = None
    for r in rates:
        for off in np.arange(0, n / m, 0.05):
            D, P = np.meshgrid(disps, psis, indexing="ij")
            beta = D * 2 * np.pi * m / n
            S = np.cos(2 * np.pi * m * (t - off) / n - beta[..., None] * np.sin(2 * np.pi * r * t / n - P[..., None]))
            o = -np.sort(-S, axis=-1)
            hi, lo = o[..., kk - 1], o[..., kk]
            good = (hi - lo > margin) & np.all(np.where(target == 1, S, np.inf) >= hi[..., None], axis=-1)
            if good.any():
                i, j = np.argwhere(good)[0]  # smallest displacement first (row-major on D)
                cand = (r, float(off), float(disps[i]), float(psis[j]))
                if best is None or cand[2] < best[2]:
                    best = cand
                if best[2] == 0:
                    return best
    return best
