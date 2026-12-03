"""Low-dimensional representations of a bar of drums: which decoder, which dictionary?

A bar is x in {0,1}^48 (kick, snare, hi-hat on 16 steps). Every method is an encoder and a decoder with a code of
M numbers, learned on half of the pieces and measured on the other half:

    pca          xhat = mean + D c, D learned (principal components), c = D^T (x - mean)      [Ellis & Arroyo 2004]
    logistic     P(x[n] = 1) = sigmoid(b[n] + (D c)[n]), D learned, c = W x + a                [Collins et al. 2001]
    fourier      same decoder, the atoms of D are sinusoids of one part (cos or sin, k = 1..8), chosen greedily
    even         same decoder, the atoms are the even sets M_K of one part (K = 1..8, every rotation), chosen greedily
    deep         48 -> 64 -> M -> 64 -> 48 with tanh, sigmoid output: a floor, not a model

Measures on the held-out bars: bits per bar (cross-entropy of x under the decoder; 48 = raw; the code itself is
not counted, it is M real numbers for everybody) and wrong steps per bar after the step at 1/2.
Control: the same measures on shuffled bars (each part keeps its number of events, at random steps). A representation
that fits music and not chance must be much worse on them.

Run:  uv run --group experiments python experiments/rhythm/representations.py
"""
from __future__ import annotations

import math

import numpy as np
import torch
from torch import nn

from banks import N, split, to_string
from interactions import joint

P = 3
DIMS = (1, 2, 3, 4, 6, 8, 12, 16)


def bars():
    pieces, M = joint()
    X = np.array([[c == "x" for m in row for c in to_string(int(m), N)] for row in M], dtype=np.float32)
    tr = split(pieces)
    return X[tr], X[~tr]


def shuffled(X: np.ndarray, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = X.copy().reshape(len(X), P, N)
    for row in out:
        for p in range(P):
            rng.shuffle(row[p])
    return out.reshape(len(X), P * N)


def measure(prob: np.ndarray, X: np.ndarray):
    p = np.clip(prob, 1e-4, 1 - 1e-4)
    bits = -(X * np.log2(p) + (1 - X) * np.log2(1 - p)).sum(1).mean()
    wrong = ((prob >= 0.5) != (X > 0.5)).sum(1).mean()
    return float(bits), float(wrong)


# ------------------------------------------------------------------------------------------------ dictionaries

def fourier_atoms() -> tuple[np.ndarray, list[str]]:
    n = np.arange(N)
    atoms, names = [], []
    for p in range(P):
        for k in range(1, N // 2 + 1):
            for f, tag in ((np.cos, "cos"), (np.sin, "sin")):
                if k == N // 2 and tag == "sin":
                    continue
                a = np.zeros(P * N)
                a[p * N:(p + 1) * N] = f(2 * np.pi * k * n / N)
                atoms.append(a)
                names.append(f"{'KSH'[p]}{tag}{k}")
    return np.array(atoms, dtype=np.float32), names


def even_atoms() -> tuple[np.ndarray, list[str]]:
    atoms, names, seen = [], [], set()
    for p in range(P):
        for K in range(1, N // 2 + 1):
            for r in range(N):
                idx = (np.floor(np.arange(K) * N / K + 0.5).astype(int) + r) % N
                a = np.zeros(P * N)
                a[p * N + idx] = 1
                key = a.tobytes()
                if key not in seen:
                    seen.add(key)
                    atoms.append(a)
                    names.append(f"{'KSH'[p]}M{K}+{r}")
    return np.array(atoms, dtype=np.float32), names


def greedy(atoms: np.ndarray, X: np.ndarray, m: int) -> list[int]:
    """Forward selection: at each turn the atom that most reduces the squared error of the centred bars."""
    R = X - X.mean(0)
    A = atoms - atoms.mean(1, keepdims=True) * 0
    chosen: list[int] = []
    for _ in range(m):
        best, best_gain = -1, -1.0
        Q = np.linalg.qr(A[chosen].T)[0] if chosen else np.zeros((A.shape[1], 0))
        for i in range(len(A)):
            if i in chosen:
                continue
            v = A[i] - Q @ (Q.T @ A[i])
            nv = v @ v
            if nv < 1e-8:
                continue
            gain = float(((R @ v) ** 2).sum() / nv)
            if gain > best_gain:
                best, best_gain = i, gain
        chosen.append(best)
        v = A[best] - Q @ (Q.T @ A[best])
        v /= np.linalg.norm(v)
        R = R - np.outer(R @ v, v)
    return chosen


# ------------------------------------------------------------------------------------------------ models

class Auto(nn.Module):
    """c = encoder(x); logits = b + decoder(c). `atoms`: fixed dictionary (M x 48), else learned. deep: hidden layers."""

    def __init__(self, m: int, atoms=None, deep: bool = False):
        super().__init__()
        d = P * N
        self.enc = nn.Sequential(nn.Linear(d, 64), nn.Tanh(), nn.Linear(64, m)) if deep else nn.Linear(d, m)
        if deep:
            self.dec = nn.Sequential(nn.Linear(m, 64), nn.Tanh(), nn.Linear(64, d))
        elif atoms is None:
            self.dec = nn.Linear(m, d)
        else:
            self.register_buffer("atoms", torch.tensor(atoms))
            self.bias = nn.Parameter(torch.zeros(d))
            self.dec = lambda c: c @ self.atoms + self.bias

    def forward(self, x):
        return self.dec(self.enc(x))


def fit(model: Auto, Xtr: np.ndarray, epochs: int = 300, seed: int = 0) -> Auto:
    torch.manual_seed(seed)
    X = torch.tensor(Xtr)
    hold = torch.rand(len(X), generator=torch.Generator().manual_seed(seed)) < 0.1
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    best, state, patience = math.inf, None, 0
    for _ in range(epochs):
        model.train()
        perm = torch.randperm(int((~hold).sum()))
        Xt = X[~hold]
        for s in range(0, len(perm), 256):
            xb = Xt[perm[s:s + 256]]
            loss = nn.functional.binary_cross_entropy_with_logits(model(xb), xb)
            opt.zero_grad()
            loss.backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            v = float(nn.functional.binary_cross_entropy_with_logits(model(X[hold]), X[hold]))
        if v < best - 1e-5:
            best, patience, state = v, 0, {k: t.clone() for k, t in model.state_dict().items()}
        else:
            patience += 1
            if patience >= 10:
                break
    model.load_state_dict(state)
    return model


def prob(model: Auto, X: np.ndarray) -> np.ndarray:
    model.eval()
    with torch.no_grad():
        return torch.sigmoid(model(torch.tensor(X))).numpy()


def sinusoid_share(D: np.ndarray) -> float:
    """Mean over the atoms (48-vectors) of the share of energy held by the best single frequency of a single part."""
    out = []
    for a in D:
        a = a.reshape(P, N)
        e = np.abs(np.fft.rfft(a - a.mean(1, keepdims=True), axis=1)) ** 2
        e[:, 1:N // 2] *= 2
        out.append(e.max() / max(e.sum(), 1e-12))
    return float(np.mean(out))


if __name__ == "__main__":
    Xtr, Xte = bars()
    Xrand = shuffled(Xte)
    print(f"bars: {len(Xtr)} to learn, {len(Xte)} held out; 48 steps per bar. Each cell: bits per bar / wrong steps per bar.")
    mean = np.tile(Xtr.mean(0), (len(Xte), 1))
    print("no code (mean bar only):   music %5.1f / %4.1f    shuffled %5.1f / %4.1f\n" % (*measure(mean, Xte), *measure(mean, Xrand)))
    fa, fnames = fourier_atoms()
    ea, enames = even_atoms()
    forder = greedy(fa, Xtr, max(DIMS))
    eorder = greedy(ea, Xtr, max(DIMS))
    print("fourier atoms, in the order chosen:", " ".join(fnames[i] for i in forder))
    print("even atoms, in the order chosen:   ", " ".join(enames[i] for i in eorder), "\n")
    mu = Xtr.mean(0)
    U = np.linalg.svd(Xtr - mu, full_matrices=False)[2]
    print(f"{'M':>3s} | {'pca':^25s} | {'logistic (learned)':^25s} | {'fourier':^25s} | {'even sets':^25s} | {'deep':^25s}")
    print(f"{'':>3s} | " + " | ".join(f"{'music':^12s} {'shuffled':^12s}" for _ in range(5)))
    shares = {}
    for m in DIMS:
        cells = []
        D = U[:m]
        cells.append((measure(mu + (Xte - mu) @ D.T @ D, Xte), measure(mu + (Xrand - mu) @ D.T @ D, Xrand)))
        models = {"logistic": Auto(m), "fourier": Auto(m, fa[forder[:m]]), "even": Auto(m, ea[eorder[:m]]), "deep": Auto(m, deep=True)}
        for name, model in models.items():
            fit(model, Xtr)
            cells.append((measure(prob(model, Xte), Xte), measure(prob(model, Xrand), Xrand)))
        shares[m] = (sinusoid_share(D), sinusoid_share(models["logistic"].dec.weight.detach().numpy().T))
        print(f"{m:3d} | " + " | ".join(f"{a[0]:5.1f}/{a[1]:4.1f}  {b[0]:5.1f}/{b[1]:4.1f} " for a, b in cells), flush=True)
    print("\nshare of the energy of a learned atom held by one sinusoid of one part (1 = a pure sinusoid; a random atom: about 0.1)")
    print("  M   pca   logistic")
    for m, (a, b) in shares.items():
        print(f"{m:3d}  {a:5.2f}  {b:5.2f}")
