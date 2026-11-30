"""Chord progressions of the McGill Billboard corpus as trajectories in the latent torus.

Run: uv run python scripts/billboard_study.py
Writes analysis/billboard_study.json (used by the 'Chord progressions' page).

Each chord (root relative to the tonic, triad quality) is placed at the
smallest shift s of the diatonic collection, in fifths (s = -1: one flat more,
the mixolydian side; s = +1: one sharp more, secondary dominants), for which it
is diatonic; then at its position on the latent circle of that collection
(latentgrid.progression). Inner steps are counted between consecutive chords
that are both diatonic in the key's own collection (s = 0).
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from latentgrid.billboard import EXPECTED, MAJOR, load
from latentgrid.progression import ROMAN_MAJOR, cell_of_root, trajectory

OUT = Path("analysis/billboard_study.json")
SITE = Path("docs/.vitepress/theme/data/billboard.json")  # read by the BillboardCharts widget


def place(root: int, q, mode: str):
    """(s, degree) with minimal |s| in -3..3, or None."""
    base = -3 if mode == "minor" else 0  # minor key: degrees counted from the relative major (tonic + 3)
    for s in sorted(range(-3, 4), key=lambda x: (abs(x), x)):
        rel = (root + base - 7 * s) % 12
        if rel in MAJOR:
            d = MAJOR.index(rel)
            if q is None or q == EXPECTED[d]:
                return s, d
    return None


def decade(y):
    return f"{(y // 10) * 10}s"


def main():
    songs = load()
    res = {"songs": len(songs), "modes": dict(Counter(s.mode for s in songs))}
    steps_all, steps_by = Counter(), defaultdict(Counter)
    shift_by = defaultdict(Counter)
    turns = defaultdict(list)
    loops = Counter()
    loop_examples = {}
    n_chords = 0
    for s in songs:
        dec = decade(s.year)
        placed = [place(r, q, s.mode) for r, q in s.chords]
        for p in placed:
            n_chords += 1
            shift_by[dec]["outside" if p is None else p[0]] += 1
        # inner trajectories: maximal runs of s = 0 chords
        run = []
        song_steps = []
        for p in placed + [None]:
            if p is not None and p[0] == 0:
                if not run or run[-1] != p[1]:
                    run.append(p[1])
            else:
                if len(run) >= 2:
                    tr = trajectory(run)
                    song_steps += tr.steps
                    for i in range(len(run) - 3):
                        w = tuple(run[i:i + 4])
                        loops[w] += 1
                        loop_examples.setdefault(w, f"{s.artist} - {s.title}")
                run = []
        steps_all.update(song_steps)
        steps_by[dec].update(song_steps)
        if len(song_steps) >= 8:
            turns[dec].append(sum(song_steps) / 7 / len(song_steps) * 100)  # turns per 100 changes
    res["n_chords"] = n_chords
    res["steps_all"] = {str(k): v for k, v in sorted(steps_all.items())}
    res["steps_by_decade"] = {d: {str(k): v for k, v in sorted(c.items())} for d, c in sorted(steps_by.items())}
    res["shift_by_decade"] = {d: {str(k): v for k, v in c.items()} for d, c in sorted(shift_by.items())}
    res["turns_per_100_changes"] = {d: {"mean": sum(v) / len(v), "n": len(v),
                                        "share_positive": sum(x > 0 for x in v) / len(v)} for d, v in sorted(turns.items())}
    top = []
    for w, c in loops.most_common(25):
        tr = trajectory(list(w))
        top.append({"cells": [cell_of_root(d) for d in w], "steps": tr.steps, "count": c,
                    "winding_if_repeated": trajectory(list(w) + [w[0]]).winding,
                    "roman": " ".join(ROMAN_MAJOR[d] for d in w), "example": loop_examples[w]})
    res["top_4chord_windows"] = top
    OUT.write_text(json.dumps(res, indent=1))
    SITE.write_text(json.dumps(res))
    print(json.dumps({k: res[k] for k in ("songs", "modes", "n_chords", "steps_all", "turns_per_100_changes")}, indent=1))
    for t in top[:15]:
        print(t)
    for d, c in res["shift_by_decade"].items():
        tot = sum(c.values())
        print(d, {k: f"{100 * v / tot:.0f}%" for k, v in sorted(c.items(), key=lambda x: str(x[0]))})
    for d, c in res["steps_by_decade"].items():
        tot = sum(c.values())
        print(d, {k: f"{100 * v / tot:.0f}%" for k, v in c.items()})


if __name__ == "__main__":
    main()
