"""First look at the banks: which patterns are played, and what simple structure they have.

Run:  uv run python experiments/rhythm/explore.py
"""
from __future__ import annotations

import collections

import numpy as np

from banks import N, load, to_string
from latentgrid.pattern import maximally_even, metric_weights


def rot(m: int, r: int) -> int:
    return ((m << r) | (m >> (N - r))) & 0xFFFF


EUCLID = {rot(int(sum(1 << q for q in np.flatnonzero(maximally_even(k, N)))), r) for k in range(1, N + 1) for r in range(N)}
W = -metric_weights(N)  # 0 = strongest step


def period(m: int) -> int:
    return next(p for p in (1, 2, 4, 8, 16) if rot(m, p) == m)


if __name__ == "__main__":
    for name, (pieces, masks) in load().items():
        c = collections.Counter(masks.tolist())
        tot = len(masks)
        print(f"\n=== {name}: {tot} bars, {len(c)} distinct")
        k = np.array([bin(m).count("1") for m in masks])
        print("events per bar K:", {int(v): f"{100 * np.mean(k == v):.0f}%" for v in np.unique(k) if np.mean(k == v) >= 0.03})
        per = collections.Counter(period(m) for m in masks.tolist())
        print("exact period (steps):", {p: f"{100 * per[p] / tot:.0f}%" for p in (1, 2, 4, 8, 16)})
        half = np.mean([(m & 0xFF) == (m >> 8) for m in masks.tolist()])
        near = np.mean([bin((m & 0xFF) ^ (m >> 8)).count("1") <= 1 for m in masks.tolist()])
        print(f"second half = first half: {100 * half:.0f}%   up to one step: {100 * near:.0f}%")
        x = np.array([[m >> q & 1 for q in range(N)] for m in masks.tolist()])
        print("share of bars with an event, per step:", " ".join(f"{100 * v:.0f}" for v in x.mean(0)))
        print("  same, per weight of the step (strong to weak):", " ".join(f"{100 * x[:, W == w].mean():.0f}" for w in range(5)))
        print("neighbouring events:", f"{100 * np.mean([(m & rot(m, 1)) != 0 for m in masks.tolist()]):.0f}%",
              "  euclidean:", f"{100 * np.mean([m in EUCLID for m in masks.tolist()]):.0f}%")
        cum = 0
        for m, v in c.most_common(12):
            cum += v
            print(f"  {to_string(m)}  {100 * v / tot:5.1f}%  cum {100 * cum / tot:5.1f}%  {'euclid' if m in EUCLID else ''}  period {period(m)}")
