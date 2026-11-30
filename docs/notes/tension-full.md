# Distances to evenness — detailed notes

Chapter 2 showed that projecting $K$ evenly spaced event times onto
$\mathbb{Z}_N$ gives the set $E(K,N)$ and its rotations. This chapter measures
how far observed data $\mathbf x$ are from that set. Each measure is a
distance, or a residual, between the data and a reference set of the model.
They are proposals for quantifying tension, not established laws of
perception: each one captures one aspect and misses others.

## 1. Model

### 1.1 Data and reference set

The data are a binary vector $\mathbf x \in \mathcal B_{N,K}$ with $K$ ones, at
the sorted event times

$$
0 \le n_0 < n_1 < \cdots < n_{K-1} \le N - 1,
\qquad x[n_i] = 1 .
$$

The **reference set** $\mathcal E_{K,N} \subset \mathcal B_{N,K}$ is the set of
all projections of evenly spaced event times
$\tau_i = \varphi + iN/K$, $i = 0, \ldots, K-1$, over all offsets $\varphi$:
by chapter 2, the rotations of $E(K,N)$. On the circle the distance between
two steps is

$$
\lvert u \rvert_N \triangleq \min_{z \in \mathbb Z} \lvert u - zN \rvert .
$$

Four quantities compare $\mathbf x$ with $\mathcal E_{K,N}$, or with a fixed
metric reference.

### 1.2 Fourier unevenness

With $X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j2\pi kn/N}$, the magnitude of the
coefficient of index $k = K$ is maximal on $\mathcal E_{K,N}$ (chapter 7).
Define

$$
U(\mathbf x) \triangleq 1 - \frac{\lvert X[K] \rvert}{\max_{\mathbf c \in \mathcal B_{N,K}} \lvert C[K] \rvert} \in [0, 1] .
$$

$U(\mathbf x) = 0$ exactly when $\mathbf x \in \mathcal E_{K,N}$. The quantity
$1 - U$ is the evenness of chapter 7.

### 1.3 Swap distance: a transport onto the reference set

Between two vectors $\mathbf x, \mathbf y \in \mathcal B_{N,K}$ with sorted
event times $n_i$ and $m_i$, the **swap distance** is the cost of the cheapest
transport of the ones of $\mathbf x$ onto those of $\mathbf y$, each move of
one step costing 1:

$$
d(\mathbf x, \mathbf y) \triangleq \min_{\pi} \sum_{i=0}^{K-1} \lvert n_i - m_{\pi(i)} \rvert_N ,
$$

the minimum running over the bijections $\pi$ of $\{0, \ldots, K-1\}$. On the
circle an optimal $\pi$ is a cyclic shift of the sorted order,
$\pi(i) = (i + s) \bmod K$, so only $K$ assignments need to be compared. The
distance to evenness is the distance to the reference set,

$$
D(\mathbf x) \triangleq \min_{\mathbf c \in \mathcal E_{K,N}} d(\mathbf x, \mathbf c),
\qquad
\hat{\mathbf c} = \arg\min_{\mathbf c \in \mathcal E_{K,N}} d(\mathbf x, \mathbf c),
$$

a projection of $\mathbf x$ onto $\mathcal E_{K,N}$ for the transport cost. It
is an integer: the number of one-step moves that turn $\mathbf x$ into a
rotation of $E(K,N)$.

### 1.4 Latent residual: least-squares fit of the offset

Model the event times as evenly spaced event times plus a residual,

$$
n_i = \varphi + i\,\frac NK + \varepsilon_i, \qquad i = 0, \ldots, K-1 ,
$$

and estimate the offset by least squares:

$$
\hat\varphi = \arg\min_{\varphi} \sum_{i=0}^{K-1} \Big(n_i - \varphi - i\frac NK\Big)^2
= \frac1K \sum_{i=0}^{K-1} \Big(n_i - i\frac NK\Big)
= \frac1K \sum_{i=0}^{K-1} n_i - \frac{(K-1)N}{2K} .
$$

The residuals and their RMS value, in steps, are

$$
\varepsilon_i = n_i - \hat\varphi - i\frac NK, \qquad
\rho(\mathbf x) \triangleq \Big(\frac1K \sum_{i=0}^{K-1} \varepsilon_i^2\Big)^{1/2},
\qquad \sum_{i=0}^{K-1} \varepsilon_i = 0 .
$$

Starting the labelling at another event time adds the constant $sN/K$ to
every $n_i - iN/K$ (with $n_i + N$ for the event times that wrap around), so
$\hat\varphi$ shifts and the $\varepsilon_i$ do not change. For $\mathbf x \in \mathcal E_{K,N}$,
$\rho$ is zero only when $K$ divides $N$. Otherwise it is positive and
at most the RMS residual of the projection of chapter 2. In that case it
measures how badly the ratio $N/K$ fits the lattice, a residual that depends
only on $K$ and $N$.

### 1.5 Metric weights and a weighted syncopation functional

The three measures above are invariant under rotation: they ignore the origin
$n = 0$. A **metric reference** fixes it. Split the period $N$ level by level
into factors $d_1, \ldots, d_L$ with $d_1 \cdots d_L = N$, set
$N_0 = N$ and $N_\ell = N_{\ell-1}/d_\ell$, and give each step the weight of
the coarsest level on which it falls:

$$
w[n] \triangleq -\min\{\ell \ge 0 : N_\ell \text{ divides } n\} .
$$

For $N = 16$ and $d_\ell = 2$ for all four levels,

$$
\mathbf w = [0, -4, -3, -4, -2, -4, -3, -4, -1, -4, -3, -4, -2, -4, -3, -4]^{T} .
$$

Let $\mathcal G_i = \{n_i + 1, \ldots, n_{i+1} - 1\}$ (modulo $N$, with
$n_K = n_0 + N$) be the empty steps after event $i$. The **weighted
syncopation functional** adds, for each event, how much stronger the
strongest empty step after it is:

$$
S_{\mathbf w}(\mathbf x) \triangleq \sum_{i=0}^{K-1}
\Big[\max_{m \in \mathcal G_i} w[m] - w[n_i]\Big]_+ ,
\qquad [u]_+ = \max(u, 0),
$$

with the convention that an empty $\mathcal G_i$ contributes 0. It is zero
when no event is followed by silence on a stronger step.

### 1.6 Projection onto a target set

Distances to a reference set lead to projections onto it. Let
$\mathcal A, \mathcal B \subset \mathbb Z_N$ with
$\lvert \mathcal A \rvert \ge \lvert \mathcal B \rvert$. The **nearest-point
motion** of $\mathcal A$ onto $\mathcal B$ is

$$
\hat f = \arg\min_{f : \mathcal A \to \mathcal B \text{ onto}}
\sum_{a \in \mathcal A} \lvert a - f(a) \rvert_N ,
\qquad
\Delta(\mathcal A, \mathcal B) \triangleq \sum_{a \in \mathcal A} \lvert a - \hat f(a) \rvert_N .
$$

Without the constraint that every point of $\mathcal B$ is reached, the
problem splits into one projection per element,
$\hat f(a) = P_{\mathcal B}(a) = \arg\min_{b \in \mathcal B} \lvert a - b \rvert_N$,
an argmin over a set as in [chapter 14](/guide/projections). The cost
$\Delta(\mathcal A, \mathcal B)$ is the residual of that projection.

## 2. Examples

### 2.1 The measures on sixteen-step patterns

Computed with `latentgrid` on $N = 16$, with the weights $\mathbf w$ above.
The last column is $1 - U(\mathbf x)$.

| data $\mathbf x$ | event times | $K$ | $1 - U$ | $D$ | $\rho$ (steps) | $S_{\mathbf w}$ |
|---|---|---|---|---|---|---|
| `x...x...x...x...` | {0, 4, 8, 12} | 4 | 1.000 | 0 | 0.00 | 0 |
| `x..x..x.x..x..x.` | {0, 3, 6, 8, 11, 14} | 6 | 1.000 | 0 | 0.27 | 4 |
| `x..x..x...x..x..` | {0, 3, 6, 10, 13} | 5 | 1.000 | 0 | 0.28 | 6 |
| `x..x..x...x.x...` | {0, 3, 6, 10, 12} | 5 | 0.848 | 1 | 0.40 | 4 |
| `x..x...x..x.x...` | {0, 3, 7, 10, 12} | 5 | 0.710 | 1 | 0.49 | 5 |
| `x...x.x...x.x...` | {0, 4, 6, 10, 12} | 5 | 0.566 | 2 | 0.57 | 2 |
| `..x...x...x...x.` | {2, 6, 10, 14} | 4 | 1.000 | 0 | 0.00 | 7 |
| `xxxxx...........` | {0, 1, 2, 3, 4} | 5 | 0.277 | 12 | 3.11 | 1 |

Three observations.

- **One move from evenness.** $\{0, 3, 6, 10, 12\}$ is
  $E(5,16) = \{0, 3, 6, 10, 13\}$ with its last event time moved by one step,
  from 13 to 12: $D = 1$, and $\hat{\mathbf c}$ is `x..x..x...x..x..`. The
  latent is the same set of five evenly spaced event times; the data are its
  projection, then displaced locally.
- **$\rho$ is not zero on the reference set.** For $E(5,16)$, $D = 0$ and
  $U = 0$, but $\rho = 0.28$ step, because 5 does not divide 16. For
  $E(4,16)$, 4 divides 16 and $\rho = 0$.
- **Rotation-invariant measures and $S_{\mathbf w}$ measure different
  things.** $\{2, 6, 10, 14\}$ is in $\mathcal E_{4,16}$ ($U = 0$, $\rho = 0$)
  and has the largest $S_{\mathbf w}$ of the table, 7. $\{0, 1, 2, 3, 4\}$
  is the farthest from evenness ($D = 12$, $\rho = 3.11$) and has
  $S_{\mathbf w} = 1$. Tension then has at least two axes. One is internal to
  the data: the distance to $\mathcal E_{K,N}$. The other is relative to the
  origin: the distance to the strong steps of $\mathbf w$.

### 2.2 Nearest-point motion of $\{7, 11, 2, 5\}$ onto $\{0, 4, 7\}$

Take $N = 12$, $\mathcal A = \{7, 11, 2, 5\}$ and
$\mathcal B = \{0, 4, 7\}$. The library returns $\Delta = 4$, with the
following $\hat f$:

| $a \in \mathcal A$ | $\hat f(a)$ | signed move (steps) |
|---|---|---|
| 7 | 7 | 0 |
| 11 | 0 | +1 |
| 2 | 0 (or 4, same cost) | ∓2 |
| 5 | 4 | −1 |

Here the unconstrained projection $P_{\mathcal B}$ already reaches every
point of $\mathcal B$, so the two problems of section 1.6 have the same
solution. The pair $\{11, 5\}$ has gap $6 = N/2$: it splits $\mathbb{Z}_{12}$
into two halves and is its own translate by 6. Its two elements move by one
step in opposite directions. The total
$\Delta = 0 + 1 + 2 + 1 = 4$ is the residual of the projection of
$\mathcal A$ onto $\mathcal B$.

## 3. Algorithms

- **$U$**: one DFT coefficient, $X[K]$, and the same coefficient for
  $E(K,N)$, which attains the maximum (chapter 7).
- **$D$**: exhaustive search over the $N$ rotations $\mathbf c$ of $E(K,N)$
  and, for each, the $K$ cyclic shifts $s$ of the assignment, at a cost of
  order $NK^2$ operations.
- **$\hat\varphi$, $\rho$**: the closed form of section 1.4, a mean and an
  RMS value.
- **$S_{\mathbf w}$**: one pass over the $K$ events, each scanning its empty
  steps $\mathcal G_i$.
- **$\hat f$**: the library enumerates the maps from the larger set onto the
  smaller one ($\lvert\mathcal B\rvert^{\lvert\mathcal A\rvert}$ candidates,
  81 here), which is cheap for sets of a few elements.

## 4. Link with music theory

**Syncopation.** $S_{\mathbf w}$ is the cyclic version of the syncopation
measure of **Longuet-Higgins and Lee** (1984), whose metric hierarchy is the
vector $\mathbf w$: 0 for the downbeat, $-1$ for the half bar, $-2$ for the
beats, $-3$ for the eighth notes, $-4$ for the sixteenth notes of a 4/4 bar.
In music, *syncopation* is a note on a weak position that is held over, or
followed by a rest on, the next stronger position. The functional is one
proposed way to measure it.

**Swap distance.** $d$ is **Toussaint's** swap distance between rhythms (a
swap exchanges an onset with an adjacent rest).

**The rows of the table**, in traditional terms:

| event times on $\mathbb Z_{16}$ | known as |
|---|---|
| {0, 4, 8, 12} | four on the floor |
| {0, 3, 6, 8, 11, 14} | tresillo (twice) |
| {0, 3, 6, 10, 13} | bossa-nova bass drum |
| {0, 3, 6, 10, 12} | son clave (3-2) |
| {0, 3, 7, 10, 12} | rumba clave |
| {0, 4, 6, 10, 12} | shiko |
| {2, 6, 10, 14} | off-beat eighth notes |
| {0, 1, 2, 3, 4} | a cluster |

So the son clave is the bossa-nova pattern with one note displaced by a
sixteenth.

**Resolution.** In $\mathbb Z_{12}$, $\mathcal A = \{7, 11, 2, 5\}$ is the
**dominant seventh chord** G B D F, $\mathcal B = \{0, 4, 7\}$ the **C major
triad**, and the nearest-point motion of section 2.2 is the **resolution
V7 → I**. The pair $\{11, 5\}$ is the **tritone** B–F, traditionally the most
unstable interval, whose two notes resolve by semitone in contrary motion
(B → C, F → E). **Tymoczko's geometry of voice leading** formalises this
view: the voice-leading distance is $\Delta$. Sets that are nearly even are
connected to many other sets by small motions, which is one proposed
explanation of the preference of tonal harmony for nearly even chords.

## In code

```python
from latentgrid import as_pattern, evenness, fit_even, syncopation, metric_weights
from latentgrid.pattern import nearest_maximally_even
from latentgrid.pitch import voice_leading

x = as_pattern("x..x..x...x.x...")
evenness(x), fit_even(x).rms, syncopation(x)   # 1 - U = 0.848, rho = 0.40, S_w = 4
nearest_maximally_even(x)     # (array of 'x..x..x...x..x..', 1): D = 1
metric_weights(16)            # w = [0, -4, -3, -4, -2, ...]
voice_leading([7, 11, 2, 5], [0, 4, 7])   # (4, [(2, 0), (5, 4), (7, 7), (11, 0)])
```
