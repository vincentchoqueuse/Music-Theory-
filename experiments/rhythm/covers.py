"""A rhythm as the union (logical OR) of a few elementary patterns, the atoms.

For each core rhythm, find the cheapest set of atoms whose union is exactly the rhythm, for several
dictionaries of atoms. Cost of a rhythm = sum of the costs of its atoms, in bits (16 = raw pattern).
The same is done for random patterns with the same numbers of events, to see what is specific to music.

Dictionaries
- steps:   one atom per step (listing the positions), 4 bits each.
- clocks:  products of the binary clocks of chapter 3 = pulse trains of period 1, 2, 4, 8, 16 with an offset;
           cost log2(5) for the period + log2(period) for the offset.
- even:    the even sets M_K, any rotation (they contain the clocks); log2(171) bits.
- even+level: an even set whose weakest tops are removed by a level (one sinusoid, detector of tops,
           level), together with the even sets; log2(size) bits.
- trains:  pulse trains of period 2, 3, 4, 5, 6, 8, 16 restarted every 8 or 16 steps.

Run:  uv run python experiments/rhythm/covers.py
"""
from __future__ import annotations

import math
import pickle

import numpy as np

from banks import N, ROOT, to_string
from families import FAMILIES, mask

FULL = (1 << N) - 1


def dictionaries() -> dict[str, dict[int, float]]:
    steps = {1 << q: 4.0 for q in range(N)}
    clocks = {}
    for p in (1, 2, 4, 8, 16):
        for r in range(p):
            clocks[mask(range(r, N, p))] = math.log2(5) + math.log2(p)
    even = set(FAMILIES["even sets M_K"]()[0].tolist())
    level = even | set(FAMILIES["tops, 1 sinusoid + level"]()[0].tolist())
    trains = set(FAMILIES["one pulse train"]()[0].tolist())
    uniform = lambda s: {m: math.log2(len(s)) for m in s}
    return {"steps": steps, "clocks": clocks, "even": uniform(even), "even+level": uniform(level), "trains": uniform(trains | set(steps))}


def cheapest(pattern: int, atoms: dict[int, float]) -> tuple[float, list[int]]:
    """Cheapest exact cover of the pattern by atoms contained in it (dynamic programme on the covered events)."""
    inside = [(a, c) for a, c in atoms.items() if a & ~pattern == 0 and a]
    pos = [q for q in range(N) if pattern >> q & 1]
    local = [(sum(1 << i for i, q in enumerate(pos) if a >> q & 1), c, a) for a, c in inside]
    best = {0: (0.0, [])}
    full = (1 << len(pos)) - 1
    for covered in range(full + 1):  # masks in increasing order: a union is never smaller
        if covered not in best:
            continue
        cost, used = best[covered]
        for am, c, a in local:
            nxt = covered | am
            if nxt != covered and (nxt not in best or best[nxt][0] > cost + c):
                best[nxt] = (cost + c, used + [a])
    return best.get(full, (math.inf, []))


if __name__ == "__main__":
    dicts = dictionaries()
    cores = pickle.load(open(ROOT / "analysis/rhythm/cores.pkl", "rb"))
    rng = np.random.default_rng(0)
    print("mean bits per core rhythm (and share of the cores written with at most 2 atoms)")
    print(f"{'bank':18s} " + " ".join(f"{d:>16s}" for d in dicts) + "   | random patterns, same K: " + " ".join(dicts))
    memo: dict[tuple[str, int], tuple[float, list[int]]] = {}
    for bank, (_, core, _) in cores.items():
        row, rnd = [], []
        ks = [bin(m).count("1") for m in core.tolist()]
        random = [mask(rng.choice(N, k, replace=False)) for k in ks]
        for d, atoms in dicts.items():
            res = [memo.setdefault((d, m), cheapest(m, atoms)) for m in core.tolist()]
            row.append(f"{np.mean([c for c, _ in res]):5.1f}b ({100 * np.mean([len(u) <= 2 for _, u in res]):3.0f}%)")
            rnd.append(f"{np.mean([cheapest(m, atoms)[0] for m in random]):5.1f}")
        print(f"{bank:18s} " + " ".join(f"{c:>16s}" for c in row) + "   | " + " ".join(rnd))
    print("\nexamples with the dictionary even+level (atoms joined by +)")
    for bank in ("GMD kick", "GMD snare"):
        seen = []
        for m in cores[bank][1].tolist():
            if m not in seen:
                seen.append(m)
        counts = {m: int((cores[bank][1] == m).sum()) for m in seen}
        for m in sorted(seen, key=lambda v: -counts[v])[:12]:
            cost, used = memo[("even+level", m)]
            print(f"  {bank:10s} {to_string(m)}  {counts[m]:3d} pieces  {cost:5.1f}b  = " + " + ".join(to_string(a) for a in used))
