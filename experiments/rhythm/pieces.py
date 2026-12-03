"""Change of scale: describe a piece, not a bar.

Model of one part of a piece: S templates (its sections), each a cycle of L bars (16 L steps); every cycle of
the piece is one of the templates seen through the noise channel of evaluate.py (an event dropped with
probability p_del, a step filled with probability p_ins[weight]).

Cost of a piece, in bits, everything included:
  2 bits for S  +  S templates of 16 L bits  +  one label per cycle  +  the noise of each cycle
The labels are coded with one number, the probability that a cycle keeps the label of the previous one.
The channel (6 numbers) and that probability are fitted on half of the pieces; the table gives bits per bar
on the other half. S = 0 is the noise alone (one probability per weight of the step).

Run:  uv run python experiments/rhythm/pieces.py
"""
from __future__ import annotations

import math

import numpy as np

from banks import N, split
from evaluate import W
from interactions import PARTS, joint

LOG2 = math.log(2)


def units(masks: np.ndarray, L: int) -> np.ndarray:
    """Cycles of L bars as rows of 16 L bits (the incomplete last cycle is dropped)."""
    m = masks[: len(masks) // L * L]
    b = ((m[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float32)
    return b.reshape(-1, L * N)


def costs(X, T, pdel, pins, L):
    """Bits to write each row of X from each template of T through the channel (rows of X by rows of T)."""
    pin = np.tile(pins[W], L)
    a = np.where(T > 0, math.log((1 - pdel) / pdel), np.log(pin / (1 - pin))[None, :])
    b = np.where(T > 0, math.log(pdel), np.log(1 - pin)[None, :]).sum(1)
    return -(X @ a.T + b[None, :]) / LOG2


def describe(X, S, L, pdel, pins, stay):
    """Greedy choice of S templates among the cycles of the piece. Returns (bits, templates, labels)."""
    if S == 0 or len(X) == 0:
        return 2 + costs(X, np.zeros((1, X.shape[1]), np.float32), pdel, pins, L).sum(), np.zeros((0, X.shape[1])), np.zeros(len(X), int)
    cand = np.unique(X, axis=0)
    C = costs(X, cand, pdel, pins, L)
    chosen, best = [], np.full(len(X), np.inf)
    for _ in range(min(S, len(cand))):
        gain = np.minimum(best[:, None], C).sum(0)
        c = int(np.argmin(gain))
        chosen.append(c)
        best = np.minimum(best, C[:, c])
    labels = np.argmin(C[:, chosen], 1)
    s = len(chosen)
    same = labels[1:] == labels[:-1]
    label_bits = math.log2(s) if s > 1 else 0.0
    if s > 1:
        label_bits += -(same * math.log2(stay) + (~same) * math.log2((1 - stay) / (s - 1))).sum()
    return 2 + s * 16 * L + label_bits + best.sum(), cand[chosen], labels


def fit_channel(train, S, L, rounds=4):
    pdel, pins, stay = 0.1, np.full(5, 0.05), 0.8
    for _ in range(rounds):
        drop = keep = 0.0
        ins, free = np.zeros(5), np.zeros(5)
        st = tr = 0
        wt = np.tile(np.eye(5)[W], (L, 1))
        for X in train:
            _, T, lab = describe(X, S, L, pdel, pins, stay)
            A = T[lab] if len(T) else np.zeros_like(X)
            drop += (A * (1 - X)).sum()
            keep += A.sum()
            ins += ((1 - A) * X).sum(0) @ wt
            free += (1 - A).sum(0) @ wt
            st += (lab[1:] == lab[:-1]).sum()
            tr += max(len(lab) - 1, 0)
        pdel = float(np.clip(drop / max(keep, 1), 1e-3, 0.5))
        pins = np.clip(ins / np.maximum(free, 1), 1e-3, 0.5)
        stay = float(np.clip(st / max(tr, 1), 0.05, 0.99))
    return pdel, pins, stay


if __name__ == "__main__":
    pieces, M = joint()
    tr_names = set(np.unique(pieces[split(pieces)]).tolist())
    names = np.unique(pieces)
    print("bits per bar on held-out pieces (16 = raw). Rows: number of sections S; columns: cycle of L bars")
    for i, part in enumerate(PARTS):
        seq = {nm: M[pieces == nm, i] for nm in names}
        seq = {nm: m for nm, m in seq.items() if len(m) >= 8 and (m > 0).mean() > 0.5}
        train = [nm for nm in seq if nm in tr_names]
        test = [nm for nm in seq if nm not in tr_names]
        nbars = sum(len(seq[nm]) for nm in test)
        print(f"\n--- {part}: {len(test)} held-out pieces, {nbars} bars, median {int(np.median([len(seq[nm]) for nm in test]))} bars per piece")
        print("        " + "".join(f"{'L = ' + str(L):>10s}" for L in (1, 2, 4)) + "    (p_del, share of cycles equal to their template, for L = 1)")
        best = {}
        for S in (0, 1, 2, 3, 4):
            row = []
            for L in (1, 2, 4):
                ch = fit_channel([units(seq[nm], L) for nm in train], S, L)
                tot = bars = exact = cyc = 0
                for nm in test:
                    X = units(seq[nm], L)
                    b, T, lab = describe(X, S, L, *ch)
                    best.setdefault((nm, L), []).append(b)
                    tot += b
                    bars += len(X) * L
                    if S and len(T):
                        exact += (T[lab] == X).all(1).sum()
                        cyc += len(X)
                row.append(tot / bars)
                if L == 1:
                    extra = f"    p_del {ch[0]:.2f}, exact {100 * exact / max(cyc, 1):3.0f}%, same label as before {100 * ch[2]:.0f}%"
            print(f"  S = {S} " + "".join(f"{v:10.2f}" for v in row) + extra)
        row = []
        for L in (1, 2, 4):
            row.append(sum(min(best[(nm, L)]) for nm in test) / sum(len(units(seq[nm], L)) * L for nm in test))
        print("  best S" + "".join(f"{v:10.2f}" for v in row) + "    (S chosen for each piece)")
