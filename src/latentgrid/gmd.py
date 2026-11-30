"""Groove MIDI Dataset (Gillick et al., 2019; CC BY 4.0) as bar patterns.

The dataset holds about 13 hours of human drumming recorded on an electronic
kit along with a metronome, so MIDI beats are real beats. Each bar of each
instrument class becomes a 16-step pattern, plus the velocity and the
micro-timing residual (in steps) of every onset.

Pitch classes follow the reduced 9-instrument mapping of the dataset paper;
only the four time-keeping classes are kept here.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import midi

ROOT = Path("midi/groove/groove")

CLASSES = {
    "kick": {36},
    "snare": {38, 40, 37},
    "hihat": {42, 22, 44, 46, 26},
    "ride": {51, 53, 59},
}
PITCH_TO_CLASS = {p: c for c, ps in CLASSES.items() for p in ps}


@dataclass
class Bar:
    file: str
    style: str
    drummer: str
    index: int
    pattern: dict[str, np.ndarray]  # class -> 0/1 (16,)
    velocity: dict[str, np.ndarray]  # class -> max velocity per step (0 if silent)
    residual: dict[str, np.ndarray]  # class -> mean residual per step (steps), nan if silent


def metadata(root: Path = ROOT) -> list[dict]:
    return list(csv.DictReader(open(root / "info.csv")))


def bars_of(row: dict, root: Path = ROOT, steps_per_beat: int = 4) -> list[Bar]:
    """All complete 4/4 bars of one file."""
    score = midi.load(root / row["midi_filename"])
    n = 4 * steps_per_beat
    hits: dict[int, dict[str, list[tuple[int, int, float]]]] = {}
    for note in score.notes:
        c = PITCH_TO_CLASS.get(note.pitch)
        if c is None:
            continue
        x = note.start * steps_per_beat
        q = int(np.floor(x + 0.5))
        bar, pos = divmod(q, n)
        hits.setdefault(bar, {}).setdefault(c, []).append((pos, note.velocity, x - q))
    last = int(score.length_beats // 4)  # drop the final incomplete bar
    out = []
    for b in sorted(hits):
        if b >= last:
            continue
        pat, vel, res = {}, {}, {}
        for c in CLASSES:
            p, v = np.zeros(n, int), np.zeros(n)
            r_sum, r_cnt = np.zeros(n), np.zeros(n)
            for pos, velo, r in hits[b].get(c, []):
                p[pos] = 1
                v[pos] = max(v[pos], velo)
                r_sum[pos] += r
                r_cnt[pos] += 1
            pat[c], vel[c] = p, v
            with np.errstate(invalid="ignore"):
                res[c] = np.where(r_cnt > 0, r_sum / np.maximum(r_cnt, 1), np.nan)
        out.append(Bar(row["midi_filename"], row["style"].split("/")[0], row["drummer"], b, pat, vel, res))
    return out


def load_beats(root: Path = ROOT, limit: int | None = None) -> list[Bar]:
    """Bars of every 'beat' (not 'fill') file in 4/4."""
    rows = [r for r in metadata(root) if r["beat_type"] == "beat" and r["time_signature"] == "4-4"]
    bars: list[Bar] = []
    for r in rows[:limit]:
        bars.extend(bars_of(r, root))
    return bars
