# Paths on the chord circle — detailed notes

Chapter 6 built a chord as a projection of a projection. Here the latent of that
chord **moves**: a progression is a continuous trajectory of a phase, and what
we hear is only its projection, taken at the end. The mathematics comes first;
the translation into traditional harmony is collected in the last section.

## 1. Model

The data model of chapter 1 with a **moving latent**: the parameter is a
chord phase $\theta$ (and, in 1.3, a scale phase $\varphi$), the set is
$\mathbb Z_7$ inside $\mathbb Z_{12}$, and a sequence of chords is the
projection of a trajectory $\theta(t)$.

### 1.1 A chord is a cell of a circle

Fix a scale of 7 degrees, indexed by $\mathbb{Z}_7$ (itself the projection of
7 even points onto $\mathbb{Z}_{12}$, chapter 2). A chord of 3 notes is the
projection onto $\mathbb{Z}_7$ of 3 evenly spaced latent points of phase
$\theta$:

$$
\mathcal M_3(\theta) = \Big\{ \big\lfloor \theta + i\,\tfrac{7}{3} \big\rceil \bmod 7 \;:\; i = 0, 1, 2 \Big\} \subset \mathbb{Z}_7 .
$$

**Periodicity.** Shifting $\theta$ by $7/3$ maps point $i$ onto point $i+1$,
so $\mathcal M_3(\theta + 7/3) = \mathcal M_3(\theta)$: the latent space is the circle
$\theta \in \mathbb{R}/\tfrac73\mathbb{Z}$.

**Cells.** $\mathcal M_3$ changes only when one of the three points crosses a
half-integer. Over one period this happens $3 \times \tfrac73 = 7$ times, so the
circle is cut into **7 cells** of length $1/3$, indexed by

$$
c(\theta) = \big\lfloor 3\theta + 1 \big\rceil \bmod 7 \;\in\; \mathbb{Z}_7 ,
$$

with $c = 0$ for the set $\{0, 2, 4\}$. Each cell is a set built with steps of
2 in $\mathbb{Z}_7$, $\{r, r+2, r+4\}$, whose base element $r$ and cell
index are related by multiplications in $\mathbb{Z}_7$:

$$
r(c) = 5c \bmod 7, \qquad c(r) = 3r \bmod 7 .
$$

This is the analogue, one level up, of the map $t \mapsto 7t$ that reorders
$\mathbb{Z}_{12}$ by fifths.

**Neighbours.** Crossing one cell boundary moves exactly one element of $\mathcal M_3$ by
one step of $\mathbb{Z}_7$. Adjacent cells therefore share two elements.

### 1.2 A progression is a path

A progression is a sequence of cells $c_0, c_1, \ldots, c_m \in \mathbb{Z}_7$.
Its **steps** are the representatives
$\Delta c_i \in \{-3, \ldots, 3\}$ of $c_{i+1} - c_i$. Its **lift** is the
integer path $\tilde c_i = c_0 + \sum_{l<i} \Delta c_l$, and its **winding
number** is

$$
w = \frac{1}{7} \sum_i \Delta c_i .
$$

For a closed path ($c_m = c_0$), $w$ is an integer: the number of turns around
the circle. A continuous latent trajectory $\theta(t)$ through the cell centres
$\theta_c = (c-1)/3$ projects onto exactly these cells, plus the cells it
crosses in between. Those intermediate cells are the one-element moves of the
previous paragraph.

**Three speeds.** Since 7 is prime, a path at constant speed
$\Delta c = v \neq 0$ visits all 7 cells before returning. There are three
speeds up to sign: $|v| = 1, 2, 3$.

**Three arcs.** Split the circle into the contiguous arcs
$A = \{6, 0, 1\}$, $B = \{2, 3\}$, $C = \{4, 5\}$. Any closed path that
visits $A$, then $B$, then $C$, then returns to $A$, always moving forwards,
has $w = +1$.

| cells | steps $\Delta c$ | arcs | $w$ |
|---|---|---|---|
| 0 2 5 0 | +2 +3 +2 | A B C A | **+1** |
| 0 1 2 5 0 | +1 +1 +3 +2 | A A B C A | **+1** |
| 0 5 1 6 2 0 2 5 0 | −2 +3 −2 +3 −2 +2 +3 +2 | A C A A B A B C A | **+1** |
| 2 5 6 1 2 | +3 +1 +2 +1 | B C A A B | **+1** |
| 0 1 2 3 4 5 6 0 | +1 (constant) | | **+1** |
| 0 2 4 6 1 3 5 0 | +2 (constant) | | **+2** |
| 1 5 2 6 | −3 (constant) | | — |
| 0 5 1 2 0 | −2 +3 +1 −2 | A C A B A | **0** |
| 0 2 0 | +2 −2 | A B A | **0** |
| 0 2 0 5 2 0 | +2 −2 −2 −3 −2 | A B A C B A | **−1** |

Two kinds of closed paths appear: those that **turn** ($w \neq 0$) and those
that **oscillate** ($w = 0$, going back and forth without completing a turn).
Section 4 gives the traditional names of every row.

### 1.3 Two latents: a torus

The scale itself is a projection, of 7 even points of phase $\varphi$ onto
$\mathbb{Z}_{12}$, and moving $\varphi$ walks the collection one fifth at a
time (chapter 2). A chord sounding in a piece is thus described by two phases:

- $\theta$, its position among the degrees (the cell $c$);
- $\varphi$, the collection, measured as a shift $s \in \mathbb{Z}$ in fifths
  from the piece's own collection.

The latent space is the **torus** $(\theta, \varphi)$. A set that is not in
the piece's collection is placed at the smallest $|s|$ for which it is. A path
on the torus can make short excursions $s \neq 0$ that return to $s = 0$, or
change $s$ for good.

## 2. Examples

### 2.1 Play with it

Choose a path (or type cells, e.g. `0 1 2 5 0`) and press play. The orange
point is $\theta$. Between two chords it glides continuously along the lift,
and the cells it crosses on the way flash: one element of $\mathcal M_3$ moves at each
crossing. On the right, the continuous $\theta(t)$ (orange) and its
projection, the cell $c$ (blue bars). Traditional names are shown small, as a
translation.

<ProgressionLatent />

### 2.2 Measured on 878 songs

The **McGill Billboard** corpus (Burgoyne, Wild & Fujinaga, 2011; CC0)
annotates the chords, bar by bar, of 878 songs drawn at random from the US
charts between 1958 and 1991, together with their tonic. Each chord is placed
on the torus: shift $s$, then cell $c$. Between consecutive chords with
$s = 0$, we record the step $\Delta c$.

<BillboardCharts chart="steps" />

**Direction.** Over 55,493 steps, small $|\Delta c|$ dominate, and for every
size the positive direction is more frequent: $+2$ is 31 % against 23 % for
$-2$, $+1$ is 9.8 % against 5.9 %, $+3$ is 17.8 % against 12.4 %. Song by song
the lift drifts forwards. In every decade the mean winding is positive, about
2 to 6 turns per 100 steps, and 55 to 69 % of songs have $w > 0$.

<BillboardCharts chart="decades" />

**Speeds over time.** In the 1950s, $|\Delta c| = 2$ accounts for 86 % of the
steps and $|\Delta c| = 3$ for 11 %. In the 1980s, $|\Delta c| = 2$ has fallen
to 47 % and $|\Delta c| = 3$ has risen to 38 % (1990–91 gives the same
picture). The fastest steps of the circle replace the medium ones.

<BillboardCharts chart="outer" />

**The second latent.** Chords with $s < 0$ rise
from about 6 % of all chords to 9–11 %. Chords with $s > 0$ fall from 6–7 % to
4–5 %.

**Most frequent windows of four consecutive cells** ($s = 0$):

| cells | steps | $w$ if repeated | count |
|---|---|---|---|
| 2 0 2 0 | −2 +2 −2 | 0 | 2185 |
| 0 2 5 0 | +2 +3 +2 | **+1** | 1413 |
| 5 0 2 0 | +2 +2 −2 | 0 | 952 |
| 0 5 0 5 | −2 +2 −2 | 0 | 779 |
| 2 0 5 2 | −2 −2 −3 | **−1** | 761 |
| 0 5 2 0 | −2 −3 −2 | **−1** | 688 |

The most common gesture is an oscillation between cells 0 and 2 ($w = 0$). It
is followed by the $+1$ turn A → B → C → A, and by its mirror image, the
$-1$ turn A → C → B → A.

### 2.3 The files of chapter 13

The same measure on the MIDI files analysed in chapter 13:

| piece | $w$ | steps |
|---|---|---|
| Satie, *Fantaisie-valse* | **+4** | $+2$: 27 times, $-2$: 15 |
| Debussy, *Clair de lune* | **+2** | mixed |
| Satie, *Gnossienne no. 1* | **0** | oscillation |

## 3. Algorithms

- **Cell of a phase.** $c(\theta) = \lfloor 3\theta + 1 \rceil \bmod 7$
  is a closed form; the chord is $\mathcal M_3(\theta)$ computed by rounding, as in
  chapter 2.
- **Steps and winding.** For a sequence of cells, the representative of each
  difference in $\{-3,\dots,3\}$ is unique because 7 is odd; the lift and $w$
  are cumulative sums.
- **Continuous trajectory.** The widget moves $\theta$ along the lift, from
  cell centre $\theta_c = (c-1)/3$ to the next, and projects at every instant.
- **Placement on the torus.** Each observed set of pitch classes is tested in
  the collections shifted by $s = 0, \pm1, \pm2, \pm3$ fifths, by increasing
  $|s|$; the first collection where it is a set $\{r, r+2, r+4\}$ of degrees
  gives $(s, c)$. This is how the corpus of section 2.2 is measured
  (`scripts/billboard_study.py`).

## 4. Link with music theory

In C major, with the scale C D E F G A B as $\mathbb{Z}_7$:

| cell $c$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| set $\mathcal M_3$ (degrees) | {0,2,4} | {5,0,2} | {3,5,0} | {1,3,5} | {6,1,3} | {4,6,1} | {2,4,6} |
| notes | C E G | A C E | F A C | D F A | B D F | G B D | E G B |
| chord | C | Am | F | Dm | B° | G | Em |
| Roman numeral | I | vi | IV | ii | vii° | V | iii |
| arc | A | A | B | B | C | C | A |

- **Steps ↔ root motion.** Since $\Delta r = 5\,\Delta c \bmod 7$:
  $\Delta c = +1$ moves the root a third down, $\Delta c = +2$ a fifth down
  (a fourth up), and $\Delta c = +3$ a second **up** (IV → V). Negative steps
  are the reverse motions.
- **Arcs ↔ functions.** $A$, $B$, $C$ are the **tonic** {iii, I, vi},
  **subdominant** {IV, ii} and **dominant** {vii°, V} groups of
  Riemann-style functional harmony. A $+1$ turn A → B → C → A is the
  tonic–subdominant–dominant–tonic cycle, i.e. a **cadence**.
- **The paths of section 2:**

| cells | traditional name |
|---|---|
| 0 2 5 0 | authentic cadence I–IV–V–I |
| 0 1 2 5 0 | "'50s progression" I–vi–IV–V–I |
| 0 5 1 6 2 0 2 5 0 | Pachelbel's canon |
| 2 5 6 1 2 | "royal road" IV–V–iii–vi |
| 0 1 2 3 4 5 6 0 | chain of descending thirds |
| 0 2 4 6 1 3 5 0 | diatonic circle of fifths |
| 1 5 2 6 | Andalusian descent vi–V–IV–iii (natural minor form) |
| 0 5 1 2 0 | "pop axis" I–V–vi–IV |
| 0 2 0 | plagal I–IV–I |
| 0 2 0 5 2 0 | twelve-bar blues skeleton I–IV–I–V–IV–I |

- **The torus.** A short excursion $s \neq 0$ is a **borrowed chord**, a lasting
  change of $s$ a **modulation**. $s = -1$ (one flat more) is where ♭VII and minor v live: the
  mixolydian colour of rock. $s = -3$ holds ♭III, ♭VI and iv, the chords
  borrowed from the minor. $s = +1, +2$ hold the major II, VI and III, the
  **secondary dominants** of classical tonality.
- **The Billboard results, re-read.** $+2$ more frequent than $-2$ means
  descending fifths (V→I, I→IV) outnumber ascending ones. The rise of
  $|\Delta c| = 3$ is the rise of IV↔V. The cell-0/cell-2 oscillation is the
  I↔IV plagal shuttle. The $-1$ windows are the rock "backwards" cadence
  I–V–IV–I, where V falls back to IV before the tonic. The flat side growing at
  the expense of the sharp side means modal mixture and ♭VII replacing
  secondary dominants.
- **Your files, re-read.** The tonal waltz cadences (forwards). Satie
  oscillates. *Time* turns backwards forever: an endless chain of plagal and
  ascending-fifth moves that never cadences.

**What is known.** The circle of diatonic triads ordered by thirds and the
two-common-tone relation between neighbours are known in music theory
(Tymoczko's geometry of voice leading; parsimonious voice-leading graphs).
Functions as groups of chords a third apart go back to Riemann. The rise of
♭VII and of plagal motion in rock was documented on rock corpora by de Clercq
and Temperley. What this chapter adds is the description as latent phases
projected onto degrees and collections: cells, speeds, continuous lifts and
winding numbers, and their measurement on the Billboard corpus.

## In code

```python
from latentgrid.progression import trajectory_cells, cell, chord

t = trajectory_cells([0, 1, 2, 5, 0])
t.steps, t.winding, t.arcs      # [1, 1, 3, 2], 1.0, ['A', 'A', 'B', 'C', 'A']
t.roman                          # ['I', 'vi', 'IV', 'V', 'I']  (dictionary)

cell(0.4), chord(0.4)            # cell of a latent phase, and its set of degrees
```

The Billboard study: `uv run python scripts/billboard_study.py`.
