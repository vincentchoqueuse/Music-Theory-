"""Command line: ``latentgrid analyze``, ``latentgrid euclid``, ``latentgrid demo``."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import analysis, midi
from .demo import demo_notes
from .grid import bjorklund, even_latent, project
from .pattern import evenness, intervals, rotation_offset, to_string
from .report import to_markdown

ROOT_MIDI = Path("midi")
ROOT_OUT = Path("analysis")
SKIP_DIRS = {"groove", "drums"}  # datasets and generated corpora, analysed by their own scripts


def _analyze_file(path: Path, out: Path, spb: int | None, seg: float | None,
                  track: bool = True, period: float | None = None) -> Path:
    score = midi.load(path)
    res = analysis.analyze(score, steps_per_beat=spb, seg_beats=seg, track_beats=track, beat_period=period)
    out.mkdir(parents=True, exist_ok=True)
    md = out / f"{path.stem}.md"
    md.write_text(to_markdown(res))
    (out / f"{path.stem}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return md


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="latentgrid")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="analyse MIDI files (default: every file in midi/)")
    a.add_argument("files", nargs="*", type=Path)
    a.add_argument("--out", type=Path, default=ROOT_OUT)
    a.add_argument("--steps-per-beat", type=int, default=None, help="force the time grid")
    a.add_argument("--segment", type=float, default=None, help="harmony segment length in beats")
    a.add_argument("--no-beat-tracking", action="store_true", help="never re-time free performances")
    a.add_argument("--beat-period", type=float, default=None, help="pulse hint in seconds for beat tracking")

    e = sub.add_parser("euclid", help="project k evenly spaced points onto Z_n")
    e.add_argument("k", type=int)
    e.add_argument("n", type=int)
    e.add_argument("--phase", type=float, default=0.0)

    d = sub.add_parser("demo", help="write a synthetic demo MIDI file")
    d.add_argument("out", type=Path, nargs="?", default=ROOT_MIDI / "demo" / "latentgrid-demo.mid")

    args = ap.parse_args(argv)
    if args.cmd == "analyze":
        files = args.files or sorted(
            p for p in ROOT_MIDI.rglob("*") if p.suffix.lower() in (".mid", ".midi")
            and not SKIP_DIRS & set(p.relative_to(ROOT_MIDI).parts[:-1]))
        if not files:
            print("no MIDI file found (drop some into midi/)")
        for f in files:
            print(f"{f} -> {_analyze_file(f, args.out, args.steps_per_beat, args.segment, not args.no_beat_tracking, args.beat_period)}")
    elif args.cmd == "euclid":
        pr = project(even_latent(args.k, args.n, args.phase), args.n)
        p = pr.pattern
        print(f"latent    : {[round(x, 3) for x in pr.latent]}")
        print(f"projected : {pr.grid.tolist()}")
        print(f"residual  : {[round(x, 3) for x in pr.residual]} (rms {pr.rms:.3f} step)")
        print(f"pattern   : {to_string(p)}   IOI {'-'.join(map(str, intervals(p)))}")
        print(f"evenness  : {evenness(p):.3f}")
        r = rotation_offset(p, bjorklund(args.k, args.n))
        print(f"Bjorklund : {to_string(bjorklund(args.k, args.n))}   (rotated by {r})")
    elif args.cmd == "demo":
        notes, names, programs = demo_notes()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        midi.write(args.out, notes, bpm=100, track_names=names, programs=programs)
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
