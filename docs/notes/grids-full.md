# Two grids — detailed notes

Music discretises two continuous quantities, frequency and time. In both cases
the discretisation is periodic, so the continuous axis is a circle and the
grid is a quotient of the lattice $\mathbb Z$. This chapter states the two
grids as one instance of the model of chapter 1; the musical names come in the
last section.

## 1. Model

### 1.1 Two circles

**Log-frequency.** Let $f > 0$ be a frequency and $f_0 > 0$ a reference. With
$N$ steps per doubling of frequency, the coordinate

$$
u(f; f_0) \triangleq N \log_2 \frac{f}{f_0}
$$

turns ratios into differences: $f \mapsto 2f$ adds exactly $N$ to $u$, for
every $f$. Identifying $u$ and $u + N$ (frequencies in ratio 2 are treated as
equivalent) wraps the real line onto the circle $\mathbb R / N\mathbb Z$.

**Time.** Let $t$ be a time in seconds, $t_0$ an origin and $\Delta > 0$ a step
duration. The coordinate

$$
u(t; t_0, \Delta) \triangleq \frac{t - t_0}{\Delta}
$$

counts steps. When the material repeats every $N$ steps, $u$ and $u + N$ are
identified, and the time axis is again the circle $\mathbb R / N\mathbb Z$.

### 1.2 Projection onto the quotient lattice

A latent signal is a set of $K$ real values (frequencies $f_i$, or event
times $t_i$), $i = 0, \ldots, K - 1$, mapped to the circle by $u_i = u(f_i)$ or
$u_i = u(t_i)$. Its parameters are
$\boldsymbol\theta = [f_0]$ for frequency and
$\boldsymbol\theta = [t_0,\ \Delta]^{T}$ for time, with the period $N$. Each
value is projected onto the lattice (chapter 2), then reduced modulo $N$:

$$
n_i = P_{\mathbb Z}(u_i) \bmod N \in \mathbb Z_N = \mathbb Z / N\mathbb Z,
\qquad
\varepsilon_i = u_i - P_{\mathbb Z}(u_i) \in \big[-\tfrac12, \tfrac12\big) .
$$

The residual $\varepsilon_i$ is in steps of the grid. In frequency, $1200\, \varepsilon_i / N$
expresses it, for any $N$, in hundredths of a step of the grid $N = 12$ (the
unit is named in section 4).

### 1.3 Data: binary vectors on $\mathbb Z_N$

The observed data are the indicator vector of the projected values,

$$
\mathbf x = [x[0], \ldots, x[N-1]]^{T} \in \{0, 1\}^N,
\qquad
x[n] = \begin{cases} 1 & \text{if } n \in \{n_0, \ldots, n_{K-1}\}, \\ 0 & \text{otherwise,} \end{cases}
$$

read cyclically ($x[n + N] = x[n]$). Both axes give the same object, so every
tool of the following chapters (projection, evenness, DFT, distances,
symmetries) applies to both. A change of origin ($f_0$ or $t_0$) by $m$ steps
translates the data, $x[n] \mapsto x[n - m]$. The two axes differ in what is
invariant: on the time axis the origin $n = 0$ is distinguished and the order
of the $n_i$ matters; on the log-frequency axis the origin is arbitrary
(translation leaves the structure unchanged), but several $n_i$ may be
observed at the same time.

### 1.4 The number of steps is itself a projection

The period $N$ of the log-frequency grid is a choice. The model requires the
ratio 2 to map exactly onto $N$ steps; the next simplest ratio, $3/2$, maps to

$$
u_N = N \alpha, \qquad \alpha \triangleq \log_2 \tfrac32 = 0.58496\ldots,
$$

which is irrational, so it is never on the grid. It is projected,
$P_{\mathbb Z}(N\alpha)$, with residual

$$
\varepsilon_N = N\alpha - P_{\mathbb Z}(N\alpha) .
$$

Choosing $N$ is then an argmin: the smallest $N$ whose residual beats every
smaller grid,

$$
\lvert \varepsilon_N \rvert < \min_{1 \le N' < N} \lvert \varepsilon_{N'} \rvert .
$$

A classical result of number theory (best rational approximations) says that
these record values of $N$ are exactly the denominators of the convergents of
the continued fraction of $\alpha$.

## 2. Examples

### 2.1 Choosing $N$

The continued fraction of $\alpha$ is

$$
\alpha = [0; 1, 1, 2, 2, 3, 1, 5, \ldots],
$$

with convergents $1, \tfrac12, \tfrac35, \tfrac{7}{12}, \tfrac{24}{41},
\tfrac{31}{53}, \ldots$ The residuals of the projection
$P_{\mathbb Z}(N\alpha)$, for a few $N$:

| $N$ | $N\alpha$ | $P_{\mathbb Z}(N\alpha)$ | $\varepsilon_N$ (steps) | $1200\,\varepsilon_N/N$ | record |
|---|---|---|---|---|---|
| 1 | 0.5850 | 1 | −0.4150 | −498.04 | yes |
| 2 | 1.1699 | 1 | 0.1699 | 101.96 | yes |
| 3 | 1.7549 | 2 | −0.2451 | −98.04 | |
| 5 | 2.9248 | 3 | −0.0752 | −18.04 | yes |
| 7 | 4.0947 | 4 | 0.0947 | 16.24 | |
| **12** | **7.0196** | **7** | **0.0196** | **1.96** | **yes** |
| 17 | 9.9444 | 10 | −0.0556 | −3.93 | |
| 19 | 11.1143 | 11 | 0.1143 | 7.22 | |
| 24 | 14.0391 | 14 | 0.0391 | 1.96 | |
| 29 | 16.9639 | 17 | −0.0361 | −1.49 | |
| 31 | 18.1338 | 18 | 0.1338 | 5.18 | |
| 41 | 23.9835 | 24 | −0.0165 | −0.48 | yes |
| 53 | 31.0030 | 31 | 0.0030 | 0.07 | yes |

Scanning every $N$ from 1 to 59, the records are $N = 1, 2, 5, 12, 41, 53$,
the convergent denominators. With $N = 12$ the ratio $3/2$ is projected onto 7
steps: $2^{7/12} = 1.4983$, a residual of $0.0196$ step ($1.96$ hundredths of
a step). $N = 12$ is the first grid with a residual below $1/50$ of a step;
the next records, 41 and 53, need many more points per period. The rest of the
site uses $N = 12$ on the log-frequency axis.

### 2.2 Projecting three frequencies

Take three frequencies in ratio $4 : 5 : 6$, with $f_0$ the lowest. On the grid
$N = 12$:

| ratio $f_i / f_0$ | $u_i = 12 \log_2(f_i/f_0)$ | $n_i = P_{\mathbb Z}(u_i)$ | $\varepsilon_i$ (steps) |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 5/4 | 3.8631 | 4 | −0.1369 |
| 3/2 | 7.0196 | 7 | 0.0196 |

The data are $\{0, 4, 7\} \subset \mathbb Z_{12}$, `x...x..x....`. The
residuals are what the grid cannot represent: the ratio $5/4$ is $0.137$ step
below its grid point.

### 2.3 Projecting event times

Take $N = 16$ steps of $\Delta = 0.125$ s (section 4 relates $\Delta$ to a
tempo) and $t_0 = 0$. Five event times, $t_i = 0.01, 0.37, 0.76, 1.24, 1.51$ s,
give $u_i = 0.08, 2.96, 6.08, 9.92, 12.08$, projected onto
$\{0, 3, 6, 10, 12\} \subset \mathbb Z_{16}$ with residuals
$0.08, -0.04, 0.08, -0.08, 0.08$ step. The data are `x..x..x...x.x...`;
the residuals are the timing that the grid discards (chapter 13 estimates
$t_0$ and $\Delta$ from real files).

### 2.4 One object on both axes

| $N$ | set $\subset \mathbb Z_N$ | $\mathbf x$ as a string |
|---|---|---|
| 12 | {0, 2, 4, 5, 7, 9, 11} | `x.x.xx.x.x.x` |
| 12 | {0, 4, 7} | `x...x..x....` |
| 16 | {0, 4, 8, 12} | `x...x...x...x...` |
| 16 | {0, 3, 6, 10, 12} | `x..x..x...x.x...` |

The same theorem about $\mathbb Z_N$ says something about both axes at once:
this is the first benefit of the signal view.

## 3. Algorithms

The records of section 1.4 can be found without scanning every $N$: the
continued-fraction expansion of $\alpha$ (Euclid's algorithm applied to a real
number, $a_\ell = \lfloor r_\ell \rfloor$, $r_{\ell+1} = 1/(r_\ell - a_\ell)$)
gives the partial quotients $[0; 1, 1, 2, 2, 3, 1, 5, \ldots]$, and the
convergents $p_\ell / q_\ell$ follow from the recursion
$q_\ell = a_\ell q_{\ell-1} + q_{\ell-2}$ (and the same for $p_\ell$). The
denominators $q_\ell = 1, 2, 5, 12, 41, 53, \ldots$ are the record grids, and
the numerators $p_\ell = 1, 1, 3, 7, 24, 31, \ldots$ are
$P_{\mathbb Z}(q_\ell \alpha)$.

## 4. Link with music theory

| mathematical object | known as |
|---|---|
| ratio 2, $u \mapsto u + N$ | octave; octave equivalence |
| ratio $3/2$ | perfect fifth |
| ratio $5/4$ | (just) major third |
| log-frequency circle $\mathbb R / 12\mathbb Z$ | pitch-class circle |
| $N = 12$ steps per ratio 2 | twelve-tone equal temperament; one step = a semitone |
| $1200\, \varepsilon / N$ | the residual in **cents** (hundredths of a semitone) |
| $P_{\mathbb Z}(12\alpha) = 7$, residual $1.96$ cents | the equal-tempered fifth (7 semitones), about 2 cents flat |
| $N = 41$, $N = 53$ | finer equal temperaments, better fifths but impractical keyboards |
| $\mathbb Z_{12}$ with $f_0$ fixed | the pitch classes $0 = \mathrm C,\ 1 = \mathrm C\sharp/\mathrm D\flat,\ \ldots,\ 11 = \mathrm B$ |
| a subset of $\mathbb Z_{12}$ | a pitch-class set (a chord, a scale) |
| $\{0, 4, 7\}$, projection of $4 : 5 : 6$ | C major triad (the equal-tempered major third is about 14 cents sharp) |
| $\{0, 2, 4, 5, 7, 9, 11\} \subset \mathbb Z_{12}$ | C major scale |
| tempo $b$ beats per minute, $\Delta = 60 / (4b)$ s | sixteenth-note step (four steps per beat); $\Delta = 0.125$ s at 120 bpm |
| $N = 16$, $\mathbb Z_{16}$ | one bar of 4/4 in sixteenth notes |
| $N = 12$, $N = 8$, $N = 24$ on the time axis | 12/8 (or 4/4 with triplets), eighth notes, sixteenth-note triplets |
| a subset of $\mathbb Z_{16}$ | a rhythm pattern (the steps carrying an onset) |
| $\{0, 4, 8, 12\} \subset \mathbb Z_{16}$ | four on the floor |
| $\{0, 3, 6, 10, 12\} \subset \mathbb Z_{16}$ | son clave |
| residuals $\varepsilon_i$ on the time axis | micro-timing, the gap between a played rhythm and the quantised score |

::: tip Pitch and time are not quite symmetric
In time, position 0 (the downbeat) is special and the order of events matters
(metrical hierarchy, chapter 8). In pitch, the origin is arbitrary
(transposition) but simultaneity matters (chords). The grids are the same; the
listening is not.
:::

## In code

```python
import numpy as np
from latentgrid import project, to_string
from latentgrid.grid import quantize

u = 12 * np.log2([1, 5/4, 3/2])          # 0, 3.863, 7.020
quantize(u), u - quantize(u)             # [0 4 7], residuals [0, -0.137, 0.020]

p = project(np.array([0.01, 0.37, 0.76, 1.24, 1.51]) / 0.125, 16)
p.onsets, to_string(p.pattern)           # [0 3 6 10 12], 'x..x..x...x.x...'
```
