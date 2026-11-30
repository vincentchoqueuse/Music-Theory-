"""A synthetic piece built from projections, used by tests and ``latentgrid demo``.

8 bars at 4/4, 16 steps per bar:
- kick: E(5,16) rotated to the bossa-nova position, x..x..x...x..x..
- snare: backbeat on steps 4 and 12, with a ghost-note variation in bar 8
- closed hat: every 8th note, off-beats delayed by `swing` steps
- keys: C - Am - F - G, one chord per bar, played twice
- bass: chord roots on the E(3,8) tresillo grid
"""

from __future__ import annotations

import numpy as np

from .grid import maximally_even
from .midi import Note
from .pattern import onsets

PROGRESSION = [(60, "maj"), (57, "min"), (53, "maj"), (55, "maj")]  # C Am F G


def demo_notes(swing: float = 0.3, seed: int = 0, jitter: float = 0.02):
    """Return (notes, track_names, programs). Times in beats (16 steps = 4 beats)."""
    rng = np.random.default_rng(seed)
    step = 0.25
    notes: list[Note] = []
    # Five evenly spaced points projected onto Z_16 with phase 0 (round rule):
    # 0, 3.2, 6.4, 9.6, 12.8 -> 0, 3, 6, 10, 13, the bossa-nova rotation of E(5,16).
    kick = onsets(maximally_even(5, 16))
    snare = [4, 12]
    for bar in range(8):
        t0 = bar * 4
        for s in kick:
            notes.append(Note(t0 + s * step, 0.2, 36, 110, 9, 1))
        sn = snare + ([7, 15] if bar == 7 else [])
        for s in sn:
            notes.append(Note(t0 + s * step, 0.2, 38, 100 if s in snare else 50, 9, 1))
        for s in range(0, 16, 2):
            off = swing * step if s % 4 == 2 else 0.0
            notes.append(Note(t0 + s * step + off + rng.normal(0, jitter), 0.1, 42, 70, 9, 1))
        root, q = PROGRESSION[bar % 4]
        third = 4 if q == "maj" else 3
        for iv in (0, third, 7):
            notes.append(Note(t0, 3.9, root + iv, 80, 0, 2))
        for s in (0, 3, 6):  # tresillo, in 8th notes -> steps 0, 6, 12
            notes.append(Note(t0 + 2 * s * step, 1.0, root - 24, 90, 1, 3))
    names = {1: "drums", 2: "keys", 3: "bass"}
    programs = {2: 0, 3: 33}
    return notes, names, programs


def waltz_notes(bars: int = 24, seed: int = 0) -> list[Note]:
    """A plain 3/4 accompaniment (bass on 1, chord on 2 and 3) with a simple
    melody, I-IV-V-I in D. Used to test beat tracking on piano-like music."""
    rng = np.random.default_rng(seed)
    roots = [50, 55, 57, 50]  # D G A D
    notes: list[Note] = []
    for bar in range(bars):
        t0 = 3 * bar
        r = roots[(bar // 2) % 4]
        notes.append(Note(t0, 0.9, r - 12, 80, 0, 0))
        for beat in (1, 2):
            for iv in (0, 4, 7):
                notes.append(Note(t0 + beat, 0.8, r + iv, 55, 0, 0))
        pattern = [(0, 2.0), (2, 1.0)] if bar % 2 == 0 else [(0, 3.0)]
        for off, dur in pattern:
            notes.append(Note(t0 + off, dur, r + 12 + int(rng.choice([0, 4, 7])), 70, 0, 0))
    return notes
