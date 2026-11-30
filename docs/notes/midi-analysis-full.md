# Reading MIDI files — detailed notes

Analysis is the inverse of the model of chapter 1: from the projected events,
estimate the grid, the latent structures and the residuals. This chapter
states the estimators, runs them on a synthetic piece and on real files,
lists the algorithms that compute them, and ends with the musical names of
what they return. The `latentgrid` library does this for any MIDI file.

```bash
# drop .mid files into midi/, then
uv run latentgrid analyze                 # every file in midi/ -> analysis/<name>.md and .json
uv run latentgrid analyze path/to/song.mid --steps-per-beat 4 --segment 2
```

## 1. Model

A MIDI file stores time in *ticks*, with a fixed number of ticks per beat.
Dividing by it gives the onset times $t_i$ in beats, $i = 0, \ldots, K - 1$,
independently of tempo changes. Each note keeps its pitch, duration, velocity,
channel and track; on the percussion channel (channel 10) the notes are split
by sound, one voice per sound.

The data are the onset times and pitches; the latent is everything the
previous chapters put before the projection: a grid, patterns on it,
pitch-class sets, a path of chords, and a warp of time.

### 1.1 The time grid

For a resolution of $R$ steps per beat, the onsets are projected onto the
lattice $\tfrac1R\mathbb Z$, i.e. $R\,t_i$ onto $\mathbb Z$ (chapter 2), with
residual in steps

$$
\varepsilon_i(R) = R\,t_i - P_{\mathbb Z}(R\,t_i) \in \big[-\tfrac12, \tfrac12\big),
\qquad
\rho(R) \triangleq \Big(\frac1K \sum_{i=0}^{K-1} \varepsilon_i^2(R)\Big)^{1/2} .
$$

The residual expressed in beats is $\rho(R)/R$. The estimated resolution is
the **coarsest** candidate $R$ for which the projection is exact, or otherwise
for which $\rho(R)/R < 0.08$ beat:

$$
\hat R = \min \big\{ R \in \{1, 2, 3, 4, 6, 8, 12, 16, 24\} : \rho(R)/R < 0.08 \big\} .
$$

The full table $\rho(R)/R$ is in the report, so the choice can be checked or
forced with `--steps-per-beat`.

**Grid confidence.** A residual uniformly distributed over a Voronoi cell has
RMS $1/\sqrt{12}$ (chapter 2). The confidence of the grid is

$$
\gamma \triangleq \max\big(0,\ 1 - \sqrt{12}\,\rho(\hat R)\big),
$$

so that $\gamma = 1$ for an exact projection and $\gamma = 0$ for a residual
no better than chance.

### 1.2 Micro-timing: the mean residual per position

On the chosen grid, each onset has a position $p_i = P_{\mathbb Z}(\hat R\,t_i) \bmod \hat R$
inside the beat. The **micro-timing profile** is the mean residual per
position,

$$
\bar\varepsilon[p] \triangleq \frac{1}{\lvert \mathcal I_p \rvert} \sum_{i \in \mathcal I_p} \varepsilon_i(\hat R),
\qquad \mathcal I_p = \{ i : p_i = p \}, \qquad p = 0, \ldots, \hat R - 1 .
$$

A systematic, non-zero $\bar\varepsilon[p]$ is a displacement of the latent, not noise.
At the middle position $p = \hat R/2$, let $d = \bar\varepsilon[\hat R/2] / (\hat R/2)$
be the mean delay in units of the half beat. Two equal cells whose second
onset is delayed by $d$ have durations in the ratio

$$
\frac{1 + d}{1 - d},
$$

equal to 1 for $d = 0$, 1.5 for $d = 0.2$ and 2 for $d = 1/3$. The same ratio
is computed at the quarter beat, for the whole piece and for each voice.

### 1.3 Patterns per bar

Each bar of each voice becomes a binary vector $\mathbf x$ on $\mathbb Z_N$,
$N = \hat R$ times the number of beats per bar. The report lists:

- the **form**: one letter per bar, the same letter for the same $\mathbf x$
  (`AAAAAAAB` is a repeated pattern with a different last bar);
- for each distinct $\mathbf x$: its ones, gaps, evenness (chapter 7),
  whether it is a rotation of $E(K,N)$, the nearest maximally even set and
  the number of moves to reach it, and its distance to the strong steps
  (chapter 8).

### 1.4 Pitch: profile, Fourier, collection, origin

The **pitch-class profile** $x[n]$, $n \in \mathbb Z_{12}$, weights each pitch
class by its total duration. Its DFT $X[k]$ is reported by the normalised
magnitudes $\lvert X[1] \rvert, \ldots, \lvert X[6] \rvert$ and by the phase
of $X[5]$: since pitch class $n = 7m \bmod 12$ has angle $2\pi m/12$ at
$k = 5$, $\angle X[5]$ is the **centre of mass of the profile on the circle**
$n \mapsto 7n$, expressed in steps of that circle.

The **dominant collection** is the translate of $E(7,12)$ that holds the
largest share of the profile,

$$
\hat{\mathbf c} = \arg\max_{\mathbf c \,\in\, \{\text{translates of } E(7,12)\}} \mathbf c^{T}\mathbf x ,
$$

a projection onto $\mathcal B_{12,7}$ restricted to the maximally even sets
(ties broken by the distance to the centre of mass of $X[5]$). An **origin**
$n_0 \in \mathbb Z_{12}$ (and one of two templates) is then chosen inside it
by correlation with 24 reference profiles (section 3); it fixes the $0$ of the
sets below.

### 1.5 Pitch-class sets per segment, cells and paths

The piece is cut into segments (half a bar by default). Segment $q$ gets a
duration-weighted profile $\mathbf x_q$, with extra weight on the lowest note,
and is projected onto the nearest **template set** (3 or 4 elements of
$\mathbb Z_{12}$, in all 12 translations $\mathbf t$) in the sense of the
cosine,

$$
\hat{\mathbf t}_q = \arg\max_{\mathbf t} \frac{\mathbf t^{T}\mathbf x_q}{\lVert \mathbf t \rVert\, \lVert \mathbf x_q \rVert},
$$

equal consecutive sets being merged. For each segment the report gives, in
this order:

- the **set** $\mathcal X \subset \mathbb{Z}_{12}$, as integers relative to
  the origin $n_0$ (the JSON also stores it with $0$ = C);
- when $\mathcal X$ lies in the dominant collection and is built of every
  other element of it, its **cell** $c = 3r \bmod 7$ on the chord circle ($r$
  the index, in the collection, of the element it is generated from, counted
  from the first element of the translate of $E(7,12)$), and the
  **step** $\Delta c \in \{-3, \ldots, 3\}$ from the previous such set
  (chapter 12);
- the voice-leading cost from the previous set;
- last, as a translation, the names of section 4.

The sets inside the collection form a path on the circle; the report gives
its share of the segments, $\sum \Delta c$ and the winding number
$w = \frac17 \sum \Delta c$ (an integer only when the path closes). Recurring
runs of 2 to 4 cells are listed with their steps; a run repeated back to back
is a loop, closed by the step back to its first cell, and gets its own
(integer) $w$. Names come in brackets.

### 1.6 A warp of time

When $\gamma$ is small, the onsets are not the projection of a grid in MIDI
time. The model has then two layers: the onsets are the projection of a grid
in a **latent time** $u$ (in beats), observed through an unknown smooth,
increasing warp $u \mapsto t(u)$ (real time $t$ in seconds),

$$
t_i = t(u_i), \qquad u_i \in \tfrac1R \mathbb Z \text{ (up to a residual)} .
$$

The analyser first estimates the warp, i.e. the latent beat times
$b_m = t(m)$, $m = 0, 1, \ldots$, and the bar length $M \in \{2, 3, 4\}$ in
beats with its first beat; then it maps every onset back with $\hat u(t)$,
the linear interpolation between $\hat u(b_m) = m$, and projects as in
section 1.1. The analyser switches to this model when $\gamma < 0.3$.

## 2. Examples

### 2.1 A synthetic piece

`uv run latentgrid demo` writes `midi/demo/latentgrid-demo.mid`: eight bars
built from projections, on $\mathbb Z_{16}$ per bar:

- percussion voice 1: $E(5,16) = \{0, 3, 6, 10, 13\}$;
- percussion voice 2: $\{4, 12\}$, with $\{4, 7, 12, 15\}$ (quieter added
  ones) in the last bar;
- percussion voice 3: the even steps, with the onsets at positions 2 mod 4
  delayed by 0.3 step, plus a small Gaussian jitter;
- a pitch voice playing the sets of cells 0 1 2 5, one per bar;
- a low pitch voice on $E(3,8)$ (steps 0, 6, 12).

The analysis recovers all of it (the names in the output are those of
section 4):

```
Onsets are projected onto 4 steps per beat, i.e. Z_16 per bar.

drums: kick    Form: AAAAAAAA   x..x..x...x..x..   evenness 1.0   E(5,16) ✓
drums: snare   Form: AAAAAAAB   ....x.......x...   (bar 8: ....x..x....x..x)
closed hat     8th swing ≈ 1.38:1
collection     no sharps or flats, X[5] centre at 1.51 fifths from C (key: C major)
sets ⊂ Z12     {0,4,7} {0,4,9} {0,5,9} {2,7,11}  (×2, relative to C)
cells          0 1 2 5 0 1 2 5    steps +1 +1 +3 +2 +1 +1 +3
loop           0 1 2 5 0, steps +1 +1 +3 +2, w = 1 (×2)   [C Am F G, I → vi → IV → V]
```

The delay of 0.3 step at the middle of the beat (2 steps of $\hat R = 4$) is
$d = 0.15$, hence a designed ratio $1.15/0.85 \approx 1.35$; with the
jitter, the estimate on the file is 1.376.

### 2.2 A free performance

A pianist recording without a metronome produces a file whose MIDI clock
(often 120 bpm, 4 beats per bar by default) has nothing to do with the music.
On Satie's *Gymnopédie no. 1* (a free performance), estimating the warp of
section 1.6 raises the confidence from $\gamma = 0.00$ to $\gamma = 0.94$. The
analyser finds $M = 3$ beats per bar, 80 bars, a tempo of 64 beats per
minute, and an oscillation between cells 2 and 0 ($\Delta c = \mp 2$,
$w = 0$; the sets $\{0,4,5,9\}$ and $\{0,4,7,11\}$ relative to $n_0$ = D),
where the MIDI clock gave 155 meaningless bars.

### 2.3 Limits

The analyser is meant to be read, not trusted blindly.

- Only the first time signature of the file is used; files with several get a
  warning in the report.
- The templates of section 1.5 are sets of 3 or 4 elements: elements of a
  segment outside the template, or sets of more elements, are not modelled,
  and a half-bar segment can merge two sets or split one.
- The origin $n_0$ is chosen by correlation and is fragile when the evidence
  is thin; the dominant collection and the cells do not depend on it, only
  the integers of the sets do (section 4).

These limits are also research questions: what is the right latent for a
warp that changes within a bar? For a pitch voice over a set?

### 2.4 Your files

Drop free MIDI files (public domain, Creative Commons) into the `midi/` folder
at the root of the project and run `uv run latentgrid analyze`. Good sources
are listed in `midi/README.md`.

## 3. Algorithms

- **Grid: exhaustive search.** Compute $\rho(R)$ for every candidate $R$ and
  take the coarsest that passes (section 1.1); one rounding per onset and per
  candidate.
- **Micro-timing.** A grouped mean of the residuals by position.
- **Origin: template correlation.** Correlate the profile with the 12
  translations of two reference profiles (24 candidates) and keep the
  largest correlation coefficient.
- **Collection and sets: projection by inner product.** Exhaustive over the
  12 translates of $E(7,12)$, and over the templates and their 12
  translations for each segment (cosine), with small bonuses for the template
  whose first element is the lowest note and for templates whose elements
  occur in the whole piece; remaining ties go to the template with fewer
  elements.
- **Warp: beat tracking**, in five steps.
  1. **Onset envelope** $o(t)$: an impulse train of the onsets, weighted by
     velocity, with the lowest quarter of the pitches counted double, smoothed
     by a Gaussian.
  2. **Tempo curve** $\tau(t)$: in each 4-second window, every candidate
     period is scored by the autocorrelation of $o$ (times a log-normal
     prior); a **Viterbi** pass over the windows picks the smoothest path, a
     change of period from $\tau$ to $\tau'$ costing a multiple of
     $(\log_2 \tau'/\tau)^2$.
  3. **Beats** $b_0 < b_1 < \dots$ by **dynamic programming** (Ellis, 2007),
     maximising
     $\sum_m o(b_m) - \alpha \sum_m \log^2\!\big((b_m - b_{m-1})/\tau(b_m)\big)$,
     with $b_m - b_{m-1}$ between $\tau/2$ and $2\tau$.
  4. **Bar length**: exhaustive over $M \in \{2, 3, 4\}$ and over the
     position of the first beat, keeping the one that maximises the contrast
     of the velocity-weighted low onsets between first beats and other beats.
  5. **Re-timing**: $\hat u(t)$ interpolates linearly between
     $\hat u(b_m) = m$; the dewarped file is then analysed with a constant
     tempo.

## 4. Link with music theory

| object (section) | known as |
|---|---|
| percussion channel, one voice per sound (1) | General MIDI drum channel: kick, snare, closed hat... |
| $\hat R = 4$; $\hat R = 3$ or 6; $\hat R = 12$ (1.1) | straight music (sixteenths); triplet music; mixed music |
| non-zero mean residual $\bar\varepsilon[\hat R/2]$ (1.2) | **swing**: the delayed off-beat eighths |
| ratio $(1+d)/(1-d)$: 1, 1.5, 2 (1.2) | straight; 60/40 swing; triplet swing |
| ratio at the quarter beat (1.2) | sixteenth-note swing |
| form `AAAAAAAB` (1.3) | a groove with a fill in bar 8 |
| distance to the strong steps (1.3) | syncopation |
| $\angle X[5]$ (1.4) | centre of mass on the circle of fifths |
| dominant collection $\hat{\mathbf c}$ (1.4) | diatonic collection, i.e. the key signature (number of sharps or flats) |
| origin $n_0$ and template (1.4) | tonic and mode: **the key**, as the best of the 24 Krumhansl–Kessler profiles |
| template sets of 3 or 4 elements (1.5) | triads and seventh chords, by chord name |
| set built of every other element of the collection (1.5) | chord built in scale-thirds; $r$ is its root degree in the major collection (in a minor key, the collection of the relative major) |
| cell $c$ and path (1.5) | the Roman numeral, and the progression on the chord circle (chapter 12) |
| $M$ and the first beat (1.6) | the metre (time signature) and the downbeat |
| the warp $t(u)$ (1.6) | rubato, tempo |

**The synthetic piece (2.1).** Voice 1 is the kick on $E(5,16)$ in its
bossa-nova rotation; voice 2 the backbeat snare with a fill of ghost notes in
the last bar; voice 3 the swung eighth-note closed hats; the pitch voice
plays the keys, cells 0 1 2 5, that is C Am F G (I–vi–IV–V) in C major; the
low voice is the bass on $E(3,8)$, the tresillo.

**The free performance (2.2).** The analyser finds 3/4 at 64 bpm; the two
sets are Gmaj7 and Dmaj7 in D, and the oscillation is the Gmaj7 ↔ Dmaj7
alternation of the piece.

**Limits (2.3).** The templates do not know about non-chord tones, inversions
or extensions beyond sevenths. Key finding by profile correlation confuses
relative keys (C major / A minor) when the evidence is thin; the collection
and the cells do not depend on that choice (a minor key uses the collection of
its relative major), only the origin of the sets does. The open questions
are: what is the right latent for rubato? For a melody over a chord?

## In code

```python
from latentgrid.midi import load
from latentgrid.analysis import analyze, infer_grid

score = load("midi/demo/latentgrid-demo.mid")
grid = infer_grid([note.start for note in score.notes])
grid.steps_per_beat, round(grid.confidence, 3)    # (4, 0.411): R̂ = 4, γ
report = analyze(score)                            # the dictionary behind analysis/<name>.json
report["rhythm"]["drums: closed hat"]["swing_ratio"]   # {'8th': 1.376}
```
