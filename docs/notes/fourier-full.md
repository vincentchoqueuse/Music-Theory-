# The Fourier view — detailed notes

A pattern is a signal on $\mathbb Z_N$, so it has a discrete Fourier
transform. The DFT turns the geometric notion of evenness into the energy of
the pattern in one subspace. The traditional names come in the last section.

## 1. Model

### 1.1 DFT of a pattern

Let $\mathbf x \in \{0, 1\}^N$ be a pattern with $K$ ones at
$n_0, \ldots, n_{K-1}$. Its DFT is

$$
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j 2\pi k n / N} = \sum_{i=0}^{K-1} e^{-j 2\pi k n_i / N},
\qquad k = 0, \ldots, N - 1 .
$$

Each element contributes a unit vector at angle $-2\pi k n_i / N$, and $X[k]$
is their sum. $X[0] = K$, and $\lvert X[k] \rvert = \lvert X[N-k] \rvert$
because $\mathbf x$ is real, so the indices $0 \le k \le N/2$ carry all the
magnitudes. The definition applies unchanged to a weighted pattern
$x[n] \ge 0$.

$\lvert X[k] \rvert \le K$, with equality exactly when all the angles
coincide, $k n_i \equiv \text{const} \pmod N$, that is when the elements lie in
one coset of the subgroup $\{n : k n \equiv 0\}$ of $\mathbb Z_N$: a pattern of
period $N / \gcd(k, N)$. $\lvert X[k] \rvert$ is large when the angles
cluster, i.e. when the pattern is close to such a periodic pattern.

### 1.2 The subspace of frequency $k$

For $0 < k < N/2$, let $\mathbf H_k = [\mathbf c_k\ \ \mathbf s_k]$ with
$c_k[n] = \cos(2\pi k n / N)$ and $s_k[n] = \sin(2\pi k n / N)$, and let
$\mathbf P_k = \mathbf H_k (\mathbf H_k^{T} \mathbf H_k)^{-1} \mathbf H_k^{T}$
be the orthogonal projector onto its span. Since
$\mathbf H_k^{T}\mathbf H_k = \tfrac N2 \mathbf I_2$,

$$
\lVert \mathbf P_k \mathbf x \rVert^2 = \frac{2}{N}\, \lvert X[k] \rvert^2 ,
$$

(with $\mathbf H_k = \mathbf c_k$ and $\lVert \mathbf P_k \mathbf x \rVert^2 =
\lvert X[k] \rvert^2 / N$ when $k = N/2$). The magnitude $\lvert X[k] \rvert$
is, up to a constant, the norm of the projection of the pattern onto the
subspace of frequency $k$.

### 1.3 Evenness is the energy at frequency $K$

At frequency $k = K$, the evenly spaced latent points
$\tau_i = \varphi + i N / K$ of chapter 2 all have the same angle,
$-2\pi K \varphi / N$, so their unit vectors add up to $K$. Projecting them
onto $\mathbb Z_N$ moves each point by its residual $\varepsilon_i$, which rotates its
vector by $2\pi K \varepsilon_i / N$; the sum shrinks, and it shrinks least when the
residuals are smallest. This is a theorem:

::: info Theorem (Amiot, 2007)
Among all $\mathbf x \in \mathcal B_{N,K}$ (binary vectors with $K$ ones),
$\lvert X[K] \rvert$, equivalently $\lVert \mathbf P_K \mathbf x \rVert$, is
maximal exactly for the rotations of $E(K, N)$.
:::

This gives a normalised **evenness** in $[0, 1]$,

$$
\eta(\mathbf x) \triangleq \frac{\lvert X[K] \rvert}{\max_{\mathbf c \in \mathcal B_{N,K}} \lvert C[K] \rvert}
= \frac{\lVert \mathbf P_K \mathbf x \rVert}{\max_{\mathbf c \in \mathcal B_{N,K}} \lVert \mathbf P_K \mathbf c \rVert},
$$

where $C[k]$ is the DFT of $\mathbf c$ and the maximum is attained by
$E(K, N)$. $\eta(\mathbf x) = 1$ exactly for the projected lines of chapter 2.

### 1.4 The phase estimates the offset

For the latent itself, $X[K] = K e^{-j 2\pi K \varphi / N}$, so the phase of
the data gives an estimator of the offset,

$$
\hat\varphi = -\frac{N}{2\pi K} \arg X[K] \pmod{N/K} .
$$

### 1.5 The permutation $n \mapsto 7n$ and $X[5]$ on $\mathbb Z_{12}$

On $N = 12$, multiplication by 7 is a bijection ($7 \cdot 7 \equiv 1$) and
$5 \cdot 7 \equiv -1 \pmod{12}$. An element $n = 7m$ has angle
$-2\pi \cdot 5 \cdot 7m / 12 = +2\pi m / 12$ in $X[5]$. The coefficient $X[5]$
therefore places each element at its position $m = 7n$ in the order of the
permutation $n \mapsto 7n$, and

$$
\hat m \triangleq \frac{12}{2\pi} \arg X[5]
$$

is the circular centre of mass of the pattern (or of a weighted pattern) in
that order. For $k = 1$ and $k = 5$, both coprime with 12, the maximisers of
$\lvert X[k] \rvert$ are arcs: contiguous in the original coordinate for
$k = 1$, contiguous after $n \mapsto 7n$ for $k = 5$.

## 2. Examples

### 2.1 Build a pattern

Click the dots to build a pattern. The orange bar is $\lvert X[K] \rvert$
where $K$ is the current number of ones; press "make it even" to see it reach
its maximum.

<PatternFourier :n="12" init="x.x.xx.x.x.x" />

<PatternFourier :n="16" init="x..x..x...x.x..." />

### 2.2 $\{0, 2, 4, 5, 7, 9, 11\} \subset \mathbb Z_{12}$

$\lvert X[7] \rvert = \lvert X[5] \rvert = 3.732$, the maximum over
$\mathcal B_{12,7}$ (checked by exhaustive search), so $\eta = 1$. The
positions $7n$ of its elements are $\{-1, 0, 1, \ldots, 5\}$ and
$\hat m = 2.000$, exactly the centre of the arc. Translating the set by $7s$
shifts every position by $s$; computed for $s = -3, \ldots, 3$, the centre is
$\hat m = s + 2$, i.e. $-1, 0, 1, 2, 3, 4, 5$.

### 2.3 $\{0, 4, 7\} \subset \mathbb Z_{12}$

| $k$ | maximiser of $\lvert X[k] \rvert$ over sets of $\mathbb Z_{12}$ |
|---|---|
| 1 | contiguous sets $\{0, 1, \ldots, K-1\}$ |
| 2 | $\{0, 6\}$ (period 6), and sets clustered around it |
| 3 | $\{0, 4, 8\}$ (period 4) |
| 4 | $\{0, 3, 6, 9\}$ (period 3) |
| 5 | sets contiguous after $n \mapsto 7n$, e.g. $\{0, 2, 4, 5, 7, 9, 11\}$ |
| 6 | $\{0, 2, 4, 6, 8, 10\}$ (period 2) |

The set $\{0, 4, 7\}$ has large $\lvert X[3] \rvert$, $\lvert X[4] \rvert$ and
$\lvert X[5] \rvert$ at once: $2.236$, $1.732$ and $1.932$, against maxima
$3$, $3$ and $2.732$ over $\mathcal B_{12,3}$. It is one step from
$\{0, 4, 8\}$, contains two elements of $\{1, 4, 7, 10\}$, and becomes the
nearly contiguous $\{0, 1, 4\}$ after $n \mapsto 7n$. Its evenness is
$\eta = 2.236 / 3 = 0.745$.

### 2.4 Patterns on $\mathbb Z_{16}$

On $N = 16$, the index $k$ measures periodicity of period $16 / k$ steps.

- $\{0, 4, 8, 12\}$: $\lvert X[k] \rvert = 4$ for $k = 0, 4, 8, 12$ and $0$
  elsewhere. All the energy is in subspaces whose period divides $N$.
- $E(5, 16) = \{0, 3, 6, 10, 13\}$: $\lvert X[5] \rvert = 4.262$, the
  maximum over $\mathcal B_{16,5}$ (exhaustive search), so $\eta = 1$. Its
  energy is at $k = 5$: a period of $16/5 = 3.2$ steps, which the grid cannot
  carry.
- $\{0, 3, 6, 10, 12\}$: $\lvert X[5] \rvert = 3.61$ and $\lvert X[8] \rvert
  = 3$, so $\eta = 0.848$: one element moved by one step from $E(5, 16)$
  ($13 \to 12$) lowers $\lvert X[5] \rvert$ from $4.262$ to $3.61$ and raises
  $\lvert X[8] \rvert$ (period 2) from $1$ to $3$.

## 3. Algorithms

- **FFT.** The $N$ coefficients $X[k]$ are computed by the fast Fourier
  transform in $O(N \log N)$ operations instead of $O(N^2)$.
- **The maximum in $\eta$ without search.** By Amiot's theorem the
  denominator, an argmax over the $\binom{N}{K}$ elements of
  $\mathcal B_{N,K}$, is attained by the projected line of chapter 2, so it is
  computed by one projection and one DFT coefficient. Exhaustive search
  confirms it for $(N, K) = (12, 3), (12, 5), (12, 7), (16, 5)$.
- **Offset estimator.** $\hat\varphi$ of section 1.4 needs one coefficient,
  $X[K]$, i.e. $K$ complex additions.

## 4. Link with music theory

| mathematical object | known as |
|---|---|
| Amiot's theorem, $\eta(\mathbf x) = 1$ | maximal evenness (Clough–Douthett) read in the DFT (Amiot); Euclidean rhythms, diatonic, pentatonic, whole-tone… collections |
| $\lvert X[k] \rvert$ on $\mathbb Z_{12}$, $k = 1, \ldots, 6$ | Quinn's "Fourier balances", the six **qualities** of a pitch-class set |
| $k = 1$ | chromaticity (chromatic cluster) |
| $k = 2$ | dyadicity, quartal colour (two clusters a tritone apart) |
| $k = 3$ | triadicity, hexatonic colour (augmented triad) |
| $k = 4$ | octatonicity (diminished seventh) |
| $k = 5$ | **diatonicity** (diatonic collection) |
| $k = 6$ | whole-tone quality |
| $\{0, 4, 7\}$ with large $\lvert X[3] \rvert, \lvert X[4] \rvert, \lvert X[5] \rvert$ | the major triad: close to the augmented triad, to a diminished seventh minus a note, and a dense part of the circle of fifths |
| the permutation $n \mapsto 7n$ | the **circle of fifths** |
| $\hat m = \tfrac{12}{2\pi}\arg X[5]$ | the fifths centroid of a pitch-class profile |
| translation by $7s$ of $\{0, 2, 4, 5, 7, 9, 11\}$, $\hat m = s + 2$ | a **key signature** with $s$ sharps ($s < 0$: flats); its centre is $s + 2$ fifths from C (D for the white keys) |
| $\{0, 4, 8, 12\} \subset \mathbb Z_{16}$, energy at $k = 4, 8, 12$ | four on the floor: pure pulse |
| $k = 2, 4, 8$ on $\mathbb Z_{16}$ | half-bar, quarter-note and eighth-note pulses |
| $E(5, 16)$, energy at $k = 5$ | the bossa-nova pattern, a pulse heard against the beat |
| $\{0, 3, 6, 10, 12\}$, $\eta = 0.848$ | son clave |
| energy at frequencies whose period does not divide the bar | a proposed reading of **syncopation** |

**On real data.** The `latentgrid` analysis reports $\hat m$ for every MIDI
file. On Debussy's *Clair de lune* (D♭ major, five flats) it reads $-3.54$,
against $-3$ for the collection with five flats ($s = -5$).

## In code

```python
from latentgrid import as_pattern, dft, evenness
import numpy as np

p = as_pattern("x..x..x...x.x...")   # {0, 3, 6, 10, 12}
np.abs(dft(p)).round(2)              # |X[k]|, k = 0..15
evenness(p)                          # 0.848
```
