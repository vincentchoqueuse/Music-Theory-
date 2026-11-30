# Several lines on one grid — detailed notes

Chapter 2 projected one line onto the lattice. Music usually superposes
several: several voices on the same time grid, or several notes in the same
octave. This chapter follows the same order: model, example, algorithm,
music.

## 1. Model

Take $V$ lines on the same grid $n = 0, \ldots, N$, each with its own slope
and offset,

$$
s_v[n;\boldsymbol\theta_v] = \tfrac{K_v}{N}\,n + \varphi_v,
\qquad \boldsymbol\theta_v = [K_v/N,\ \varphi_v]^{T}, \qquad v = 1, \ldots, V,
$$

and project each of them onto $\mathbb{Z}$ as in chapter 2. Voice $v$ is the
data $\mathbf x_v$, a rotation of $E(K_v, N)$.

**What the model fixes and what it leaves free.**

- The **slope** $K_v/N$ fixes the number of ones and the two gap sizes
  $\lfloor N/K_v \rfloor$, $\lceil N/K_v \rceil$.
- The **offset** $\varphi_v$ fixes only a rotation. Between two voices $u$ and
  $v$, the difference $\varphi_u - \varphi_v$ fixes their **relative
  rotation**: this is the only freedom left once the slopes are chosen.

**How two voices meet.** Two voices coincide on
$\mathbf x_u^{T}\mathbf x_v = \sum_n x_u[n]\,x_v[n]$ steps. If their ones were
placed at random, the expected number would be $K_u K_v / N$. The model shows
that this count is not random. With $\varphi = 0$ for both lines, on $N = 16$:

| $K$ | projected line of slope $K/16$ | coincidences with $K = 4$ | random placement |
|---|---|---|---|
| 2 | `...x.......x....` | 0 | 0.5 |
| 3 | `..x....x.....x..` | 1 | 0.75 |
| 5 | `.x..x..x...x..x.` | 1 | 1.25 |
| 6 | `.x.x..x..x.x..x.` | 2 | 1.5 |
| 7 | `.x.x.x.x..x.x.x.` | 2 | 1.75 |
| 8 | `x.x.x.x.x.x.x.x.` | 0 | 2 |

Coincidences are a matter of relative offset: changing $\varphi$ for one of
the two lines moves them from 0 to their maximum. Chapter 11 turns this count
into an inner product and splits it frequency by frequency.

**Two slopes and one period.** Voice $v$ repeats every $N/\gcd(K_v, N)$
steps, and the superposition repeats every $N$ steps. Inside the bar, two
pulses of periods $N/K_u$ and $N/K_v$ drift against each other and realign at
the end of the bar.

## 2. Example: four lines on sixteen steps

Each row below is one line, set by its number of ones $K_v$ (the slope) and a
rotation (the offset). The default superposes $K = 4$; $K = 2$ rotated by 4;
$K = 5$; and $K = 7$.

<EuclidSequencer />

Things to try:

- Set a row to $K = 6$: its pattern is the line of slope $3/8$ drawn twice,
  $E(6,16) = E(3,8) \times 2$, because $\gcd(6, 16) = 2$.
- Third row, $K = 5$: rotation 0 gives `x..x..x..x..x...` (the long gap at the
  end); rotation 10 gives `x..x..x...x..x..`, the projected line with
  $\varphi = 0$. Each rotation moves the long gap.
- Fourth row with $K = 7$ or $K = 9$ against $K = 4$: two incommensurate
  pulses drifting against each other within the bar.

**Rotation is not neutral in time.** $E(K, N)$ is defined up to rotation, but
time has an origin, the first step of the bar. The rotations of
`x..x..x...x..x..` that start on an onset are five distinct patterns relative
to that origin. Chapter 8 measures how far each one sits from the strong
steps; chapter 9 treats rotation as a transformation of the offset
$\varphi$.

## 3. Algorithm

Nothing new: each voice is computed by any of the algorithms of chapter 2
(rounding, Bresenham, Bjorklund). The sequencer above uses Bjorklund's
pattern rotated by the chosen amount. The library checks that every
projected line is a rotation of Bjorklund's pattern.

## 4. Link with music theory

**Rhythms.** Godfried Toussaint (2005) observed that many traditional rhythms
are single projected lines $E(K, N)$, and named them *Euclidean rhythms* after
Bjorklund's algorithm:

| $E(K,N)$ | pattern (up to rotation) | known as |
|---|---|---|
| $E(3,8)$ | `x..x..x.` | tresillo (Cuba, and much of pop music) |
| $E(5,8)$ | `x.xx.xx.` | cinquillo (Cuba) |
| $E(4,9)$ | `x.x.x.x..` | aksak rhythm (Turkey) |
| $E(7,12)$ | `x.xx.x.xx.x.` | West-African bell pattern |
| $E(5,16)$ | `x..x..x...x..x..` | bossa-nova bass drum |

**Several lines.** The superposition of section 1 is what drummers and
sequencer users call a groove or a polyrhythm. $E(4,16)$ is the
"four-on-the-floor" kick, and $E(2,16)$ rotated by 4 the backbeat snare. Two
lines of slopes $3/8$ and $2/8$, or $3/12$ and $4/12$, are the classic
**3-against-2** and **3-against-4** polyrhythms. Drum machines with a
"Euclidean" mode let one choose exactly $K$ and the rotation for each voice.

## In code

```python
from latentgrid import bjorklund, maximally_even, is_rotation, to_string
from latentgrid.grid import line_pattern

a, b = line_pattern(4, 16), line_pattern(7, 16)       # two projected lines
int((a & b).sum())                                     # coincidences: 2
is_rotation(line_pattern(5, 16), bjorklund(5, 16))     # True
```
