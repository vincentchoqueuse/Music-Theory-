# The model — detailed notes

This site describes music with a single signal model, stated here once in
general. Every following chapter is an instance of it: a choice of latent
signal, of parameters and of projection set. Inside each chapter the order is
always the same: **model, example, algorithm, then the link with music
theory**. Timbre, lyrics and performance gestures are left out on purpose.

## 1. Data model

<ModelDiagram />

A **latent signal** $s(t;\boldsymbol\theta)$, continuous and governed by a
small parameter vector $\boldsymbol\theta$, is sampled on a grid of $N$ steps,
$s[n;\boldsymbol\theta] = s(n;\boldsymbol\theta)$ for $n = 0, \ldots, N-1$, and
projected onto a set $\mathcal C$. The observed data are

$$
\mathbf{x} = P_{\mathcal C}\big(\mathbf{s}(\boldsymbol\theta)\big),
\qquad
P_{\mathcal C}(\mathbf{u}) \triangleq \arg\min_{\mathbf{c} \in \mathcal C} \lVert \mathbf{u} - \mathbf{c} \rVert,
$$

and the **residual** is what the projection leaves behind,

$$
\boldsymbol\varepsilon = \mathbf{s}(\boldsymbol\theta) - \mathbf{x} .
$$

| symbol | object | examples on this site |
|---|---|---|
| $s(t;\boldsymbol\theta)$ | **latent signal**, continuous | a straight line, evenly spaced event times, a sum of sinusoids, a moving phase, a random process |
| $\boldsymbol\theta$ | **parameters** | offset $\varphi$, slope $K/N$, warp depth and rate, modulation depth, gains |
| $\mathcal C$ | **projection set** | the lattice $\mathbb{Z}$ and its quotient $\mathbb{Z}_N$; the binary vectors with $K$ ones $\mathcal B_{N,K}$; a linear subspace |
| $P_{\mathcal C}$ | **projection** onto $\mathcal C$ (an argmin) | rounding; decision on the $K$ largest samples; orthogonal projector $\mathbf{P}_{\mathbf H} = \mathbf H(\mathbf H^{T}\mathbf H)^{-1}\mathbf H^{T}$ |
| $\mathbf{x}$, $x[n]$ | **observed data** | a binary pattern on $\mathbb{Z}_N$, a set of pitch classes, a sequence of chords |
| $\boldsymbol\varepsilon$, $\varepsilon[n]$ | **residual** | uneven gaps, offsets from the strong steps, micro-timing |

The model separates three things:

- what is **continuous and simple**: the latent signal;
- how it is **varied**: a change of the parameters $\boldsymbol\theta$, made
  *before* the projection;
- how it becomes **discrete**: the projection, applied *at the end*.

The residual is not noise to be discarded. It is the part of the latent
signal that the grid cannot represent.

## 2. Estimation

Analysing music means going back up the diagram. From data $\mathbf{x}$ (a
MIDI file, a score, a chord list), estimate the parameters:

$$
\hat{\boldsymbol\theta} = \arg\min_{\boldsymbol\theta} \;
\big\lVert \mathbf{x} - P_{\mathcal C}\big(\mathbf{s}(\boldsymbol\theta)\big) \big\rVert^2
\;+\; \lambda\, \Omega(\boldsymbol\theta),
$$

where the penalty $\Omega$ favours simple latents (few events, few harmonics,
small warps). Each analysis in the library is an instance: fitting evenly
spaced event times, inferring the time grid, tracking a drifting beat,
fitting a bank of oscillators, placing chords on a circle.

## 3. Consequences of the model

1. **Grids are lattices.** Frequency (on a logarithmic scale, modulo the
   octave) and time (modulo the bar) are circles. Their discretisations are
   the quotients $\mathbb{Z}_{12}$ and $\mathbb{Z}_{16}$ of the lattice
   $\mathbb{Z}$ (chapter 3).
2. **A zero residual needs a divisor.** $K$ evenly spaced event times on a
   circle of circumference $N$ project with zero residual when $K$ divides
   $N$: $\{0,4,8,12\} \subset \mathbb{Z}_{16}$,
   $\{0,3,6,9\} \subset \mathbb{Z}_{12}$ (chapter 2).
3. **Otherwise the residual cannot vanish.** The projection leaves gaps of two
   sizes, $\lfloor N/K \rfloor$ and $\lceil N/K \rceil$:
   $\{0,2,4,5,7,9,11\} \subset \mathbb{Z}_{12}$ (gaps 2 and 1),
   $\{0,3,6\} \subset \mathbb{Z}_8$ (gaps 3 and 2). This forced unevenness is
   structured, not random (chapters 2, 7, 8).
4. **Variation happens in the parameters.** Offsets, warps, modulations and
   moving phases change $\boldsymbol\theta$; the projection is applied last.
   Small continuous changes of $\boldsymbol\theta$ produce discrete changes of
   $\mathbf{x}$ one element at a time (chapters 9 to 12).

## 4. The chapters as instances

| chapter | latent $s(t;\boldsymbol\theta)$ | parameters $\boldsymbol\theta$ | set $\mathcal C$ |
|---|---|---|---|
| [2. Two grids](/guide/sound) | frequency, time | — | $\mathbb{Z}_{12}$, $\mathbb{Z}_{16}$ |
| [3. Projection onto a lattice](/guide/projection) | a real value; a straight line | slope $K/N$, offset $\varphi$ | $\mathbb{Z}$, $\mathbb{Z}_N$ |
| [4. Several lines on one grid](/guide/euclidean) | several lines | slopes, relative offsets | $\mathbb{Z}_N$ per voice |
| [5. Nested projections](/guide/scales) | evenly spaced event times, twice | offsets $\varphi$, $\theta$ | $\mathbb{Z}_7$, then $\mathbb{Z}_{12}$ |
| [6. The Fourier view](/guide/fourier) | a pattern | — | subspaces of the DFT |
| [7. Distances to evenness](/guide/tension) | a pattern | — | projected lines, metric weights |
| [8. Transformations](/guide/transformations) | a pattern or its latent | rotation, reflection, complement, phase drift | $\mathbb{Z}_N$ |
| [9. Random latents](/guide/stochastic) | event times plus noise | noise variance $\sigma^2$ | $\mathbb{Z}_N$ |
| [10. Grooves in Fourier space](/guide/grooves) | a few sinusoids shared by several voices | gains, warp, modulation | subspace, then $\mathcal B_{N,K}$ |
| [11. Paths on the chord circle](/guide/progressions) | a moving chord phase | trajectory $\theta(t)$ | $\mathbb{Z}_7$, then $\mathbb{Z}_{12}$ |
| [12. Reading MIDI files](/guide/midi-analysis) | all of the above | tempo warp | estimation on real data |
| [13. Projections](/guide/projections) | — | — | all the sets $\mathcal C$, side by side |

## 5. Notation

The notation follows signal-processing usage (Kay, *Fundamentals of
Statistical Signal Processing*).

| object | convention | examples |
|---|---|---|
| scalar | italic | $N$, $K$, $\varphi$, $\sigma^2$ |
| vector | bold lowercase | $\mathbf x = [x[0], \ldots, x[N-1]]^{T}$, $\boldsymbol\theta$ |
| matrix | bold uppercase | $\mathbf H$, $\mathbf P_{\mathbf H}$, $\mathbf I_N$ |
| set | calligraphic (number sets in blackboard bold) | $\mathcal C$, $\mathcal B_{N,K}$, $\mathbb Z_N$ |
| discrete-time sample | square brackets | $x[n]$, $s[n;\boldsymbol\theta]$ |
| continuous-time signal | parentheses, parameters after a semicolon | $s(t;\boldsymbol\theta)$ |
| estimator | hat | $\hat{\boldsymbol\theta}$, $\hat x[n]$ |
| definition | $\triangleq$ | |
| imaginary unit | $j = \sqrt{-1}$ (never an index) | |

Symbols with one meaning on the whole site:

- $N$: number of steps of the grid (its period), with time index
  $n = 0, \ldots, N - 1$;
- $K$: number of events, with event index $i = 0, \ldots, K - 1$;
- $k$: frequency index of the DFT,
  $X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j 2\pi k n / N}$;
- $x[n]$: observed data; $s(t;\boldsymbol\theta)$: latent signal;
  $\varepsilon[n]$: residual on the grid, $\varepsilon_i$: residual of event $i$;
  $P_{\mathcal C}$: projection onto $\mathcal C$;
- $\tau_i$: latent event times; $E(K, N)$: the projected line of slope $K/N$
  (chapter 2), $\mathcal E_{K,N}$: the set of its $N$ rotations;
  $\mathcal B_{N,K}$: the binary vectors of length $N$ with $K$ ones.

## 6. Link with music theory

The vocabulary of music names the *outputs* $\mathbf x$ of this model: rhythms
(tresillo, bossa nova, clave), pitch collections (diatonic, pentatonic,
whole-tone), chords (major, minor, diminished) and progressions (cadence,
circle of fifths). On this site those names come at the end of each chapter,
as a dictionary. They are read off the mathematical objects, never used to
define them.

Every widget is backed by the Python library [`latentgrid`](/library/),
which computes the same quantities on real files.
