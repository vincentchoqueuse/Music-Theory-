"""Simple reference models, on the same held-out pieces and in the same unit (bits per bar, three parts).

- position:      one probability per step of the bar and per part (16 numbers per part).
- previous bar:  the probability of an event depends on the step and on what the part played at the same step
                 one bar before (32 numbers per part): "play the last bar again, with errors".
- step n-gram:   the probability depends on the step and on the last j steps of the part (j = 2, 4, 8),
                 with back-off to shorter contexts: a Markov chain over steps.
- kit n-gram:    same, but the context is the last j steps of the three parts together (j = 1, 2, 4).
- bar and steps: context = same step one bar before + the last j steps of the part (j = 2, 4).
All are count tables with additive smoothing and back-off; nothing is tuned on the held-out pieces.

Run:  uv run python experiments/rhythm/baselines.py
"""
from __future__ import annotations

import collections
import math

import numpy as np

from banks import N, split
from coupled import timeline
from interactions import PARTS, joint

P = len(PARTS)


def contexts(X, p, kind, j):
    """One tuple of nested contexts per step (from the poorest to the richest), for part p."""
    T = len(X)
    pos = np.arange(T) % N
    own = X[:, p].astype(int)
    code = (X.astype(int) @ (1 << np.arange(P)))
    out = []
    for t in range(T):
        levels = [(pos[t],)]
        if kind in ("bar", "bar+steps"):
            levels.append((pos[t], own[t - N] if t >= N else 2))
        if kind in ("steps", "bar+steps"):
            for d in range(1, j + 1):
                levels.append(levels[-1] + (own[t - d] if t >= d else 2,))
        if kind == "kit":
            for d in range(1, j + 1):
                levels.append(levels[-1] + (code[t - d] if t >= d else 8,))
            levels.append(levels[-1] + tuple(int(X[t, q]) for q in range(p)))  # parts already decided at this step
        out.append(levels)
    return out


def evaluate(data, train, kind, j, alpha=0.5):
    row = []
    for p in range(P):
        tables = collections.defaultdict(lambda: [0.0, 0.0])
        for nm, X in data.items():
            if nm in train:
                for levels, y in zip(contexts(X, p, kind, j), X[:, p]):
                    for depth, c in enumerate(levels):
                        tables[(depth, c)][int(y)] += 1
        bits = bars = 0
        for nm, X in data.items():
            if nm not in train:
                bars += len(X) // N
                for levels, y in zip(contexts(X, p, kind, j), X[:, p]):
                    prob = 0.5
                    for depth, c in enumerate(levels):  # back-off: each level is smoothed towards the poorer one
                        n0, n1 = tables.get((depth, c), (0.0, 0.0))
                        prob = (n1 + 2 * alpha * prob) / (n0 + n1 + 2 * alpha)
                    bits -= math.log2(prob if y else 1 - prob)
        row.append(bits / bars)
    return row


MODELS = [("position", "position", 0), ("previous bar", "bar", 0), ("step n-gram, 2 steps", "steps", 2), ("step n-gram, 4 steps", "steps", 4),
          ("step n-gram, 8 steps", "steps", 8), ("kit n-gram, 1 step", "kit", 1), ("kit n-gram, 2 steps", "kit", 2), ("kit n-gram, 4 steps", "kit", 4),
          ("previous bar + 2 steps", "bar+steps", 2), ("previous bar + 4 steps", "bar+steps", 4)]

if __name__ == "__main__":
    pieces, M = joint()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    print("bits per bar on held-out pieces (48 = raw). Oscillator model (resonators.py): 22.98 without, 22.08 with recovery and coupling\n")
    print(f"{'model':26s} " + " ".join(f"{p:>7s}" for p in PARTS) + f" {'sum':>7s}")
    for name, kind, j in MODELS:
        row = evaluate(data, train, kind, j)
        print(f"{name:26s} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}")
