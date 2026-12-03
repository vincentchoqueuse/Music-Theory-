"""Compare families of templates on the banks, in bits per bar on pieces not used for the fit.

Model of a bar: draw a template t from the family (prior: one probability per group), then pass it
through a noise channel: an event of the template is dropped with probability p_del; a step without
event receives one with probability p_ins[w], w the metric weight of the step (5 values).
Code length of a bar x:  -log2 sum_t prior(t) P(x | t).  16 bits = no model.

Run:  uv run python experiments/rhythm/evaluate.py [bank substring] [--piece]
--piece: one template for all the bars of a piece (the piece has one latent, its bars are noisy copies).
"""
from __future__ import annotations

import sys

import numpy as np
from scipy.special import logsumexp

from banks import N, load, split
from families import FAMILIES
from latentgrid.pattern import metric_weights

W = (-metric_weights(N)).astype(int)
WI = np.eye(5)[W]  # N x 5


def bits(masks: np.ndarray) -> np.ndarray:
    return ((masks[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float32)


def counts(masks: np.ndarray):
    u, c = np.unique(masks, return_counts=True)
    return bits(u), c.astype(float)


class Channel:
    """Templates + noise channel, fitted by EM."""

    def __init__(self, masks, groups):
        self.T = bits(masks)
        self.groups = groups
        self.ng = int(groups.max()) + 1
        self.size = np.bincount(groups, minlength=self.ng)
        self.pg = np.full(self.ng, 1.0 / self.ng)
        self.pdel, self.pins = 0.1, np.full(5, 0.05)

    def _loglik(self, X, lo, hi):
        # X: one row per unit (a bar, or the sum of the bars of a piece); self.n: bars per unit
        T = self.T[lo:hi]
        pin = self.pins[W]
        a = np.where(T > 0, np.log((1 - self.pdel) / self.pdel), np.log(pin / (1 - pin))[None, :])
        b = np.where(T > 0, np.log(self.pdel), np.log(1 - pin)[None, :]).sum(1)
        prior = np.log(self.pg[self.groups[lo:hi]] / self.size[self.groups[lo:hi]])
        return X @ a.T.astype(np.float32) + self.n[:, None] * b[None, :] + prior[None, :]

    def _pass(self, X, w, learn, n=None):
        self.n = np.ones(len(X)) if n is None else n
        tot = np.full(len(X), -np.inf)
        chunks = range(0, len(self.T), 4000)
        for lo in chunks:
            tot = np.logaddexp(tot, logsumexp(self._loglik(X, lo, lo + 4000), 1))
        if not learn:
            return tot
        tbar = np.zeros((len(X), N))
        mass = np.zeros(self.ng)
        for lo in chunks:
            R = np.exp(self._loglik(X, lo, lo + 4000) - tot[:, None])
            tbar += R @ self.T[lo:lo + 4000]
            mass += np.bincount(self.groups[lo:lo + 4000], w @ R, self.ng)
        self.pg = (mass + 0.01) / (mass + 0.01).sum()
        wt, nn = w[:, None], self.n[:, None]
        self.pdel = float(np.clip((wt * (nn - X) * tbar).sum() / max((wt * nn * tbar).sum(), 1e-9), 1e-3, 0.5))
        self.pins = np.clip(((wt * X * (1 - tbar)) @ WI).sum(0) / np.maximum(((wt * nn * (1 - tbar)) @ WI).sum(0), 1e-9), 1e-3, 0.5)
        return tot

    def fit(self, X, w, iters=40, n=None):
        for _ in range(iters):
            self._pass(X, w, True, n)
        return self

    def code_length(self, X, w, n=None) -> float:
        """Bits per bar."""
        tot = self._pass(X, w, False, n)
        return float(-(w @ tot) / (w @ self.n) / np.log(2))


def by_piece(pieces, masks):
    """One row per piece: the sum of its bars (how many bars have an event at each step), and its number of bars."""
    names, idx = np.unique(pieces, return_inverse=True)
    S = np.zeros((len(names), N), dtype=np.float32)
    np.add.at(S, idx, bits(masks))
    return S, np.bincount(idx).astype(float)


def free():
    """Any pattern as the template of a piece: 16 bits to say which."""
    return np.arange(1 << N, dtype=np.int64), np.zeros(1 << N, dtype=int)


def run(bank: str, pieces, masks, seed=0, piece_level=False):
    tr = split(pieces, seed)
    if piece_level:
        (Xtr, ntr), (Xte, nte) = by_piece(pieces[tr], masks[tr]), by_piece(pieces[~tr], masks[~tr])
        wtr, wte = np.ones(len(Xtr)), np.ones(len(Xte))
    else:
        (Xtr, wtr), (Xte, wte), ntr, nte = counts(masks[tr]), counts(masks[~tr]), None, None
    rows = []
    fams = dict(FAMILIES, **({"any pattern (16 bits per piece)": free} if piece_level else {}))
    for name, make in fams.items():
        m = Channel(*make()).fit(Xtr, wtr, n=ntr)
        exact = float(np.isin(masks[~tr], make()[0]).mean())
        rows.append((name, len(m.T), m.ng, exact, m.code_length(Xtr, wtr, ntr), m.code_length(Xte, wte, nte), m.pdel, m.pins))
    return rows


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--piece"]
    piece_level = "--piece" in sys.argv
    want = args[0] if args else ""
    for bank, (pieces, masks) in load().items():
        if want not in bank or bank == "site corpus":
            continue
        unit = "one template per PIECE" if piece_level else "one template per bar"
        print(f"\n=== {bank}, {unit}: bits per bar on held-out pieces (16 = no model)")
        print(f"{'family':38s} {'templates':>9s} {'groups':>6s} {'exact':>6s} {'train':>6s} {'test':>6s}  p_del  p_ins strong..weak")
        for name, nt, ng, exact, ltr, lte, pdel, pins in run(bank, pieces, masks, piece_level=piece_level):
            print(f"{name:38s} {nt:9d} {ng:6d} {100 * exact:5.0f}% {ltr:6.2f} {lte:6.2f}  {pdel:.2f}   " + " ".join(f"{v:.2f}" for v in pins))
