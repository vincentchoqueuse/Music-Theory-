"""Pitch classes on Z_12: scales, chords, keys and the Fourier view."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .pattern import from_onsets, rotate

PC_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

SCALES: dict[str, list[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "natural minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic minor": [0, 2, 3, 5, 7, 8, 11],
    "melodic minor": [0, 2, 3, 5, 7, 9, 11],
    "major pentatonic": [0, 2, 4, 7, 9],
    "minor pentatonic": [0, 3, 5, 7, 10],
    "blues": [0, 3, 5, 6, 7, 10],
    "whole tone": [0, 2, 4, 6, 8, 10],
    "octatonic": [0, 1, 3, 4, 6, 7, 9, 10],
}

MODES = ["ionian", "dorian", "phrygian", "lydian", "mixolydian", "aeolian", "locrian"]

CHORDS: dict[str, list[int]] = {
    "": [0, 4, 7],
    "m": [0, 3, 7],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
    "sus4": [0, 5, 7],
    "sus2": [0, 2, 7],
    "7": [0, 4, 7, 10],
    "maj7": [0, 4, 7, 11],
    "m7": [0, 3, 7, 10],
    "m7b5": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9],
}

# Krumhansl-Kessler probe-tone profiles (Krumhansl, 1990).
KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def pc_name(pc: int, signature: int | None = None) -> str:
    """Name of a pitch class, spelled with sharps (signature > 0), flats
    (signature < 0) or a neutral mix (None or 0)."""
    names = PC_NAMES if not signature else (SHARP_NAMES if signature > 0 else FLAT_NAMES)
    return names[int(pc) % 12]


def pcset(pitches) -> np.ndarray:
    """Binary pattern of the pitch classes present."""
    return from_onsets(np.mod(np.asarray(pitches, dtype=int), 12), 12)


def pc_profile(pitches, weights=None) -> np.ndarray:
    """Weighted pitch-class histogram (weights: durations, velocities...)."""
    pitches = np.asarray(pitches, dtype=int)
    w = np.ones(len(pitches)) if weights is None else np.asarray(weights, dtype=float)
    prof = np.zeros(12)
    np.add.at(prof, np.mod(pitches, 12), w)
    return prof


def mode_rotations() -> dict[str, np.ndarray]:
    """The seven diatonic modes as rotations of one pattern, all on C."""
    major = SCALES["major"]
    out = {}
    for i, name in enumerate(MODES):
        out[name] = from_onsets(np.mod(np.array(major) - major[i], 12), 12)
    return out


def identify_scale(p) -> list[tuple[int, str]]:
    """All (root, name) such that pattern p equals a transposed scale or mode."""
    p = np.asarray(p)
    hits = []
    table = {**{k: from_onsets(v, 12) for k, v in SCALES.items()}, **mode_rotations()}
    for name, tpl in table.items():
        for root in range(12):
            if np.array_equal(rotate(tpl, root), p):
                hits.append((root, name))
    return hits


# -------------------------------------------------------------------- keys
@dataclass(frozen=True)
class Key:
    tonic: int
    mode: str  # "major" or "minor"
    score: float

    def __str__(self) -> str:
        return f"{pc_name(self.tonic)} {self.mode}"


def key_candidates(profile) -> list[Key]:
    """All 24 keys ranked by correlation with the Krumhansl-Kessler profiles."""
    prof = np.asarray(profile, dtype=float)
    out = []
    if prof.std() == 0:
        return out
    for tonic in range(12):
        for mode, tpl in (("major", KK_MAJOR), ("minor", KK_MINOR)):
            r = float(np.corrcoef(prof, np.roll(tpl, tonic))[0, 1])
            out.append(Key(tonic, mode, r))
    return sorted(out, key=lambda k: -k.score)


def fifths_centroid(profile) -> float:
    """Phase of the fifth Fourier coefficient, in fifths.

    F(5) places pitch class t at angle 2 pi m / 12 where m is its position on
    the circle of fifths (t = 7 m mod 12). The phase of F(5) is therefore the
    centre of mass of the profile on the circle of fifths. A flat diatonic
    collection with no sharps (F C G D A E B) has its centre on D, m = 2.
    """
    f5 = np.fft.fft(np.asarray(profile, dtype=float))[5]
    return float(np.angle(f5) / (2 * np.pi / 12))


def diatonic_collection(profile) -> int:
    """Key signature (sharps > 0, flats < 0, in [-6, 5]) of the diatonic
    collection holding the largest share of the profile. Ties are broken by
    the distance to the fifths centroid."""
    prof = np.asarray(profile, dtype=float)
    c = fifths_centroid(prof)
    best = None
    for sharps in range(-6, 6):
        tpl = from_onsets(np.array(SCALES["major"]) + 7 * sharps, 12)
        mass = float(prof @ tpl)
        dist = abs(((c - (sharps + 2)) + 6) % 12 - 6)
        key = (round(mass, 9), -dist)
        if best is None or key > best[0]:
            best = (key, sharps)
    return best[1]


def voice_leading(a, b) -> tuple[int, list[tuple[int, int]]]:
    """Smallest total motion, in semitones, taking pitch-class set a to b.

    Every note of the larger set moves to a note of the smaller one, and every
    note of the smaller set is reached (doublings allowed). This is the
    projection of one chord onto the other: each voice goes to a nearest point.
    """
    from itertools import product

    a, b = sorted(set(int(x) % 12 for x in a)), sorted(set(int(x) % 12 for x in b))
    if not a or not b:
        return 0, []
    big, small, swap = (a, b, False) if len(a) >= len(b) else (b, a, True)
    best = None
    for f in product(range(len(small)), repeat=len(big)):
        if len(set(f)) != len(small):
            continue
        cost = sum(min((big[i] - small[j]) % 12, (small[j] - big[i]) % 12) for i, j in enumerate(f))
        if best is None or cost < best[0]:
            pairs = [(big[i], small[j]) for i, j in enumerate(f)]
            best = (cost, [(y, x) for x, y in pairs] if swap else pairs)
    return best


# ------------------------------------------------------------------ chords
@dataclass(frozen=True)
class Chord:
    root: int
    quality: str
    score: float

    @property
    def label(self) -> str:
        return pc_name(self.root) + self.quality

    def spelled(self, signature: int | None) -> str:
        return pc_name(self.root, signature) + self.quality

    @property
    def pcs(self) -> list[int]:
        return [(self.root + i) % 12 for i in CHORDS[self.quality]]

    def roman(self, key: Key) -> str:
        return roman_numeral(self.root, self.quality, key)


def match_chord(profile, threshold: float = 0.6, bass: int | None = None,
                bass_bonus: float = 0.03, context=None, context_bonus: float = 0.02) -> Chord | None:
    """Best chord template by cosine similarity.

    A bare dyad is an under-determined projection of a triad: A-C fits Am and
    F equally well. ``bass`` (pitch class of the lowest note) breaks such ties
    in favour of the root-position reading, through a small additive bonus.
    ``context`` (the pitch-class profile of the whole piece) adds a bonus
    proportional to the share of template notes that occur in the piece, so
    that A-C over C reads as Am rather than F in a piece without F.
    Remaining ties go to the template with fewer notes.
    """
    present = None
    if context is not None:
        ctx = np.asarray(context, dtype=float)
        present = ctx > 0.01 * ctx.sum()
    prof = np.asarray(profile, dtype=float)
    norm = np.linalg.norm(prof)
    if norm == 0:
        return None
    best: Chord | None = None
    best_key = None
    for quality, ivs in CHORDS.items():
        tpl = from_onsets(ivs, 12).astype(float)
        tnorm = np.linalg.norm(tpl)
        for root in range(12):
            s = float(prof @ np.roll(tpl, root) / (norm * tnorm))
            prior = bass_bonus if bass is not None and root == bass % 12 else 0.0
            if present is not None:
                prior += context_bonus * float(np.mean(present[(np.array(ivs) + root) % 12]))
            key = (round(s + prior, 9), -len(ivs))
            if best_key is None or key > best_key:
                best, best_key = Chord(root, quality, s), key
    if best is None or best.score < threshold:
        return None
    return best


_MAJOR_DEGREES = ["I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII"]
_MINOR_DEGREES = ["I", "bII", "II", "III", "#III", "IV", "#IV", "V", "VI", "#VI", "VII", "#VII"]
_SUFFIX = {"": "", "m": "", "dim": "°", "aug": "+", "sus4": "sus4", "sus2": "sus2",
           "7": "7", "maj7": "maj7", "m7": "7", "m7b5": "ø7", "dim7": "°7"}


def roman_numeral(root: int, quality: str, key: Key) -> str:
    deg = (root - key.tonic) % 12
    numeral = (_MAJOR_DEGREES if key.mode == "major" else _MINOR_DEGREES)[deg]
    if quality in ("m", "dim", "m7", "m7b5", "dim7"):
        numeral = numeral.lower()
    return numeral + _SUFFIX[quality]
