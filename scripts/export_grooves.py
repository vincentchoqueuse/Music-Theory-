"""Export the corpus and its fitted shared-oscillator models for the website.

Run: uv run python scripts/export_grooves.py
Writes docs/.vitepress/theme/data/grooves.json (every number shown by the
GrooveLatent widget comes from here, i.e. from the library).
"""

import json
from pathlib import Path

import numpy as np

from latentgrid.corpus import PATTERNS, voices
from latentgrid.groove import fit_groove, threshold
from latentgrid.pattern import to_string
from latentgrid.spectral import sparse_code

OUT = Path(__file__).resolve().parents[1] / "docs/.vitepress/theme/data/grooves.json"

out = []
for e in PATTERNS:
    V = voices(e)
    n = e["n"]
    model = fit_groove(V)
    rendered = model.render()
    inst = []
    for v, p in V.items():
        k = int(p.sum())
        g = model.gains[v]
        if 0 < k < n:  # check exact reconstruction
            assert np.array_equal(threshold(rendered[v], k), p), (e["name"], v)
        inst.append({"name": v, "pattern": to_string(p), "k": k,
                     "gains": [round(float(x), 4) for x in g],
                     "sparsity": sparse_code(p).sparsity if 0 < k < n else 0})
    out.append({"name": e["name"], "family": e["family"], "n": n, "bpm": e["bpm"],
                "bank": [{"m": o.m, "phi": round(o.phi, 6)} for o in model.bank],
                "instruments": inst})

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(f"wrote {OUT} ({len(out)} grooves)")
