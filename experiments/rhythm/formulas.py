"""Search for one compact formula for the core rhythms.

Each candidate is a formula with a few parameters. For each, three numbers:
- parameters: how many numbers the formula needs;
- cores: share of the core rhythms of a bank that the formula writes exactly;
- random: share of random patterns with the same numbers of events that it also writes.
A good formula is high on the cores and low on random patterns (it is selective), with few parameters.

Formulas (N = 16, n = 0..15, P = nearest integer, ties up)
- line:            x[n] = P(s[n]) - P(s[n-1]),  s[n] = phi + K n / N                      (the even sets, chapter 2)
- warped line:     same, with s[n] = phi + K n / N + b sin(2 pi m (n - psi) / N)          (one sinusoid bends the line)
- warped line 2:   same, with two sinusoids added to the line
- nested:          K points evenly among M points evenly among N (chapter 8, two projections)
- tops:            detector of tops with a level on one sinusoid                          (chapter 5, an "atom")
- tops of a sum:   the same detector on the sum of two sinusoids                          (chapter 5, step 3)
- tops of a product: the same detector on (1 + a cos(2 pi m (n - psi) / N)) cos(2 pi K (n - phi) / N)
- OR of two atoms: union of two patterns of the family "tops"

Run:  uv run python experiments/rhythm/formulas.py
"""
from __future__ import annotations

import itertools
import math
import pickle

import numpy as np

from banks import N, ROOT
from families import FAMILIES, even, rot

n = np.arange(N)
BIT = 1 << n


def _cached(name, build):
    path = ROOT / f"analysis/rhythm/formula_{name}.pkl"
    if not path.exists():
        pickle.dump(build(), open(path, "wb"))
    return pickle.load(open(path, "rb"))


def _events(s):
    """x[n] = P(s[n]) - P(s[n-1]) on the circle, s of shape (..., N + 1) holding s[-1], s[0], ..., s[N-1]; keeps the 0/1 rows."""
    p = np.floor(s + 0.5)
    x = np.diff(p, axis=-1)
    ok = ((x == 0) | (x == 1)).all(-1)
    return set((x[ok].astype(np.int64) @ BIT).tolist())


def warped(terms: int):
    def build():
        found = set()
        t = np.arange(-1, N)
        phis = (np.arange(16) + 0.5) / 16
        if terms == 1:
            bs, psis = np.linspace(0, 3, 61), np.arange(32) / 32
            for K, m in itertools.product(range(0, N + 1), range(1, 9)):
                wave = np.sin(2 * np.pi * m * (t[None, :] / N - psis[:, None]))  # psi counted in periods
                s = phis[:, None, None, None] + K * t / N + bs[None, :, None, None] * wave[None, None, :, :]
                found |= _events(s.reshape(-1, N + 1))
        else:
            bs, psis = np.linspace(0.25, 2, 8), np.arange(16) / 16
            for K in range(0, N + 1):
                for m1, m2 in itertools.combinations(range(1, 9), 2):
                    w1 = bs[:, None, None] * np.sin(2 * np.pi * m1 * (t[None, None, :] / N - psis[None, :, None]))
                    w2 = bs[:, None, None] * np.sin(2 * np.pi * m2 * (t[None, None, :] / N - psis[None, :, None]))
                    both = (w1.reshape(-1, 1, N + 1) + w2.reshape(1, -1, N + 1)).reshape(-1, N + 1)
                    for phi in phis[::2]:
                        found |= _events(phi + K * t / N + both)
        found.discard(0)
        return found
    return _cached(f"warped{terms}", build)


def nested():
    out = set()
    for M in range(1, N + 1):
        for r1 in range(N):
            pos = [q for q in range(N) if rot(even(M), r1) >> q & 1]
            for K in range(1, M + 1):
                e = even(K, M)
                for r2 in range(M):
                    out.add(sum(1 << pos[c] for c in range(M) if rot(e, r2, M) >> c & 1))
    return out


def coarse():
    """An even set M_K on a coarser clock: K points evenly among M = 1, 2, 4, 8 or 16 steps of the cycle, with an offset."""
    out = set()
    for M in (1, 2, 4, 8, 16):
        step = N // M
        for off in range(step):
            for K in range(1, M + 1):
                for r in range(M):
                    e = rot(even(K, M), r, M)
                    out.add(sum(1 << (off + c * step) for c in range(M) if e >> c & 1))
    return out


def product():
    def build():
        found = set()
        ph = np.arange(48) / 48
        for K, m in itertools.product(range(1, 9), range(1, 9)):
            if m >= K:
                continue
            car = np.cos(2 * np.pi * K * (n[None, :] / N - ph[:, None] / K))
            env = np.cos(2 * np.pi * m * (n[None, :] / N - ph[:, None] / m))
            for a in (0.25, 0.5, 0.75, 1.0):
                s = ((1 + a * env)[:, None, :] * car[None, :, :]).reshape(-1, N)
                top = (np.roll(s, 1, 1) <= s) & (s > np.roll(s, -1, 1))
                h = np.where(top, s, -np.inf)
                order = np.argsort(-h, 1)
                hs = np.take_along_axis(h, order, 1)
                acc = np.zeros(len(s), dtype=np.int64)
                for c in range(N // 2 + 1):
                    ok = np.isfinite(hs[:, c])
                    acc = acc + np.where(ok, BIT[order[:, c]], 0)
                    found.update(acc[ok & (hs[:, c] > hs[:, c + 1] + 1e-9)].tolist())
        return found
    return _cached("product", build)


def candidates() -> dict[str, tuple[int, set]]:
    fam = lambda k: set(FAMILIES[k]()[0].tolist())
    atom = fam("tops, 1 sinusoid + level") | fam("even sets M_K")
    return {
        "line (even sets)": (2, fam("even sets M_K")),
        "even set on a coarser clock": (4, coarse()),
        "OR of two even sets on clocks": (8, {a | b for a in coarse() for b in coarse()}),
        "tops, one sinusoid + level (atom)": (3, fam("tops, 1 sinusoid + level")),
        "nested even sets": (4, nested()),
        "warped line, 1 sinusoid": (5, warped(1)),
        "tops of a product": (6, product()),
        "tops of a sum of 2 sinusoids": (6, fam("tops, 2 sinusoids + level")),
        "OR of two atoms": (6, {a | b for a in atom for b in atom}),
        "warped line, 2 sinusoids": (8, warped(2)),
        "gate on a sum of 2 sinusoids": (6, fam("gate, 2 sinusoids")),
    }


def report(cands, cores):
    """cores: share of the cores written; random: share of random patterns with the same K; saved: bits saved per core.

    saved = log2 C(N, K) - code length, for the code "say whether the core is in the formula's set, then which
    pattern among those with K events, inside or outside the set". Zero means the formula says nothing about music.
    """
    banks = list(cores)
    short = lambda b: b.replace("GMD ", "").replace("TapTam ", "TT ")[:9]
    print(f"{'formula':34s} {'par':>3s} {'size':>6s}  " + "  ".join(f"{short(b):>16s}" for b in banks))
    print(f"{'':46s}" + "  ".join(f"{'cores rand saved':>16s}" for _ in banks))
    for name, (par, s) in cands.items():
        by_k = np.zeros(N + 1)
        for m in s:
            by_k[bin(m).count("1")] += 1
        cells = []
        for b in banks:
            core = np.array(cores[b][1].tolist())
            k = np.array([bin(m).count("1") for m in core])
            inside = np.array([m in s for m in core])
            tot = np.array([math.comb(N, v) for v in k], float)
            fk = by_k[k]
            cov = np.clip(inside.mean(), 1e-3, 1 - 1e-3)
            q = np.where(inside, cov / np.maximum(fk, 1), (1 - cov) / np.maximum(tot - fk, 1))
            q = np.where((tot == fk) | (fk == 0), 1 / tot, q)  # the formula says nothing for this K
            saved = np.mean(np.log2(tot) + np.log2(q))
            cells.append(f"{100 * inside.mean():3.0f}% {100 * np.mean(fk / tot):3.0f}% {saved:5.2f}b")
        print(f"{name:34s} {par:3d} {len(s):6d}  " + "  ".join(f"{c:>16s}" for c in cells))
    base = "  ".join(f"{np.mean([math.log2(math.comb(N, bin(m).count('1'))) for m in cores[b][1].tolist()]):15.1f}b" for b in banks)
    print(f"{'bits per core once K is known':46s}" + base)


if __name__ == "__main__":
    report(candidates(), pickle.load(open(ROOT / "analysis/rhythm/cores.pkl", "rb")))
