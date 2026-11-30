# Projection onto a lattice — detailed notes

Every chapter of this site is built in the same order: a **model** (a general,
signal-inspired framework), an **example**, the **algorithms** that compute it
when they exist, and only then the **link with music theory**. This chapter
sets the model that all the others use.

## 1. Model

### 1.1 Projecting a real value

Let $u$ be any real number. Its **projection onto the lattice** $\mathbb{Z}$ is
the closest integer,

$$
P_{\mathbb Z}(u) \triangleq \arg\min_{z \in \mathbb{Z}} \lvert u - z \rvert = \lfloor u \rceil
\qquad (\text{ties sent up}),
$$

and the **residual** is what the projection leaves behind,

$$
\varepsilon(u) = u - P_{\mathbb Z}(u) \in \big[-\tfrac12, \tfrac12\big) .
$$

The interval $[z - \tfrac12, z + \tfrac12)$ of all $u$ sent to $z$ is the
**Voronoi cell** of $z$. Four properties are used everywhere:

- **idempotence**: $P_{\mathbb Z}(P_{\mathbb Z}(u)) = P_{\mathbb Z}(u)$;
- **equivariance**: $P_{\mathbb Z}(u + m) = P_{\mathbb Z}(u) + m$ for every
  integer $m$ (shifting the input by a whole step shifts the output);
- **piecewise constancy**: $P_{\mathbb Z}$ is a staircase that jumps only at
  the half-integers, the borders of the cells;
- **bounded residual**: $\varepsilon$ is a sawtooth confined to $[-\tfrac12, \tfrac12)$.
  If $u$ is uniformly distributed over a cell, $\varepsilon$ is uniform with variance
  $\operatorname{var}(\varepsilon) = 1/12$, i.e. an RMS of $1/\sqrt{12} \approx 0.289$.

<ScalarProjection />

In signal-processing terms, $P_{\mathbb Z}$ is a **uniform quantiser** of
step 1 and $\varepsilon$ its **quantisation error**.

### 1.2 Vectors, circles, signals

- **Vectors.** For $\mathbf u \in \mathbb{R}^N$ the squared distance is a sum
  over components, so the projection onto $\mathbb{Z}^N$ is separable:
  $P_{\mathbb{Z}^N}(\mathbf u) = [P_{\mathbb Z}(u[0]), \ldots, P_{\mathbb Z}(u[N-1])]^{T}$.
- **Circles.** $P_{\mathbb Z}$ commutes with reduction modulo an integer $N$
  (equivariance), so it is well defined from the circle $\mathbb{R}/N\mathbb{Z}$
  onto $\mathbb{Z}_N = \mathbb{Z}/N\mathbb{Z}$.
- **Signals.** A latent signal $s(t;\boldsymbol\theta)$ becomes data in two
  steps: **sampling**, $s[n;\boldsymbol\theta] = s(n;\boldsymbol\theta)$, and
  **quantisation**, $P_{\mathbb Z}$ applied to the samples. This is the data
  model of chapter 1 with $\mathcal C = \mathbb Z^N$.

## 2. Example: a straight line

### 2.1 Projection of the samples

Take the line of slope $K/N$ (with $0 \le K \le N$) and offset $\varphi$,
sampled at $n = 0, \ldots, N$:

$$
s[n;\boldsymbol\theta] = \tfrac{K}{N}\,n + \varphi,
\qquad \boldsymbol\theta = [K/N,\ \varphi]^{T} .
$$

Project the samples onto $\mathbb{Z}$, which by separability is the same as
projecting the whole vector onto $\mathbb{Z}^{N+1}$:

$$
\hat{\mathbf c} = \arg\min_{\mathbf c \,\in\, \mathbb{Z}^{N+1}} \sum_{n=0}^{N} \big(c[n] - s[n;\boldsymbol\theta]\big)^2,
\qquad \hat c[n] = \big\lfloor \tfrac{K}{N}\,n + \varphi \big\rceil .
$$

The result is a **staircase**. Its first difference is the **data**, a binary
pattern:

$$
x[n] = \hat c[n] - \hat c[n-1], \qquad n = 1, \ldots, N,
$$

with $n = N$ identified with $n = 0$ on the circle $\mathbb{Z}_N$.

<LineProjection />

Three properties follow from the model alone:

- **binary**: the slope is at most 1, so each step is 0 or 1;
- **$K$ ones**: $\sum_{n=1}^{N} x[n] = \hat c[N] - \hat c[0] = K$;
- **two gap sizes**: between two consecutive ones the line rises by exactly
  1, which takes $N/K$ steps, and the projection turns this into
  $\lfloor N/K \rfloor$ or $\lceil N/K \rceil$.

The set $\{n : x[n] = 1\}$ is written $E(K, N)$. Changing $\varphi$ rotates
it, and up to rotation it does not depend on $\varphi$.

### 2.2 The same projection, read on the time axis

The staircase steps up at $n$ exactly when the line crosses a half-integer
$i + \tfrac12$ between $n - 1$ and $n$, that is at the projected **event
times**

$$
n_i = \big\lceil \tau_i \big\rceil, \qquad
\tau_i = \big(i + \tfrac12 - \varphi\big)\,\tfrac{N}{K}, \qquad i = 0, \ldots, K - 1 .
$$

The latent event times are $K$ **evenly spaced points** on the circle
$\mathbb{R}/N\mathbb{Z}$, $\tau_i = \varphi' + i\,N/K$ with
$\varphi' = (\tfrac12 - \varphi)\,N/K$. The data are therefore also their
projection onto $\mathbb{Z}_N$. Projecting them with $P_{\mathbb Z}$ (rounding
instead of the ceiling) gives the same pattern up to a rotation, with
residuals in the Voronoi cells:

<ProjectionCircle :n="16" :k="5" />

The orange polygon is regular (the event times before projection); the blue
one is deformed (after projection). When $K$ divides $N$ the two coincide and
every residual is zero; when it does not, the deformation cannot vanish. The
vertical reading (project the line, then differentiate) and the horizontal
one (project the event times) are two faces of the same problem.

### 2.3 A slow drift of the offset

Increase the offset $\varphi'$ of the event times continuously, and project
them with $P_{\mathbb Z}$. Each time one of the $\tau_i$ crosses a cell border,
exactly one element of the set moves by one step. With $N = 12$ and $K = 7$:

| $\varphi'$ | set $\subset \mathbb{Z}_{12}$ | element that moved |
|---|---|---|
| 0 | {0, 2, 3, 5, 7, 9, 10} | |
| 0.08 | {0, 2, **4**, 5, 7, 9, 10} | 3 → 4 |
| 0.22 | {0, 2, 4, 5, 7, 9, **11**} | 10 → 11 |
| 0.36 | {0, 2, 4, **6**, 7, 9, 11} | 5 → 6 |
| … | … | … |

The element that moves is each time the one at $+7$ from the previous one
($3 \to 10 \to 5$): the drift walks the 12 translates of the set along the
map $n \mapsto n + 7$, one element and one step at a time.

<ProjectionCircle :n="12" :k="7" mode="pitch" />

### 2.4 Event times that are not evenly spaced

The model accepts any latent. If the event times $\tau_i$ are not evenly
spaced (a random latent, chapter 10), two of them may fall into the same cell
and the data lose an element (a **collision**). Evenly spaced times with
$K \le N$ never collide, because consecutive times are at least one step
apart.

## 3. Algorithms

Several algorithms compute the projected line without writing the argmin:

- **Rounding** of each sample, $\lfloor \tfrac KN n + \varphi \rceil$:
  the closed form above.
- **Bresenham's algorithm**, from computer graphics, draws a line of slope
  $K/N$ on a pixel grid with integer additions only; its pixels are the
  staircase $\hat{\mathbf c}$.
- **Bjorklund's algorithm** builds the pattern by recursive grouping. Start
  with $K$ groups `[1]` and $N - K$ groups `[0]`, and repeatedly append one
  remainder group to each leading group until at most one remainder is left.
  For $K = 3$, $N = 8$:

  ```
  [1][1][1] [0][0][0][0][0]
  [10][10][10] [0][0]
  [100][100] [10]          ->  10010010
  ```

  Its steps follow Euclid's algorithm on $(8, 3)$: $8 = 2 \cdot 3 + 2$,
  $3 = 1 \cdot 2 + 1$, $2 = 2 \cdot 1$.

All three return the same pattern up to rotation. The library checks this for
every $K \le N \le 24$ and several $\varphi$, and checks Bjorklund against the
projection of evenly spaced event times for every $K \le N \le 32$.

## 4. Link with music theory

The same set $E(K, N)$ has names in music, depending on what the grid counts.

**Time.** With $N = 16$ steps in a 4/4 bar, $E(5,16) = \{0, 3, 6, 10, 13\}$
(gaps 3-3-4-3-3) is the **bossa-nova** bass drum. With $N = 8$, $E(3,8)$
(gaps 3-3-2) is the **tresillo** and $E(5,8)$ the **cinquillo**. That many
traditional rhythms are such projections is **Toussaint's observation**
(2005), who named them *Euclidean rhythms* after Bjorklund's algorithm.

**Pitch.** With $N = 12$ semitones, $E(7,12)$ (gaps 2-2-1-2-2-2-1) is the
**diatonic** collection (the white keys for $\varphi' = 0.22$), and $E(5,12)$
the **pentatonic** one. The drift of section 2.3 visits the 12 major keys in
the order of the **circle of fifths**: the sets of the table are, in order,
the collections of B♭ major, F major, C major and G major, and each step is a
modulation to a neighbouring key.

**Sequencers.** "Quantise" in a sequencer is $P_{\mathbb Z}$ applied to note
times; its residual is what a drummer's timing adds (chapter 13).

## In code

```python
from latentgrid import project, even_latent, to_string
from latentgrid.grid import staircase, line_pattern

staircase(5, 16)                 # c[n] = floor(5n/16 + 1/2), n = 0..16
to_string(line_pattern(5, 16))   # '..x..x..x...x..x'  (a rotation of E(5,16))

p = project(even_latent(5, 16, phase=0.0), 16)   # projection of evenly spaced points
to_string(p.pattern), p.residual, p.rms          # 'x..x..x...x..x..', residuals, 0.283
```
