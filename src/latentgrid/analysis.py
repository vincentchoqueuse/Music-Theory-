"""Analysis of a MIDI score as projections onto time and pitch grids.

Pipeline
--------
1. Time grid: infer how many steps per beat the onsets live on, and measure
   the residual (micro-timing, swing) left by the projection.
2. Rhythm: for each layer (a drum sound or a pitched part), turn each bar into
   a binary pattern on Z_n, build the catalogue of recurring patterns, and
   explain each one as a projected evenly spaced latent set.
3. Pitch: pitch-class profile, Fourier magnitudes, key.
4. Harmony: chord per segment as a pitch-class set; when the set lies in the
   key's diatonic collection, its cell c on the chord circle (c = 3 r mod 7,
   r the root degree in the major collection, see ``progression``), the steps
   Delta c and the winding number w of the diatonic path; recurring cell
   n-grams. Chord names and Roman numerals are kept as a translation.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from .midi import GM_DRUMS, Note, Score
from .warp import dewarp, estimate_warp
from .pattern import (evenness, fit_even, intervals, nearest_maximally_even, rotation_offset,
                      syncopation, to_string)
from .grid import bjorklund
from .billboard import MAJOR, diatonic_degree
from .progression import cell_of_root, steps_of
from .pitch import Key, diatonic_collection, fifths_centroid, key_candidates, voice_leading, match_chord, pc_name, pc_profile

# ------------------------------------------------------------------- time grid
GRID_CANDIDATES = (1, 2, 3, 4, 6, 8, 12, 16, 24)


@dataclass(frozen=True)
class GridFit:
    steps_per_beat: int
    rms_beats: float  # RMS residual of all onsets, in beats
    rms_ms: float
    table: dict[int, float]  # RMS residual (beats) for each candidate resolution
    microtiming: list[tuple[int, float, int]]  # (step within beat, mean residual in steps, count)
    swing: dict[str, float]  # long/short ratio at the 8th and 16th levels, when measurable
    quantized: bool  # onsets lie exactly on the grid (score-like file)
    confidence: float  # 1 - rms/(1/sqrt 12) in steps: 1 exact, 0 no better than uniform noise

    @property
    def rubato(self) -> bool:
        """True when the chosen grid explains the onsets no better than chance:
        a performance recorded without a tempo map."""
        return self.confidence < 0.3


def onset_residuals(onsets_beats, steps_per_beat: int) -> tuple[np.ndarray, np.ndarray]:
    """Grid index and signed residual (in steps) of each onset."""
    x = np.asarray(onsets_beats, dtype=float) * steps_per_beat
    q = np.floor(x + 0.5).astype(int)
    return q, x - q


def _swing_ratio(shift: float) -> float | None:
    """Long/short ratio of a pair of equal cells whose second onset moved by shift cells."""
    return (1 + shift) / (1 - shift) if abs(shift) < 1 else None


def infer_grid(onsets_beats, bpm: float = 120.0, tol_beats: float = 0.08,
               candidates=GRID_CANDIDATES, steps_per_beat: int | None = None) -> GridFit:
    """Smallest subdivision whose projection residual is below ``tol_beats``.

    On the chosen grid the residual is then averaged per position within the
    beat (the micro-timing profile). A systematic delay of the off-beat
    positions is swing: a displacement of the latent structure, not noise.
    """
    on = np.unique(np.round(np.asarray(onsets_beats, dtype=float), 6))
    table = {}
    for c in candidates:
        _, r = onset_residuals(on, c)
        table[c] = float(np.sqrt(np.mean((r / c) ** 2))) if len(on) else 0.0
    exact = [c for c in candidates if table[c] < 1e-3]
    if steps_per_beat is None:
        if exact:  # quantised file: the coarsest grid that is exact
            steps_per_beat = exact[0]
        else:
            steps_per_beat = next((c for c in candidates if table[c] < tol_beats),
                                  min(table, key=table.get))
    spb = steps_per_beat
    q, r = onset_residuals(on, spb)
    pos = np.mod(q, spb)
    micro = [(int(i), float(r[pos == i].mean()), int((pos == i).sum()))
             for i in range(spb) if (pos == i).any()]
    swing = {}
    if spb % 2 == 0:
        half = pos == spb // 2  # the off-beat 8th
        if half.sum() >= 4:
            swing["8th"] = _swing_ratio(float(r[half].mean()) / (spb // 2))
        if spb % 4 == 0:
            odd = np.mod(pos, spb // 4) == 0  # 16th positions...
            odd &= np.mod(pos // (spb // 4), 2) == 1  # ...that are off-beat 16ths
            if odd.sum() >= 4:
                swing["16th"] = _swing_ratio(float(r[odd].mean()) / (spb // 4))
    swing = {k: v for k, v in swing.items() if v is not None}
    rms_beats = table.get(spb, float(np.sqrt(np.mean((r / spb) ** 2))) if len(on) else 0.0)
    confidence = max(0.0, 1 - rms_beats * spb * np.sqrt(12))
    return GridFit(spb, rms_beats, rms_beats * 60000 / bpm, table, micro, swing,
                   bool(table.get(spb, 1.0) < 1e-3), float(confidence))


# ---------------------------------------------------------------------- rhythm
@dataclass
class PatternEntry:
    pattern: np.ndarray
    count: int
    bars: list[int]

    def describe(self) -> dict:
        p = self.pattern
        k, n = int(p.sum()), len(p)
        fit = fit_even(p)
        e = bjorklund(k, n)
        near, moves = nearest_maximally_even(p)
        return {
            "pattern": to_string(p),
            "count": self.count,
            "bars": self.bars,
            "onsets": k,
            "intervals": intervals(p).tolist(),
            "evenness": round(evenness(p), 3),
            "euclidean": f"E({k},{n})",
            "is_euclidean_rotation": rotation_offset(p, e) is not None,
            "latent_phase": round(fit.phase, 3),
            "latent_rms": round(fit.rms, 3),
            "nearest_even": to_string(near),
            "swaps_to_even": moves,
            "syncopation": syncopation(p) if _power_of_two(n) else None,
        }


def _power_of_two(n: int) -> bool:
    return n > 0 and n & (n - 1) == 0


def rhythm_layers(score: Score, min_notes: int = 4) -> dict[str, list[Note]]:
    """Drums split by sound (merging GM aliases), pitched parts kept whole."""
    layers: dict[str, list[Note]] = defaultdict(list)
    for part in score.parts():
        if part.is_drum:
            for n in part.notes:
                layers[f"drums: {GM_DRUMS.get(n.pitch, f'note {n.pitch}')}"].append(n)
        else:
            layers[part.name].extend(part.notes)
    return {k: v for k, v in layers.items() if len(v) >= min_notes}


def bar_patterns(notes: list[Note], beats_per_bar: float, steps_per_beat: int,
                 n_bars: int) -> dict[int, np.ndarray]:
    n = round(beats_per_bar * steps_per_beat)
    pats: dict[int, np.ndarray] = {}
    for note in notes:
        step = math.floor(note.start * steps_per_beat + 0.5)
        bar, pos = divmod(step, n)
        if bar >= n_bars:
            continue
        pats.setdefault(bar, np.zeros(n, dtype=int))[pos] = 1
    return pats


def pattern_catalogue(pats: dict[int, np.ndarray]) -> list[PatternEntry]:
    groups: dict[tuple, list[int]] = defaultdict(list)
    for bar, p in sorted(pats.items()):
        groups[tuple(p)].append(bar)
    entries = [PatternEntry(np.array(k), len(v), v) for k, v in groups.items()]
    return sorted(entries, key=lambda e: (-e.count, e.bars[0]))


def pattern_form(pats: dict[int, np.ndarray], n_bars: int) -> str:
    """Letter per bar (A, B, ...) in order of first appearance; '-' for empty bars."""
    letters: dict[tuple, str] = {}
    out = []
    for b in range(n_bars):
        p = pats.get(b)
        if p is None:
            out.append("-")
            continue
        key = tuple(p)
        if key not in letters:
            i = len(letters)
            letters[key] = chr(65 + i) if i < 26 else f"[{i}]"
        out.append(letters[key])
    return "".join(out)


# ---------------------------------------------------------------------- harmony
@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    chord: str
    roman: str
    score: float
    pcs: tuple = ()
    root: int | None = None
    quality: str | None = None


def segment_profiles(notes: list[Note], seg_beats: float, n_segments: int,
                     bass_weight: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Pitch-class profile of each segment, weighted by overlap duration, and
    the pitch class of the lowest note of each segment (-1 if silent).

    The lowest sounding pitch receives an extra weight, a crude but effective
    cue for the chord root.
    """
    prof = np.zeros((n_segments, 12))
    lowest: dict[int, tuple[int, float]] = {}
    for n in notes:
        s0 = int(n.start // seg_beats)
        s1 = int(math.ceil(n.end / seg_beats))
        for s in range(max(s0, 0), min(s1, n_segments)):
            ov = min(n.end, (s + 1) * seg_beats) - max(n.start, s * seg_beats)
            if ov <= 0:
                continue
            prof[s, n.pitch % 12] += ov
            if s not in lowest or n.pitch < lowest[s][0]:
                lowest[s] = (n.pitch, ov)
    bass = -np.ones(n_segments, dtype=int)
    for s, (p, ov) in lowest.items():
        prof[s, p % 12] += bass_weight * ov
        bass[s] = p % 12
    return prof, bass


def harmony(notes: list[Note], key: Key, seg_beats: float, n_segments: int,
            signature: int | None = None) -> list[Segment]:
    prof, bass = segment_profiles(notes, seg_beats, n_segments)
    context = prof.sum(axis=0)
    segs: list[Segment] = []
    for s in range(n_segments):
        ch = match_chord(prof[s], bass=None if bass[s] < 0 else int(bass[s]), context=context)
        label = ch.spelled(signature) if ch else "N"
        roman = ch.roman(key) if ch else "-"
        score = ch.score if ch else 0.0
        pcs = tuple(ch.pcs) if ch else ()
        root, quality = (ch.root, ch.quality) if ch else (None, None)
        if segs and segs[-1].chord == label:
            last = segs[-1]
            segs[-1] = Segment(last.start, (s + 1) * seg_beats, label, roman, max(last.score, score), pcs,
                               root, quality)
        else:
            segs.append(Segment(s * seg_beats, (s + 1) * seg_beats, label, roman, score, pcs, root, quality))
    return segs


# triad contained in each chord template (None: not built in stacked thirds)
_TRIAD = {"": "maj", "7": "maj", "maj7": "maj", "m": "min", "m7": "min",
          "dim": "dim", "m7b5": "dim"}


def chord_cell(pcs, root: int | None, quality: str | None, key: Key) -> int | None:
    """Cell c in Z_7 of a chord on the chord circle of the key's diatonic
    collection (that of the relative major in a minor key), or None when the
    set is not contained in the collection or not built in scale-thirds.

    c = 3 r mod 7, r the root degree in the major collection (see
    ``billboard.diatonic_degree`` and ``progression.cell_of_root``)."""
    if root is None or not pcs or _TRIAD.get(quality) is None:
        return None
    shift = 3 if key.mode == "minor" else 0  # tonic of the relative major
    collection = {(key.tonic + shift + m) % 12 for m in MAJOR}
    if not set(int(p) % 12 for p in pcs) <= collection:
        return None
    d = diatonic_degree((root - key.tonic) % 12, _TRIAD[quality], key.mode)
    return None if d is None else cell_of_root(d)


def recurring_cell_ngrams(cells: list[int | None], romans: list[str], n_min: int = 2, n_max: int = 4,
                          min_count: int = 2) -> list[dict]:
    """Recurring runs of consecutive diatonic cells, with their steps. When a
    run occurs twice back to back it is a loop: ``loop_winding`` is the winding
    number of the closed path (steps plus the step back to the first cell)."""
    out = []
    for n in range(n_max, n_min - 1, -1):
        pos: dict[tuple, list[int]] = defaultdict(list)
        for i in range(len(cells) - n + 1):
            g = cells[i:i + n]
            if None not in g:
                pos[tuple(g)].append(i)
        for g, idx in sorted(pos.items(), key=lambda kv: (-len(kv[1]), kv[1][0])):
            if len(idx) < min_count:
                continue
            st = steps_of(list(g))
            loop = any(b - a == n for a, b in zip(idx, idx[1:]))
            i0 = idx[0]
            loop_steps = st + steps_of([g[-1], g[0]]) if loop else None
            out.append({
                "cells": list(g), "steps": st, "count": len(idx),
                "loop_steps": loop_steps,
                "loop_winding": sum(loop_steps) / 7 if loop else None,
                "roman": " → ".join(romans[i0:i0 + n]),
            })
    return out


def key_timeline(notes: list[Note], beats_per_bar: float, n_bars: int, window_bars: int = 8,
                 hop_bars: int = 4, signature: int | None = None) -> list[dict]:
    """Local key (Krumhansl-Kessler) in sliding windows, merged into runs."""
    runs: list[dict] = []
    for b0 in range(0, max(1, n_bars - window_bars + 1), hop_bars):
        t0, t1 = b0 * beats_per_bar, (b0 + window_bars) * beats_per_bar
        sel = [(n.pitch, min(n.end, t1) - max(n.start, t0)) for n in notes if n.end > t0 and n.start < t1]
        if not sel:
            continue
        prof = pc_profile([p for p, _ in sel], [w for _, w in sel])
        cands = key_candidates(prof)
        if not cands:
            continue
        k = cands[0]
        name = f"{pc_name(k.tonic, signature)} {k.mode}"
        if runs and runs[-1]["key"] == name:
            runs[-1]["to_bar"] = b0 + window_bars
        else:
            runs.append({"from_bar": b0 + 1, "to_bar": b0 + window_bars, "key": name, "score": round(k.score, 2)})
    return runs


def recurring_ngrams(labels: list[str], n_min: int = 2, n_max: int = 4, min_count: int = 2):
    out = []
    for n in range(n_max, n_min - 1, -1):
        c = Counter(tuple(labels[i:i + n]) for i in range(len(labels) - n + 1))
        out += [(" → ".join(g), cnt) for g, cnt in c.most_common() if cnt >= min_count and "-" not in g]
    return out


# ---------------------------------------------------------------------- driver
def analyze(score: Score, steps_per_beat: int | None = None, seg_beats: float | None = None,
            track_beats: bool = True, beat_period: float | None = None) -> dict:
    """Full analysis of a score, returned as a JSON-serialisable dict.

    When the MIDI clock explains the onsets no better than chance (a free
    performance without a tempo map) and ``track_beats`` is set, the beats are
    tracked first (see ``warp``), the notes are re-timed in latent beats, and
    the analysis runs on the de-warped score. ``beat_period`` (seconds) is an
    optional hint for the pulse level.
    """
    grid = infer_grid([n.start for n in score.notes], score.bpm, steps_per_beat=steps_per_beat)
    if grid.rubato and track_beats and steps_per_beat is None and len(score.notes) >= 16:
        w = estimate_warp(score, period=beat_period)
        res = analyze(dewarp(score, w), seg_beats=seg_beats, track_beats=False)
        res["file"] = score.name
        res["warp"] = {**w.summary(), "original_grid": {
            "confidence": round(grid.confidence, 3), "rms_residual_ms": round(grid.rms_ms, 1),
            "midi_bpm": round(score.bpm, 2), "midi_time_signature": list(score.time_signature),
            "midi_bars": score.n_bars}}
        return res
    bpb = score.beats_per_bar
    nb = score.n_bars
    spb = grid.steps_per_beat
    n_steps = round(bpb * spb)

    rhythm = {}
    for name, notes in rhythm_layers(score).items():
        pats = bar_patterns(notes, bpb, spb, nb)
        cat = pattern_catalogue(pats)
        lg = infer_grid([n.start for n in notes], score.bpm, steps_per_beat=spb)
        rhythm[name] = {
            "rms_residual_ms": round(lg.rms_ms, 1),
            "swing_ratio": {k: round(v, 3) for k, v in lg.swing.items()},
            "form": pattern_form(pats, nb),
            "distinct_patterns": len(cat),
            "patterns": [e.describe() for e in cat[:8]],
        }

    pitched = [n for n in score.notes if n.channel != 9]
    result = {
        "file": score.name,
        "ticks_per_beat": score.ticks_per_beat,
        "time_signature": list(score.time_signature),
        "time_signature_changes": len(score.time_signatures) > 1,
        "bpm": round(score.bpm, 2),
        "bars": nb,
        "parts": [{"name": p.name, "channel": p.channel + 1, "notes": len(p.notes),
                   "program": p.program} for p in score.parts()],
        "grid": {
            "steps_per_beat": spb,
            "steps_per_bar": n_steps,
            "rms_residual_beats": round(grid.rms_beats, 4),
            "rms_residual_ms": round(grid.rms_ms, 1),
            "quantized": grid.quantized,
            "confidence": round(grid.confidence, 3),
            "rubato": grid.rubato,
            "microtiming": [{"step": i, "mean_residual_steps": round(m, 3), "onsets": c}
                            for i, m, c in grid.microtiming],
            "swing_ratio": {k: round(v, 3) for k, v in grid.swing.items()},
            "rms_by_resolution": {str(k): round(v, 4) for k, v in grid.table.items()},
        },
        "rhythm": rhythm,
    }
    if not pitched:
        return result

    prof = pc_profile([n.pitch for n in pitched], [n.duration for n in pitched])
    keys = key_candidates(prof)
    key = keys[0]
    centroid, sharps = fifths_centroid(prof), diatonic_collection(prof)
    spell = sharps if sharps else None
    mags = np.abs(np.fft.fft(prof))
    result["pitch"] = {
        "profile": {pc_name(i, spell): round(float(v / prof.sum()), 4) for i, v in enumerate(prof)},
        "key": f"{pc_name(key.tonic, spell)} {key.mode}",
        "key_candidates": [(f"{pc_name(k.tonic, spell)} {k.mode}", round(k.score, 3)) for k in keys[:4]],
        "key_timeline": key_timeline(pitched, bpb, nb, signature=spell),
        "fourier_magnitudes": {f"f{i}": round(float(mags[i] / mags[0]), 3) for i in range(1, 7)},
        "fifths_centroid": round(centroid, 2),
        "key_signature": sharps,
    }
    if seg_beats is None:
        seg_beats = bpb / 2 if bpb >= 4 and bpb % 2 == 0 else bpb
    n_seg = max(1, math.ceil(score.length_beats / seg_beats - 1e-9))
    segs = harmony(pitched, key, seg_beats, n_seg, signature=spell)
    romans = [s.roman for s in segs]
    cells = [chord_cell(s.pcs, s.root, s.quality, key) for s in segs]
    diatonic = [c for c in cells if c is not None]
    path_steps = steps_of(diatonic)
    step_at: list[int | None] = []
    j = 0
    for c in cells:
        if c is None:
            step_at.append(None)
        else:
            step_at.append(path_steps[j - 1] if j > 0 else None)
            j += 1
    vl = [None] + [voice_leading(a.pcs, b.pcs)[0] if a.pcs and b.pcs else None
                   for a, b in zip(segs, segs[1:])]
    vl_valid = [v for v in vl if v is not None]
    tonic = key.tonic
    result["harmony"] = {
        "segment_beats": seg_beats,
        "set_reference": f"pitch classes relative to the tonic of {result['pitch']['key']} "
                         f"(0 = {pc_name(tonic, spell)}); set_absolute: 0 = C",
        "progression": [{"bar": round(s.start / bpb + 1, 2),
                         "set": sorted((p - tonic) % 12 for p in s.pcs),
                         "set_absolute": sorted(int(p) % 12 for p in s.pcs),
                         "cell": c, "step": d,
                         "chord": s.chord, "roman": s.roman,
                         "fit": round(s.score, 2), "voice_leading": v}
                        for s, v, c, d in zip(segs, vl, cells, step_at)],
        "diatonic_path": {
            "cells": diatonic,
            "steps": path_steps,
            "winding": round(sum(path_steps) / 7, 3),
            "steps_sum": sum(path_steps),
            "diatonic_share": round(len(diatonic) / len(segs), 3) if segs else None,
        },
        "recurring_cell_ngrams": recurring_cell_ngrams(cells, romans)[:12],
        "mean_voice_leading": round(float(np.mean(vl_valid)), 2) if vl_valid else None,
        "recurring_roman_ngrams": recurring_ngrams(romans)[:12],
        "chord_counts": Counter(s.chord for s in segs if s.chord != "N").most_common(12),
    }
    return result
