"""Final comparison: the hard gate on clocks + one sinusoid against the other formulas, on the core rhythms.

Run after softgate.py:  uv run python experiments/rhythm/compare.py
"""
from __future__ import annotations

import collections
import pickle

from banks import ROOT, to_string
from families import FAMILIES
from formulas import coarse, report

if __name__ == "__main__":
    cores = pickle.load(open(ROOT / "analysis/rhythm/cores.pkl", "rb"))
    for bank in cores:
        fam = pickle.load(open(ROOT / f"analysis/rhythm/softgate_{bank.replace(' ', '_')}.pkl", "rb"))["family"]
        print(f"\n--- {bank}")
        report({"line (even sets)": (2, set(FAMILIES["even sets M_K"]()[0].tolist())),
                "even set on a coarser clock": (4, coarse()),
                "tops of a sum of 2 sinusoids": (6, set(FAMILIES["tops, 2 sinusoids + level"]()[0].tolist())),
                "gate on clocks + 1 sinusoid": (3, fam)}, {bank: cores[bank]})
        c = collections.Counter(cores[bank][1].tolist())
        print("  most common cores:  " + "   ".join(f"{to_string(m)} {'yes' if m in fam else 'NO'} ({v})" for m, v in c.most_common(14)))
