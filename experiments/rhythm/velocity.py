"""The strength of the strokes: does it carry the structure that the 0/1 patterns lose?

The Groove MIDI Dataset gives a velocity (1..127) for each stroke. A stroke is called loud if its velocity is
at least LOUD (per part, see below), soft otherwise. Three questions, all in bits per bar on held-out pieces,
with the oscillator model of resonators.py (clock + damped oscillators + recovery + coupling):

1. Same target as before (is there a stroke?), but the oscillators are driven by the velocity instead of 0/1.
2. Loud strokes alone, as a pattern of their own: are they more regular than all the strokes?
3. Three levels (silent, soft, loud) written in two decisions, "a stroke?" then "loud?", which is a gate with
   two levels. Compared with tables that only know the position in the bar.

Run:  uv run python experiments/rhythm/velocity.py
"""
from __future__ import annotations

import math
import pickle

import numpy as np

from banks import N, ROOT, split
from coupled import lag, logistic
from evaluate import W
from interactions import PARTS
from latentgrid import gmd
from resonators import forecasts

P = len(PARTS)
RHO = 0.5 ** (1 / (2 * N))
LOUD = {"kick": 64, "snare": 64, "hihat": 64}  # a stroke at or above this velocity is loud


def load():
    path = ROOT / "analysis/rhythm/joint_velocity.pkl"
    if not path.exists():
        bars = gmd.load_beats()
        pickle.dump((np.array([b.file for b in bars]), np.array([[b.velocity[c] for c in PARTS] for b in bars])), open(path, "wb"))
    return pickle.load(open(path, "rb"))


def design(X, part, drives, coupling=True):
    """Clock, one bank of oscillators per drive signal (columns of `drives`), recovery and coupling on the strokes X."""
    T = len(X)
    cols = [(np.tile(W, T // N) == v).astype(float) for v in range(5)]
    for d in drives:
        cols += list(forecasts(d, RHO).T)
    cols += [lag(X[:, part], 1), lag(X[:, part], 2)]
    if coupling:
        for q in range(P):
            if q != part:
                cols += [lag(X[:, q], d) for d in (0, 1, 2) if not (d == 0 and q > part)]
    return np.array(cols).T


def nll_bits(A, y, b):
    z = A @ b
    return float((np.logaddexp(0, z).sum() - y @ z) / math.log(2))


def score(data, train, part, target, drives, where=None):
    """Bits per bar on the held-out pieces. target, drives: functions of the piece dict; where: steps that count."""
    def stack(names):
        A, y = [], []
        for nm in names:
            d = data[nm]
            a, t = design(d["x"], part, drives(d)), target(d)
            keep = np.ones(len(t), bool) if where is None else where(d)
            A.append(a[keep]); y.append(t[keep])
        return np.concatenate(A), np.concatenate(y)
    tr = [nm for nm in data if nm in train]
    te = [nm for nm in data if nm not in train]
    A, y = stack(tr)
    b = logistic(A, y)
    At, yt = stack(te)
    return nll_bits(At, yt, b) / sum(len(data[nm]["x"]) // N for nm in te)


def table(data, train, target, where=None):
    """Reference: one probability per step of the bar."""
    num, den = np.full(N, 0.5), np.full(N, 1.0)
    for nm in data:
        if nm in train:
            t = target(data[nm]); keep = np.ones(len(t), bool) if where is None else where(data[nm])
            pos = np.arange(len(t)) % N
            np.add.at(num, pos[keep], t[keep]); np.add.at(den, pos[keep], 1)
    p = num / den
    bits = bars = 0
    for nm in data:
        if nm not in train:
            t = target(data[nm]); keep = np.ones(len(t), bool) if where is None else where(data[nm])
            pp = p[np.arange(len(t)) % N][keep]
            bits -= (t[keep] * np.log2(pp) + (1 - t[keep]) * np.log2(1 - pp)).sum()
            bars += len(t) // N
    return bits / bars


if __name__ == "__main__":
    pieces, V = load()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {}
    for nm in np.unique(pieces):
        v = V[pieces == nm]  # bars x parts x 16
        if len(v) >= 8:
            vel = v.transpose(0, 2, 1).reshape(-1, P)
            x = (vel > 0).astype(float)
            loud = np.stack([(vel[:, p] >= LOUD[c]).astype(float) for p, c in enumerate(PARTS)], 1)
            data[nm] = {"x": x, "v": vel / 127.0, "loud": loud}
    print("velocity of the strokes (all pieces)")
    for p, c in enumerate(PARTS):
        vel = np.concatenate([d["v"][:, p][d["x"][:, p] > 0] for d in data.values()]) * 127
        q = np.percentile(vel, [10, 25, 50, 75, 90])
        print(f"  {c:5s} strokes {len(vel):6d}   velocity percentiles 10/25/50/75/90: " + " ".join(f"{v:3.0f}" for v in q) + f"   loud (>= {LOUD[c]}): {100 * np.mean(vel >= LOUD[c]):.0f}%")
    print("\nbits per bar on held-out pieces")
    rows = []
    for p, c in enumerate(PARTS):
        any_x = score(data, train, p, lambda d: d["x"][:, p], lambda d: [d["x"][:, p]])
        any_v = score(data, train, p, lambda d: d["x"][:, p], lambda d: [d["v"][:, p]])
        any_xv = score(data, train, p, lambda d: d["x"][:, p], lambda d: [d["x"][:, p], d["v"][:, p]])
        loud_only = score(data, train, p, lambda d: d["loud"][:, p], lambda d: [d["loud"][:, p]])
        loud_tab = table(data, train, lambda d: d["loud"][:, p])
        soft_only = score(data, train, p, lambda d: d["x"][:, p] - d["loud"][:, p], lambda d: [d["x"][:, p] - d["loud"][:, p]])
        hit = lambda d: d["x"][:, p] > 0
        level = score(data, train, p, lambda d: d["loud"][:, p], lambda d: [d["x"][:, p], d["loud"][:, p]], hit)
        level_tab = table(data, train, lambda d: d["loud"][:, p], hit)
        any_tab = table(data, train, lambda d: d["x"][:, p])
        rows.append((c, any_x, any_v, any_xv, loud_only, loud_tab, soft_only, level, level_tab, any_tab))
    print("\n1. a stroke or not (same target as before); the oscillators are driven by ...")
    print(f"   {'':6s} {'0/1':>7s} {'velocity':>9s} {'both':>7s}")
    for c, ax, av, axv, *_ in rows:
        print(f"   {c:6s} {ax:7.2f} {av:9.2f} {axv:7.2f}")
    print(f"   {'sum':6s} {sum(r[1] for r in rows):7.2f} {sum(r[2] for r in rows):9.2f} {sum(r[3] for r in rows):7.2f}")
    print("\n2. the loud strokes as a pattern of their own, and the soft ones (oscillators; in brackets: position table)")
    for c, _, _, _, lo, lt, so, *_ in rows:
        print(f"   {c:6s} loud {lo:6.2f} ({lt:5.2f})    soft {so:6.2f}")
    print("\n3. three levels (silent, soft, loud) = 'a stroke?' + 'loud?'")
    print(f"   {'':6s} {'stroke?':>8s} {'loud?':>7s} {'total':>7s}   position tables: {'stroke?':>8s} {'loud?':>7s} {'total':>7s}")
    for c, ax, _, axv, _, _, _, lv, lvt, at in rows:
        print(f"   {c:6s} {axv:8.2f} {lv:7.2f} {axv + lv:7.2f}                    {at:8.2f} {lvt:7.2f} {at + lvt:7.2f}")
    print(f"   {'sum':6s} {sum(r[3] for r in rows):8.2f} {sum(r[7] for r in rows):7.2f} {sum(r[3] + r[7] for r in rows):7.2f}                    {sum(r[9] for r in rows):8.2f} {sum(r[8] for r in rows):7.2f} {sum(r[9] + r[8] for r in rows):7.2f}")
