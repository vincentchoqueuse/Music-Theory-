"""One oscillator bank per performance (Groove MIDI Dataset).

Run: uv run python scripts/gmd_banks.py        (parallel, ~10 minutes)
Writes analysis/gmd_banks.json.

For each binary 'beat' performance, on accent patterns (velocity >= 50) of
kick, snare and time-keeper:

M0  the loop: share of bars equal to the most frequent bar ensemble.
M2  one bank for the whole performance, gains free per bar: greedy forward
    selection among candidate oscillators (harmonics 1..8, crest offsets on a
    half-step grid, phase modulo pi since the sign is in the gains), adding at
    each step the oscillator that makes the most (bar, voice) cells
    representable (a smooth objective; bar coverage, which needs all three
    voices, breaks ties). Records the bar coverage after each addition. Monotone: a pattern separable by a bank
    stays separable when an oscillator is added, so it is never re-tested.
M1  one bank and ONE readout (gains) per instrument for the whole performance,
    only the number of hits k varying per bar (a threshold moving over a fixed
    signal). For each instrument, the largest (by bars) family of its patterns
    that one readout explains is grown greedily (patterns must be nested and a
    common readout must exist: an LP); M1 = share of bars whose three voices
    are all in their family. Uses the final M2 bank.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from gmd_study import binary_rows, voices_of  # noqa: E402

from latentgrid.gmd import bars_of  # noqa: E402
from latentgrid.groove import Oscillator, readout, threshold  # noqa: E402
from latentgrid.pattern import to_string  # noqa: E402

N = 16
MAX_J = 8
VOICES = ("kick", "snare", "timekeeper")
OUT = Path("analysis/gmd_banks.json")


def candidates() -> list[Oscillator]:
    out = []
    for m in range(1, N // 2 + 1):
        half_period = N / (2 * m)  # phase mod pi <-> crest offset mod half a period
        for off in np.arange(0, half_period - 1e-9, 0.5):
            if m == N // 2 and off > 0:
                continue  # sin(pi t) vanishes on the grid
            out.append(Oscillator(m, 2 * np.pi * m * off / N))
    return out


CANDS = candidates()
VALS = [o.values(N) for o in CANDS]


def common_readout(sets: list[np.ndarray], U: np.ndarray) -> bool:
    """Is there ONE gain vector g such that every pattern in `sets` is the set
    of its k largest values of g.U? (LP: each onset step above each silent
    step, by a margin, for every pattern.)"""
    from scipy.optimize import linprog
    J = U.shape[0]
    rows = []
    for p in sets:
        on, off = np.flatnonzero(p), np.flatnonzero(p == 0)
        for t in on:
            for q in off:
                d = U[:, t] - U[:, q]  # need g.d >= 1
                rows.append(np.concatenate([-d, d]))
    if not rows:
        return True
    res = linprog(np.ones(2 * J), A_ub=np.array(rows), b_ub=-np.ones(len(rows)),
                  bounds=[(0, None)] * (2 * J), method="highs")
    return res.status == 0


def nested_family(freq: Counter, arr: dict, U: np.ndarray) -> set:
    """Greedy largest (by bars) family of one voice's patterns that a single
    fixed readout explains with a moving threshold: they must be nested, and a
    common readout must exist. Trivial patterns (empty / full) always fit."""
    chosen: list[str] = []
    fam = {s for s in freq if s.count("x") in (0, N)}
    for s, _ in freq.most_common():
        if s in fam:
            continue
        a = arr[s]
        if any(not (np.all(a <= arr[c]) or np.all(arr[c] <= a)) for c in chosen):
            continue
        if U.shape[0] and common_readout([arr[c] for c in chosen + [s]], U):
            chosen.append(s)
            fam.add(s)
    return fam


def study(row: dict) -> dict | None:
    ens = []
    for b in bars_of(row):
        V, _ = voices_of(b, True)
        ens.append(tuple(to_string(V[v]) for v in VOICES))
    return study_ensembles(ens, row)


def study_ensembles(ens: list[tuple], row: dict) -> dict | None:
    """Bank fit on a list of bar ensembles (kick, snare, time-keeper strings)."""
    if len(ens) < 4:
        return None
    counts = Counter(ens)
    total = len(ens)
    modal, modal_n = counts.most_common(1)[0]
    pats = {s for e in counts for s in e}
    trivial = {s for s in pats if s.count("x") in (0, N)}
    arr = {s: np.array([c == "x" for c in s], int) for s in pats}

    bank: list[int] = []
    ok: set[str] = set(trivial)
    curve = []

    def coverage(okset):
        return sum(c for e, c in counts.items() if all(s in okset for s in e)) / total

    def voice_cov(okset):  # smooth objective: share of (bar, voice) cells representable
        return sum(c * sum(s in okset for s in e) for e, c in counts.items()) / (3 * total)

    while len(bank) < MAX_J and coverage(ok) < 1.0:
        best = None
        for ci in range(len(CANDS)):
            if ci in bank:
                continue
            U = np.array([VALS[j] for j in bank + [ci]])
            newly = {s for s in pats - ok if readout(arr[s], U) is not None}
            key = (voice_cov(ok | newly), coverage(ok | newly))
            if best is None or key > best[0]:
                best = (key, ci, newly)
        bank.append(best[1])
        ok |= best[2]
        curve.append(round(coverage(ok), 4))

    # M1: one fixed readout per instrument, only k varies per bar
    U = np.array([VALS[j] for j in bank]) if bank else np.zeros((0, N))
    chains = {}
    for vi, v in enumerate(VOICES):
        freq = Counter()
        for e, c in counts.items():
            freq[e[vi]] += c
        chains[v] = nested_family(freq, arr, U)
    hit = sum(c for e, c in counts.items() if all(e[vi] in chains[v] for vi, v in enumerate(VOICES)))
    m1 = hit / total
    return {
        "file": row["midi_filename"], "style": row["style"].split("/")[0], "drummer": row["drummer"],
        "bars": total, "distinct": len(counts), "m0": modal_n / total, "m1": m1,
        "bank": [{"m": CANDS[j].m, "offset": round(CANDS[j].offset_steps(N), 2)} for j in bank],
        "curve": curve,
    }


def main():
    rows = binary_rows()
    with Pool(11) as pool:
        res = [r for r in pool.imap_unordered(study, rows, chunksize=2) if r]
    OUT.write_text(json.dumps(res, indent=1))
    print(len(res), "performances ->", OUT)


if __name__ == "__main__":
    main()
