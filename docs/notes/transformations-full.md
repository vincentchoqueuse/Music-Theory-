# Transformations — detailed notes

In the model of chapter 1, data are changed in two places. A transformation
can act on the **data** $\mathbf x$, as a map of $\mathbb Z_N$ onto itself,
or on the **parameters** $\boldsymbol\theta$ of the latent, *before* the
projection. This chapter states both kinds and says when they agree.

## 1. Model

### 1.1 Group actions on the data

Let $\mathbf x \in \mathcal B_{N,K}$ be binary data on $\mathbb Z_N$, with
DFT $X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j2\pi kn/N}$. Four maps act on it.

| map | definition | effect on the DFT |
|---|---|---|
| rotation $\mathcal T_r$, $r \in \mathbb Z_N$ | $(\mathcal T_r\mathbf x)[n] = x[n - r]$ | $X[k]\, e^{-j2\pi kr/N}$ |
| reflection $\mathcal R$ | $(\mathcal R\mathbf x)[n] = x[-n]$ | $X[-k] = X^*[k]$ |
| complement $\bar{\mathcal I}$ | $(\bar{\mathcal I}\mathbf x)[n] = 1 - x[n]$ | $N\delta[k] - X[k]$ |
| multiplication $\mathcal M_u$, $\gcd(u, N) = 1$ | $(\mathcal M_u\mathbf x)[un] = x[n]$ | $X[uk]$ |

All indices are taken modulo $N$, and $\delta[k]$ is 1 for $k = 0$ and 0
otherwise.

- **Dihedral group.** The rotations and the compositions
  $\mathcal T_r\mathcal R : n \mapsto r - n$ form the dihedral group, the
  $2N$ isometries of the circle $\mathbb Z_N$. They leave every
  $\lvert X[k] \rvert$ unchanged. Hence they leave unchanged the Fourier
  unevenness $U$, the swap distance $D$ and the latent residual $\rho$ of
  chapter 8, and they map $\mathcal E_{K,N}$, the rotations of $E(K,N)$, onto
  itself.
- **Complement.** $\bar{\mathcal I}$ maps $\mathcal B_{N,K}$ to
  $\mathcal B_{N,N-K}$ and keeps $\lvert X[k] \rvert$ for $k \ne 0$. Since
  $\lvert X[N-K] \rvert = \lvert X[K] \rvert$, the complement of an element of
  $\mathcal E_{K,N}$ is an element of $\mathcal E_{N-K,N}$.
- **Multiplication.** The units $u$ of $\mathbb Z_N$ act by
  $n \mapsto un$. $\mathcal M_u$ permutes the magnitudes of the DFT,
  $k \mapsto uk$, and therefore does **not** preserve evenness in general.
- **What the dihedral group changes.** The isometries change the position of
  $\mathbf x$ relative to a *fixed* origin $n = 0$. Quantities tied to the
  origin, such as the weighted syncopation $S_{\mathbf w}$ of chapter 8,
  change.

### 1.2 Transformations of the latent parameters

The latent event times of chapter 2 are $\tau_i = \varphi + iN/K$, with
parameters $\boldsymbol\theta = [\varphi, K, N]^{T}$. A transformation of the
latent maps $\boldsymbol\theta$ (or the $\tau_i$) to new values, and the
projection is applied after it:
$\mathbf x' = P_{\mathbb Z_N}\big(\mathbf s(\boldsymbol\theta')\big)$.

| latent change | effect on the data after projection |
|---|---|
| integer shift of the offset, $\varphi \to \varphi + r$ | $\mathbf x' = \mathcal T_r\mathbf x$, by equivariance of $P_{\mathbb Z}$ |
| slow drift of the offset $\varphi$ | one element moves by one step each time a $\tau_i$ crosses a cell border (chapter 2) |
| reflection of the latent, $\tau_i \to -\tau_i$ | $\mathbf x' = \mathcal R\mathbf x$, because $P_{\mathbb Z}(-u) = -P_{\mathbb Z}(u)$ except at the half-integers (ties go up) |
| perturbation of one event time, $\tau_i \to \tau_i + w_i$ | at most one element moves (by at most one step if $\lvert w_i \rvert < 1$), or it merges with a neighbour |
| warp, $\tau_i \to g(\tau_i)$ with $g$ increasing on the circle | the order of events is kept; only event times close to a cell border change cell when the warp is small |
| change of $K$ | the slope changes, and in general so do many elements |
| change of $N$, with $\tau_i = (\varphi + i/K)\,N$ | the same latent, read on a circle of unit circumference, projected onto another grid |

The first and third rows show that the dihedral group acts on the latent too,
and commutes with the projection. The complement and the multiplications
have no such latent counterpart, and they do not commute with the projection
(section 2.2).

### 1.3 Variation as a small move in the latent

Two data vectors can be compared in two ways: by a distance between the data,
such as the swap distance $d(\mathbf x, \mathbf x')$ of chapter 8, or by the
distance between their fitted latents, such as
$\lvert \hat\varphi - \hat\varphi' \rvert$. The two can disagree. Data with
close latents can differ in many places. Data that differ by one element can
have very different fits, because a single displaced event time can make
another latent (fewer events, a different spacing) fit better. The analysis
tools report both.

## 2. Examples

### 2.1 The dihedral group on $E(5,16)$

Take $\mathbf x$ = `x..x..x...x..x..`, i.e. $E(5,16) = \{0, 3, 6, 10, 13\}$.

- $\mathcal T_2\mathbf x$ = `..x..x..x...x..x`.
- $\mathcal R\mathbf x = \mathbf x$: $E(5,16)$ is its own reflection.
- $\bar{\mathcal I}\mathbf x$ = `.xx.xx.xxx.xx.xx`, an element of
  $\mathcal E_{11,16}$.
- Over the 16 rotations $\mathcal T_r\mathbf x$, the evenness $1 - U$ stays
  equal to 1 while $S_{\mathbf w}$ takes every value from 5 to 9
  ($S_{\mathbf w} = 6$ for $r = 0$).

For $\{0, 3, 6, 10, 12\}$, the magnitudes $\lvert X[k] \rvert$ of
$\mathbf x$ and of $\mathcal R\mathbf x$ are the same, and those of
$\bar{\mathcal I}\mathbf x$ differ only at $k = 0$ (5 becomes 11).

The rotations $\mathcal T_{-n_i}$ that bring one event time $n_i$ to the
origin give $K$ data vectors; for $E(7,12)$ they are 7 distinct vectors.

### 2.2 Multiplication by a unit on $\mathbb Z_{12}$

The unit $u = 7$ satisfies $7 \cdot 7 = 49 \equiv 1 \pmod{12}$, so
$\mathcal M_7$ is its own inverse. It sends the contiguous set
$\{0, 1, \ldots, 6\}$ (evenness 0.072) to $\{0, 7, 2, 9, 4, 11, 6\}$, an
element of $\mathcal E_{7,12}$ (evenness 1.000). Conversely
$E(7,12) = \{0, 2, 3, 5, 7, 9, 10\}$ is sent to the contiguous set
$\{9, 10, 11, 0, 1, 2, 3\}$. Projecting first and multiplying afterwards
therefore does not give an element of $\mathcal E_{7,12}$: $\mathcal M_7$
does not commute with the projection. On $\mathbb Z_{16}$, every odd $u$ is a
unit, and $\mathcal M_u$ permutes the DFT magnitudes as
$\lvert X[k] \rvert \to \lvert X[uk] \rvert$.

### 2.3 One latent, three grids: $E(3, \cdot)$ on $N = 8, 12, 16$

Keep three evenly spaced event times, $\tau_i = iN/3$, and change only the
grid. The widget below starts at $N = 8$, $K = 3$; change $N$ to 12, then 16.

| $N$ | data (offset 0) | gaps | RMS residual (steps) |
|---|---|---|---|
| 8 | {0, 3, 5} | 3-2-3 | 0.272 |
| 12 | {0, 4, 8} | 4-4-4 | 0 |
| 16 | {0, 5, 11} | 5-6-5 | 0.272 |

Only $N = 12$ is divisible by 3, and only there is the residual zero.

<ProjectionCircle :n="8" :k="3" />

### 2.4 Two latent changes on $N = 16$

- **Perturbation of one event time.** Moving the last event of $E(5,16)$ by
  one step gives $\{0, 3, 6, 10, 12\}$: swap distance 1, and the fitted
  offset moves from $\hat\varphi = 0$ to $\hat\varphi = -0.2$ step.
- **Change of $K$.** Over all relative rotations, $E(K,16)$ and
  $E(K+1,16)$ share at most 1, 2, 3, 3 and 4 steps for $K = 3, 4, 5, 6, 7$;
  $E(4,16)$ and $E(5,16)$, for instance, share at most 2 of their steps. No
  rotation of $E(K+1,16)$ contains $E(K,16)$ for $2 \le K \le 13$. Adding
  one event to the latent is not adding one element to the data.

## 3. Algorithms

The inverse question, *which transformation relates two data vectors*, is an
estimation problem. For the rotation between $\mathbf x$ and $\mathbf y$ in
$\mathcal B_{N,K}$, the norms do not depend on $r$, so

$$
\hat r = \arg\min_{r \in \mathbb Z_N} \lVert \mathbf x - \mathcal T_r\mathbf y \rVert^2
= \arg\max_{r \in \mathbb Z_N} \sum_{n=0}^{N-1} x[n]\, y[n - r],
$$

the peak of the circular cross-correlation. It can be computed directly, as
the library does (`rotation_offset`, `is_rotation`, by comparing the $N$
rotations), or through the DFT, the cross-correlation being the inverse DFT
of $X[k]\, Y^*[k]$. Adding $\mathcal R$ to the search gives the dihedral
equivalence, and the lexicographically largest rotation (`necklace`) is a
canonical representative of the rotation class.

## 4. Link with music theory

| mathematical map | in pitch ($N = 12$) | in time ($N = 16$) |
|---|---|---|
| rotation $\mathcal T_r$ | transposition by $r$ semitones | metric displacement by $r$ steps |
| reflection $\mathcal R$ | inversion (major triad ↔ minor triad) | retrograde |
| $\mathcal T_r\mathcal R$ | inversion about an axis | retrograde starting elsewhere |
| $\mathcal T_{-n_i}$ on $E(7,12)$ | the seven modes of the diatonic collection | the rotations of a timeline starting on each of its onsets |
| complement $\bar{\mathcal I}$ | diatonic ↔ pentatonic ($E(7,12)$ ↔ $E(5,12)$) | a rhythm ↔ its rests, the "negative" of a groove, often given to a second instrument |
| multiplication $\mathcal M_7$ | chromatic order ↔ circle-of-fifths order | |
| drift of the offset $\varphi$ | modulation around the circle of fifths (chapter 2) | slow drift between rotations of a timeline |
| perturbation of one $\tau_i$ | | displacing one note: bossa-nova bass drum → son clave |
| change of $N$ | | the same three events as a tresillo in a binary metre ($N = 8$, 16) or as an even triplet in a ternary one ($N = 12$) |
| change of $K$, non-integer $N/K$ | | polyrhythm: two latents with different $K$ on the same grid |

Examples of the dictionary: $\mathcal M_7$ sends C D♭ D E♭ E F G♭ to the
G major scale; the bossa-nova pattern $E(5,16)$ is its own retrograde.
Variation, development and modulation, in composition, consist largely in
applying such maps to an existing pattern, to the data or to its latent.

## In code

```python
import numpy as np
from latentgrid import as_pattern, rotate, reflect, complement, onsets, from_onsets, to_string

x = as_pattern("x..x..x...x..x..")
to_string(rotate(x, 2))      # '..x..x..x...x..x'
to_string(reflect(x))        # 'x..x..x...x..x..': E(5,16) is its own reflection
to_string(complement(x))     # '.xx.xx.xxx.xx.xx'

c = from_onsets(range(7), 12)                       # {0, ..., 6}
sorted(int(n) for n in (7 * onsets(c)) % 12)        # [0, 2, 4, 6, 7, 9, 11]: multiplication by 7
```
