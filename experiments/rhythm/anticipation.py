"""Does one ornament operator help? An anticipation is a note one step before an event.

Two versions, applied at most once to a pattern of a base formula:
- added:  a new event one step before an existing event (a pickup);
- moved:  an existing event played one step early (a syncopation).
Measured as in formulas.py: share of the cores written, share of random patterns with the same K, bits saved.

Run after softgate.py:  uv run python experiments/rhythm/anticipation.py
"""
from __future__ import annotations

import pickle

from banks import N, ROOT
from families import FAMILIES
from formulas import coarse, report


def added(fam: set[int]) -> set[int]:
    out = set(fam)
    for m in fam:
        for q in range(N):
            if m >> q & 1 and not m >> (q - 1) % N & 1:
                out.add(m | 1 << (q - 1) % N)
    return out


def moved(fam: set[int]) -> set[int]:
    out = set(fam)
    for m in fam:
        for q in range(N):
            if m >> q & 1 and not m >> (q - 1) % N & 1:
                out.add(m & ~(1 << q) | 1 << (q - 1) % N)
    return out


if __name__ == "__main__":
    cores = pickle.load(open(ROOT / "analysis/rhythm/cores.pkl", "rb"))
    even = set(FAMILIES["even sets M_K"]()[0].tolist())
    for bank in cores:
        gate = pickle.load(open(ROOT / f"analysis/rhythm/softgate_{bank.replace(' ', '_')}.pkl", "rb"))["family"]
        print(f"\n--- {bank}")
        cands = {}
        for name, fam, par in (("even set on a clock", coarse(), 4), ("gate, clocks + 1 sinusoid", gate, 3)):
            cands[name] = (par, fam)
            cands[name + " + 1 added"] = (par + 1, added(fam))
            cands[name + " + 1 moved"] = (par + 1, moved(fam))
            cands[name + " + added or moved"] = (par + 1, added(fam) | moved(fam))
        report(cands, {bank: cores[bank]})
