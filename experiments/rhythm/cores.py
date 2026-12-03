"""The core rhythm of each piece, and which families of templates contain it.

The core of a piece is its bar played most often (the fills and variations are left out). The cores
form a cleaner bank of rhythms than the bars: one pattern per piece and per instrument.

Run:  uv run python experiments/rhythm/cores.py
Writes analysis/rhythm/cores.pkl : {bank: (pieces, core masks, share of the bars equal to the core)}.
"""
from __future__ import annotations

import collections
import math
import pickle

import numpy as np

from banks import ROOT, load, to_string
from families import FAMILIES


def cores(pieces, masks, min_bars=4):
    out = []
    for name in np.unique(pieces):
        m = masks[pieces == name]
        if len(m) >= min_bars:
            core, count = collections.Counter(m.tolist()).most_common(1)[0]
            out.append((name, core, count / len(m)))
    return out


if __name__ == "__main__":
    fams = {k: set(f()[0].tolist()) for k, f in FAMILIES.items() if not k.startswith("none")}
    saved, table = {}, {}
    for bank, (pieces, masks) in load().items():
        if bank == "site corpus":
            continue
        cs = cores(pieces, masks)
        core = np.array([c for _, c, _ in cs])
        saved[bank] = ([p for p, _, _ in cs], core, np.array([s for _, _, s in cs]))
        c = collections.Counter(core.tolist())
        print(f"\n=== {bank}: {len(core)} pieces, {len(c)} distinct cores; a core is played in {100 * np.median(saved[bank][2]):.0f}% of the bars of its piece (median)")
        for m, v in c.most_common(10):
            inside = [k for k, s in fams.items() if m in s]
            print(f"  {to_string(m)}  {v:3d} pieces   in {len(inside)} of {len(fams)} families")
        table[bank] = {k: float(np.mean([m in s for m in core.tolist()])) for k, s in fams.items()}
    pickle.dump(saved, open(ROOT / "analysis/rhythm/cores.pkl", "wb"))
    banks = list(table)
    print("\nShare of the cores written exactly by each family, and bits to name a core (1 flag bit, then the family or 16 raw bits)")
    print(f"{'family':38s} {'size':>6s} " + " ".join(f"{b.replace('GMD ', '').replace('TapTam ', 'TT ')[:9]:>12s}" for b in banks))
    for k, s in fams.items():
        cells = []
        for b in banks:
            cov = table[b][k]
            cells.append(f"{100 * cov:3.0f}% {1 + cov * math.log2(len(s)) + (1 - cov) * 16:5.1f}b")
        print(f"{k:38s} {len(s):6d} " + " ".join(f"{c:>12s}" for c in cells))
