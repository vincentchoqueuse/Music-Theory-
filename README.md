# Latent Grid

*Music as latent structures projected onto discrete grids.*

This folder holds two things that share one idea:

- **`docs/`** — a pedagogical website (VitePress, in English) that describes music
  from a signal-processing and mathematical point of view: pitch and time are
  discretised on cyclic grids (Z₁₂, Z₁₆), simple latent structures (evenly spaced
  points, random processes) are projected onto these grids, and the projection
  leaves residuals that we hear as tension, groove or colour.
- **`src/latentgrid/`** — a Python library implementing the same objects:
  projection, Euclidean / maximally even patterns, Fourier evenness, latent fits,
  syncopation, and a MIDI analyser (time grid, swing, rhythm patterns, key,
  chords, recurring progressions).

## Layout

| path | content |
|---|---|
| `docs/` | VitePress site (chapters in `docs/guide/`, interactive widgets in `docs/.vitepress/theme/components/`) |
| `src/latentgrid/` | Python library |
| `tests/` | pytest suite |
| `midi/` | **drop your free MIDI files here** (see `midi/README.md`) |
| `analysis/` | reports generated from `midi/` (`.md` + `.json`) |

## Quick start

```bash
uv sync                       # Python library + CLI
uv run pytest                 # tests
uv run latentgrid euclid 7 12 # 7 evenly spaced points projected onto 12 semitones
uv run latentgrid analyze     # analyse every file in midi/ -> analysis/
```

```bash
npm install
npm run docs:dev              # local site on http://localhost:5173
npm run docs:build            # static build in site-dist/
```
