# The `latentgrid` library

A small Python library (NumPy + mido) that implements every object of the
guide and analyses MIDI files. Source in `src/latentgrid/`, tests in `tests/`.

```bash
uv sync            # install in a local virtual environment
uv run pytest      # run the tests
```

## Modules

| module | content |
|---|---|
| `grid` | the lattice projection $\arg\min_{z\in\mathbb Z}$: `project`, `even_latent`, `maximally_even`, `bjorklund`, `quantize`, `wrap` |
| `pattern` | subsets of $\mathbb Z_n$: conversions, rotations, reflections, necklaces, `dft`, `evenness`, `fit_even`, `swap_distance`, `nearest_maximally_even`, `metric_weights`, `syncopation` |
| `projectors` | orthogonal projectors and decisions: `projector`, `fourier_basis`, `centre`, `energy_split`, `slice_topk`, `psk_decision`, `harmonic_receiver`, `bank_receiver`, `fit_bank_projector` |
| `spectral` | sparse harmonic codes (top-$k$ of a few harmonics), `warp_code` (Euclidean carrier + phase modulation), `correlation`, `cross_spectrum` |
| `groove` | shared oscillator banks for several voices: `fit_groove`, `Oscillator`, `readout` |
| `progression` | the chord latent: `chord`, `cell`, `cell_centre`, `trajectory_cells`, steps, winding, arcs; dictionary `roman`, `functions` |
| `pitch` | sets in $\mathbb Z_{12}$: `pcset`, `pc_profile`, `fifths_centroid`, `diatonic_collection`, `voice_leading`; traditional labels: `identify_scale`, `key_candidates`, `match_chord`, `roman_numeral` |
| `midi` | `load` (MIDI → `Score` of `Note`s in beats), `write`, General MIDI drum names |
| `warp` | beat tracking for free performances: `estimate_warp`, `dewarp`, `tempo_curve`, `track_beats`, `estimate_meter` |
| `analysis` | `infer_grid`, `bar_patterns`, `pattern_catalogue`, `harmony`, `key_timeline`, `analyze` |
| `report` | `to_markdown` |
| `corpus`, `gmd`, `billboard` | the 31 textbook grooves; Groove MIDI Dataset bars; McGill Billboard chord sequences |
| `cli` | `latentgrid analyze`, `latentgrid euclid`, `latentgrid demo` |

## Projection

```python
from latentgrid import project, even_latent

p = project(even_latent(k=7, n=12, phase=0.22), n=12)
p.pattern      # array([1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1])
p.grid         # projected position of each latent point
p.residual     # latent - grid, in [-1/2, 1/2)
p.rms          # RMS residual in steps
p.collisions   # latent points lost to shared cells
```

`project` accepts any latent positions, not only even ones; `rule` can be
`"round"` (default), `"floor"` or `"ceil"`.

## Patterns

```python
from latentgrid import as_pattern, to_string, intervals, evenness, fit_even, syncopation

p = as_pattern("x..x..x...x.x...")   # also: as_pattern([0, 3, 6, 10, 12], n=16)
intervals(p)                          # [3, 3, 4, 2, 4]
evenness(p)                           # 0.848  (|F(k)| / maximum)
fit = fit_even(p)                     # least-squares even latent
fit.phase, fit.rms, to_string(fit.nearest)
syncopation(p)                        # Longuet-Higgins & Lee, 16-step metre
```

## MIDI

```python
from latentgrid import midi
from latentgrid.analysis import analyze
from latentgrid.report import to_markdown

score = midi.load("midi/song.mid")
score.time_signature, score.bpm, score.n_bars
for part in score.parts():
    print(part.name, part.is_drum, len(part.notes))

result = analyze(score)               # JSON-serialisable dict
print(to_markdown(result))
```

## Command line

| command | effect |
|---|---|
| `latentgrid analyze [files...]` | analyse the files (default: everything in `midi/`), write `analysis/<name>.md` and `.json` |
| `latentgrid analyze --steps-per-beat 3` | force the time grid |
| `latentgrid analyze --segment 4` | one chord per 4 beats |
| `latentgrid analyze --no-beat-tracking` | keep the MIDI clock even for free performances |
| `latentgrid analyze --beat-period 0.9` | pulse hint (seconds) for beat tracking |
| `latentgrid euclid K N [--phase φ]` | print the projection of K even points on Z_N |
| `latentgrid demo [out.mid]` | write the synthetic demo piece |

## Web widgets

The interactive figures of this site use a TypeScript port of `grid` and
`pattern` (`docs/.vitepress/theme/lib/grid.ts`), so the browser and the Python
library compute the same patterns.
