"""The periodic memory written with oscillators: a bank of damped rotations driven by the events.

State of part p, one complex number per frequency k of the grid (k = 0..8 periods per bar):

    z_k[n] = rho e^{j 2 pi k / N} z_k[n-1] + x_p[n]          a rotation, damped (rho < 1), kicked by each event

Each oscillator turns at its own speed and remembers the events that came in step with it. Its forecast for
the next step is the real part of the state turned once more, f_k[n] = Re( e^{j 2 pi k / N} z_k[n-1] ).

    drive_p[n] = a_p[w(n)] + sum_k g_k f_k[n]                 clock + oscillators
               + r_p x_p[n-1] + r'_p x_p[n-2]                 recovery of the limb
               + sum_q c_pq x_q[n], ...                       coupling with the other parts
    P(x_p[n] = 1) = sigmoid(drive_p[n])                       the gate, with noise

With all the frequencies and equal gains the bank is exactly "the same step one bar before, two bars before, ..."
(a comb filter); with a few frequencies it is a smoother memory. rho sets how many bars are remembered.

Run:  uv run python experiments/rhythm/resonators.py
"""
from __future__ import annotations

import numpy as np

from banks import N, split
from coupled import bits, lag, logistic, timeline
from evaluate import W
from interactions import PARTS, joint

KS = range(0, 9)


def forecasts(x, rho):
    """f_k[n] for k in KS: columns, from the events x[0..n-1]."""
    rot = rho * np.exp(2j * np.pi * np.array(KS) / N)
    z = np.zeros(len(KS), complex)
    out = np.zeros((len(x), len(KS)))
    for t in range(len(x)):
        out[t] = (np.exp(2j * np.pi * np.array(KS) / N) * z).real
        z = rot * z + x[t]
    return out


def design(X, part, rho, blocks, ks=None):
    T = len(X)
    cols = [(np.tile(W, T // N) == v).astype(float) for v in range(5)]
    F = forecasts(X[:, part], rho)
    cols += [F[:, i] for i, k in enumerate(KS) if ks is None or k in ks]
    if "recovery" in blocks:
        cols += [lag(X[:, part], 1), lag(X[:, part], 2)]
    if "coupling" in blocks:
        for q in range(X.shape[1]):
            if q != part:
                cols += [lag(X[:, q], d) for d in (0, 1, 2) if not (d == 0 and q > part)]
    if "cross" in blocks:
        for q in range(X.shape[1]):
            if q != part:
                cols += list(forecasts(X[:, q], rho).T)
    return np.array(cols).T


if __name__ == "__main__":
    pieces, M = joint()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    nbars = sum(len(x) // N for nm, x in data.items() if nm not in train)

    def run(rho, blocks, ks=None):
        row, gains = [], []
        for p in range(len(PARTS)):
            A = np.concatenate([design(x, p, rho, blocks, ks) for nm, x in data.items() if nm in train])
            y = np.concatenate([x[:, p] for nm, x in data.items() if nm in train])
            At = np.concatenate([design(x, p, rho, blocks, ks) for nm, x in data.items() if nm not in train])
            yt = np.concatenate([x[:, p] for nm, x in data.items() if nm not in train])
            b = logistic(A, y)
            row.append(bits(At, yt, b) / nbars)
            gains.append(b[5:5 + (len(KS) if ks is None else len(ks))])
        return row, gains

    print(f"bits per bar on held-out pieces ({nbars} bars). Reference (coupled.py): clock only 39.10, full model 23.10\n")
    print(f"{'model':52s} " + " ".join(f"{p:>7s}" for p in PARTS) + f" {'sum':>7s}")
    for half in (1, 2, 4):
        rho = 0.5 ** (1 / (half * N))
        row, _ = run(rho, [])
        print(f"{'clock + 9 oscillators, memory halves in ' + str(half) + ' bar(s)':52s} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}")
    rho = 0.5 ** (1 / (2 * N))
    for name, blocks, ks in (("  only the clock frequencies k = 0, 1, 2, 4, 8", [], (0, 1, 2, 4, 8)),
                             ("  + recovery of the limb", ["recovery"], None),
                             ("  + coupling between parts", ["recovery", "coupling"], None),
                             ("  + oscillators of the other parts", ["recovery", "coupling", "cross"], None)):
        row, gains = run(rho, blocks, ks)
        print(f"{name:52s} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}")
    _, gains = run(rho, ["recovery", "coupling"])
    print("\ngains g_k of the oscillators, k = 0..8 periods per bar (memory halves in 2 bars)")
    for p, g in zip(PARTS, gains):
        print(f"  {p:5s} " + " ".join(f"{v:5.2f}" for v in g))
