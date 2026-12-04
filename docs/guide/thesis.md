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

The site is built in four stages.

1. **Quantisation, the traditional approach** (chapters 1 to 4). Ideal
   positions are rounded to the nearest point of a grid. The projection is
   defined on plain numbers; then come the two grids of music and the
   reasons for their sizes: 16 steps for time, 12 steps for height, the
   second after a look at what a sound is.
2. **A signal and a decision** (chapters 5 and 6). The same events without
   any rounding: a continuous signal is read at each step of a clock and a
   decision lets an event through, or not. Then oscillators that build the
   signal from the events they hear. Quantisation comes back as the
   simplest case.
3. **Objects** (chapters 7 to 14). Even sets on these grids, the measures of
   the distance to them, the maps that change them, noise, several
   instruments, chords.
4. **The inverse problem** (chapters 15 and 16). From real files back to the
   latent, and one formula for all the projections used.

Each chapter takes one latent and one grid:

| chapter | latent | grid |
|---|---|---|
| [2. Projection onto a lattice](./projection) | a value, a line | the integers |
| [3. The time grid](./time-grid) | an instant | 16 steps per cycle |
| [4. Periodic sounds and scales](./sound) | a periodic sound, a frequency | 12 steps per doubling |
| [5. Event generators](./generators) | a sinusoid | a clock and a decision at each step |
| [6. Oscillators that listen](./oscillators) | oscillators pushed by the events | a gate that reads them |
| [7. Several lines on one grid](./euclidean) | several lines | one grid per voice |
| [8. Nested projections](./scales) | evenly spaced points, twice | 7 degrees, then 12 semitones |
| [9. The Fourier view](./fourier) | a pattern | frequencies |
| [10. Distances to evenness](./tension) | a pattern | the even patterns |
| [11. Transformations](./transformations) | a pattern or its latent | rotations, reflections |
| [12. Random latents](./stochastic) | points plus noise | the grid |
| [13. Grooves in Fourier space](./grooves) | a few shared sinusoids | a threshold on the samples |
| [14. Paths on the chord circle](./progressions) | a moving chord phase | 7 chords |
| [15. Reading MIDI files](./midi-analysis) | all of the above | real files |
| [16. Projections](./projections) | — | all the grids, side by side |

Every page follows the same order: the model, an example with an interactive
figure, and the musical names at the end. The symbols are gathered in one
[table](/symbols).

## What is borrowed, what is proposed

Most building blocks come from earlier work: Toussaint's Euclidean rhythms,
the maximally even sets of Clough and Douthett, the Fourier view of Amiot and
Quinn, detectors from signal processing. Each chapter ends with its sources.
What this site proposes is the assembly: one chain, *continuous latent →
decision → projection*, used for pitch, time, chords and several instruments,
and read backwards as an estimation problem. See the
[references](/references).

*The detailed version of this chapter (estimation problem, notation table) is
in the [notes](/notes/thesis-full).*
