"""McGill Billboard chord annotations (Burgoyne, Wild & Fujinaga, ISMIR 2011; CC0).

890 chart slots (740 distinct songs, US Billboard Hot 100, 1958-1991), each with
an annotated tonic and chords bar by bar ("E:maj", "C#:min", "G#:7", ...).

Each song becomes a sequence of chords relative to its key. The mode is not
annotated: it is inferred from the chords built on the tonic (minor if
minor-quality chords dominate there). Chords are then classified as
diatonic (root on a degree of the key's diatonic collection with the expected
triad quality) or not, and the diatonic ones are placed on the latent circle
of latentgrid.progression.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path("data/chords/billboard")

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
EXPECTED = ["maj", "min", "min", "maj", "maj", "min", "dim"]  # triad quality on each degree of a major key

MINOR_Q = ("min", "minmaj", "min6", "min7", "min9", "min11", "min13")
DIM_Q = ("dim", "hdim")


def pc(name: str) -> int:
    v = NOTE[name[0]]
    for c in name[1:]:
        v += 1 if c == "#" else -1 if c == "b" else 0
    return v % 12


def triad_quality(q: str) -> str | None:
    """Reduce a Harte quality to maj / min / dim / aug, or None (power, sus, single note)."""
    q = q.split("(")[0].split("/")[0]
    if q.startswith(MINOR_Q):
        return "min"
    if q.startswith(DIM_Q):
        return "dim"
    if q.startswith("aug"):
        return "aug"
    if q.startswith(("sus", "1", "5")) or q == "":
        return None
    return "maj"  # maj, 7, maj7, 9, 11, 13, maj6, ...


@dataclass
class Song:
    id: str
    title: str
    artist: str
    year: int | None
    tonic: int
    mode: str  # "major" or "minor"
    chords: list[tuple[int, str | None]] = field(default_factory=list)  # (root pc relative to tonic, quality), repeats merged


CHORD_RE = re.compile(r"^([A-G][#b]*):([^ ]*)$")


def parse(path: Path, year: int | None, sid: str) -> Song | None:
    title = artist = ""
    tonic = None
    chords: list[tuple[int, str | None]] = []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("# title:"):
            title = line.split(":", 1)[1].strip()
        elif line.startswith("# artist:"):
            artist = line.split(":", 1)[1].strip()
        elif line.startswith("# tonic:"):
            t = line.split(":", 1)[1].strip()
            tonic = pc(t) if t and t[0] in NOTE else None
        elif "|" in line:
            for tok in line.split("|")[1:-1]:
                for c in tok.split():
                    m = CHORD_RE.match(c)
                    if not m or tonic is None:
                        continue
                    root = (pc(m.group(1)) - tonic) % 12
                    q = triad_quality(m.group(2))
                    if not chords or chords[-1] != (root, q):
                        chords.append((root, q))
    if tonic is None or len(chords) < 4:
        return None
    on_tonic = [q for r, q in chords if r == 0 and q]
    mode = "minor" if on_tonic and sum(q == "min" for q in on_tonic) > len(on_tonic) / 2 else "major"
    return Song(sid, title, artist, year, tonic, mode, chords)


def load(root: Path = ROOT) -> list[Song]:
    years = {}
    idx = root / "billboard-2.0-index.csv"
    if idx.exists():
        for row in csv.DictReader(open(idx)):
            if row.get("chart_date"):
                years[row["id"].zfill(4)] = int(row["chart_date"][:4])
    songs = []
    for d in sorted((root / "McGill-Billboard").iterdir()):
        f = d / "salami_chords.txt"
        if f.exists():
            s = parse(f, years.get(d.name), d.name)
            if s:
                songs.append(s)
    return songs


def diatonic_degree(root: int, quality: str | None, mode: str) -> int | None:
    """Degree (0 = I of the relative major collection) if the chord is diatonic, else None.
    In a minor key the collection is that of the relative major (i = vi)."""
    rel = (root - 3) % 12 if mode == "minor" else root
    if rel not in MAJOR:
        return None
    d = MAJOR.index(rel)
    if quality is not None and quality != EXPECTED[d]:
        return None
    return d
