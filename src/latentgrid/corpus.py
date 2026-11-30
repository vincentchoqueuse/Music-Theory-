"""A corpus of classic drum and percussion patterns, one bar each.

Textbook versions written from common practice, not transcriptions of
recordings. They are simplified (no ghost notes or dynamics, no fills) and some
are one of several accepted variants: corrections are welcome. Grids are 16
steps (sixteenth notes in 4/4) or 12 steps (triplet eighths in 4/4, i.e. a
12/8 feel; sixteenths in 3/4 for the waltz).

Each entry: name, family, grid n, typical tempo, voices {voice: pattern}.
"""

from __future__ import annotations

from .pattern import as_pattern

PATTERNS: list[dict] = [
    # ------------------------------------------------------------- rock / pop
    {"name": "rock beat", "family": "rock/pop", "n": 16, "bpm": 110, "voices": {
        "kick": "x.......x.......", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "rock beat, kick on 3-and", "family": "rock/pop", "n": 16, "bpm": 110, "voices": {
        "kick": "x.......x.x.....", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "pop 16ths", "family": "rock/pop", "n": 16, "bpm": 100, "voices": {
        "kick": "x......x..x.....", "snare": "....x.......x...", "hat": "xxxxxxxxxxxxxxxx"}},
    {"name": "half-time", "family": "rock/pop", "n": 16, "bpm": 140, "voices": {
        "kick": "x.....x...x.....", "snare": "........x.......", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "Motown backbeat", "family": "rock/pop", "n": 16, "bpm": 120, "voices": {
        "kick": "x.......x.x.....", "snare": "x...x...x...x...", "tambourine": "....x.......x..."}},
    # -------------------------------------------------------------- dance
    {"name": "four on the floor (house)", "family": "dance", "n": 16, "bpm": 124, "voices": {
        "kick": "x...x...x...x...", "clap": "....x.......x...", "open hat": "..x...x...x...x.",
        "closed hat": "xxxxxxxxxxxxxxxx"}},
    {"name": "disco", "family": "dance", "n": 16, "bpm": 118, "voices": {
        "kick": "x...x...x...x...", "snare": "....x.......x...", "open hat": "..x...x...x...x.",
        "closed hat": "x.x.x.x.x.x.x.x."}},
    {"name": "techno", "family": "dance", "n": 16, "bpm": 130, "voices": {
        "kick": "x...x...x...x...", "open hat": "..x...x...x...x.", "clap": "....x.......x..."}},
    {"name": "UK garage 2-step", "family": "dance", "n": 16, "bpm": 132, "voices": {
        "kick": "x.........x..x..", "snare": "....x.......x...", "hat": "..x...x...x...x."}},
    {"name": "drum and bass 2-step", "family": "dance", "n": 16, "bpm": 172, "voices": {
        "kick": "x.........x.....", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "breakbeat", "family": "dance", "n": 16, "bpm": 136, "voices": {
        "kick": "x.x.......xx....", "snare": "....x..x.x..x..x", "hat": "x.x.x.x.x.x.x.x."}},
    # ------------------------------------------------------- funk / hip-hop
    {"name": "funk 16ths", "family": "funk/hip-hop", "n": 16, "bpm": 100, "voices": {
        "kick": "x.....x...x..x..", "snare": "....x.......x...", "hat": "xxxxxxxxxxxxxxxx"}},
    {"name": "linear funk", "family": "funk/hip-hop", "n": 16, "bpm": 100, "voices": {
        "kick": "x.....x...x.....", "snare": "....x..x....x..x", "hat": ".xx.....x.....x."}},
    {"name": "boom bap", "family": "funk/hip-hop", "n": 16, "bpm": 90, "voices": {
        "kick": "x......x..x.....", "snare": "....x.......x...", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "trap", "family": "funk/hip-hop", "n": 16, "bpm": 140, "voices": {
        "kick": "x......x..x.....", "snare": "........x.......", "hat": "xxxxxxxxxxxxxxxx"}},
    # ------------------------------------------------------------- reggae
    {"name": "one drop", "family": "reggae", "n": 16, "bpm": 75, "voices": {
        "kick": "........x.......", "rim": "........x.......", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "steppers", "family": "reggae", "n": 16, "bpm": 75, "voices": {
        "kick": "x...x...x...x...", "rim": "........x.......", "hat": "..x...x...x...x."}},
    {"name": "dembow", "family": "reggae", "n": 16, "bpm": 95, "voices": {
        "kick": "x...x...x...x...", "snare": "...x..x....x..x."}},
    # -------------------------------------------------------- Latin / Brazil
    {"name": "bossa nova", "family": "Latin/Brazil", "n": 16, "bpm": 130, "voices": {
        "kick": "x..xx..xx..xx..x", "rim": "x..x..x...x..x..", "hat": "x.x.x.x.x.x.x.x."}},
    {"name": "son montuno", "family": "Latin/Brazil", "n": 16, "bpm": 100, "voices": {
        "clave": "x..x..x...x.x...", "bell": "x...x...x...x...", "bass": "......x.....x..."}},
    {"name": "rumba clave", "family": "Latin/Brazil", "n": 16, "bpm": 110, "voices": {
        "clave": "x..x...x..x.x..."}},
    {"name": "habanera", "family": "Latin/Brazil", "n": 16, "bpm": 90, "voices": {
        "bass": "x..xx.x.x..xx.x."}},
    {"name": "tresillo", "family": "Latin/Brazil", "n": 16, "bpm": 100, "voices": {
        "bass": "x..x..x.x..x..x."}},
    # ---------------------------------------------- African timelines (16)
    {"name": "gahu bell", "family": "African", "n": 16, "bpm": 120, "voices": {
        "bell": "x..x..x...x...x."}},
    {"name": "shiko", "family": "African", "n": 16, "bpm": 120, "voices": {
        "bell": "x...x.x...x.x..."}},
    {"name": "soukous", "family": "African", "n": 16, "bpm": 120, "voices": {
        "bell": "x..x..x...xx...."}},
    # ------------------------------------------------------------- ternary
    {"name": "bembé (12/8 bell)", "family": "ternary", "n": 12, "bpm": 110, "voices": {
        "bell": "x.x.xx.x.x.x", "kick": "x..x..x..x.."}},
    {"name": "shuffle", "family": "ternary", "n": 12, "bpm": 100, "voices": {
        "kick": "x.....x.....", "snare": "...x.....x..", "hat": "x.xx.xx.xx.x"}},
    {"name": "jazz swing", "family": "ternary", "n": 12, "bpm": 160, "voices": {
        "ride": "x..x.xx..x.x", "hat": "...x.....x..", "kick": "x..x..x..x.."}},
    {"name": "12/8 blues", "family": "ternary", "n": 12, "bpm": 70, "voices": {
        "kick": "x.....x.....", "snare": "...x.....x..", "hat": "xxxxxxxxxxxx"}},
    {"name": "waltz", "family": "ternary", "n": 12, "bpm": 160, "voices": {
        "kick": "x...........", "snare": "....x...x..."}},
]


def voices(entry: dict) -> dict:
    """Voice name -> 0/1 numpy pattern."""
    out = {}
    for v, s in entry["voices"].items():
        p = as_pattern(s)
        if len(p) != entry["n"]:
            raise ValueError(f"{entry['name']} / {v}: length {len(p)} != {entry['n']}")
        out[v] = p
    return out


GM_PITCH = {"kick": 36, "snare": 38, "rim": 37, "clap": 39, "hat": 42, "closed hat": 42,
            "open hat": 46, "ride": 51, "tambourine": 54, "bell": 56, "clave": 75, "bass": 35}


def to_midi(path, entry: dict, bars: int = 4) -> None:
    """Write a pattern as a General MIDI drum file (channel 10)."""
    from .midi import Note, write

    n = entry["n"]
    waltz = entry["name"] == "waltz"
    step = 0.25 if n == 16 or waltz else 1 / 3  # 12 steps = 4/4 in triplet eighths
    notes = []
    for v, p in voices(entry).items():
        for b in range(bars):
            for t, on in enumerate(p):
                if on:
                    notes.append(Note(b * n * step + t * step, step * 0.9, GM_PITCH.get(v, 76), 100, 9, 1))
    ts = (3, 4) if waltz else (4, 4)
    write(path, notes, bpm=entry["bpm"], time_signature=ts, track_names={1: entry["name"]})
