# Projections — detailed notes

Every chapter instantiates the data model of chapter 1,
$\mathbf x = P_{\mathcal C}(\mathbf s(\boldsymbol\theta))$, with

$$
P_{\mathcal C}(\mathbf u) \triangleq \arg\min_{\mathbf c \,\in\, \mathcal C} \lVert \mathbf u - \mathbf c \rVert .
$$

Only the set $\mathcal C$ changes. This chapter puts the sets side by side,
shows how the chapters compose them, and ends with the telecom and music
reading.

## 1. Model

### 1.1 Three sets

**The lattice $\mathbb Z$ (and $\mathbb Z^N$, $\mathbb Z_N$).** For a real $u$,
$P_{\mathbb Z}(u) = \lfloor u \rceil$, with residual
$\varepsilon = u - P_{\mathbb Z}(u)$ in the Voronoi cell $[-\tfrac12, \tfrac12)$.
Componentwise on $\mathbb Z^N$; modulo $N$ on the circle (chapter 2).

**A linear subspace.** For $\mathcal C = \operatorname{span}(\mathbf H)$ with
$\mathbf H \in \mathbb R^{N\times L}$ of full column rank, the argmin is linear
(Kay's linear model):

$$
\mathbf P_{\mathbf H} = \mathbf H (\mathbf H^{T}\mathbf H)^{-1} \mathbf H^{T},
\qquad \mathbf P_{\mathbf H}^2 = \mathbf P_{\mathbf H} = \mathbf P_{\mathbf H}^{T},
\qquad \lVert \mathbf u \rVert^2 = \lVert \mathbf P_{\mathbf H}\mathbf u \rVert^2 + \lVert (\mathbf I_N - \mathbf P_{\mathbf H})\mathbf u \rVert^2 .
$$

Three families of subspaces are used on the site:

- the **constants**, $\mathbf P_{\mathbf 1} = \tfrac1N \mathbf 1 \mathbf 1^{T}$,
  so that $(\mathbf I_N - \mathbf P_{\mathbf 1})\mathbf x$ is the centred data;
- the **frequency subspaces** $\mathcal S_{\mathcal K}$ spanned by
  $\cos(2\pi k n/N)$ and $\sin(2\pi k n/N)$ for $k \in \mathcal K$, mutually
  orthogonal, with
  $\sum_{k=1}^{\lfloor N/2 \rfloor} \mathbf P_{\mathcal S_{\{k\}}} = \mathbf I_N - \mathbf P_{\mathbf 1}$;
- the span of an **oscillator bank**, the columns $\mathbf h_1, \ldots, \mathbf h_L$
  of $\mathbf H$ (chapter 11).

**The binary vectors with $K$ ones, $\mathcal B_{N,K}$.** For
$\mathbf u \in \mathbb R^N$ and $\mathbf b \in \mathcal B_{N,K}$,

$$
\lVert \mathbf u - \mathbf b \rVert^2 = \lVert \mathbf u \rVert^2 + K - 2\,\mathbf u^{T}\mathbf b ,
$$

so $P_{\mathcal B_{N,K}}(\mathbf u)$ maximises $\mathbf u^{T}\mathbf b$: it
puts the ones on the $K$ **largest samples** of $\mathbf u$.

### 1.2 Compositions

| object (chapter) | composition |
|---|---|
| projected line, evenly spaced event times (2) | $P_{\mathbb Z}$ on the samples $\tfrac KN n + \varphi$, or $P_{\mathbb Z_N}$ on $\tau_i = \varphi' + iN/K$ |
| the same data, read in amplitude (11) | $P_{\mathcal B_{N,K}} \circ \mathbf P_{\mathcal S_{\{K\}}}$ |
| spectral code of a pattern (11) | $\mathbf x = P_{\mathcal B_{N,K}}\big(\mathbf P_{\mathcal S_{\mathcal K}} (\mathbf I_N - \mathbf P_{\mathbf 1})\, \mathbf x\big)$, $\lvert \mathcal K \rvert$ minimal |
| nested projection (5, 11) | $P_{\mathbb Z_7}\big(\theta + 7i/3\big)$ inside $P_{\mathbb Z_{12}}\big(\varphi + 12i/7\big)$ |
| several voices on one bank (11) | $\mathbf x_v = P_{\mathcal B_{N,K_v}}\big(\mathbf P_{\mathbf H} (\mathbf I_N - \mathbf P_{\mathbf 1})\, \mathbf x_v\big)$ for every voice $v$ |
| evenness (7) | $\lVert \mathbf P_{\mathcal S_{\{K\}}} \mathbf x \rVert \propto \lvert X[K] \rvert$, maximal for $E(K,N)$ |
| least-squares latent fit (8) | projection of the event times onto the affine line $\{\varphi + iN/K\}$; the residual is orthogonal to $\mathbf 1$ |
| coincidences between voices (4, 10) | $(\mathbf I_N - \mathbf P_{\mathbf 1})\mathbf x_u \cdot (\mathbf I_N - \mathbf P_{\mathbf 1})\mathbf x_v = \sum_k \mathbf x_u^{T} \mathbf P_{\mathcal S_{\{k\}}} \mathbf x_v$ |
| template matching (13) | projection onto the line of a template: $\mathbf x^{T}\mathbf h / \lVert \mathbf h \rVert$ |

In every case the data are the result of an argmin, and the residual is what
it leaves behind.

## 2. Examples

### 2.1 The chain, step by step

Pick a pattern $\mathbf x$ and a set of frequencies $\mathcal K$. Grey bars:
the centred data; orange: their orthogonal projection onto
$\mathcal S_{\mathcal K}$ (continuous, and sampled); second row: the
projection of those samples onto $\mathcal B_{N,K}$. The readout checks
Pythagoras and whether the chain returns $\mathbf x$.

<ReceiverChain />

- **$K = 5$ evenly spaced, $\mathcal K = \{5\}$.** The data come back exactly: a
  two-dimensional subspace suffices.
- **$K = 5$, one element moved, $\mathcal K = \{5\}$.** One element is
  misplaced. Add $8$ to $\mathcal K$: exact again.
- **A cluster.** Its energy spreads over all frequencies, and no small
  $\mathcal K$ recovers it.

### 2.2 Orthogonal projection or margin?

Chapter 11 fitted the voices' gains by linear programming, which maximises a
margin between ones and zeros rather than minimising a distance. Replacing it
by the orthogonal projector $\mathbf P_{\mathbf H}$, on the 31 corpus
ensembles of chapter 11:

- on the banks found by linear programming, $\mathbf P_{\mathbf H}$ recovers
  **70 of the 75 voices** exactly;
- searching instead for the smallest bank that works with $\mathbf P_{\mathbf H}$
  alone gives **75 oscillators** in total against 76: the projector is just as
  sparse. It needs fewer oscillators on two ensembles and one more on one.

The several-voice model can therefore be written with projectors only:
$\mathbf P_{\mathbf H}$ onto a subspace shared by all voices, then
$P_{\mathcal B_{N,K_v}}$.

## 3. Algorithms

- $P_{\mathbb Z}$: rounding.
- $\mathbf P_{\mathbf H}$: a QR factorisation $\mathbf H = \mathbf Q \mathbf R$
  gives $\mathbf P_{\mathbf H} = \mathbf Q\mathbf Q^{T}$ (numerically stable).
  For frequency subspaces, the DFT gives the projection directly.
- $P_{\mathcal B_{N,K}}$: sorting, $O(N \log N)$.
- The margin readout of chapter 11: a linear programme (HiGHS).
- The smallest bank: exhaustive search over subsets of candidate oscillators
  by increasing size.

## 4. Link with telecom and music

**Telecom.**

| projection | name |
|---|---|
| $P_{\mathbb Z_N}$ on phases | hard decision on an $N$-PSK constellation; residual = phase error, its RMS ≈ error vector magnitude |
| evenly spaced event times, $K \nmid N$ | $K$-PSK symbols decided on an $N$-PSK grid: a deterministic phase error |
| event times + Gaussian jitter (chapter 10) | PSK over a phase-noise channel; the survival probability of chapter 10 is a symbol-success rate |
| $\mathbf P_{\mathbf H}$ | least-squares (zero-forcing) receiver onto the signal subspace |
| $\mathbf x^{T}\mathbf h$ | matched filter |
| $P_{\mathcal B_{N,K}}$ | decision for a constant-weight code ($K$-of-$N$) |
| $P_{\mathcal B} \circ \mathbf P_{\mathbf H}$ | subspace receiver followed by a hard decision |
| linear-programming readout | maximum-margin detector |

**Music.** $P_{\mathbb Z_N}$ on note times is the "quantise" function of a
sequencer. $\mathbf P_{\mathcal S_{\mathcal K}}$ keeps only the periodicities in
$\mathcal K$. $P_{\mathcal B_{N,K}}$ means "play the $K$ strongest places".

## In code

```python
from latentgrid.projectors import (projector, fourier_basis, centre, slice_topk,
                                   harmonic_receiver, bank_receiver, psk_decision)

P = projector(fourier_basis(16, [5, 8]))            # P onto S_K, K = {5, 8}
x_hat = slice_topk(P @ centre(x), K)                # P_B ∘ P_S (I − P_1) x
q, e = psk_decision([0, 3.2, 6.4, 9.6, 12.8], 16)   # P_Z on phases, and the residual
```
