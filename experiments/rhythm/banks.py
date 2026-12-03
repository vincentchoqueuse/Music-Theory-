"""Rhythm banks as 16-step bar patterns, with the piece each bar comes from.

Run once:  uv run python experiments/rhythm/banks.py
Writes analysis/rhythm/banks.pkl : {bank name: (pieces, masks)} with one entry per bar.
A pattern is stored as an integer mask, bit n = x[n].

Banks
- Groove MIDI Dataset (Gillick et al., 2019, CC BY 4.0), folder midi/groove: kick, snare, hihat, ride.
- TapTamDrum (Haki et al., 2023), folder midi/taptamdrum: two-hand reductions, low hand (pitch 60)
  and high hand (pitch 74); each file is two bars.
- The 31 grooves of the site (docs/.vitepress/theme/data/grooves.json).
"""
from __future__ import annotations

import glob
import json
import pickle
from pathlib import Path

import numpy as np

from latentgrid import gmd, midi

ROOT = Path(__file__).resolve().parents[2]  # the scripts are run from the repository root
OUT = ROOT / "analysis/rhythm/banks.pkl"
N = 16


def mask(p) -> int:
    return int(sum(1 << n for n, c in enumerate(p) if c))


def to_string(m: int, n: int = N) -> str:
    return "".join("x" if m >> q & 1 else "." for q in range(n))


def build() -> dict:
    banks: dict[str, tuple[list, list]] = {}

    def add(name, piece, m):
        if m:
            banks.setdefault(name, ([], []))
            banks[name][0].append(piece)
            banks[name][1].append(m)

    for b in gmd.load_beats():
        for c in gmd.CLASSES:
            add(f"GMD {c}", b.file, mask(b.pattern[c]))
    for f in sorted(glob.glob("midi/taptamdrum/midi_files/**/*.mid", recursive=True)):
        if "original" in f:
            continue
        pat = {60: np.zeros(2 * N, int), 74: np.zeros(2 * N, int)}
        for note in midi.load(f).notes:
            q = int(np.floor(note.start * 4 + 0.5))
            if note.pitch in pat and 0 <= q < 2 * N:
                pat[note.pitch][q] = 1
        piece = Path(f).parent.name  # one test = one source pattern
        for pitch, name in ((60, "TapTam low hand"), (74, "TapTam high hand")):
            add(name, piece, mask(pat[pitch][:N]))
            add(name, piece, mask(pat[pitch][N:]))
    for e in json.load(open("docs/.vitepress/theme/data/grooves.json")):
        if e["n"] == N:
            for i in e["instruments"]:
                add("site corpus", e["name"], mask(c == "x" for c in i["pattern"]))
    return {k: (np.array(p), np.array(m)) for k, (p, m) in banks.items()}


def load() -> dict:
    if not OUT.exists():
        OUT.parent.mkdir(parents=True, exist_ok=True)
        pickle.dump(build(), open(OUT, "wb"))
    return pickle.load(open(OUT, "rb"))


def split(pieces: np.ndarray, seed: int = 0, share: float = 0.5) -> np.ndarray:
    """Boolean vector, True for the bars of the training pieces. The split is by piece, never by bar."""
    names = np.unique(pieces)
    rng = np.random.default_rng(seed)
    train = set(rng.permutation(names)[: int(len(names) * share)])
    return np.array([p in train for p in pieces])


if __name__ == "__main__":
    if OUT.exists():
        OUT.unlink()
    for k, (p, m) in load().items():
        print(f"{k:18s} bars {len(m):6d}  distinct patterns {len(set(m.tolist())):5d}  pieces {len(set(p.tolist())):4d}")
