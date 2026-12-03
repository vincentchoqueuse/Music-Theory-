"""Which rhythms does the machine of oscillators fall into by itself?

The fitted model (generate.py) is started on random bars (random patterns for the three parts, played 4 times),
then runs alone with the hard gate for 24 bars. The last bar is where it settled. Are these bars real rhythms?

Run:  uv run python experiments/rhythm/attractors.py
"""
from __future__ import annotations

import collections

import numpy as np

from banks import N, split, to_string
from coupled import timeline
from generate import P, fit, masks, run
from interactions import PARTS, joint

if __name__ == "__main__":
    pieces, M = joint()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    coef = fit(data, train)
    rng = np.random.default_rng(0)
    bank = [collections.Counter(M[:, p].tolist()) for p in range(P)]
    ks = [np.array([bin(m).count("1") for m in M[:, p].tolist() if m]) for p in range(P)]
    ends, stable, moved, in_bank_start, in_bank_end = collections.defaultdict(collections.Counter), [], [], [], []
    for trial in range(400):
        start = tuple(int(sum(1 << int(q) for q in rng.choice(N, int(rng.choice(ks[p])), replace=False))) for p in range(P))
        gen = masks(run(coef, np.tile(timeline(np.array([start])), (4, 1)), 24, True, rng))
        stable.append(gen[-1] == gen[-2])
        for p in range(P):
            ends[p][gen[-1][p]] += 1
            moved.append(gen[-1][p] != start[p])
            in_bank_start.append(start[p] in bank[p])
            in_bank_end.append(gen[-1][p] in bank[p])
    print(f"400 random starts. The machine has settled (last two bars equal) in {100 * np.mean(stable):.0f}% of the runs.")
    print(f"A part changed its pattern in {100 * np.mean(moved):.0f}% of the cases.")
    print(f"Patterns that exist in the bank: {100 * np.mean(in_bank_start):.0f}% of the random starts, {100 * np.mean(in_bank_end):.0f}% of the final bars.\n")
    for p, part in enumerate(PARTS):
        tot = sum(bank[p].values())
        print(f"{part}: {len(ends[p])} distinct final patterns; the most frequent, with their share of the real bars")
        for m, v in ends[p].most_common(8):
            print(f"   {to_string(m)}  reached {v:3d} times   real bars {100 * bank[p][m] / tot:5.2f}%")
