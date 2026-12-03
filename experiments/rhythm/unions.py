"""A bar as the union of a few atoms, with an honest cost in bits.

Code of one part of one bar (16 steps):
    m atoms a_1 .. a_m from a dictionary (m = 0 .. MAX), their union u = a_1 | ... | a_m,
    then a noise channel from u to the bar x: an event of u is dropped with probability p_del,
    a step outside u receives an event with probability p_ins[w], w the metric weight of the step.
Code length = -log2 P(m) - sum log2 prior(a_i) - log2(m!) + channel bits. It is the length of a real code:
the atoms are found greedily (an upper bound of the best code), and every number (P(m), the prior of the atoms,
p_del, p_ins) is learned on half of the pieces. Measured on the other half, and on shuffled bars (same number
of events per part, at random steps).

Dictionaries
    even      the even sets M_K, K = 1..8, every rotation (the projections of chapter 2)
    clocks    pulse trains of period 1, 2, 4, 8, 16 with an offset (the even sets whose K divides 16)
    learned   the most frequent patterns of the part in the training pieces, as many as `even` has atoms
    steps     one atom per step (listing the positions)

Run:  uv run python experiments/rhythm/unions.py
"""
from __future__ import annotations

import math

import numpy as np

from banks import N, split, to_string
from evaluate import W
from interactions import PARTS, joint

FULL = (1 << N) - 1
POP = np.array([bin(v).count("1") for v in range(1 << N)], dtype=np.int16)
WMASK = np.array([sum(1 << n for n in range(N) if W[n] == w) for w in range(5)])


def even_atoms(ks=range(1, N // 2 + 1)) -> np.ndarray:
    out = set()
    for K in ks:
        for r in range(N):
            out.add(sum(1 << int((math.floor(q * N / K + 0.5) + r) % N) for q in range(K)))
    return np.array(sorted(out))


def shuffled(masks: np.ndarray, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    out = np.empty_like(masks)
    for q, m in enumerate(masks):
        k = int(POP[m])
        out[q] = sum(1 << int(s) for s in rng.choice(N, k, replace=False))
    return out


class Code:
    def __init__(self, atoms: np.ndarray, max_atoms: int):
        self.atoms, self.max = np.asarray(atoms), max_atoms
        self.atom_bits = np.full(len(atoms), math.log2(max(len(atoms), 1)))
        self.m_bits = np.full(max_atoms + 1, math.log2(max_atoms + 1))
        self.p_del, self.p_ins = 0.1, np.full(5, 0.05)

    def channel(self, u: np.ndarray, x: np.ndarray) -> np.ndarray:
        """Bits to write x once the union u is known."""
        b = POP[u & ~x & FULL] * -math.log2(self.p_del) + POP[u & x] * -math.log2(1 - self.p_del)
        for w in range(5):
            out = ~u & WMASK[w]
            b = b + POP[x & out] * -math.log2(self.p_ins[w]) + POP[~x & out] * -math.log2(1 - self.p_ins[w])
        return b

    def encode(self, x: np.ndarray):
        """Greedy: add the atom that shortens the code most, while it does. Returns (bits, list of chosen atom indices, union)."""
        u = np.zeros_like(x)
        m = np.zeros(len(x), int)
        extra = np.zeros(len(x))                     # bits of the atoms chosen so far
        chosen = [np.full(len(x), -1) for _ in range(self.max)]
        total = self.channel(u, x) + self.m_bits[0]
        for step in range(self.max):
            best, best_i = np.full(len(x), np.inf), np.zeros(len(x), int)
            for i, a in enumerate(self.atoms):
                c = self.channel(u | a, x) + self.atom_bits[i]
                better = c < best
                best[better], best_i[better] = c[better], i
            new_total = best + extra + self.m_bits[step + 1] - math.log2(step + 1)  # -log2(m!) accumulates
            go = (m == step) & (new_total < total - 1e-9)
            u[go] |= self.atoms[best_i[go]]
            extra[go] += self.atom_bits[best_i[go]]
            extra[go] -= math.log2(step + 1)
            total[go] = new_total[go]
            m[go] += 1
            chosen[step][go] = best_i[go]
        return total, chosen, u, m

    def fit(self, x: np.ndarray, rounds: int = 4) -> "Code":
        for _ in range(rounds):
            _, chosen, u, m = self.encode(x)
            cm = np.bincount(m, minlength=self.max + 1) + 0.5
            self.m_bits = -np.log2(cm / cm.sum())
            ca = np.full(len(self.atoms), 0.5)
            for c in chosen:
                ca += np.bincount(c[c >= 0], minlength=len(self.atoms))
            if len(self.atoms):
                self.atom_bits = -np.log2(ca / ca.sum())
            dropped, kept = POP[u & ~x & FULL].sum(), POP[u & x].sum()
            self.p_del = float((dropped + 0.5) / (dropped + kept + 1))
            for w in range(5):
                out = ~u & WMASK[w]
                ins, no = POP[x & out].sum(), POP[~x & out].sum()
                self.p_ins[w] = float((ins + 0.5) / (ins + no + 1))
        return self


def name_of(a: int) -> str:
    return to_string(int(a), N)


if __name__ == "__main__":
    pieces, M = joint()
    tr = split(pieces)
    ev = even_atoms()
    rows = [("no atom (noise channel only)", lambda p: np.array([], dtype=int), 0),
            ("steps, up to 6", lambda p: np.array([1 << n for n in range(N)]), 6),
            ("clocks, 1 atom", lambda p: even_atoms((1, 2, 4, 8)), 1),
            ("clocks, up to 3", lambda p: even_atoms((1, 2, 4, 8)), 3),
            ("even sets, 1 atom", lambda p: ev, 1),
            ("even sets, up to 2", lambda p: ev, 2),
            ("even sets, up to 3", lambda p: ev, 3),
            ("learned patterns, 1 atom", "top", 1),
            ("learned patterns, up to 2", "top", 2),
            ("learned patterns, up to 3", "top", 3)]
    print(f"even sets: {len(ev)} atoms. Bits per bar on held-out pieces, 16 per part = raw.\n")
    print(f"{'dictionary':30s} {'atoms':>5s} | " + " ".join(f"{p:>6s}" for p in PARTS) + f" {'sum':>6s} | {'shuffled':>8s} | {'exact':>6s} | atoms used per part (mean)")
    report = {}
    for label, make, mx in rows:
        music, rand, exact, used, size = [], [], [], [], 0
        for p in range(len(PARTS)):
            xtr, xte = M[tr, p], M[~tr, p]
            if make == "top":
                vals, cnt = np.unique(xtr[xtr != 0], return_counts=True)
                atoms = vals[np.argsort(-cnt)][: len(ev)]
            else:
                atoms = make(p)
            size = len(atoms)
            code = Code(atoms, mx).fit(xtr)
            bits, chosen, u, m = code.encode(xte)
            music.append(bits.mean())
            rand.append(code.encode(shuffled(xte))[0].mean())
            exact.append((u == xte).mean())
            used.append(m.mean())
            if label in ("even sets, up to 3", "learned patterns, up to 3"):
                cnt = np.zeros(len(atoms))
                for c in chosen:
                    cnt += np.bincount(c[c >= 0], minlength=len(atoms))
                top = np.argsort(-cnt)[:6]
                report[(label, PARTS[p])] = [(name_of(atoms[q]), cnt[q] / len(xte)) for q in top]
        print(f"{label:30s} {size:5d} | " + " ".join(f"{v:6.2f}" for v in music) + f" {sum(music):6.2f} | {sum(rand):8.2f} | {np.mean(exact):5.0%} | "
              + " ".join(f"{v:.2f}" for v in used), flush=True)
    print("\nmost used atoms (share of the held-out bars that use them)")
    for (label, part), items in report.items():
        print(f"  {label:26s} {part:6s} " + "  ".join(f"{s} {v:.0%}" for s, v in items))
