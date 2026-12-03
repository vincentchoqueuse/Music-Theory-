"""How many oscillators does a rhythm need?

Same model as resonators.py, but each part of each piece may use only m of the 9 oscillators (frequencies
k = 0..8 periods per bar); which ones is chosen for the piece (and paid: log2 C(9, m) bits). With m oscillators
the memory of a part is its pattern seen through m frequencies only: the projection onto a few sinusoids of
chapter 16, followed by the gate.

Measures, for m = 0, 1, 2, 3, 4, 6, 9
- bits per bar on held-out pieces (gains refitted for each m on the training pieces);
- hold: the core of each held-out piece is played 4 times, the best m oscillators for that pattern are chosen,
  and the machine runs alone with the hard gate for 8 bars; share of the patterns still exact. Same for random
  patterns with the same numbers of events.

Run:  uv run python experiments/rhythm/sparse.py
"""
from __future__ import annotations

import collections
import math

import numpy as np
from scipy.special import expit

from banks import N, split
from coupled import logistic, timeline
from evaluate import W
from interactions import PARTS, joint
from resonators import KS, design

RHO = 0.5 ** (1 / (2 * N))
ROT = np.exp(2j * np.pi * np.array(KS) / N)
BLOCKS = ["recovery", "coupling"]
P, OSC = len(PARTS), slice(5, 5 + len(KS))
LOG2 = math.log(2)


def nll(z, y):
    return np.logaddexp(0, z).sum(0) - y @ z


def choose(A, y, b, m):
    """Greedy choice of m oscillators for one part of one piece; returns a 0/1 vector over the 9 oscillators."""
    mask = np.zeros(len(KS))
    rest = np.delete(A, np.arange(5, 5 + len(KS)), axis=1) @ np.delete(b, np.arange(5, 5 + len(KS)))
    osc = A[:, OSC] * b[OSC][None, :]
    base = rest.copy()
    for _ in range(m):
        cand = base[:, None] + osc
        cost = nll(cand, y) + 1e9 * mask
        k = int(np.argmin(cost))
        mask[k] = 1
        base = base + osc[:, k]
    return mask


def masked(A, mask):
    B = A.copy()
    B[:, OSC] *= mask[None, :]
    return B


def fit_sparse(train, m, rounds=3):
    """train: list of (A, y) for one part. Alternates the choice of the oscillators and the fit of the gains."""
    b = logistic(np.concatenate([a for a, _ in train]), np.concatenate([y for _, y in train]))
    if m >= len(KS):
        return b
    for _ in range(rounds):
        mats = [masked(a, choose(a, y, b, m)) for a, y in train]
        b = logistic(np.concatenate(mats), np.concatenate([y for _, y in train]))
    return b


def run(coef, masks, seed, free_bars):
    z = np.zeros((P, len(KS)), complex)
    hist = np.zeros((2, P))
    out = []
    for t in range(len(seed) + free_bars * N):
        x = np.zeros(P)
        for p in range(P):
            f = [(W[t % N] == v) * 1.0 for v in range(5)] + list((ROT * z[p]).real * masks[p]) + [hist[0, p], hist[1, p]]
            for q in range(P):
                if q != p:
                    f += ([x[q]] if q < p else []) + [hist[0, q], hist[1, q]]
            x[p] = seed[t, p] if t < len(seed) else float(np.dot(coef[p], f) > 0)
        z = RHO * ROT[None, :] * z + x[:, None]
        hist = np.array([x, hist[0]])
        if t >= len(seed):
            out.append(x)
    return np.array(out)


def held(coef, m, pattern):
    """pattern: one mask per part. True per part if the machine still plays it after 8 bars alone."""
    bar = timeline(np.array([pattern]))
    X = np.tile(bar, (8, 1))
    masks = [choose(design(X, p, RHO, BLOCKS), X[:, p], coef[p], m) if m < len(KS) else np.ones(len(KS)) for p in range(P)]
    last = run(coef, masks, np.tile(bar, (4, 1)), 8)[-N:]
    return [bool((last[:, p] == bar[:, p]).all()) for p in range(P)], masks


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
    print(f"{'oscillators':>11s} | bits per bar: " + " ".join(f"{p:>6s}" for p in PARTS) + f" {'sum':>6s} | core held: " + " ".join(f"{p:>6s}" for p in PARTS) + " | random held: " + " ".join(f"{p:>6s}" for p in PARTS))
    usage = {}
    for m in (0, 1, 2, 3, 4, 6, 9):
        coef, row = [], []
        for p in range(P):
            b = fit_sparse([mats[(nm, p)] for nm in data if nm in train_names], m)
            coef.append(b)
            tot = 0.0
            for nm in test:
                A, y = mats[(nm, p)]
                mask = choose(A, y, b, m) if m < len(KS) else np.ones(len(KS))
                tot += nll(masked(A, mask) @ b, y) / LOG2 + math.log2(math.comb(len(KS), m))
            row.append(tot / nbars)
        hc, hr = np.zeros(P), np.zeros(P)
        cnt = np.zeros(P)
        use = np.zeros((P, len(KS)))
        for nm in test:
            ok, masks = held(coef, m, cores[nm])
            okr, _ = held(coef, m, rand[nm])
            for p in range(P):
                if cores[nm][p]:
                    cnt[p] += 1
                    hc[p] += ok[p]
                    hr[p] += okr[p]
                    use[p] += masks[p]
        usage[m] = use / cnt[:, None]
        print(f"{m:11d} |               " + " ".join(f"{v:6.2f}" for v in row) + f" {sum(row):6.2f} |            " + " ".join(f"{100 * v:5.0f}%" for v in hc / cnt) + " |              " + " ".join(f"{100 * v:5.0f}%" for v in hr / cnt))
    print("\nwhich oscillators are chosen to hold the cores (share of the pieces), k = 0..8 periods per bar")
    for m in (1, 2, 3):
        for p, part in enumerate(PARTS):
            print(f"  m = {m}  {part:5s} " + " ".join(f"{100 * v:3.0f}" for v in usage[m][p]))
