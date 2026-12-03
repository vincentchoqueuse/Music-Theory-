"""One formula with the grid inside the latent: clocks + one sinusoid, read by a gate.

Latent of a bar:   s[n] = a[w(n)] + g_K cos(2 pi K (n - phi) / N) + b_K
  a[w]  : one number per metric weight of the step (the clocks of the grid); 5 numbers for a whole bank
  K, phi: the sinusoid of the bar (K periods, offset phi); the only parameters of a rhythm, with the level
Decision
  soft gate:  P(x[n] = 1) = 1 / (1 + exp(-s[n]))       (used to fit, and to measure in bits)
  hard gate:  x[n] = 1 if s[n] >= level                 (the compact, deterministic formula: K, phi, level)

Fitted on the bars of half of the pieces, measured on the core rhythms of the other half.

Run:  uv run python experiments/rhythm/softgate.py
"""
from __future__ import annotations

import math
import pickle

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logsumexp

from banks import N, ROOT, load, split, to_string
from evaluate import W, bits, counts

n = np.arange(N)
COMPS = [(0, 0.0)] + [(K, phi) for K in range(1, 9) for phi in np.arange(0, N / K, 0.5)]
KC = np.array([c[0] for c in COMPS])
F = np.array([np.cos(2 * np.pi * K * (n - phi) / N) if K else np.zeros(N) for K, phi in COMPS])
NK = 9


def logits(t, clocks=True, sinus=True):
    a, b, g = t[:5] * clocks, t[5:5 + NK], t[5 + NK:5 + 2 * NK] * sinus
    return b[KC][:, None] + a[W][None, :] + g[KC][:, None] * F


def fit(X, w, clocks=True, sinus=True, seed=0):
    comps = slice(None) if sinus else slice(0, 1)

    def loss(t):
        lp = t[5 + 2 * NK:][comps]
        lp = lp - logsumexp(lp)
        Z = logits(t, clocks, sinus)[comps]
        LL = X @ Z.T - np.logaddexp(0, Z).sum(1)[None, :] + lp[None, :]
        tot = logsumexp(LL, 1)
        R = np.exp(LL - tot[:, None])
        mass = w @ R
        G = R.T @ (w[:, None] * X) - mass[:, None] * expit(Z)
        kc, f = KC[comps], F[comps]
        ga = np.array([G[:, W == v].sum() for v in range(5)]) * clocks
        gb = np.bincount(kc, G.sum(1), NK)
        gg = np.bincount(kc, (G * f).sum(1), NK) * sinus
        glp = np.zeros(len(COMPS))
        glp[comps] = mass - np.exp(lp) * w.sum()
        return -(w @ tot), -np.concatenate([ga, gb, gg, glp])

    rng = np.random.default_rng(seed)
    t0 = np.concatenate([np.zeros(5), -np.ones(NK), 2 * np.ones(NK), rng.normal(0, 0.01, len(COMPS))])
    return minimize(loss, t0, jac=True, method="L-BFGS-B", options={"maxiter": 800}).x


def code_length(t, X, w, clocks=True, sinus=True):
    comps = slice(None) if sinus else slice(0, 1)
    lp = t[5 + 2 * NK:][comps]
    Z = logits(t, clocks, sinus)[comps]
    LL = X @ Z.T - np.logaddexp(0, Z).sum(1)[None, :] + (lp - logsumexp(lp))[None, :]
    return float(-(w @ logsumexp(LL, 1)) / w.sum() / math.log(2))


def hard_family(t) -> set[int]:
    """Patterns of the hard gate: every level, on every latent (K, phi)."""
    Z = logits(t)
    order = np.argsort(-Z, 1)
    zs = np.take_along_axis(Z, order, 1)
    out, acc = set(), np.zeros(len(Z), dtype=np.int64)
    for c in range(N):
        acc = acc + (1 << order[:, c])
        nxt = zs[:, c + 1] if c + 1 < N else np.full(len(Z), -np.inf)
        out.update(acc[zs[:, c] > nxt + 1e-9].tolist())
    return out


if __name__ == "__main__":
    cores = pickle.load(open(ROOT / "analysis/rhythm/cores.pkl", "rb"))
    print("bits per core rhythm on held-out pieces (lower is better)")
    print(f"{'bank':17s} {'K, then':>8s} {'per':>7s} {'per':>6s} {'sinus':>6s} {'clocks':>7s} {'clocks+':>8s} | hard gate (K, phi, level): size, cores, random, clock numbers a[w] strong..weak")
    print(f"{'':17s} {'uniform':>8s} {'weight':>7s} {'step':>6s} {'only':>6s} {'only':>7s} {'sinus':>8s} |")
    for bank, (pieces, masks) in load().items():
        if bank == "site corpus":
            continue
        tr = split(pieces)
        X, w = counts(masks[tr])
        test = np.array([m for p, m in zip(cores[bank][0], cores[bank][1].tolist()) if p in set(pieces[~tr].tolist())])
        train = np.array([m for p, m in zip(cores[bank][0], cores[bank][1].tolist()) if p in set(pieces[tr].tolist())])
        Xc, wc = bits(test), np.ones(len(test))
        k = np.array([bin(m).count("1") for m in test])
        ktr = np.bincount([bin(m).count("1") for m in train], minlength=N + 1) + 0.5
        uniform = np.mean(-np.log2(ktr[k] / ktr.sum()) + [math.log2(math.comb(N, v)) for v in k])
        p = np.clip((w[:, None] * X).sum(0) / w.sum(), 1e-3, 1 - 1e-3)
        per_step = -np.mean(Xc @ np.log2(p) + (1 - Xc) @ np.log2(1 - p))
        row = [uniform]
        res = {}
        for name, (c, s) in {"weight": (1, 0), "sinus": (0, 1), "both": (1, 1)}.items():
            t = fit(X, w, c, s)
            res[name] = (t, code_length(t, Xc, wc, c, s))
        fam = hard_family(res["both"][0])
        by_k = np.bincount([bin(m).count("1") for m in fam], minlength=N + 1)
        inside = np.mean([m in fam for m in test.tolist()])
        rnd = np.mean([by_k[v] / math.comb(N, v) for v in k])
        a = res["both"][0][:5]
        print(f"{bank:17s} {uniform:8.1f} {res['weight'][1]:7.1f} {per_step:6.1f} {res['sinus'][1]:6.1f} {res['weight'][1]:7.1f} {res['both'][1]:8.1f} | "
              f"{len(fam):5d} {100 * inside:3.0f}% {100 * rnd:3.0f}%   " + " ".join(f"{v:5.1f}" for v in a - a.mean()))
        pickle.dump({"params": res["both"][0], "family": fam}, open(ROOT / f"analysis/rhythm/softgate_{bank.replace(' ', '_')}.pkl", "wb"))
