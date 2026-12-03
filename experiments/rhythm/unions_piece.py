"""Same code as unions.py, but the atoms are chosen once per piece: every bar of the piece is a noisy copy of one union.

Code of one part of a piece with B bars: m atoms (paid once), then the noise channel for each bar.
Bits per bar = (atom bits + sum of channel bits) / B. Parameters learned on half of the pieces (hard EM).
Control: the same pieces with a fixed random permutation of the 16 steps per piece and part (the bars stay
copies of each other, but the pattern is no longer musical).

Run:  uv run python experiments/rhythm/unions_piece.py
"""
from __future__ import annotations

import math

import numpy as np

from banks import N, split, to_string
from interactions import PARTS, joint
from unions import FULL, POP, WMASK, Code, even_atoms


def permuted(x: np.ndarray, rng) -> np.ndarray:
    perm = rng.permutation(N)
    out = np.zeros_like(x)
    for n in range(N):
        out |= ((x >> n) & 1) << int(perm[n])
    return out


def encode_piece(code: Code, x: np.ndarray):
    u, m, extra = 0, 0, 0.0
    total = code.channel(np.full(len(x), u), x).sum() + code.m_bits[0]
    picked = []
    for step in range(code.max):
        costs = np.array([code.channel(np.full(len(x), u | int(a)), x).sum() for a in code.atoms]) + code.atom_bits
        i = int(np.argmin(costs)) if len(costs) else -1
        if i < 0:
            break
        new = costs[i] + extra + code.m_bits[step + 1] - math.lgamma(step + 2) / math.log(2)
        if new >= total - 1e-9:
            break
        u |= int(code.atoms[i]); extra += code.atom_bits[i]; total = new; m += 1; picked.append(i)
    return total, picked, u


def fit(code: Code, groups, rounds: int = 4) -> Code:
    for _ in range(rounds):
        cm, ca = np.full(code.max + 1, 0.5), np.full(len(code.atoms), 0.5)
        d = k = 0
        ins, no = np.zeros(5), np.zeros(5)
        for x in groups:
            _, picked, u = encode_piece(code, x)
            cm[len(picked)] += 1
            for i in picked:
                ca[i] += 1
            d += POP[u & ~x & FULL].sum(); k += POP[u & x].sum()
            for w in range(5):
                out = ~u & WMASK[w]
                ins[w] += POP[x & out].sum(); no[w] += POP[~x & out].sum()
        code.m_bits = -np.log2(cm / cm.sum())
        if len(ca):
            code.atom_bits = -np.log2(ca / ca.sum())
        code.p_del = float((d + 0.5) / (d + k + 1))
        code.p_ins = (ins + 0.5) / (ins + no + 1)
    return code


if __name__ == "__main__":
    pieces, M = joint()
    tr = split(pieces)
    names = np.unique(pieces)
    train = [nm for nm in names if tr[pieces == nm][0]]
    test = [nm for nm in names if not tr[pieces == nm][0]]
    ev = even_atoms()
    steps = np.array([1 << n for n in range(N)])
    rows = [("no atom (noise channel only)", np.array([], dtype=int), 0), ("clocks, up to 3", even_atoms((1, 2, 4, 8)), 3),
            ("even sets, 1 atom", ev, 1), ("even sets, up to 2", ev, 2), ("even sets, up to 4", ev, 4),
            ("steps (list the positions), up to 12", steps, 12)]
    print("One union per piece and part. Bits per bar on held-out pieces (48 = raw); 'permuted': steps of each piece shuffled.\n")
    print(f"{'dictionary':38s} | " + " ".join(f"{p:>6s}" for p in PARTS) + f" {'sum':>6s} | {'permuted':>8s} | atoms per part")
    rng = np.random.default_rng(0)
    perm_test = {(nm, p): permuted(M[pieces == nm, p], rng) for nm in test for p in range(3)}
    for label, atoms, mx in rows:
        music, rand, used = [], [], []
        for p in range(3):
            code = fit(Code(atoms, mx), [M[pieces == nm, p] for nm in train])
            b = bars = br = 0
            ms = []
            for nm in test:
                x = M[pieces == nm, p]
                t, picked, _ = encode_piece(code, x)
                b += t; bars += len(x); ms.append(len(picked))
                br += encode_piece(code, perm_test[(nm, p)])[0]
            music.append(b / bars); rand.append(br / bars); used.append(np.mean(ms))
        print(f"{label:38s} | " + " ".join(f"{v:6.2f}" for v in music) + f" {sum(music):6.2f} | {sum(rand):8.2f} | " + " ".join(f"{v:.2f}" for v in used), flush=True)
