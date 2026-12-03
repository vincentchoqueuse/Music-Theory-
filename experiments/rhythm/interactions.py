"""Interactions between the parts of a drum kit (Groove MIDI Dataset): kick, snare, hihat, bar by bar.

Questions
1. Do two parts avoid each other? Per step, share of bars where both play, against what independence would give.
2. How much does one part tell about another? Bits to write a part alone, and once the other part is known
   (a pattern table learned on half of the pieces, measured on the other half; lower bound of what a model can use).
3. Is the union kick + snare simpler than its parts? Coverage of the core unions by the compact formulas.
4. One latent for two parts: kick where a sinusoid is high, snare where it is low (two levels on one curve).

Run:  uv run python experiments/rhythm/interactions.py
"""
from __future__ import annotations

import collections
import math
import pickle

import numpy as np

from banks import N, ROOT, mask, split, to_string
from evaluate import bits
from families import FAMILIES
from formulas import coarse
from latentgrid import gmd

PARTS = ("kick", "snare", "hihat")


def joint():
    path = ROOT / "analysis/rhythm/joint.pkl"
    if not path.exists():
        rows = [(b.file, *(mask(b.pattern[c]) for c in PARTS)) for b in gmd.load_beats()]
        pickle.dump((np.array([r[0] for r in rows]), np.array([r[1:] for r in rows])), open(path, "wb"))
    return pickle.load(open(path, "rb"))


def table_bits(train_keys, train_vals, test_keys, test_vals, alpha=0.5):
    """Mean -log2 P(value | key) on the test bars, with a smoothed table learned on the training bars."""
    table = collections.defaultdict(collections.Counter)
    for k, v in zip(train_keys, train_vals):
        table[k][v] += 1
    out = []
    for k, v in zip(test_keys, test_vals):
        c = table[k]
        out.append(-math.log2((c[v] + alpha) / (sum(c.values()) + alpha * 65536)))
    return float(np.mean(out))


def pair_family(two: bool = False):
    """(high set, low set): steps where a sinusoid (or a sum of two) is above a level, and below another level."""
    n = np.arange(N)
    one = {m: np.cos(2 * np.pi * m * (n[None, :] / N - (np.arange(48) / 48 / m + 1e-3)[:, None])) for m in range(1, 9)}
    sigs = [np.concatenate(list(one.values()))]
    if two:
        for m1 in range(1, 9):
            for m2 in range(m1 + 1, 9):
                sigs.append((one[m1][:, None, :] + one[m2][None, :, :]).reshape(-1, N))
    out = set()
    for s in sigs:
        order = np.argsort(-s, 1)
        ss = np.take_along_axis(s, order, 1)
        w = 1 << order.astype(np.int64)
        hi = np.cumsum(w, 1)  # the c+1 highest steps
        lo = np.cumsum(w[:, ::-1], 1)  # the c+1 lowest steps
        gap = np.concatenate([ss[:, :-1] > ss[:, 1:] + 1e-9, np.ones((len(s), 1), bool)], 1)  # a level fits after rank c
        for a in range(N - 1):
            for b in range(N - 1 - a):
                ok = gap[:, a] & gap[:, N - 2 - b]
                out.update(zip(hi[ok, a].tolist(), lo[ok, b].tolist()))
    return out


if __name__ == "__main__":
    pieces, M = joint()
    X = {p: bits(M[:, i]) for i, p in enumerate(PARTS)}
    print(f"{len(M)} bars, {len(set(pieces.tolist()))} pieces\n")
    print("1. both parts on the same step: observed share of bars / share if independent (mean over the 16 steps)")
    for a, b in (("kick", "snare"), ("kick", "hihat"), ("snare", "hihat")):
        both, ind = (X[a] * X[b]).mean(0), X[a].mean(0) * X[b].mean(0)
        print(f"   {a:5s} & {b:5s}: {100 * both.mean():4.1f}% / {100 * ind.mean():4.1f}%   ratio per step: " + " ".join(f"{v:.1f}" for v in both / np.maximum(ind, 1e-9)))
    print("\n2. bits per bar for a part, alone and once another part is known (pattern tables, held-out pieces)")
    tr = split(pieces)
    for i, a in enumerate(PARTS):
        alone = table_bits([0] * tr.sum(), M[tr, i].tolist(), [0] * (~tr).sum(), M[~tr, i].tolist())
        row = [f"{a:5s} alone {alone:5.2f}"]
        for j, b in enumerate(PARTS):
            if j != i:
                row.append(f"given {b} {table_bits(M[tr, j].tolist(), M[tr, i].tolist(), M[~tr, j].tolist(), M[~tr, i].tolist()):5.2f}")
        print("   " + "   ".join(row))
    print("\n3. core of each piece for the pair (kick, snare), and for their union")
    core_pair, core_union = [], []
    for name in np.unique(pieces):
        rows = M[pieces == name]
        rows = rows[(rows[:, 0] > 0) & (rows[:, 1] > 0)]
        if len(rows) >= 4:
            (k, s), _ = collections.Counter(map(tuple, rows[:, :2].tolist())).most_common(1)[0]
            core_pair.append((k, s))
            core_union.append(k | s)
    c = collections.Counter(core_pair)
    print(f"   {len(core_pair)} pieces, {len(c)} distinct pairs; overlap of kick and snare in the cores: {100 * np.mean([(k & s) != 0 for k, s in core_pair]):.0f}% of the pieces")
    for (k, s), v in c.most_common(8):
        print(f"     kick {to_string(k)}  snare {to_string(s)}  union {''.join('K' if k >> q & 1 else 'S' if s >> q & 1 else '.' for q in range(N))}  {v} pieces")
    fams = {"even sets": set(FAMILIES["even sets M_K"]()[0].tolist()), "even set on a clock": coarse()}
    for label, items in (("kick", [k for k, _ in core_pair]), ("snare", [s for _, s in core_pair]), ("union", core_union)):
        cells = []
        for fname, fam in fams.items():
            by_k = np.bincount([bin(m).count("1") for m in fam], minlength=N + 1)
            cov = np.mean([m in fam for m in items])
            rnd = np.mean([by_k[bin(m).count("1")] / math.comb(N, bin(m).count("1")) for m in items])
            cells.append(f"{fname}: {100 * cov:3.0f}% / {100 * rnd:3.0f}%")
        print(f"   {label:6s} cores written / random   " + "   ".join(cells))
    print("\n4. one latent, two levels: kick = steps above a level, snare = steps below another level")
    for two in (False, True):
        fam = pair_family(two)
        sizes = collections.Counter((bin(a).count("1"), bin(b).count("1")) for a, b in fam)
        cov = np.mean([p in fam for p in core_pair])
        rnd = np.mean([sizes[(bin(k).count("1"), bin(s).count("1"))] / (math.comb(N, bin(k).count("1")) * math.comb(N, bin(s).count("1"))) for k, s in core_pair])
        print(f"   {'sum of two sinusoids' if two else 'one sinusoid':22s} pairs in the family {len(fam):7d}   core pairs written {100 * cov:3.0f}%   random pairs with the same sizes {100 * rnd:6.3f}%")
