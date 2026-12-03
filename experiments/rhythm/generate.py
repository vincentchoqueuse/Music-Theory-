"""Let the oscillator model run alone: does it hold a rhythm, and does it invent plausible ones?

The model of resonators.py (clock + damped oscillators driven by the events + recovery + coupling) is fitted on
half of the pieces. Then, for each held-out piece, the model hears its core bar 4 times (the oscillators are
charged by these events) and runs alone for 8 bars. Two ways to decide:
- hard gate: an event when the probability is above 1/2 (no randomness: a pure machine of oscillators);
- soft gate: an event drawn with the probability (the model as fitted).

Measures
- held: share of the pieces whose generated bar is still exactly the core, 1, 2, 4 and 8 bars after the hand-over;
- for the soft gate, the same share measured on the real pieces (how often the real drummer plays the core
  again 1, 2, 4, 8 bars later), and how often a generated bar is a bar that exists in the bank.

Run:  uv run python experiments/rhythm/generate.py
"""
from __future__ import annotations

import collections

import numpy as np
from scipy.special import expit

from banks import N, split, to_string
from coupled import logistic, timeline
from evaluate import W
from interactions import PARTS, joint
from resonators import KS, design

RHO = 0.5 ** (1 / (2 * N))
ROT = np.exp(2j * np.pi * np.array(KS) / N)
BLOCKS = ["recovery", "coupling"]
P = len(PARTS)


def fit(data, train):
    coef = []
    for p in range(P):
        A = np.concatenate([design(x, p, RHO, BLOCKS) for nm, x in data.items() if nm in train])
        y = np.concatenate([x[:, p] for nm, x in data.items() if nm in train])
        coef.append(logistic(A, y))
    return coef


def run(coef, seed_bars, free_bars, hard, rng, temperature=1.0):
    """seed_bars: array (steps, parts) played to the model; then free_bars bars generated. Returns the generated steps."""
    z = np.zeros((P, len(KS)), complex)
    hist = np.zeros((2, P))  # the last two steps, most recent first
    out = []
    total = len(seed_bars) + free_bars * N
    for t in range(total):
        x = np.zeros(P)
        for p in range(P):
            f = [(W[t % N] == v) * 1.0 for v in range(5)]
            f += list((ROT * z[p]).real)
            f += [hist[0, p], hist[1, p]]
            for q in range(P):
                if q != p:
                    f += ([x[q]] if q < p else []) + [hist[0, q], hist[1, q]]
            pr = expit(np.dot(coef[p], f) / temperature)
            if t < len(seed_bars):
                x[p] = seed_bars[t, p]
            else:
                x[p] = float(pr > 0.5) if hard else float(rng.random() < pr)
        z = RHO * ROT[None, :] * z + x[:, None]
        hist = np.array([x, hist[0]])
        if t >= len(seed_bars):
            out.append(x)
    return np.array(out)


def masks(steps):
    return [tuple(int(sum(1 << q for q in range(N) if bar[q, p])) for p in range(P)) for bar in steps.reshape(-1, N, P)]


if __name__ == "__main__":
    pieces, M = joint()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    coef = fit(data, train)
    rng = np.random.default_rng(0)
    bank = [set(M[:, p].tolist()) for p in range(P)]
    held = {h: collections.defaultdict(list) for h in ("hard", "soft")}
    real = collections.defaultdict(list)
    known = collections.defaultdict(list)
    examples = []
    for nm, x in data.items():
        if nm in train:
            continue
        bars = [tuple(r) for r in M[pieces == nm].tolist()]
        core = collections.Counter(bars).most_common(1)[0][0]
        seed = np.tile(timeline(np.array([core])), (4, 1))
        for mode in ("hard", "soft"):
            gen = masks(run(coef, seed, 8, mode == "hard", rng))
            for p in range(P):
                if core[p] == 0:
                    continue
                for d in (1, 2, 4, 8):
                    held[mode][(p, d)].append(gen[d - 1][p] == core[p])
                if mode == "soft":
                    known[p] += [g[p] in bank[p] for g in gen if g[p]]
            if mode == "hard" and len(examples) < 6:
                examples.append((core, gen[7]))
        for p in range(P):
            idx = [i for i, b in enumerate(bars) if b[p] == core[p] and core[p]]
            for d in (1, 2, 4, 8):
                real[(p, d)] += [bars[i + d][p] == core[p] for i in idx if i + d < len(bars)]
    print("share of the held-out pieces whose bar is still the core, d bars after the model is left alone\n")
    print(f"{'':34s}" + "".join(f"{'d = ' + str(d):>9s}" for d in (1, 2, 4, 8)))
    for p, part in enumerate(PARTS):
        for label, src in (("hard gate (pure machine)", held["hard"]), ("soft gate (with noise)", held["soft"]), ("real drummer", real)):
            print(f"  {part:5s} {label:26s}" + "".join(f"{100 * np.mean(src[(p, d)]):8.0f}%" for d in (1, 2, 4, 8)))
        print(f"  {part:5s} generated bars (soft gate) that exist in the bank: {100 * np.mean(known[p]):.0f}%\n")
    print("examples, hard gate: core given to the model, then its 8th bar alone")
    for core, last in examples:
        for p, part in enumerate(PARTS):
            print(f"  {part:5s} {to_string(core[p])}   ->   {to_string(last[p])}")
        print()


def controls(coef, data, train, pieces, M, rng):
    """Is the machine selective? Same test with random patterns (same numbers of events), and with less noise."""
    cores = {}
    for nm in data:
        if nm not in train:
            cores[nm] = collections.Counter(tuple(r) for r in M[pieces == nm].tolist()).most_common(1)[0][0]
    print("control 1, hard gate, 8 bars alone: share of patterns still held")
    res = collections.defaultdict(list)
    for nm, core in cores.items():
        rnd = tuple(int(sum(1 << int(q) for q in rng.choice(N, bin(m).count("1"), replace=False))) for m in core)
        for label, pat in (("core", core), ("random", rnd)):
            gen = masks(run(coef, np.tile(timeline(np.array([pat])), (4, 1)), 8, True, rng))
            for p in range(P):
                if pat[p]:
                    res[(label, p)].append(gen[7][p] == pat[p])
    for p, part in enumerate(PARTS):
        print(f"  {part:5s} real cores {100 * np.mean(res[('core', p)]):3.0f}%   random patterns with the same number of events {100 * np.mean(res[('random', p)]):3.0f}%")
    print("\ncontrol 2, soft gate with less noise (the drive is divided by a temperature): bar still the core after 1 and 8 bars;")
    print("           then, among the generated bars that differ from the core, share that exist in the bank")
    bank = [set(M[:, p].tolist()) for p in range(P)]
    for temp in (1.0, 0.5, 0.35, 0.25):
        held, known = collections.defaultdict(list), collections.defaultdict(list)
        for nm, core in cores.items():
            gen = masks(run(coef, np.tile(timeline(np.array([core])), (4, 1)), 8, False, rng, temp))
            for p in range(P):
                if core[p]:
                    held[(p, 1)].append(gen[0][p] == core[p])
                    held[(p, 8)].append(gen[7][p] == core[p])
                    known[p] += [g[p] in bank[p] for g in gen if g[p] and g[p] != core[p]]
        print(f"  temperature {temp:4.2f}  " + "   ".join(f"{part} {100 * np.mean(held[(p, 1)]):3.0f}% {100 * np.mean(held[(p, 8)]):3.0f}%  variations in bank {100 * np.mean(known[p]) if known[p] else 0:3.0f}%" for p, part in enumerate(PARTS)))


if __name__ == "__main__":
    print()
    controls(coef, data, train, pieces, M, np.random.default_rng(1))
