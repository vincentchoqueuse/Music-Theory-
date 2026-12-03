"""A drum kit as coupled units: each part decides at each step from the clock, its own past and the other parts.

    P(x_p[n] = 1) = sigmoid( drive_p[n] ),
    drive_p[n] = a_p[w(n)]                                  the clock (metric weight of the step)
               + sum_d m_p[d] x_p[n - d],  d = 16, 32       periodic memory: the bar before, two bars before
               + sum_d r_p[d] x_p[n - d],  d = 1, 2, 3, 4   recovery of the limb after a stroke
               + sum_q sum_d c_pq[d] x_q[n - d]             coupling with the other parts (d = 0, 1, 2)
               + tempo terms                                the recovery depends on the tempo

The parts are read in the order kick, snare, hihat inside a step, so a part may see the parts before it at
the same step (d = 0): the product of the three probabilities is a proper probability of the whole bar.
Fitted on half of the pieces; the table gives bits per bar on the other half, for each part and their sum.

Run:  uv run python experiments/rhythm/coupled.py
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from banks import N, split
from evaluate import W
from interactions import PARTS, joint
from latentgrid import gmd


def timeline(M):
    """Bars of one piece (rows: bars, columns: parts as masks) -> array steps x parts of 0/1."""
    return np.array([[(m >> q) & 1 for m in bar] for bar in M.tolist() for q in range(N)], dtype=float)


def lag(x, d):
    out = np.zeros_like(x)
    if d == 0:
        return x.copy()
    out[d:] = x[:-d]
    return out


def design(X, part, tempo, blocks):
    """Columns of the regression for one part of one piece; returns (matrix, names)."""
    T = len(X)
    cols, names = [], []
    for v in range(5):
        cols.append((np.tile(W, T // N) == v).astype(float)); names.append(f"clock w{v}")
    if "memory" in blocks:
        for d in (16, 32):
            cols.append(lag(X[:, part], d)); names.append(f"self -{d}")
    if "recovery" in blocks:
        for d in (1, 2, 3, 4):
            cols.append(lag(X[:, part], d)); names.append(f"self -{d}")
    if "coupling" in blocks:
        for q in range(X.shape[1]):
            if q == part:
                continue
            for d in (0, 1, 2):
                if d == 0 and q > part:
                    continue
                cols.append(lag(X[:, q], d)); names.append(f"{PARTS[q]} -{d}")
            cols.append(lag(X[:, q], 16)); names.append(f"{PARTS[q]} -16")
    if "tempo" in blocks:
        cols.append(np.full(T, tempo)); names.append("tempo")
        cols.append(tempo * lag(X[:, part], 1)); names.append("tempo x self -1")
        cols.append(tempo * lag(X[:, part], 2)); names.append("tempo x self -2")
        cols.append((np.arange(T) // N % 4 == 3).astype(float)); names.append("4th bar of a phrase")
    return np.array(cols).T, names


def logistic(A, y):
    def loss(b):
        z = A @ b
        return np.logaddexp(0, z).sum() - y @ z + 1e-3 * b @ b, A.T @ (expit(z) - y) + 2e-3 * b
    return minimize(loss, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 500}).x


def bits(A, y, b):
    z = A @ b
    return float((np.logaddexp(0, z).sum() - y @ z) / math.log(2))


MODELS = {"clock only": [], "+ periodic memory": ["memory"], "+ recovery of the limb": ["memory", "recovery"],
          "+ coupling between parts": ["memory", "recovery", "coupling"], "+ tempo and phrase": ["memory", "recovery", "coupling", "tempo"]}

if __name__ == "__main__":
    pieces, M = joint()
    bpm = {r["midi_filename"]: (float(r["bpm"]) - 100) / 40 for r in gmd.metadata()}
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    nbars = sum(len(x) // N for nm, x in data.items() if nm not in train)
    print(f"bits per bar on held-out pieces ({nbars} bars); raw = 16 per part, 48 for the three parts\n")
    print(f"{'model':28s} " + " ".join(f"{p:>7s}" for p in PARTS) + f" {'sum':>7s}")
    keep = {}
    for name, blocks in MODELS.items():
        row = []
        for p in range(len(PARTS)):
            tr = [design(x, p, bpm[nm], blocks) for nm, x in data.items() if nm in train]
            te = [design(x, p, bpm[nm], blocks) for nm, x in data.items() if nm not in train]
            A, y = np.concatenate([a for a, _ in tr]), np.concatenate([x[:, p] for nm, x in data.items() if nm in train])
            At, yt = np.concatenate([a for a, _ in te]), np.concatenate([x[:, p] for nm, x in data.items() if nm not in train])
            b = logistic(A, y)
            row.append(bits(At, yt, b) / nbars)
            keep[(name, p)] = dict(zip(tr[0][1], b))
        print(f"{name:28s} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}")
    print("\ncoefficients of the full model (a positive number makes an event more likely)")
    for p, part in enumerate(PARTS):
        c = keep[("+ tempo and phrase", p)]
        print(f"  {part:5s} " + "  ".join(f"{k} {v:+.1f}" for k, v in c.items() if not k.startswith("clock")))
