"""Reading and writing MIDI files as lists of notes measured in beats."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import mido

DRUM_CHANNEL = 9

GM_DRUMS = {
    35: "kick", 36: "kick", 37: "side stick", 38: "snare", 39: "clap", 40: "snare",
    41: "low tom", 42: "closed hat", 43: "low tom", 44: "pedal hat", 45: "mid tom",
    46: "open hat", 47: "mid tom", 48: "high tom", 49: "crash", 50: "high tom",
    51: "ride", 52: "china", 53: "ride bell", 54: "tambourine", 55: "splash",
    56: "cowbell", 57: "crash", 59: "ride", 70: "maracas", 75: "claves", 76: "wood block",
}


@dataclass(frozen=True)
class Note:
    start: float  # beats (quarter notes)
    duration: float  # beats
    pitch: int
    velocity: int
    channel: int
    track: int

    @property
    def end(self) -> float:
        return self.start + self.duration


@dataclass
class Part:
    name: str
    track: int
    channel: int
    program: int | None
    notes: list[Note]

    @property
    def is_drum(self) -> bool:
        return self.channel == DRUM_CHANNEL


@dataclass
class Score:
    name: str
    ticks_per_beat: int
    notes: list[Note]
    time_signatures: list[tuple[float, int, int]] = field(default_factory=list)
    tempos: list[tuple[float, float]] = field(default_factory=list)
    track_names: dict[int, str] = field(default_factory=dict)
    programs: dict[tuple[int, int], int] = field(default_factory=dict)

    @property
    def time_signature(self) -> tuple[int, int]:
        return self.time_signatures[0][1:] if self.time_signatures else (4, 4)

    @property
    def beats_per_bar(self) -> float:
        num, den = self.time_signature
        return num * 4 / den

    @property
    def bpm(self) -> float:
        return self.tempos[0][1] if self.tempos else 120.0

    @property
    def length_beats(self) -> float:
        return max((n.end for n in self.notes), default=0.0)

    @property
    def n_bars(self) -> int:
        import math

        return max(1, math.ceil(self.length_beats / self.beats_per_bar - 1e-9))

    def parts(self) -> list[Part]:
        groups: dict[tuple[int, int], list[Note]] = defaultdict(list)
        for n in self.notes:
            groups[(n.track, n.channel)].append(n)
        out = []
        for (track, ch), notes in sorted(groups.items()):
            name = self.track_names.get(track) or ("drums" if ch == DRUM_CHANNEL else f"track {track}")
            if ch == DRUM_CHANNEL and name.lower() != "drums":
                name = f"{name} (drums)"
            out.append(Part(name, track, ch, self.programs.get((track, ch)), sorted(notes, key=lambda n: n.start)))
        return out


def _fix_text(s: str) -> str:
    """mido decodes meta text as Latin-1. Undo that (possibly twice, for files
    that were re-encoded) to recover UTF-8 or Windows-1251 (Cyrillic) names."""
    for _ in range(2):
        try:
            raw = s.encode("latin-1")
        except UnicodeEncodeError:
            return s
        if raw.isascii():
            return s
        try:
            s = raw.decode("utf-8")
            continue
        except UnicodeDecodeError:
            pass
        t = raw.decode("cp1251", errors="replace")
        cyr = sum("\u0400" <= c <= "\u04ff" for c in t)
        if cyr >= 0.5 * sum(c.isalpha() for c in t):
            s = t
        return s
    return s


def load(path: str | Path) -> Score:
    """Parse a MIDI file. Times are converted from ticks to beats."""
    path = Path(path)
    mid = mido.MidiFile(path)
    tpb = mid.ticks_per_beat
    notes: list[Note] = []
    tsigs, tempos, names, programs = [], [], {}, {}
    for ti, track in enumerate(mid.tracks):
        tick = 0
        active: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
        for msg in track:
            tick += msg.time
            if msg.is_meta:
                if msg.type == "time_signature":
                    tsigs.append((tick / tpb, msg.numerator, msg.denominator))
                elif msg.type == "set_tempo":
                    tempos.append((tick / tpb, mido.tempo2bpm(msg.tempo)))
                elif msg.type == "track_name" and msg.name.strip():
                    names[ti] = _fix_text(msg.name.strip())
                continue
            if msg.type == "program_change":
                programs.setdefault((ti, msg.channel), msg.program)
            elif msg.type == "note_on" and msg.velocity > 0:
                active[(msg.channel, msg.note)].append((tick, msg.velocity))
            elif msg.type in ("note_off", "note_on"):
                stack = active.get((msg.channel, msg.note))
                if stack:
                    t0, vel = stack.pop(0)
                    notes.append(Note(t0 / tpb, (tick - t0) / tpb, msg.note, vel, msg.channel, ti))
        for (ch, pitch), stack in active.items():  # notes never released
            for t0, vel in stack:
                notes.append(Note(t0 / tpb, max(tick - t0, 1) / tpb, pitch, vel, ch, ti))
    notes.sort(key=lambda n: (n.start, n.pitch))
    tsigs.sort()
    tempos.sort()
    return Score(path.stem, tpb, notes, tsigs, tempos, names, programs)


def write(path: str | Path, notes: list[Note], *, ticks_per_beat: int = 480, bpm: float = 120.0,
          time_signature: tuple[int, int] = (4, 4), track_names: dict[int, str] | None = None,
          programs: dict[int, int] | None = None) -> None:
    """Write notes to a type-1 MIDI file, one MIDI track per Note.track value."""
    track_names = track_names or {}
    programs = programs or {}
    mid = mido.MidiFile(type=1, ticks_per_beat=ticks_per_beat)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("time_signature", numerator=time_signature[0],
                                 denominator=time_signature[1], time=0))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    mid.tracks.append(meta)
    by_track: dict[int, list[Note]] = defaultdict(list)
    for n in notes:
        by_track[n.track].append(n)
    for ti in sorted(by_track):
        tr = mido.MidiTrack()
        if ti in track_names:
            tr.append(mido.MetaMessage("track_name", name=track_names[ti], time=0))
        events = []
        chans = {n.channel for n in by_track[ti]}
        for ch in chans:
            if ti in programs and ch != DRUM_CHANNEL:
                events.append((0, 0, mido.Message("program_change", channel=ch, program=programs[ti])))
        for n in by_track[ti]:
            t0 = round(n.start * ticks_per_beat)
            t1 = max(t0 + 1, round(n.end * ticks_per_beat))
            events.append((t0, 2, mido.Message("note_on", channel=n.channel, note=n.pitch, velocity=n.velocity)))
            events.append((t1, 1, mido.Message("note_off", channel=n.channel, note=n.pitch, velocity=0)))
        events.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for t, _, msg in events:
            tr.append(msg.copy(time=t - last))
            last = t
        mid.tracks.append(tr)
    mid.save(Path(path))
