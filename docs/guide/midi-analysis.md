# 14. Reading MIDI files

The earlier chapters went from a latent to events on a grid. This chapter
goes backwards: from the events of a file, it estimates the grid, the sets
on it, and the path of chords. A *MIDI file* is a list of notes, each
with a start time, a duration and a pitch number (a step of the pitch grid
of chapter 4).

## Step 1: find the time grid

The distinct start times $t[n]$, $n = 0, \ldots, K - 1$, are given in beats
(chapter 3). The first unknown is the number $R$ of grid steps per beat. For a
candidate $R$, project each $R\,t[n]$ and take the root mean square of the
errors:

$$
\varepsilon[n] = R\,t[n] - P(R\,t[n]), \qquad
\bar\varepsilon(R) = \Big(\frac1K \sum_{n=0}^{K-1} \varepsilon[n]^2\Big)^{1/2} .
$$

A fine enough grid fits anything, so the smallest error cannot be the criterion. The
estimate $\hat R$ is the **coarsest** candidate whose error, in beats, is
small: $\bar\varepsilon(R)/R < 0.08$.

Errors spread at random over a step have a root mean square of
$1/\sqrt{12}$. The **confidence** compares $\bar\varepsilon$ with that value:

$$
\gamma = \max\big(0,\ 1 - \sqrt{12}\,\bar\varepsilon(\hat R)\big) ,
$$

$\gamma = 1$ for an exact grid, $0$ for one no better than chance.

## Step 2: read the sets, bar by bar

With $\hat R$ known, each voice (one instrument, chapter 6) gives one set
of occupied steps per cycle. The report writes it as a pattern, with one
letter per cycle: same letter, same pattern.

`uv run latentgrid demo` writes a synthetic file of eight cycles built only
from projections: three drum voices (chapter 12), a chord path (chapter 13)
and a low voice. The candidates
$R = 1, 2, 3$ leave errors of 0.298, 0.105 and 0.083 beat; $R = 4$ leaves
0.043, so $\hat R = 4$ and $N = 16$. The report, condensed:

```
Onsets are projected onto 4 steps per beat, i.e. Z_16 per bar.
drums: kick    Form: AAAAAAAA   x..x..x...x..x..
drums: snare   Form: AAAAAAAB   ....x.......x...   (bar 8: ....x..x....x..x)
closed hat     8th swing ≈ 1.38:1
cells          0 1 2 5 0 1 2 5    steps +1 +1 +3 +2 +1 +1 +3
loop           0 1 2 5 0, steps +1 +1 +3 +2, w = 1 (×2)
```

The first voice is $\mathcal M_5 = \{0, 3, 6, 10, 13\}$ in every cycle; the
second has two extra events in the last one.

## Step 3: an error that repeats is a latent

Here $\gamma$ is only 0.41, although the file is synthetic. The reason is in
the third voice (`closed hat`, the hi-hat of chapter 12): its events at
mid-beat were written 0.3 step late on purpose, with a little noise. An
error that repeats at every beat is not noise, so the mean error is computed
for each position in the beat. A mean delay $d$, in half beats, cuts the beat into two parts of ratio $(1 + d)/(1 - d)$.
The design gives $d = 0.15$, a ratio of 1.35; the estimate is 1.38. This
systematic delay is called *swing*.

## Step 4: pitch sets and the chord path

Pitch numbers are read modulo 12. The scale is the shift of $\mathcal M_7$
that holds most of the sounding time. The piece is then cut into half
cycles; in each, the notes are replaced by the nearest chord, and the chord
by its cell (chapter 13). The demo gives $\{0,4,7\}$, $\{0,4,9\}$,
$\{0,5,9\}$, $\{2,7,11\}$, twice: cells `0 1 2 5`, a loop with $w = 1$.

## Step 5: when no grid fits

A pianist recorded without a metronome gives a file whose beats mean
nothing: $\gamma = 0.00$. Add one layer to the model: the events lie on a
grid in a latent time, seen through a **warp**, a smooth stretching of the
time axis. The warp is estimated first, by *beat tracking* (Ellis, 2007), and undone; then the grid is found. On one such recording $\gamma$ rises to 0.94, with 3 beats
per cycle and 80 cycles at 64 beats per minute (instead of 155 meaningless
ones), and a path that oscillates between cells 2 and 0, $w = 0$.

## In music

| object | known as |
|---|---|
| start time of a note; one cycle | onset; a bar |
| $\hat R = 4$; $\hat R = 3$ or 6 | sixteenth notes; triplets |
| constant mean error at mid-beat (half a beat: an eighth note, *8th*) | swing (ratio 1.5: 60/40; 2: triplet swing) |
| letters `AAAAAAAB` | the *form*: a groove with a *fill* in the last bar |
| cells `0 1 2 5` | C Am F G, I–vi–IV–V |
| beats per cycle and first beat | time signature, downbeat |
| beats per minute; the warp | *tempo*; rubato |
| the recording of step 5 | Satie, *Gymnopédie no. 1*: 3/4, Gmaj7 ↔ Dmaj7 in D |

*Sources. Beat tracking follows <Cite k="ellis2007" />; the estimation of the scale follows <Cite k="krumhansl1990" />. The rest applies the earlier chapters. Full list in the [references](/references).*

*The detailed version of this chapter (estimators, pitch profile and key,
chord templates, beat tracking in five steps, limits) is in the
[notes](/notes/midi-analysis-full).*
