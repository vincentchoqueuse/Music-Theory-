"""Reference network: how many bits per bar does a flexible model reach on the same data?

A GRU reads the kit step by step. Input at step n: the three parts at step n - 1 and the position in the bar.
Output: the probability of kick, then of snare given the kick of this step, then of hi-hat given both (same
order as coupled.py, so the three numbers multiply into a proper probability of the bar).
It is a yardstick, not a model of the site: it says how much structure is left for the oscillators to explain.

Same split as everywhere (half of the pieces); a tenth of the training pieces is kept to choose when to stop.

Run:  uv run --group experiments python experiments/rhythm/rnn.py [hidden sizes] [--bars]
--bars: the network also receives what was played 16 and 32 steps before (it need not learn to count a bar).
"""
from __future__ import annotations

import math
import sys

import numpy as np
import torch
from torch import nn

from banks import N, split
from coupled import timeline
from interactions import PARTS, joint

P = len(PARTS)


LAGS = [1]  # steps of the past given to the network as inputs; [1, 16, 32] also gives it the bars before


def features(X: np.ndarray):
    """X: steps x parts. Returns inputs (the parts at the lags, the position in the bar) and targets."""
    T = len(X)
    past = [np.vstack([np.zeros((d, P)), X[:-d]])[:T] for d in LAGS]
    pos = np.eye(N)[np.arange(T) % N]
    return torch.tensor(np.hstack(past + [pos]), dtype=torch.float32), torch.tensor(X.copy(), dtype=torch.float32)


class Net(nn.Module):
    def __init__(self, hidden: int):
        super().__init__()
        self.gru = nn.GRU(P * len(LAGS) + N, hidden, batch_first=True)
        self.heads = nn.ModuleList([nn.Linear(hidden + p, 1) for p in range(P)])

    def forward(self, inp, tgt):
        h, _ = self.gru(inp)
        return torch.cat([head(torch.cat([h, tgt[..., :p]], -1)) for p, head in enumerate(self.heads)], -1)


def bits(model, seqs):
    """Bits per bar, per part, on whole pieces (the state runs through the piece)."""
    model.eval()
    tot, bars = torch.zeros(P), 0
    with torch.no_grad():
        for inp, tgt in seqs:
            loss = nn.functional.binary_cross_entropy_with_logits(model(inp[None], tgt[None])[0], tgt, reduction="none")
            tot += loss.sum(0)
            bars += len(tgt) // N
    return (tot / bars / math.log(2)).tolist()


def train(hidden: int, seed: int = 0, epochs: int = 60, chunk: int = 16 * N):
    torch.manual_seed(seed)
    pieces, M = joint()
    names = np.unique(pieces)
    tr = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in names if (pieces == nm).sum() >= 8}
    train_names = sorted(nm for nm in data if nm in tr)
    rng = np.random.default_rng(seed)
    val_names = set(rng.permutation(train_names)[: len(train_names) // 10].tolist())
    fit = [features(data[nm]) for nm in train_names if nm not in val_names]
    val = [features(data[nm]) for nm in train_names if nm in val_names]
    test = [features(data[nm]) for nm in data if nm not in tr]
    model = Net(hidden)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    best, best_state, patience = math.inf, None, 0
    for epoch in range(epochs):
        model.train()
        chunks = []
        for inp, tgt in fit:
            off = int(rng.integers(0, N)) * 0  # chunks start on a bar line
            for s in range(off, len(tgt) - chunk + 1, chunk // 2):
                chunks.append((inp[s:s + chunk], tgt[s:s + chunk]))
            if len(tgt) < chunk:
                continue
        order = rng.permutation(len(chunks))
        for b in range(0, len(order), 32):
            batch = [chunks[c] for c in order[b:b + 32]]
            inp = torch.stack([c[0] for c in batch])
            tgt = torch.stack([c[1] for c in batch])
            loss = nn.functional.binary_cross_entropy_with_logits(model(inp, tgt), tgt)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        v = sum(bits(model, val))
        if v < best - 1e-3:
            best, patience = v, 0
            best_state = {k: t.clone() for k, t in model.state_dict().items()}
        else:
            patience += 1
            if patience >= 8:
                break
    model.load_state_dict(best_state)
    return model, bits(model, test), best, epoch + 1, sum(p.numel() for p in model.parameters())


if __name__ == "__main__":
    if "--bars" in sys.argv:
        LAGS[:] = [1, 16, 32]
    sizes = [int(a) for a in sys.argv[1:] if a != "--bars"] or [96]
    print("bits per bar on held-out pieces (48 = raw). Oscillators: 22.08 (all 9), 21.84 (6 chosen per piece); free autoregression on 48 steps: 22.04\n")
    print(f"{'network':22s} {'weights':>8s} {'epochs':>6s} " + " ".join(f"{p:>7s}" for p in PARTS) + f" {'sum':>7s}   (validation {''})")
    for h in sizes:
        _, row, val, ep, npar = train(h)
        print(f"{'GRU, ' + str(h) + ' units' + (' + bars' if len(LAGS) > 1 else ''):22s} {npar:8d} {ep:6d} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}   ({val:.2f})")
