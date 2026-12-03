# 14. Paths on the chord circle

Chapter 8 built a scale $\mathcal M_7 \subset \mathbb Z_{12}$ and, inside it,
a set of 3 of its 7 elements. That is one chord, and a piece plays many,
one after the other: how to describe their succession with the same model?
This chapter moves the offset of that small set: it changes one element at a time, and a piece becomes a path.

## Step 1: a chord with a phase

Number the 7 elements of the scale $0, \ldots, 6$: these are its *degrees*.
A *chord* is several notes sounded together. The most even choice of 3
degrees among 7 is the set of chapter 2 with $N = 7$ and $K = 3$. Its offset
is called here the **phase** $\theta$, because it will move:

$$
\mathcal M_3(\theta) = \big\{\, P\big(\theta + n\,7/3\big) \bmod 7 \,\big\}_{n=0}^{2}
\subset \mathbb Z_7 .
$$

For $\theta = -1/3$ this is $\{0, 2, 4\}$: every other degree. The notes
heard are $m[\mathcal M_3(\theta)]$ on the 12 steps (chapter 8).

## Step 2: seven cells

Increase $\theta$. Nothing changes until one of the three points passes
midway between two degrees; then that point alone jumps by one degree. Once
$\theta$ has grown by $7/3$, each point has taken the place of the next and the chord is back, 7
jumps later. One period of the phase is thus cut into **7 cells** of width
$1/3$, numbered

$$
c = P(3\theta + 1) \bmod 7 ,
$$

and each cell is one chord:

| cell $c$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| $\mathcal M_3$ | {0,2,4} | {0,2,5} | {0,3,5} | {1,3,5} | {1,3,6} | {1,4,6} | {2,4,6} |

The 7 cells are the 7 chords of this kind in the scale, placed on a circle:
neighbours share two notes, and the third moves by one degree.

## Step 3: a path, its steps, its winding

A piece plays one chord after another: a sequence of cells, called a *chord
progression*. Between two consecutive cells, the **step** $\Delta c$ is their
difference taken the short way round the circle, between $-3$ and $+3$. For a
path that returns to its start, the sum of the steps counts the turns made,
the **winding**:

$$
w = \frac{1}{7} \sum \Delta c .
$$

A closed path either **turns** ($w \neq 0$) or **oscillates** ($w = 0$).

Choose a path, or type cells such as `0 1 2 5 0`, and press play. The orange
point is $\theta$; between two chords it glides, and each cell it crosses
flashes. On the right, $\theta$ over time (orange) and its cell (blue bars).

<ProgressionLatent />

Three paths to type: `0 2 5 0` (steps $+2, +3, +2$) makes one forward turn,
$w = +1$; `0 5 1 2 0` goes back and forth, $w = 0$; `0 2 0 5 2 0` makes one
backward turn, $w = -1$.

## Step 4: 878 songs

The McGill Billboard corpus lists the chords of 878 songs from the US
charts, 1958–1991. Every step between consecutive chords is counted.

<BillboardCharts chart="steps" />

Small steps dominate, and for every size the forward direction is more
frequent: song by song, the path drifts forwards.

<BillboardCharts chart="decades" />

Over the decades, steps of $\pm 3$ replace steps of $\pm 2$: from the 1950s
to the 1980s they grow from 11 % to 38 % of the steps, while $\pm 2$ falls
from 86 % to 47 %.

Some chords are not in the scale of their song but in a neighbouring one:
$\mathcal M_7$ with its offset moved, which lowers or raises one note
(chapter 8).

<BillboardCharts chart="outer" />

Chords from scales with lowered notes become more frequent, those from
scales with raised notes less.

## In music

With the scale read as C D E F G A B (the *key* of C major):

| cell | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| known as | C (I) | Am (vi) | F (IV) | Dm (ii) | B° (vii°) | G (V) | Em (iii) |

Each chord is of the form $\{r, r+2, r+4\}$ modulo 7; $r$ is its *root*, and
the Roman numeral is $r$ counted from 1.

| object | $w$ | known as |
|---|---|---|
| `0 2 5 0` | +1 | authentic cadence I–IV–V–I |
| `0 1 2 5 0` | +1 | "'50s progression" I–vi–IV–V |
| `0 5 1 2 0` | 0 | "pop axis" I–V–vi–IV |
| `0 2 0 5 2 0` | −1 | twelve-bar blues I–IV–I–V–IV–I |
| step $+2$ / $+3$ | | root down a fifth / up a step (IV→V) |
| a note lowered / raised in the scale | | a flat / a sharp |
| a chord from the scale with one note lowered | | borrowed ♭VII, the mixolydian colour of rock |

Moving the offsets continuously to produce chord progressions is the idea of
Douthett's *filtered point-symmetry* (2008), developed by Plotkin (2019) and
Yust (2013). What this chapter adds is the reading as a path with a winding
number, and its measurement on a corpus. See the [references](/references).

*The detailed version of this chapter (cells, lifts, the torus of scale and
chord, Billboard tables, analysed MIDI files) is in the
[notes](/notes/progressions-full).*
