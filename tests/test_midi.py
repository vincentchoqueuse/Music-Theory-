from latentgrid import midi
from latentgrid.analysis import analyze, infer_grid
from latentgrid.demo import demo_notes
from latentgrid.report import to_markdown


def test_demo_roundtrip_and_analysis(tmp_path):
    notes, names, programs = demo_notes(jitter=0.0)
    path = tmp_path / "demo.mid"
    midi.write(path, notes, bpm=100, track_names=names, programs=programs)
    score = midi.load(path)
    assert len(score.notes) == len(notes)
    assert score.bpm == 100
    assert score.n_bars == 8

    a = analyze(score)
    assert a["grid"]["steps_per_bar"] == 16
    kick = a["rhythm"]["drums: kick"]
    assert kick["form"] == "AAAAAAAA"
    assert kick["patterns"][0]["pattern"] == "x..x..x...x..x.."
    assert kick["patterns"][0]["is_euclidean_rotation"]
    assert a["rhythm"]["drums: snare"]["form"] == "AAAAAAAB"
    hat = a["rhythm"]["drums: closed hat"]
    assert 1.3 < hat["swing_ratio"]["8th"] < 1.4  # off-beats delayed by 0.3 sixteenth
    assert a["pitch"]["key"] == "C major"
    chords = [s["chord"] for s in a["harmony"]["progression"]]
    assert chords == ["C", "Am", "F", "G"] * 2
    assert ("I → vi → IV → V", 2) in [tuple(x) for x in a["harmony"]["recurring_roman_ngrams"]]
    assert "# Analysis" in to_markdown(a)


def test_infer_triplets():
    on = [b + i / 3 for b in range(16) for i in range(3)]
    assert infer_grid(on).steps_per_beat == 3
    on = [b + i / 4 for b in range(16) for i in range(4)]
    assert infer_grid(on).steps_per_beat == 4


def test_quantized_and_rubato_grids():
    import numpy as np
    on = [b + i / 8 for b in range(16) for i in (0, 1, 3, 4)]  # 32nds, exact
    g = infer_grid(on)
    assert g.quantized and g.steps_per_beat == 8 and not g.rubato
    rng = np.random.default_rng(0)
    g = infer_grid(np.cumsum(rng.uniform(0.3, 1.7, 300)))  # free timing
    assert g.rubato


def _warp_score(notes, bpm, depth, ramp, jitter, seed=1):
    """Play `notes` (beats) with a smooth tempo drift and timing noise, and
    store them on a meaningless 120 bpm 4/4 MIDI clock, as free performances are."""
    import numpy as np
    from dataclasses import replace
    rng = np.random.default_rng(seed)
    L = max(n.end for n in notes) + 4
    u = np.linspace(0, L, int(L * 1000))
    per = 60 / bpm * (1 + depth * np.sin(2 * np.pi * u / 24) + ramp * u / L)
    t = np.concatenate([[0], np.cumsum(per[1:] * np.diff(u))])
    f = lambda x: np.interp(x, u, t)
    out = [replace(n, start=(f(n.start) + rng.normal(0, jitter)) / 0.5,
                   duration=max(f(n.end) - f(n.start), 0.01) / 0.5) for n in notes]
    return midi.Score("warped", 480, sorted(out, key=lambda n: n.start), [(0, 4, 4)], [(0, 120.0)])


def test_beat_tracking_recovers_waltz():
    from latentgrid.demo import waltz_notes
    for bpm, depth, ramp, seed in [(70, 0.2, 0.0, 0), (60, 0.2, 0.3, 1), (90, 0.25, -0.2, 2)]:
        sc = _warp_score(waltz_notes(seed=seed), bpm, depth, ramp, 0.03, seed=seed)
        a = analyze(sc)
        assert a["warp"]["original_grid"]["confidence"] < 0.3
        assert a["warp"]["beats"] == 72 and a["warp"]["beats_per_bar"] == 3
        assert a["grid"]["confidence"] > 0.8
        chords = [s["chord"] for s in a["harmony"]["progression"] if s["chord"] != "N"]
        assert chords[:4] == ["D", "G", "A", "D"]


def test_groove_midi_dataset_bars():
    import pytest
    from latentgrid.gmd import ROOT, bars_of, metadata
    if not (ROOT / "info.csv").exists():
        pytest.skip("Groove MIDI Dataset not downloaded")
    row = next(r for r in metadata() if r["beat_type"] == "beat" and r["time_signature"] == "4-4")
    bars = bars_of(row)
    assert len(bars) > 4
    kick = sum(b.pattern["kick"][0] for b in bars) / len(bars)
    assert kick > 0.5  # bars start on the downbeat


def test_demo_harmony_cells_and_winding(tmp_path):
    """C Am F G twice: sets relative to C, cells 0 1 2 5, one turn per loop."""
    notes, names, programs = demo_notes(jitter=0.0)
    path = tmp_path / "demo.mid"
    midi.write(path, notes, bpm=100, track_names=names, programs=programs)
    h = analyze(midi.load(path))["harmony"]
    prog = h["progression"]
    assert [s["set"] for s in prog[:4]] == [[0, 4, 7], [0, 4, 9], [0, 5, 9], [2, 7, 11]]
    assert [s["cell"] for s in prog] == [0, 1, 2, 5] * 2
    assert [s["step"] for s in prog] == [None, 1, 1, 3, 2, 1, 1, 3]
    dp = h["diatonic_path"]
    assert dp["steps_sum"] == 12 and dp["diatonic_share"] == 1.0
    loop = h["recurring_cell_ngrams"][0]
    assert loop["cells"] == [0, 1, 2, 5] and loop["count"] == 2
    assert loop["loop_steps"] == [1, 1, 3, 2] and loop["loop_winding"] == 1
    assert loop["roman"] == "I → vi → IV → V"
    md = to_markdown(analyze(midi.load(path)))
    assert "cells 0 1 2 5, steps +1 +1 +3" in md
