"""Families of template patterns on 16 steps. Each family is a clean, deterministic way to write a bar.

A family is (masks, groups): the template patterns, and a group label per template. The prior is one
probability per group, shared equally by the templates of the group, so the number of groups is the
number of free parameters of the family.
"""
from __future__ import annotations

import itertools
import pickle

import numpy as np

from banks import N, ROOT
from latentgrid.pattern import maximally_even

FULL = (1 << N) - 1


def rot(m: int, r: int, n: int = N) -> int:
    r %= n
    return ((m << r) | (m >> (n - r))) & ((1 << n) - 1)


def mask(positions) -> int:
    m = 0
    for q in positions:
        m |= 1 << int(q) % N
    return m


def even(k: int, n: int = N) -> int:
    return int(sum(1 << int(q) for q in np.flatnonzero(maximally_even(k, n))))


def _family(items: dict) -> tuple[np.ndarray, np.ndarray]:
    """items: {mask: group label}; returns arrays, labels turned into integers."""
    labels = {g: i for i, g in enumerate(dict.fromkeys(items.values()))}
    return np.array(list(items), dtype=np.int64), np.array([labels[g] for g in items.values()])


def none():
    return _family({0: 0})


def euclid():
    """M_K, all rotations; one probability per pattern."""
    return _family({rot(even(k), r): (k, r) for k in range(1, N + 1) for r in range(N)})


def euclid_moved(moves: int):
    """M_K with at most `moves` events displaced by one step; group = (even set, number of moves)."""
    out = {}
    for base, _ in zip(*euclid()):
        base = int(base)
        level = {base}
        out.setdefault(base, (base, 0))
        for c in range(1, moves + 1):
            nxt = set()
            for m in level:
                for q in range(N):
                    if m >> q & 1 and base >> q & 1:  # move an event that has not moved yet
                        for d in (1, -1):
                            t = (q + d) % N
                            if not m >> t & 1:
                                nxt.add(m & ~(1 << q) | 1 << t)
            for m in nxt:
                out.setdefault(m, (base, c))
            level = nxt
    return _family(out)


def two_cells():
    """Bar = two cells of 8 steps, each an even set of Z_8 (or empty); one probability per pair."""
    cells = {0} | {rot(even(k, 8), r, 8) for k in range(1, 9) for r in range(8)}
    return _family({a | b << 8: (a, b) for a in cells for b in cells})


def repeated_cell():
    """Bar = any cell of 8 steps played twice; one probability per cell."""
    return _family({a | a << 8: a for a in range(1, 256)})


def clock_shifts():
    """A clock of period p steps and offset r, each pulse kept, played one step early, or one step late.

    Group = (p, r, number early, number late).
    """
    out = {}
    for p in (16, 8, 4, 2):
        for r in range(p):
            base = [r + c * p for c in range(N // p)]
            for shifts in itertools.product((0, -1, 1), repeat=len(base)):
                m = mask(b + s for b, s in zip(base, shifts))
                if bin(m).count("1") == len(base):
                    out.setdefault(m, (p, r, shifts.count(-1), shifts.count(1)))
    return _family(out)


def trains(count: int = 2):
    """Union of at most `count` pulse trains. A train has a period p, an offset r, and restarts every R steps.

    Group = the (p, R) of the trains; the offsets share the probability.
    """
    single = {}
    for big in (16, 8):
        for p in (2, 3, 4, 5, 6, 8, 16):
            if p > big:
                continue
            for r in range(min(p, big)):
                cell = [q for q in range(r, big, p)]
                m = mask(q + c * big for q in cell for c in range(N // big))
                single.setdefault(m, (p, big))
    out = dict(single)
    if count >= 2:
        for (a, ga), (b, gb) in itertools.combinations(single.items(), 2):
            out.setdefault(a | b, tuple(sorted((ga, gb))))
    return _family(out)


def _sinusoid_sets(kind: str, terms: int, unit: bool):
    """Patterns given by a decision on a sum of `terms` sinusoids (frequencies 1..8, 48 phases).

    kind 'tops': detector of tops with a level (chapter 5, step 3); kind 'gate': level on the samples.
    unit: amplitudes all equal to 1 (the representation is then only frequencies and phases).
    Group = number of events.
    """
    cache = ROOT / f"analysis/rhythm/{kind}{terms}{'u' if unit else ''}.pkl"
    if cache.exists():
        return _family(pickle.load(open(cache, "rb")))
    n = np.arange(N)
    w = 1 << n
    one = {m: np.cos(2 * np.pi * m * (n[None, :] - (np.arange(48) / 48 * N / m + 1e-3)[:, None]) / N) for m in range(1, 9)}
    found: set[int] = set()

    def collect(s):
        if kind == "tops":
            top = (np.roll(s, 1, 1) <= s) & (s > np.roll(s, -1, 1))
            s = np.where(top, s, -np.inf)
        order = np.argsort(-s, 1)
        ss = np.take_along_axis(s, order, 1)
        acc = np.zeros(len(s), dtype=np.int64)
        for c in range(N):
            ok = np.isfinite(ss[:, c])
            acc = acc + np.where(ok, w[order[:, c]], 0)
            nxt = ss[:, c + 1] if c + 1 < N else np.full(len(s), -np.inf)
            found.update(acc[ok & (ss[:, c] > nxt + 1e-9)].tolist())

    collect(np.concatenate(list(one.values())))
    if terms == 2:
        amps = [1.0] if unit else [0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0]
        for m1, m2 in itertools.permutations(range(1, 9), 2):
            for a in amps:
                collect((one[m1][:, None, :] + a * one[m2][None, :, :]).reshape(-1, N))
    out = {m: bin(m).count("1") for m in sorted(found)}
    pickle.dump(out, open(cache, "wb"))
    return _family(out)


def merge(*fams):
    out = {}
    for f, (masks, groups) in enumerate(fams):
        for m, g in zip(masks.tolist(), groups.tolist()):
            out.setdefault(m, (f, g))
    return _family(out)


FAMILIES = {
    "none (noise only)": none,
    "even sets M_K": euclid,
    "even set, <= 1 event moved": lambda: euclid_moved(1),
    "even set, <= 2 events moved": lambda: euclid_moved(2),
    "two cells of 8, each even": two_cells,
    "any cell of 8, played twice": repeated_cell,
    "clock, pulses early or late": clock_shifts,
    "one pulse train": lambda: trains(1),
    "union of two pulse trains": lambda: trains(2),
    "tops, 1 sinusoid + level": lambda: _sinusoid_sets("tops", 1, False),
    "tops, 2 sinusoids + level": lambda: _sinusoid_sets("tops", 2, False),
    "tops, 2 sinusoids, unit amplitudes": lambda: _sinusoid_sets("tops", 2, True),
    "gate, 2 sinusoids, unit amplitudes": lambda: _sinusoid_sets("gate", 2, True),
    "gate, 2 sinusoids": lambda: _sinusoid_sets("gate", 2, False),
}

if __name__ == "__main__":
    for name, f in FAMILIES.items():
        masks, groups = f()
        print(f"{name:38s} templates {len(masks):6d}  groups {groups.max() + 1:5d}")
