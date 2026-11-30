"""Control for gmd_banks.py: same greedy bank fit on random bars.

Run: uv run python scripts/gmd_banks_control.py
Writes analysis/gmd_banks_control.json.

For a sample of performances, every distinct voice pattern is replaced by a
random pattern with the same number of onsets (the bar-to-bar repetition
structure and the densities are kept, the musical placement is destroyed).
If real performances need markedly fewer oscillators than these surrogates,
the shared bank captures musical structure rather than the mere capacity of
the model.
"""

import json
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import gmd_banks as B  # noqa: E402
from gmd_study import binary_rows, voices_of  # noqa: E402
from latentgrid.gmd import bars_of  # noqa: E402
from latentgrid.pattern import to_string  # noqa: E402

OUT = Path("analysis/gmd_banks_control.json")


def surrogate_bars(row, seed):
    rng = np.random.default_rng(seed)
    bars = bars_of(row)
    mapping = {}

    def rand_like(s):
        if s not in mapping:
            k = s.count("x")
            p = np.zeros(16, int)
            p[rng.choice(16, k, replace=False)] = 1
            mapping[s] = to_string(p)
        return mapping[s]

    out = []
    for b in bars:
        V, _ = voices_of(b, True)
        out.append(tuple(rand_like(to_string(V[v])) for v in B.VOICES))
    return out


def run(args):
    row, seed = args
    ens = surrogate_bars(row, seed)
    return B.study_ensembles(ens, row)


def main():
    rows = binary_rows()
    rng = np.random.default_rng(1)
    sample = [rows[i] for i in rng.choice(len(rows), 100, replace=False)]
    with Pool(11) as pool:
        real = [r for r in pool.imap_unordered(B.study, sample) if r]
        fake = [r for r in pool.imap_unordered(run, [(r, i) for i, r in enumerate(sample)]) if r]
    OUT.write_text(json.dumps({"real": real, "surrogate": fake}, indent=1))
    print(len(real), len(fake), "->", OUT)


if __name__ == "__main__":
    main()
