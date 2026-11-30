# MIDI drop folder

Put `.mid` / `.midi` files here (sub-folders are fine), then from the project root:

```bash
uv run latentgrid analyze
```

The folders `groove/` and `drums/` are skipped by default (they have their own scripts). Each file `midi/<name>.mid` produces `analysis/<name>.md` (readable report) and
`analysis/<name>.json` (all numbers). Claude can then read these reports, compare
files and look for recurring patterns and progressions.

Only use files you are allowed to use: public domain, Creative Commons, or your
own. Note the source and licence of each file in the table below.

## Good free sources

| source | content | licence |
|---|---|---|
| Groove MIDI Dataset (Magenta) | 13 h of human drumming with micro-timing, ideal for swing and groove | CC BY 4.0 |
| Lakh MIDI Dataset | ~170 000 pop/rock files | CC BY 4.0 (check the original songs' rights before publishing excerpts) |
| Mutopia Project | classical scores typeset in LilyPond, with MIDI | public domain / CC per piece |
| piano-midi.de | classical piano performances | CC BY-SA (Germany), attribution to Bernd Krueger |
| your own sequencer exports | | yours |

## Files and licences

| file | piece | source | licence |
|---|---|---|---|
| `groove/` | Groove MIDI Dataset v1.0.0 (Magenta, Gillick et al. 2019): 1150 files, 10 drummers | storage.googleapis.com/magentadata | CC BY 4.0 |
| `drums/` | the 31 textbook grooves of `latentgrid.corpus` | generated | yours |
| `demo/latentgrid-demo.mid` | synthetic demo (`uv run latentgrid demo`) | generated | yours |
| `debussy-clair-de-lune.mid` | Debussy, *Clair de lune* | ? | to confirm |
| `gymnopedie_1_(c)oguri.mid` | Satie, *Gymnopédie no. 1* (seq. Oguri) | probably piano-midi.de or similar | to confirm |
| `gnossienne_1_(c)oguri.mid` | Satie, *Gnossienne no. 1* (seq. Oguri) | idem | to confirm |
| `gnossienne_4_(c)dery.mid` | Satie, *Gnossienne no. 4* (seq. Déry) | idem | to confirm |
| `fantaisie_valse_(c)dery.mid` | Satie, *Fantaisie-valse* (seq. Déry) | idem | to confirm |
