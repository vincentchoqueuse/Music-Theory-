"""Markdown rendering of an analysis dict."""

from __future__ import annotations


def _bar(v: float, width: int = 30) -> str:
    return "█" * round(v * width)


def to_markdown(a: dict) -> str:
    L: list[str] = []
    w = L.append
    w(f"# Analysis of `{a['file']}`\n")
    ts = "/".join(map(str, a["time_signature"]))
    w(f"- Time signature {ts}" + (" (changes later: only the first is used)" if a["time_signature_changes"] else ""))
    w(f"- Tempo {a['bpm']} bpm, {a['bars']} bars, {a['ticks_per_beat']} ticks per beat")
    w("- Parts: " + ", ".join(f"{p['name']} (ch {p['channel']}, {p['notes']} notes)" for p in a["parts"]))

    if a.get("warp"):
        wp, og = a["warp"], a["warp"]["original_grid"]
        w("\n## Beat tracking\n")
        w(f"The MIDI clock ({og['midi_bpm']} bpm, {'/'.join(map(str, og['midi_time_signature']))}, "
          f"{og['midi_bars']} bars) does not explain the onsets: grid confidence {og['confidence']}. "
          "The file is a free performance, so the latent pulse was tracked (onset envelope, "
          "Viterbi tempo curve, dynamic-programming beats) and every note re-timed in latent beats.\n")
        w(f"- {wp['beats']} beats, median tempo {wp['median_bpm']} bpm "
          f"(10–90 % range {wp['bpm_range'][0]}–{wp['bpm_range'][1]} bpm), beat-to-beat CV {wp['beat_cv']}")
        w(f"- tempo at the end / tempo at the start: {wp['tempo_last_over_first']}")
        w(f"- metre: {wp['beats_per_bar']} beats per bar (bass-accent contrast "
          + ", ".join(f"{k}: {v}" for k, v in wp["meter_contrast"].items()) + ")")
        w("\nEverything below refers to the de-warped score.")

    g = a["grid"]
    w("\n## Time grid\n")
    w(f"Onsets are projected onto **{g['steps_per_beat']} steps per beat**, "
      f"i.e. Z_{g['steps_per_bar']} per bar. RMS residual: {g['rms_residual_beats']} beat "
      f"({g['rms_residual_ms']} ms); grid confidence {g['confidence']} "
      "(1 = exact, 0 = no better than uniform noise)."
      + (" The file is quantised." if g["quantized"] else ""))
    if g["rubato"]:
        w("\n> **No stable grid.** The onsets are not better explained by this grid than by "
          "chance: the file is most likely a free performance recorded without a tempo map. "
          "Bar numbers, bar patterns and the swing estimate below are not meaningful; "
          "pitch and chord results remain usable.")
    if g["microtiming"]:
        w("\nMicro-timing profile (mean residual per step of the beat, in steps; "
          "positive means late):\n")
        w("| step in beat | " + " | ".join(str(m["step"]) for m in g["microtiming"]) + " |")
        w("|---|" + "---|" * len(g["microtiming"]))
        w("| mean residual | " + " | ".join(f"{m['mean_residual_steps']:+.3f}" for m in g["microtiming"]) + " |")
        w("| onsets | " + " | ".join(str(m["onsets"]) for m in g["microtiming"]) + " |")
    for level, ratio in g["swing_ratio"].items():
        w(f"\nSwing at the {level}-note level: long/short ratio ≈ {ratio}:1 "
          "(1.0 straight, 1.5 is 60/40, 2.0 triplet swing).")
    w("\n| steps per beat | " + " | ".join(g["rms_by_resolution"]) + " |")
    w("|---|" + "---|" * len(g["rms_by_resolution"]))
    w("| RMS residual (beat) | " + " | ".join(str(v) for v in g["rms_by_resolution"].values()) + " |")

    w("\n## Rhythm layers\n")
    w("Each bar of each layer is a binary pattern on the grid. `form` gives one letter per bar "
      "(same letter, same pattern). For each pattern: number of onsets k, evenness |F(k)|/|F_ME(k)|, "
      "the closest rotation of the maximally even pattern and the number of single-step "
      "moves (swap distance) separating the two.\n")
    for name, r in a["rhythm"].items():
        w(f"### {name}\n")
        sw = ", ".join(f"{k} swing {v}:1" for k, v in r["swing_ratio"].items())
        w(f"Form: `{r['form']}` ({r['distinct_patterns']} distinct patterns). "
          f"Timing residual {r['rms_residual_ms']} ms RMS" + (f"; {sw}" if sw else "") + ".\n")
        w("| pattern | bars | k | IOI | evenness | Euclidean? | nearest even | moves | syncop. |")
        w("|---|---|---|---|---|---|---|---|---|")
        for p in r["patterns"]:
            eu = f"{p['euclidean']} ✓" if p["is_euclidean_rotation"] else p["euclidean"] + " ✗"
            sy = "" if p["syncopation"] is None else p["syncopation"]
            w(f"| `{p['pattern']}` | {p['count']} | {p['onsets']} | {'-'.join(map(str, p['intervals']))} "
              f"| {p['evenness']} | {eu} | `{p['nearest_even']}` | {p['swaps_to_even']} | {sy} |")
        w("")

    if "pitch" in a:
        pi = a["pitch"]
        w("## Pitch\n")
        sh = pi["key_signature"]
        sig = f"{sh} sharp(s)" if sh > 0 else (f"{-sh} flat(s)" if sh < 0 else "no sharps or flats")
        w(f"Phase of the DFT coefficient X[5] of the profile: centre of mass at "
          f"{pi['fifths_centroid']} fifths from C. Dominant diatonic collection (the 7-element "
          f"maximally even subset of Z12 holding the largest share of the profile): {sig}; its "
          f"centre would sit at {sh + 2}.\n")
        w(f"Tonic and mode, by correlation with the Krumhansl–Kessler profiles (the traditional "
          f"label): **{pi['key']}**. Other candidates: "
          + ", ".join(f"{k} ({s})" for k, s in pi["key_candidates"][1:]) + ".\n")
        tl = pi.get("key_timeline") or []
        if len(tl) > 1:
            w("Local keys (8-bar windows): " + " → ".join(
                f"{r['key']} (bars {r['from_bar']}–{r['to_bar']})" for r in tl) + ".\n")
        w("```")
        mx = max(pi["profile"].values()) or 1
        for name, v in pi["profile"].items():
            w(f"{name:>3} {_bar(v / mx)} {v:.3f}")
        w("```\n")
        w("Normalised DFT magnitudes |X[k]|/X[0] of the profile, k = 1..6 "
          "(known as: k=1 chromatic cluster, 2 quartal, 3 augmented, 4 octatonic/diminished, "
          "5 diatonicity, 6 whole-tone):\n")
        w("| " + " | ".join(f"k = {key[1:]}" for key in pi["fourier_magnitudes"]) + " |")
        w("|" + "---|" * len(pi["fourier_magnitudes"]))
        w("| " + " | ".join(str(v) for v in pi["fourier_magnitudes"].values()) + " |\n")

    if "harmony" in a:
        h = a["harmony"]
        w("## Harmony\n")
        if "progression" in h and h["progression"] and "set" in h["progression"][0]:
            w(f"One pitch-class set per {h['segment_beats']} beats, consecutive repeats merged. "
              f"`set ⊂ Z12`: {h['set_reference']}. When the set lies in the diatonic collection "
              "of the key (that of the relative major in a minor key), `c` is its cell on the "
              "chord circle (c = 3r mod 7, r the root degree in the major collection) and `Δc` "
              "the step in {−3, …, 3} from the previous diatonic set (see the chapter on "
              "progressions). `VL` is the voice-leading cost from the previous set (semitones "
              "moved when each element goes to its nearest element of the next set); "
              f"mean {h['mean_voice_leading']}. Chord name and Roman numeral come last, as the "
              "traditional translation.\n")
            w("| bar | set ⊂ Z12 | c | Δc | fit | VL | known as | Roman |")
            w("|---|---|---|---|---|---|---|---|")
            for s in h["progression"][:200]:
                vl = "" if s["voice_leading"] is None else s["voice_leading"]
                st = "{" + ",".join(map(str, s["set"])) + "}" if s["set"] else "∅"
                c = "–" if s["cell"] is None else s["cell"]
                d = "" if s["step"] is None else f"{s['step']:+d}"
                w(f"| {s['bar']} | {st} | {c} | {d} | {s['fit']} | {vl} | {s['chord']} | {s['roman']} |")
            dp = h["diatonic_path"]
            if dp["cells"]:
                w(f"\nDiatonic path ({round(100 * dp['diatonic_share'])} % of the sets): "
                  f"{len(dp['cells'])} cells, Σ Δc = {dp['steps_sum']}, winding number "
                  f"w = {dp['steps_sum']}/7 ≈ {dp['winding']} (open path: w is an integer only "
                  "when the path closes).")
            if h.get("recurring_cell_ngrams"):
                w("\nRecurring progressions (cells, steps; a loop is a run repeated back to back, "
                  "closed by the step back to its first cell):\n")
                for g_ in h["recurring_cell_ngrams"]:
                    cs = " ".join(map(str, g_["cells"]))
                    st = " ".join(f"{x:+d}" for x in g_["steps"])
                    lp = ""
                    if g_["loop_winding"] is not None:
                        ls = " ".join(f"{x:+d}" for x in g_["loop_steps"])
                        lp = f"; loop {cs} {g_['cells'][0]}, steps {ls}, w = {g_['loop_winding']:g}"
                    w(f"- cells {cs}, steps {st} (×{g_['count']}){lp} [{g_['roman']}]")
        else:  # analyses written before the set/cell description
            w(f"One chord per {h['segment_beats']} beats, consecutive repeats merged.\n")
            w("| bar | chord | roman | fit | VL |")
            w("|---|---|---|---|---|")
            for s in h["progression"][:200]:
                vl = "" if s["voice_leading"] is None else s["voice_leading"]
                w(f"| {s['bar']} | {s['chord']} | {s['roman']} | {s['fit']} | {vl} |")
        w("")
    return "\n".join(L) + "\n"
