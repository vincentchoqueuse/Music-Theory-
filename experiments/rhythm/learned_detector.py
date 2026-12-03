"""Learn the detector instead of choosing it.

The latent of a bar is a rotation: at step n its phase is theta[n] = 2 pi K (n - phi) / N (chapter 5: the
state of a sinusoid is a point on a circle). A detector is then any function of that phase:

    P(x[n] = 1) = sigmoid( a[w(n)] + b_K + h(theta[n]) ),   h(theta) = sum_j c_j cos(j theta) + d_j sin(j theta)

- J = 1, cosine only: the gate of chapter 5 (soft), h = g cos(theta).
- more harmonics: a free shape. A narrow peak at theta = 0 is a detector of tops; a peak before 0 is an
  anticipation; a second bump is a second event per period.
The shape h is shared by all the bars of a bank; a bar keeps only K and phi. Fitted on half of the pieces,
measured in bits per bar on the other half.

Run:  uv run python experiments/rhythm/learned_detector.py
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp

from banks import N, load, split
from evaluate import W, counts

n = np.arange(N)
COMPS = [(0, 0.0)] + [(K, phi) for K in range(1, 9) for phi in np.arange(0, N / K, 0.5)]
KC = np.array([c[0] for c in COMPS])
THETA = np.array([2 * np.pi * K * (n - phi) / N for K, phi in COMPS])
ON = (KC > 0)[:, None]
NK = 9


def features(J: int, sines: bool):
    f = []
    for j in range(1, J + 1):
        f.append(np.cos(j * THETA) * ON)
        if sines and j > 1:  # the sine of the first harmonic is only a shift of phi
            f.append(np.sin(j * THETA) * ON)
    return np.array(f)  # (features, components, N)


def fit(X, w, Phi, seed=0):
    nf = len(Phi)

    def unpack(t):
        return t[:5], t[5:5 + NK], t[5 + NK:5 + NK + nf], t[5 + NK + nf:]

    def loss(t):
        a, b, c, lp = unpack(t)
        lp = lp - logsumexp(lp)
        Z = a[W][None, :] + b[KC][:, None] + np.tensordot(c, Phi, 1)
        LL = X @ Z.T - np.logaddexp(0, Z).sum(1)[None, :] + lp[None, :]
        tot = logsumexp(LL, 1)
        R = np.exp(LL - tot[:, None])
        mass = w @ R
        G = R.T @ (w[:, None] * X) - mass[:, None] * expit(Z)
        grad = np.concatenate([[G[:, W == v].sum() for v in range(5)], np.bincount(KC, G.sum(1), NK),
                               (Phi * G[None]).sum((1, 2)), mass - np.exp(lp) * w.sum()])
        return -(w @ tot), -grad

    rng = np.random.default_rng(seed)
    t0 = np.concatenate([np.zeros(5), -np.ones(NK), [2.0] + [0.0] * (nf - 1), rng.normal(0, 0.01, len(COMPS))])
    t = minimize(loss, t0, jac=True, method="L-BFGS-B", options={"maxiter": 800}).x
    return t, lambda Xt, wt: loss_bits(t, Xt, wt, Phi, unpack)


def loss_bits(t, X, w, Phi, unpack):
    a, b, c, lp = unpack(t)
    Z = a[W][None, :] + b[KC][:, None] + np.tensordot(c, Phi, 1)
    LL = X @ Z.T - np.logaddexp(0, Z).sum(1)[None, :] + (lp - logsumexp(lp))[None, :]
    return float(-(w @ logsumexp(LL, 1)) / w.sum() / math.log(2))


SHAPES = {"gate: cos": (1, False), "2 harmonics, even": (2, False), "4 harmonics, even": (4, False),
          "2 harmonics, free": (2, True), "4 harmonics, free": (4, True)}

if __name__ == "__main__":
    grid = np.linspace(-np.pi, np.pi, 17)
    print("bits per bar on held-out pieces; then the learned shape h(theta), theta from -180 to 180 degrees in steps of 22.5")
    for bank, (pieces, masks) in load().items():
        if bank == "site corpus":
            continue
        tr = split(pieces)
        (X, w), (Xt, wt) = counts(masks[tr]), counts(masks[~tr])
        print(f"\n--- {bank}")
        for name, (J, sines) in SHAPES.items():
            Phi = features(J, sines)
            t, score = fit(X, w, Phi)
            c = t[5 + NK:5 + NK + len(Phi)]
            h, q = np.zeros_like(grid), 0
            for j in range(1, J + 1):
                h += c[q] * np.cos(j * grid)
                q += 1
                if sines and j > 1:
                    h += c[q] * np.sin(j * grid)
                    q += 1
            print(f"  {name:20s} {score(Xt, wt):6.2f} bits   h: " + " ".join(f"{v:5.1f}" for v in h - h.max()))
