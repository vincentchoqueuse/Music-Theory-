# 1. The model

One idea runs through the whole site: music is a **simple continuous
signal**, the latent, which is **projected onto a grid**. What we play or
write is the result of that projection.

<ModelDiagram />

$$
\mathbf x = P\big(\mathbf s(\boldsymbol\theta)\big)
$$

- $\mathbf s(\boldsymbol\theta)$ is the **latent**: a line, a few evenly spaced
  points, a few sinusoids, a moving phase. A handful of parameters
  $\boldsymbol\theta$ describe it: an offset, a slope, a depth of modulation.
- $P$ is the **projection**: it sends the latent to the nearest point of the
  grid (the integers, the 12 semitones, the 16 steps of a bar).
- $\mathbf x$ is the **data**: a rhythm pattern, a set of notes, a sequence of
  chords.
- What the projection cannot represent is the **error**
  $\boldsymbol\varepsilon = \mathbf s(\boldsymbol\theta) - \mathbf x$. It is not
  noise: much of what we hear as tension or groove lives there.

**Varying** a piece means moving the parameters $\boldsymbol\theta$, before
the projection. **Analysing** it means going back up the diagram: from the
data, find the simplest latent that produced it.

## The chapters

The site is built in three stages.

1. **Foundations** (chapters 2 to 5). The projection is defined on plain
   numbers. Then come the two grids of music and the reasons for their
   sizes: 16 steps for time, 12 steps for height, the second after a look at
   what a sound is. Last, the rule that turns a continuous curve into events.
2. **Objects** (chapters 6 to 13). Even sets on these grids, the measures of
   the distance to them, the maps that change them, noise, several
   instruments, chords.
3. **The inverse problem** (chapters 14 and 15). From real files back to the
   latent, and one formula for all the projections used.

Each chapter takes one latent and one grid:

| chapter | latent | grid |
|---|---|---|
| [2. Projection onto a lattice](./projection) | a value, a line | the integers |
| [3. The time grid](./time-grid) | an instant | 16 steps per cycle |
| [4. Periodic sounds and scales](./sound) | a periodic sound, a frequency | 12 steps per doubling |
| [5. Event generators](./generators) | a continuous signal | the decision that creates the events |
| [6. Several lines on one grid](./euclidean) | several lines | one grid per voice |
| [7. Nested projections](./scales) | evenly spaced points, twice | 7 degrees, then 12 semitones |
| [8. The Fourier view](./fourier) | a pattern | frequencies |
| [9. Distances to evenness](./tension) | a pattern | the even patterns |
| [10. Transformations](./transformations) | a pattern or its latent | rotations, reflections |
| [11. Random latents](./stochastic) | points plus noise | the grid |
| [12. Grooves in Fourier space](./grooves) | a few shared sinusoids | a threshold on the samples |
| [13. Paths on the chord circle](./progressions) | a moving chord phase | 7 chords |
| [14. Reading MIDI files](./midi-analysis) | all of the above | real files |
| [15. Projections](./projections) | — | all the grids, side by side |

Every page follows the same order: the model, an example with an interactive
figure, and the musical names at the end.

## In music

The vocabulary of music names the **outputs** of this model: rhythms
(tresillo, bossa nova), scales (major, pentatonic), chords and progressions.
On this site those names always come last, read off the figures, never used
to define them.

## What is borrowed, what is proposed

Most building blocks come from earlier work: Toussaint's Euclidean rhythms,
the maximally even sets of Clough and Douthett, the Fourier view of Amiot and
Quinn, detectors from signal processing. Each chapter ends with its sources.
What this site proposes is the assembly: one chain, *continuous latent →
decision → projection*, used for pitch, time, chords and several instruments,
and read backwards as an estimation problem. See the
[references](/references).

## Symbols

Each symbol is defined where it is first used; this table gathers them.

| symbol | meaning | defined in |
|---|---|---|
| $u$ | a real value, in steps | chapter 2 |
| $P(u) = \lfloor u \rceil$ | projection: the grid point nearest to $u$ | chapter 2 |
| $\varepsilon$ | error of the projection, $\varepsilon = u - P(u)$ | chapter 2 |
| $N$, $n$ | number of steps of a grid; $n$ is the only index of the site: it numbers the $N$ steps, $n = 0, \ldots, N-1$, or the $K$ events, $n = 0, \ldots, K-1$ (the range is always written) | chapter 2 |
| $\mathbb Z$, $\mathbb Z_N$ | the lattice of integers; the same read as a circle of $N$ steps | chapter 2 |
| $K$ | number of events | chapter 2 |
| $\varphi$ | offset of a latent | chapter 2 |
| $\mathcal M_K$ | a set of $K$ points of the grid; $\lvert \mathcal M_K \rvert = K$ | chapter 2 |
| $x[n]$ | the same set written as a pattern: 1 if $n \in \mathcal M_K$, else 0 | chapter 2 |
| $q$, $r$ | number of turns and remainder of a position, $n = qN + r$ | chapter 2 |
| weight of a step | number of final zeros of $r$ in base 2 | chapter 3 |
| $T$, $f$ | period of a sound and its frequency $f = 1/T$, in hertz | chapter 4 |
| $a[k]$ | amplitude of the component of frequency $k f$ of a periodic sound | chapter 4 |
| $\rho$ | ratio of two frequencies | chapter 4 |
| $f_0$ | the reference frequency, in hertz | chapter 4 |
| $v$ | perceived height, $v = \log_2(f / f_0)$ | chapter 4 |
| $s(t)$, $\lambda$ | the latent, a continuous signal; the level of the decision that creates the events | chapter 5 |
| $X[k]$ | Fourier transform of $x[n]$, frequency index $k$ | chapter 8 |
| $\eta$ | evenness of a pattern, between 0 and 1 | chapter 8 |

*The detailed version of this chapter (estimation problem, notation table) is
in the [notes](/notes/thesis-full).*
