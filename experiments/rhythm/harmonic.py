"""Harmonic constraint: each part of a piece chooses one fundamental K and may use only K, 2K, 3K, ...

On a grid of 16 steps the harmonic j K is heard at the frequency j K folded into 0..8 (k and 16 - k are the
same oscillation on the samples). With h harmonics, a part of a piece is described by ONE integer, K = 1..8
(3 bits), instead of a free choice of oscillators. The oscillator k = 0 (density) is always available.

Compared with sparse.py (free choice of m oscillators among 9).

Run:  uv run python experiments/rhythm/harmonic.py
"""
from __future__ import annotations

import collections
import json
import math

import numpy as np

from banks import N, ROOT, split
from coupled import logistic, timeline
from interactions import PARTS, joint
from resonators import KS, design
from sparse import BLOCKS, LOG2, OSC, P, RHO, masked, nll, run


def fold(k: int) -> int:
    k %= N
    return min(k, N - k)


def sets(h: int) -> list[np.ndarray]:
    out = []
    for K in range(1, 9):
        m = np.zeros(len(KS))
        m[0] = 1
        for c in range(1, h + 1):
            m[fold(c * K)] = 1
        out.append(m)
    return out


def choose(A, y, b, cands):
    cost = [nll(masked(A, m) @ b, y) for m in cands]
    return int(np.argmin(cost))


def fit(train, cands, rounds=3):
    b = logistic(np.concatenate([a for a, _ in train]), np.concatenate([y for _, y in train]))
    for _ in range(rounds):
        mats = [masked(a, cands[choose(a, y, b, cands)]) for a, y in train]
        b = logistic(np.concatenate(mats), np.concatenate([y for _, y in train]))
    return b


def held(coef, cands, pattern):
    bar = timeline(np.array([pattern]))
    X = np.tile(bar, (8, 1))
    picks = [choose(design(X, p, RHO, BLOCKS), X[:, p], coef[p], cands) for p in range(P)]
    last = run(coef, [cands[c] for c in picks], np.tile(bar, (4, 1)), 8)[-N:]
    return [bool((last[:, p] == bar[:, p]).all()) for p in range(P)], picks


if __name__ == "__main__":
    pieces, M = joint()
    train_names = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    mats = {(nm, p): (design(x, p, RHO, BLOCKS), x[:, p]) for nm, x in data.items() for p in range(P)}
    test = [nm for nm in data if nm not in train_names]
    nbars = sum(len(data[nm]) // N for nm in test)
    cores = {nm: collections.Counter(tuple(r) for r in M[pieces == nm].tolist()).most_common(1)[0][0] for nm in test}
    rng = np.random.default_rng(0)
    rand = {nm: tuple(int(sum(1 << int(q) for q in rng.choice(N, bin(v).count("1"), replace=False))) for v in c) for nm, c in cores.items()}
    print(f"{'harmonics':>9s} | bits per bar: " + " ".join(f"{p:>6s}" for p in PARTS) + f" {'sum':>6s} | core held: " + " ".join(f"{p:>6s}" for p in PARTS) + " | random held: " + " ".join(f"{p:>6s}" for p in PARTS))
    results = {}
    for h in (1, 2, 3, 4):
        cands = sets(h)
        coef, row = [], []
        for p in range(P):
            b = fit([mats[(nm, p)] for nm in data if nm in train_names], cands)
            coef.append(b)
            tot = sum(nll(masked(*[mats[(nm, p)][0], cands[choose(*mats[(nm, p)], b, cands)]]) @ b, mats[(nm, p)][1]) / LOG2 + 3 for nm in test)
            row.append(tot / nbars)
        hc, hr, cnt = np.zeros(P), np.zeros(P), np.zeros(P)
        fund = np.zeros((P, 8))
        for nm in test:
            ok, picks = held(coef, cands, cores[nm])
            okr, _ = held(coef, cands, rand[nm])
            for p in range(P):
                if cores[nm][p]:
                    cnt[p] += 1
                    hc[p] += ok[p]
                    hr[p] += okr[p]
                    fund[p, picks[p]] += 1
        results[h] = {"bits": row, "core": (hc / cnt).tolist(), "random": (hr / cnt).tolist(), "fundamental": (fund / cnt[:, None]).tolist()}
        print(f"{h:9d} |               " + " ".join(f"{v:6.2f}" for v in row) + f" {sum(row):6.2f} |            " + " ".join(f"{100 * v:5.0f}%" for v in hc / cnt) + " |              " + " ".join(f"{100 * v:5.0f}%" for v in hr / cnt))
    json.dump(results, open(ROOT / "analysis/rhythm/harmonic_results.json", "w"), indent=1)
    print("\nfundamental K chosen to hold the cores with 3 harmonics (share of the pieces), K = 1..8")
    for p, part in enumerate(PARTS):
        print(f"  {part:5s} " + " ".join(f"{100 * v:3.0f}" for v in results[3]["fundamental"][p]))
