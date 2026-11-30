"""Core + AM-PM: a drummer's variations as amplitude and phase modulations
of the core latent signal.

Run: uv run python scripts/gmd_ampm.py        (parallel, a few minutes)
Writes analysis/gmd_ampm.json.

For each binary 'beat' performance and each voice (accents, velocity >= 50):

core     the voice's most frequent bar; its latent is its own warped carrier
         c0(t) = cos(phi0(t)), phi0(t) = 2 pi m (t - off)/n - b0 sin(2 pi r0 t/n - psi0),
         from spectral.warp_code (rests instead of hits for dense patterns).
variant  every other distinct bar is tested as
             top_kb( (1 + a cos(2 pi q t/n - chi)) * cos(phi0(t) - db sin(2 pi r t/n - psi)) )
         a: AM depth (a < 1 lowers crests: removed hits; a > 1 over-modulates
         and turns troughs into crests: added hits); db = D 2 pi m / n with D
         the extra crest displacement in steps (PM). Grid search; for every
         variant we record which perturbation budgets (a_max, D_max) suffice.
control  each variant replaced by a random bar with the same number of hits.
"""

from __future__ import annotations

import json
import sys
import zlib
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
OUT = Path("analysis/gmd_ampm.json")

# AM grid: depth, rate, phase
ALPHAS = np.arange(0.0, 3.0001, 0.25)
QS = (1, 2, 4)
CHIS = np.linspace(0, 2 * np.pi, 16, endpoint=False)
AM_PAR = [(a, q, c) for q in QS for c in CHIS for a in ALPHAS]
AM = np.array([1 + a * np.cos(2 * np.pi * q * T / N - c) for a, q, c in AM_PAR])  # (nAM, N)
AM_A = np.array([a for a, _, _ in AM_PAR])
# PM grid: displacement (steps), rate, phase
DS = np.arange(0.0, 1.0001, 0.1)
RS = (1, 2)
PSIS = np.linspace(0, 2 * np.pi, 16, endpoint=False)
PM_PAR = [(d, r, p) for r in RS for p in PSIS for d in DS]
PM_SHAPE = np.array([np.sin(2 * np.pi * r * T / N - p) for _, r, p in PM_PAR])  # (nPM, N)
PM_D = np.array([d for d, _, _ in PM_PAR])

BUDGETS = {  # name: (alpha_max, D_max)
    "threshold only": (0.0, 0.0),
    "PM D<=0.5": (0.0, 0.5), "PM D<=1": (0.0, 1.0),
    "AM a<=0.5": (0.5, 0.0), "AM a<=1": (1.0, 0.0), "AM a<=2": (2.0, 0.0), "AM a<=3": (3.0, 0.0),
    "AM-PM a<=0.5 D<=0.5": (0.5, 0.5), "AM-PM a<=1 D<=1": (1.0, 1.0), "AM-PM a<=2 D<=1": (2.0, 1.0),
    "AM-PM a<=3 D<=1": (3.0, 1.0),
}


def feasible(target: np.ndarray, phi0: np.ndarray, m: int, margin: float = 0.02) -> np.ndarray:
    """Boolean (nAM, nPM): which (AM, PM) pairs give target as top-k."""
    kk = int(target.sum())
    beta = PM_D[:, None] * 2 * np.pi * m / N * PM_SHAPE  # (nPM, N)
    carrier = np.cos(phi0[None, :] - beta)  # (nPM, N)
    S = AM[:, None, :] * carrier[None, :, :]  # (nAM, nPM, N)
    o = -np.sort(-S, axis=-1)
    hi, lo = o[..., kk - 1], o[..., kk]
    return (hi - lo > margin) & np.all(np.where(target == 1, S, np.inf) >= hi[..., None], axis=-1)


def budgets_ok(good: np.ndarray) -> dict:
    out = {}
    for name, (amax, dmax) in BUDGETS.items():
        mask = (AM_A[:, None] <= amax + 1e-9) & (PM_D[None, :] <= dmax + 1e-9)
        out[name] = bool((good & mask).any())
    return out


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
        if k in (0, N):
            continue
        code = warp_code(c)
        if code is None:
            continue
        dense = k > N // 2
        m = int((1 - c).sum()) if dense else k
        r0, off, D0, psi0 = code
        phi0 = 2 * np.pi * m * (T - off) / N - D0 * 2 * np.pi * m / N * np.sin(2 * np.pi * r0 * T / N - psi0)
        variants = []
        for s, n_b in cnt.items():
            if s == core:
                continue
            p = arr(s)
            kb = int(p.sum())
            if kb in (0, N):
                continue
            q = np.zeros(N, int)
            q[rng.choice(N, kb, replace=False)] = 1
            tr, tc = (1 - p, 1 - q) if dense else (p, q)
            variants.append({"n": n_b, "dk": kb - k, "real": budgets_ok(feasible(tr, phi0, m)),
                             "control": budgets_ok(feasible(tc, phi0, m))})
        out["voices"][v] = {"bars": total, "core_share": core_n / total, "core": core, "variants": variants}
    return out


def main():
    rows = binary_rows()
    with Pool(11) as pool:
        res = [r for r in pool.imap_unordered(study, rows, chunksize=2) if r]
    OUT.write_text(json.dumps(res))
    print(len(res), "performances ->", OUT)


if __name__ == "__main__":
    main()
