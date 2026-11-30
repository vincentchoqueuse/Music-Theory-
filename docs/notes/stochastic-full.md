# Random latents — detailed notes

So far the latent was deterministic: $K$ evenly spaced event times. The model
of chapter 1 also allows a **random** latent: a random process generates
continuous event times, and the projection turns them into data. The
projection is unchanged; only the latent is now a random vector, so the data
become a random vector too.

## 1. Model

### 1.1 Evenly spaced event times plus Gaussian noise

The latent event times are

$$
\tau_i = \varphi + i\,\frac NK + w_i,
\qquad w_i \sim \mathcal N(0, \sigma^2) \ \text{i.i.d.},
\qquad i = 0, \ldots, K - 1,
$$

with parameters $\boldsymbol\theta = [\varphi, K, \sigma^2]^{T}$. The data are
their projection onto $\mathbb Z_N$, $x[n] = 1$ if
$P_{\mathbb Z}(\tau_i) = n \pmod N$ for at least one $i$, and $x[n] = 0$
otherwise.

Write $\tau_i^0 = \varphi + iN/K$ for the noiseless event times, $\mathbf x^0$
for their projection, and

$$
\varepsilon_i = \tau_i^0 - P_{\mathbb Z}(\tau_i^0) \in \big[-\tfrac12, \tfrac12\big)
$$

for the noiseless residuals. Event $i$ stays in its cell exactly when
$-\tfrac12 \le \varepsilon_i + w_i < \tfrac12$, which has probability

$$
P_i = \Phi\!\left(\frac{\tfrac12 - \varepsilon_i}{\sigma}\right) - \Phi\!\left(\frac{-\tfrac12 - \varepsilon_i}{\sigma}\right),
\qquad \Phi(u) \triangleq \int_{-\infty}^{u} \frac{1}{\sqrt{2\pi}}\, e^{-v^2/2}\, dv .
$$

The noises are independent, so the probability that every event stays in its
cell is

$$
P_{\text{stay}} = \prod_{i=0}^{K-1} P_i .
$$

If every event stays in its cell, then $\mathbf x = \mathbf x^0$. The converse
fails only if the events leave their cells and refill them in a cycle, which
needs large noise, so $\Pr(\mathbf x = \mathbf x^0) \ge P_{\text{stay}}$, and
the two are close for small $\sigma$. $P_i$ is smallest for the largest
$\lvert \varepsilon_i \rvert$. **The fragile events are those whose noiseless latent
was furthest from the lattice.** They are the events the deterministic
projection already had to move the most.

**Non-zero mean.** If $\mathrm E[w_i] = \mu_i \ne 0$, with a mean that depends
on the position of the event, the same formula holds with $\varepsilon_i$ replaced by
$\varepsilon_i + \mu_i$. A systematic displacement is a change of the latent, not of
the noise.

### 1.2 The uniform latent: a null model

With no structure at all,

$$
\tau_i \sim \mathcal U[0, N) \ \text{i.i.d.}, \qquad i = 0, \ldots, K - 1 .
$$

The Voronoi cell of each step has length 1 on the circle (the cell of $n = 0$
is $[N - \tfrac12, N) \cup [0, \tfrac12)$), so each $P_{\mathbb Z}(\tau_i)$ is
uniform on $\mathbb Z_N$. Two events in the same cell give a **collision**,
and the data then have fewer than $K$ ones. As in the birthday problem,

$$
\Pr(\text{no collision}) = \frac{N!}{(N-K)!\,N^K},
\qquad
\mathrm E\Big[\sum_n x[n]\Big] = N\Big(1 - \big(1 - \tfrac1N\big)^K\Big).
$$

Conditioned on no collision, $\mathbf x$ is uniform on $\mathcal B_{N,K}$,
and the probability of landing in the reference set $\mathcal E_{K,N}$ of
chapter 8 is $\lvert \mathcal E_{K,N} \rvert / \binom NK$. This is the null
model against which structure is measured.

### 1.3 Other random latents

Any process that produces continuous event times (or continuous pitches)
before the projection fits the same scheme:

- a Markov chain on the gaps between event times, sampled in continuous time;
- an offset $\varphi$ that performs a random walk, which drifts slowly between
  the rotations of $E(K,N)$ (chapter 9);
- a smooth random curve projected onto a nested set, a projection of a
  projection as in chapter 6.

In each case the projection turns a continuous, possibly random, latent into
discrete data and leaves a residual that the analysis can measure.

## 2. Examples

### 2.1 $E(5,16)$ with Gaussian noise

Take $N = 16$, $K = 5$, $\varphi = 0$. The noiseless event times are
$0, 3.2, 6.4, 9.6, 12.8$; they project onto $\mathbf x^0 = E(5,16) = \{0, 3, 6, 10, 13\}$
with residuals $\varepsilon_i = 0, 0.2, 0.4, -0.4, -0.2$.

In the widget, the top line is one draw of the latent and its projection; the
histogram estimates $\Pr(x[n] = 1)$ for each step $n$ over 3000 draws. Play
the latent and then its projection to hear what the projection does.

<StochasticGrid :n="16" :k="5" />

The closed form of section 1.1 gives, per event and in total:

| $\sigma$ (steps) | $P_i$ for $\tau_i^0 = 0, 3.2, 6.4, 9.6, 12.8$ | $P_{\text{stay}}$ | Monte-Carlo, $10^5$ draws |
|---|---|---|---|
| 0.02 | 1.000, 1.000, 1.000, 1.000, 1.000 | 1.000 | |
| 0.05 | 1.000, 1.000, 0.977, 0.977, 1.000 | 0.955 | 0.955 |
| 0.1 | 1.000, 0.999, 0.841, 0.841, 0.999 | 0.706 | 0.706 |
| 0.2 | 0.988, 0.933, 0.692, 0.692, 0.933 | 0.411 | 0.412 |
| 0.3 | 0.904, 0.832, 0.629, 0.629, 0.832 | 0.248 | 0.246 |
| 0.5 | 0.683, 0.645, 0.543, 0.543, 0.645 | 0.084 | |

Observations:

- **For $\sigma = 0.02$ step the projection absorbs all the noise**: the data
  are always $E(5,16)$. Projection onto the lattice is a denoiser as long as
  the noise stays inside the cells.
- **The protection is uneven.** With $\sigma = 0.1$ step the data are
  unchanged only 71 % of the time, almost entirely because of the events at
  $\tau_i^0 = 6.4$ and $9.6$, which sit 0.1 step from a cell border.
- **For $\sigma$ between 0.3 and 0.5 step** the fragile events hesitate
  between two cells: the histogram shows pairs of bars of unequal height. At
  $\sigma = 0.3$ the estimated $\Pr(x[n] = 1)$ is 0.63 at $n = 6$ and 0.37
  at $n = 7$.
- **For $\sigma \gtrsim 2$ steps** the data forget the latent: the histogram
  is flat, about 0.28 on every step, and collisions appear. A collision
  occurred in 13 % of $2 \times 10^4$ draws at $\sigma = 1$ and in 38 % at
  $\sigma = 2$.

### 2.2 The uniform null model for $K = 5$, $N = 16$

- $\Pr(\text{no collision}) = 16 \cdot 15 \cdot 14 \cdot 13 \cdot 12 / 16^5 = 0.500$,
  and the expected number of ones is 4.41 (0.59 events lost on average).
- Among the $\binom{16}{5} = 4368$ vectors of $\mathcal B_{16,5}$, the mean
  evenness $1 - U$ of chapter 8 is 0.403. Only 16 of them (0.37 %) are in
  $\mathcal E_{5,16}$, and 96 (2.2 %) have evenness at least 0.848.

A uniform draw is therefore far less even than $E(5,16)$ (evenness 1) or
$\{0, 3, 6, 10, 12\}$ (evenness 0.848).

## 3. Algorithms

- **Monte-Carlo estimation.** Draw $M$ independent latents, project each one,
  and count:
  $$
  \hat P = \frac1M \sum_{m=1}^{M} \mathbb 1\{\mathbf x^{(m)} = \mathbf x^0\},
  \qquad \mathrm E[\hat P] = P, \qquad \operatorname{var}(\hat P) = \frac{P(1-P)}{M} .
  $$
  With the widget's $M = 3000$, the standard deviation is at most
  $0.5/\sqrt{3000} \approx 0.009$. The histogram is the same estimator applied
  to each $x[n]$.
- **Estimating the noise from data (the inverse problem).** Given $M$
  realisations of the same latent, for instance $M$ bars, the residuals
  $\varepsilon_i^{(m)}$ of each event give the sample mean and variance per position,
  $$
  \hat\mu_i = \frac1M \sum_{m=1}^{M} \varepsilon_i^{(m)},
  \qquad
  \hat\sigma_i^2 = \frac1M \sum_{m=1}^{M} \big(\varepsilon_i^{(m)} - \hat\mu_i\big)^2 ,
  $$
  the maximum-likelihood estimators of the mean and of the variance at
  position $i$ under the Gaussian model, when each position is allowed its own
  variance (chapter 13).

## 4. Link with music theory

**Performance.** The Gaussian model with $E(5,16)$ and $\varphi = 0$ is what
a drummer playing the **bossa-nova** bass-drum pattern produces, with
$\sigma$ of a few milliseconds.

**Swing** is a non-zero mean $\mathrm E[w_i] = \mu_i$ that depends on the
position in the beat: a systematic delay of the off-beats.

**Sequencers.** The "quantise" function of a sequencer is the projection
$P_{\mathbb Z}$; its "humanise" function adds $w_i$ back. The per-position
mean and spread $(\hat\mu_i, \hat\sigma_i)$ of section 3 are the
**micro-timing profile** of a performance.

**Generative music and improvisation** fit the random latents of
section 1.3. A melodic contour projected onto the seven points of a
**scale** is the nested projection of chapter 6, applied to a random curve.

## In code

```python
import numpy as np
from latentgrid import even_latent, project, to_string

tau0 = even_latent(5, 16, phase=0.0)                 # 0, 3.2, 6.4, 9.6, 12.8
p0 = project(tau0, 16)
to_string(p0.pattern), p0.residual                   # 'x..x..x...x..x..', e_i

rng = np.random.default_rng(0)
x = project(tau0 + rng.normal(0, 0.1, 5), 16)        # one noisy draw
x.pattern, x.collisions
```
