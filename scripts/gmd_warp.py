"""Core + warp: are a drummer's variations small warps of a fixed carrier?

Run: uv run python scripts/gmd_warp.py        (parallel, a few minutes)
Writes analysis/gmd_warp.json.

For each binary 'beat' performance and each voice (kick, snare, time-keeper;
accents, velocity >= 50):

core     the voice's most frequent bar pattern. Its carrier is
         cos(2 pi m (t - off) / n) with m = its number of onsets (rests if the
         pattern is dense) and the phase `off` from spectral.warp_code (the
         carrier of the core itself, unwarped).
variant  every other distinct bar pattern of the voice. Its cost is the
         smallest crest displacement D (steps) such that the pattern is the
         top-k_b of the SAME carrier warped by
         beta sin(2 pi r t / n - psi), r in {1, 2, 3}; k_b is the bar's own
         number of onsets. D = inf if no warp up to 2 steps works.
control  same, with each variant pattern replaced by a random pattern with the
         same number of onsets (the core stays real).
"""

from __future__ import annotations

import json
import zlib
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from gmd_study import binary_rows, voices_of  # noqa: E402

from latentgrid.gmd import bars_of  # noqa: E402
from latentgrid.pattern import to_string  # noqa: E402
from latentgrid.spectral import warp_code  # noqa: E402

N = 16
T = np.arange(N)
VOICES = ("kick", "snare", "timekeeper")
DISPS = np.arange(0.0, 2.0001, 0.02)
PSIS = np.linspace(0, 2 * np.pi, 72, endpoint=False)
OUT = Path("analysis/gmd_warp.json")


def min_warp(target: np.ndarray, m: int, off: float, margin: float = 0.02) -> float:
    """Smallest displacement D such that target = top-k of the warped carrier."""
    kk = int(target.sum())
    if kk in (0, N):
        return 0.0
    best = np.inf
    D, P = np.meshgrid(DISPS, PSIS, indexing="ij")
    beta = D * 2 * np.pi * m / N
    for r in (1, 2, 3):
        S = np.cos(2 * np.pi * m * (T - off) / N - beta[..., None] * np.sin(2 * np.pi * r * T / N - P[..., None]))
        o = -np.sort(-S, axis=-1)
        hi, lo = o[..., kk - 1], o[..., kk]
        good = (hi - lo > margin) & np.all(np.where(target == 1, S, np.inf) >= hi[..., None], axis=-1)
        if good.any():
            best = min(best, float(DISPS[np.argwhere(good)[0][0]]))
    return best


def arr(s: str) -> np.ndarray:
    return np.array([c == "x" for c in s], int)


def study(row: dict) -> dict | None:
    rng = np.random.default_rng(zlib.crc32(row["midi_filename"].encode()))
    per_voice = {v: Counter() for v in VOICES}
    for b in bars_of(row):
        V, _ = voices_of(b, True)
        for v in VOICES:
            per_voice[v][to_string(V[v])] += 1
    out = {"file": row["midi_filename"], "style": row["style"].split("/")[0], "voices": {}}
    for v, cnt in per_voice.items():
        total = sum(cnt.values())
        if total < 4:
            continue
        core, core_n = cnt.most_common(1)[0]
        c = arr(core)
        k = int(c.sum())
        if total < 4 or k in (0, N):
            continue
        dense = k > N // 2
        tgt = 1 - c if dense else c
        code = warp_code(c)
        if code is None:
            continue
        m = int(tgt.sum())
        _, off, core_D, _ = code
        real, ctrl = [], []
        for s, n_b in cnt.items():
            if s == core:
                continue
            p = arr(s)
            kb = int(p.sum())
            if kb in (0, N):
                continue
            t_real = 1 - p if dense else p
            d = min_warp(t_real, m, off)
            q = np.zeros(N, int)
            q[rng.choice(N, kb, replace=False)] = 1
            t_ctrl = 1 - q if dense else q
            dc = min_warp(t_ctrl, m, off)
            real.append((d, n_b, kb - k, s))
            ctrl.append((dc, n_b, kb - k, to_string(q)))
        out["voices"][v] = {"bars": total, "core_share": core_n / total, "core": core, "core_warp": core_D,
                            "real": real, "control": ctrl}
    return out


def main():
    rows = binary_rows()
    with Pool(11) as pool:
        res = [r for r in pool.imap_unordered(study, rows, chunksize=2) if r]
    OUT.write_text(json.dumps(res, default=lambda x: None if x == np.inf else x))
    print(len(res), "performances ->", OUT)


if __name__ == "__main__":
    main()
