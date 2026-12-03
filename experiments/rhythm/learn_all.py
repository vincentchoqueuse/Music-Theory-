"""The oscillator machine with every number learned by gradient descent.

Model, for P parts and M oscillators per part (m = 0 .. M-1), at each step n:

    memory     z_pm[n] = alpha_pm A(omega_pm) z_pm[n-1] + x_p[n] [1 0]^T        (a point of the plane)
    forecast   xhat_p[n] = sigmoid( b_p + c_p^T clock[n] + sum_q sum_m g_pqm^T A(omega_qm) z_qm[n-1] + sum_{q<p} d_pq x_q[n] )
    decision   x_p[n] = step(xhat_p[n] - 1/2)

Learned: the angle omega_pm and the damping alpha_pm of every oscillator, the read-out g (two numbers per
oscillator: a weight and a phase), the bias b, the weights c of the clock and the coupling d inside a step.
The clock is the grid as sinusoids (chapter 16): cos and sin of 2 pi k n / N for k = 1, 2, 4, and cos for k = 8.
Loss: the cross-entropy between xhat and x, with x heard (teacher forcing), i.e. the code length in bits.

The memory is linear, so z_pm[n-1] is a filter of the past events: A z[n-1] = sum_{d>=1} alpha^(d-1) (cos, sin)(omega d) x[n-d].
It is computed as a convolution (lags up to D), which makes the training fast.

Run:  uv run --group experiments python experiments/rhythm/learn_all.py one        (one rhythm at a time)
      uv run --group experiments python experiments/rhythm/learn_all.py control    (random patterns, same test)
      uv run --group experiments python experiments/rhythm/learn_all.py drums [M ...] [--grid]   (Groove MIDI Dataset)
--grid: omega and alpha stay on the grid (omega = 2 pi k / N, alpha^(2N) = 1/2); only the read-out is learned.
"""
from __future__ import annotations

import math
import sys

import numpy as np
import torch
from torch import nn

N = 16
D = 256  # lags kept by the convolution; alpha^256 is below 0.01 for a memory that halves in two bars


def clock(T: int) -> torch.Tensor:
    n = torch.arange(T, dtype=torch.float32)
    cols = [f(2 * math.pi * k * n / N) for k in (1, 2, 4) for f in (torch.cos, torch.sin)] + [torch.cos(math.pi * n)]
    return torch.stack(cols, 1)


class Machine(nn.Module):
    def __init__(self, parts: int, M: int, omega=None, learn_memory: bool = True, use_clock: bool = True, seed: int = 0):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        if omega is None:
            omega = torch.rand(parts, M, generator=g) * math.pi
        self.omega = nn.Parameter(torch.as_tensor(omega, dtype=torch.float32).reshape(parts, M).clone(), requires_grad=learn_memory)
        a0 = math.log(0.5 ** (1 / (2 * N)) / (1 - 0.5 ** (1 / (2 * N))))
        self.a = nn.Parameter(torch.full((parts, M), a0), requires_grad=learn_memory)
        self.parts, self.M, self.use_clock = parts, M, use_clock
        self.read = nn.Linear(parts * M * 2 + (7 if use_clock else 0), parts)
        nn.init.zeros_(self.read.weight)
        nn.init.zeros_(self.read.bias)
        self.same = nn.Parameter(torch.zeros(parts, parts))  # d_pq, used for q < p

    @property
    def alpha(self):
        return torch.sigmoid(self.a)

    def forecasts(self, X: torch.Tensor) -> torch.Tensor:
        """X: T x parts. Returns T x (parts M 2): the two entries of A z[n-1] for every oscillator."""
        T = len(X)
        d = torch.arange(1, D + 1, dtype=torch.float32)
        env = self.alpha[..., None] ** (d - 1)                      # parts x M x D
        ker = torch.stack([env * torch.cos(self.omega[..., None] * d), env * torch.sin(self.omega[..., None] * d)], 2)
        ker = ker.reshape(self.parts * self.M * 2, 1, D).flip(-1)    # conv1d correlates: flip the lags
        inp = nn.functional.pad(X.T[None], (D, 0))[..., :-1]         # the sample at lag d = 1 is x[n-1]
        return nn.functional.conv1d(inp, ker, groups=self.parts)[0].T[:T]

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        F = self.forecasts(X)
        if self.use_clock:
            F = torch.cat([F, clock(len(X))], 1)
        return self.read(F) + X @ torch.tril(self.same, -1).T


def bits(model, seqs, skip: int = 0):
    model.eval()
    tot, bars = torch.zeros(model.parts), 0
    with torch.no_grad():
        for X in seqs:
            loss = nn.functional.binary_cross_entropy_with_logits(model(X), X, reduction="none")[skip:]
            tot += loss.sum(0)
            bars += (len(X) - skip) // N
    return (tot / bars / math.log(2)).tolist()


# ------------------------------------------------------------------------------------------------ one rhythm

RHYTHMS = {"four on the floor": "x...x...x...x...", "eighth notes": "x.x.x.x.x.x.x.x.", "backbeat": "....x.......x...",
           "bossa nova": "x..x..x...x..x..", "rumba clave": "x..x...x..x.x...", "son clave": "x..x..x...x.x...",
           "soukous": "x..x..x...xx...."}


def free_run(model, pat: np.ndarray, heard: int = 4, alone: int = 8) -> np.ndarray:
    """The learned machine hears the pattern, then plays alone with the step as decision; its last cycle."""
    om, al = model.omega.detach().numpy()[0], model.alpha.detach().numpy()[0]
    W, b = model.read.weight.detach().numpy()[0], float(model.read.bias[0])
    turn = al * np.exp(1j * om)
    z = np.zeros(len(om), complex)
    out = []
    for t in range((heard + alone) * N):
        f = np.exp(1j * om) * z
        u = b + W[0::2] @ f.real + W[1::2] @ f.imag
        x = pat[t % N] if t < heard * N else float(u >= 0)
        z = turn * z + x
        out.append(x)
    return np.array(out[-N:])


def learn_one(pat: np.ndarray, M: int, seed: int, cycles: int = 8, iters: int = 1500):
    X = torch.tensor(np.tile(pat, cycles)[:, None], dtype=torch.float32)
    model = Machine(1, M, use_clock=False, seed=seed)
    opt = torch.optim.Adam([{"params": [model.omega, model.a], "lr": 0.01}, {"params": model.read.parameters(), "lr": 0.05}])
    for _ in range(iters):
        loss = nn.functional.binary_cross_entropy_with_logits(model(X)[N:], X[N:])
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model, float(loss.detach()) * N / math.log(2)


def one():
    print("One rhythm, heard 8 cycles; everything learned (omega, alpha, read-out, bias). Best of 8 random starts.")
    print("k = omega N / 2 pi: turns per cycle. 'half' = cycles after which the memory halves. bits = code length of one cycle.\n")
    for name, s in RHYTHMS.items():
        pat = np.array([c == "x" for c in s], float)
        for M in (1, 2, 3):
            runs = [learn_one(pat, M, seed) for seed in range(8)]
            model, b = min(runs, key=lambda r: r[1])
            k = model.omega.detach().numpy()[0] * N / (2 * math.pi)
            half = math.log(0.5) / np.log(model.alpha.detach().numpy()[0]) / N
            order = np.argsort(k)
            holds = bool(np.array_equal(free_run(model, pat), pat))
            print(f"{name:18s} M={M}  bits={b:5.2f}  holds={str(holds):5s}  k=" + " ".join(f"{v:5.2f}" for v in k[order])
                  + "   half=" + " ".join(f"{v:5.1f}" for v in half[order]))
            if holds:
                break


def control(count: int = 60, K: int = 5):
    """Random patterns with K events: how many oscillators does the fully learned machine need?"""
    rng = np.random.default_rng(0)
    need = []
    for _ in range(count):
        pat = np.isin(np.arange(N), rng.choice(N, K, replace=False)).astype(float)
        for M in (1, 2, 3, 4):
            model, _ = min((learn_one(pat, M, seed) for seed in range(4)), key=lambda r: r[1])
            if np.array_equal(free_run(model, pat), pat):
                break
        else:
            M = 5
        need.append(M)
    print(f"{count} random patterns of {K} events: held with 1, 2, 3, 4 oscillators, or more: " + " ".join(str(need.count(m)) for m in (1, 2, 3, 4, 5)))


# ------------------------------------------------------------------------------------------------ drummers

def drums(Ms, grid: bool):
    from banks import split
    from coupled import timeline
    from interactions import PARTS, joint

    pieces, Mx = joint()
    names = np.unique(pieces)
    tr = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: torch.tensor(timeline(Mx[pieces == nm]).copy(), dtype=torch.float32) for nm in names if (pieces == nm).sum() >= 8}
    train_names = sorted(nm for nm in data if nm in tr)
    rng = np.random.default_rng(0)
    val_names = set(rng.permutation(train_names)[: len(train_names) // 10].tolist())
    fit = [data[nm] for nm in train_names if nm not in val_names]
    val = [data[nm] for nm in train_names if nm in val_names]
    test = [data[nm] for nm in data if nm not in tr]
    print("bits per bar on held-out pieces (48 = raw). Fitted machine of the library: 22.08; GRU with the bars before: 21.2\n")
    print(f"{'machine':34s} {'numbers':>7s} {'epochs':>6s} " + " ".join(f"{p:>7s}" for p in PARTS) + f" {'sum':>7s}")
    for M in Ms:
        torch.manual_seed(0)
        if grid:
            ks = np.round(np.linspace(0, N // 2, M)).astype(int) if M < N // 2 + 1 else np.arange(N // 2 + 1)
            omega = np.tile(2 * math.pi * ks / N, (3, 1))
        else:
            omega = np.tile((np.arange(M) + 0.5) * math.pi / M, (3, 1))  # spread over (0, pi), then learned
        model = Machine(3, len(omega[0]), omega=omega, learn_memory=not grid)
        params = [{"params": list(model.read.parameters()) + [model.same], "lr": 0.02}]
        if not grid:
            params.append({"params": [model.omega, model.a], "lr": 0.003})
        opt = torch.optim.Adam(params)
        best, state, patience = math.inf, None, 0
        for epoch in range(80):
            model.train()
            order = rng.permutation(len(fit))
            for s in range(0, len(order), 8):
                loss = sum(nn.functional.binary_cross_entropy_with_logits(model(fit[i]), fit[i], reduction="sum") for i in order[s:s + 8])
                loss = loss / sum(fit[i].numel() for i in order[s:s + 8])
                opt.zero_grad()
                loss.backward()
                opt.step()
            v = sum(bits(model, val))
            if v < best - 1e-3:
                best, patience, state = v, 0, {k: t.clone() for k, t in model.state_dict().items()}
            else:
                patience += 1
                if patience >= 6:
                    break
        model.load_state_dict(state)
        row = bits(model, test)
        count = sum(p.numel() for p in model.parameters() if p.requires_grad) - 6  # the upper half of `same` is unused
        label = f"{model.M} oscillators per part, " + ("on the grid" if grid else "all learned")
        print(f"{label:34s} {count:7d} {epoch + 1:6d} " + " ".join(f"{v:7.2f}" for v in row) + f" {sum(row):7.2f}", flush=True)
        if not grid:
            k = model.omega.detach().numpy() * N / (2 * math.pi)
            half = math.log(0.5) / np.log(model.alpha.detach().numpy()) / N
            for p, part in enumerate(PARTS):
                o = np.argsort(k[p])
                print(f"    {part:6s} k = " + " ".join(f"{v:5.2f}" for v in k[p][o]) + "   half (bars) = " + " ".join(f"{v:5.2f}" for v in half[p][o]), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "drums":
        args = sys.argv[2:]
        drums([int(a) for a in args if a.isdigit()] or [4], "--grid" in args)
    elif len(sys.argv) > 1 and sys.argv[1] == "control":
        control()
    else:
        one()
