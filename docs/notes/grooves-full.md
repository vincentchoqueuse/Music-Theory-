# Grooves in Fourier space — detailed notes

Chapter 5 superposed several projected lines on one grid, one per voice, each
with its own slope and offset and independent of the others. This chapter
couples the voices: a few latent sinusoids are **shared** by all the voices,
and each voice reads them through its own gains. The projection moves from the
time axis to the amplitude axis: instead of rounding event times, we keep the
largest samples.

## 1. Model

### 1.1 One sinusoid, projected onto $\mathcal B_{N,K}$

Let $\mathcal B_{N,K}$ be the set of binary vectors of length $N$ with $K$
ones. For any $\mathbf s \in \mathbb R^N$,

$$
\lVert \mathbf s - \mathbf b \rVert^2 = \lVert \mathbf s \rVert^2 + K - 2\,\mathbf s^{T}\mathbf b,
\qquad \mathbf b \in \mathcal B_{N,K},
$$

so the projection $P_{\mathcal B_{N,K}}(\mathbf s)$ maximises
$\mathbf s^{T}\mathbf b$: it puts the ones on the **$K$ largest samples** of
$\mathbf s$ (chapter 14).

Take as latent a single sinusoid with $K$ periods over the grid,

$$
s[n;\varphi] = \cos\!\big(2\pi K n / N - \varphi\big), \qquad n = 0, \ldots, N-1,
\qquad \mathbf x = P_{\mathcal B_{N,K}}\big(\mathbf s(\varphi)\big).
$$

In each period the sample closest to the crest is the largest. It is also
larger than every sample of every other period: it lies at most half a step
from its crest, while every other sample lies at least half a step from one.
The $K$ largest samples are therefore one per period, at the grid point
nearest to each crest, which is the projection of $K$ evenly spaced event
times onto $\mathbb Z_N$ (chapter 2):

::: info Projected lines are projected sinusoids
Every maximally even set, hence every $E(K,N)$, is the projection onto
$\mathcal B_{N,K}$ of a single sinusoid of frequency index $K$:
$\mathbf x = P_{\mathcal B_{N,K}}\big(\cos(2\pi K n/N - \varphi)\big)$.
Checked in the library for every $N \le 24$, every $K$ and several phases.
:::

### 1.2 A few sinusoids: the sparse spectral code

Let $\mathcal K \subset \{1, \ldots, N/2\}$ be a set of frequency indices and
$\mathbf P_{\mathcal K}$ the orthogonal projector onto the span of the cosines
and sines at the frequencies $k \in \mathcal K$. Applied to the data,

$$
\big(\mathbf P_{\mathcal K}\mathbf x\big)[n]
= \frac1N \sum_{k \in \mathcal K} w_k \operatorname{Re}\!\big(X[k]\, e^{j 2\pi k n / N}\big),
\qquad w_k = \begin{cases} 1 & k = N/2 \\ 2 & \text{otherwise,} \end{cases}
$$

with $X[k] = \sum_{n} x[n] e^{-j 2\pi k n / N}$. The data $\mathbf x$ with $K$
ones are **coded** by $\mathcal K$ when they are a fixed point of the chain

$$
\mathbf x = P_{\mathcal B_{N,K}}\big(\mathbf P_{\mathcal K}\,\mathbf x\big),
$$

and the **sparsity** of $\mathbf x$ is the smallest $\lvert \mathcal K \rvert$
that achieves it. The code is $(K, \mathcal K, \{X[k]\}_{k \in \mathcal K})$.
By section 1.1, the projected lines $E(K,N)$ are exactly the data of
sparsity 1 (with $\mathcal K = \{K\}$, or $\{N-K\}$ for the complement).

### 1.3 A modulated sinusoid

Instead of adding sinusoids, modulate the one of section 1.1. With **phase
modulation** of rate $r$ cycles per grid period,

$$
s[n;\boldsymbol\theta] = \cos\!\Big(\frac{2\pi K (n - n_0)}{N} - \beta \sin\!\Big(\frac{2\pi r n}{N} - \psi\Big)\Big),
\qquad \beta = \frac{2\pi K}{N}\,D,
\qquad \boldsymbol\theta = [n_0,\ r,\ D,\ \psi]^{T},
$$

each crest moves by at most $D$ steps: the latent event times are still $K$
evenly spaced points, deformed by a smooth warp of the time axis (chapters 2
and 9). With **amplitude modulation**, the carrier is multiplied by an
envelope $1 + \alpha \cos(2\pi q n / N - \chi)$. For $\alpha < 1$ it only
lowers some crests, which may then fall out of the $K$ largest samples; for
$\alpha > 1$ the envelope changes sign and a trough of the carrier becomes a
crest. Phase modulation moves ones; amplitude modulation removes them or, when
it over-modulates, adds them.

### 1.4 Several voices: a shared oscillator bank

Take $V$ voices $\mathbf x_1, \ldots, \mathbf x_V$ on the same grid. The most
literal model, one latent signal with one threshold per voice, already fails
on three voices of $\mathbb Z_{16}$: $\mathbf x_1$ on the crests of the
sinusoid $k = 2$, $\mathbf x_2$ on its troughs, and $\mathbf x_3$ on every
even step (crests *and* troughs of $k = 2$, never an odd step). No set of
thresholds on one signal separates these three sets.

What the voices share is instead an **oscillator bank**, the observation
matrix of Kay's linear model,

$$
\mathbf H = [\mathbf h_1, \ldots, \mathbf h_L] \in \mathbb R^{N \times L},
\qquad h_l[n] = \cos\!\big(2\pi k_l n / N - \varphi_l\big), \qquad l = 1, \ldots, L,
$$

whose frequencies $k_l$ and phases $\varphi_l$ are common to all voices. Each
voice $v$ has its own **gain vector** $\boldsymbol\theta_v \in \mathbb R^{L}$
and number of ones $K_v$:

$$
\mathbf s_v = \mathbf H \boldsymbol\theta_v,
\qquad
\mathbf x_v = P_{\mathcal B_{N,K_v}}\big(\mathbf H \boldsymbol\theta_v\big),
\qquad v = 1, \ldots, V .
$$

A **negative gain** $\theta_v[l] < 0$ is a phase opposition (the voice reads
the troughs of $\mathbf h_l$); a zero gain means the voice ignores it. For a
fixed bank, voice $v$ is representable if and only if its ones are linearly
separable from its zeros in the space of the rows of $\mathbf H$: there exist
$\boldsymbol\theta_v$ and a threshold $\tau_v$ with
$[\mathbf H\boldsymbol\theta_v]_n > \tau_v$ exactly where $x_v[n] = 1$.

In the examples a bank is named by its frequencies, as the bank
$\{k = 2, k = 8\}$, and its oscillators by their frequency in parentheses,
$\mathbf h_{(2)}, \mathbf h_{(8)}$ (to keep $l$ for the column index).

When the frequencies satisfy $0 < k_l < N/2$ and are distinct, the columns are
orthogonal, $\mathbf H^{T}\mathbf H = \tfrac N2 \mathbf I_L$, and the inner
product of two latents is

$$
\mathbf s_u^{T}\mathbf s_v = \tfrac N2\, \boldsymbol\theta_u^{T}\boldsymbol\theta_v :
$$

the gain matrix $[\boldsymbol\theta_1, \ldots, \boldsymbol\theta_V]$
factorises the correlations between voices.

### 1.5 Correlation and cross-spectrum

How strongly do two voices complement each other? Centre each one,
$\tilde{\mathbf x}_u = \mathbf x_u - \tfrac{K_u}{N}\mathbf 1$, and take the
inner product:

$$
\tilde{\mathbf x}_u^{T}\tilde{\mathbf x}_v = \mathbf x_u^{T}\mathbf x_v - \frac{K_u K_v}{N} .
$$

It counts the coincidences **minus those expected by chance**. Normalised, it
is the correlation coefficient

$$
r_{uv} \triangleq \frac{\tilde{\mathbf x}_u^{T}\tilde{\mathbf x}_v}{\lVert \tilde{\mathbf x}_u \rVert\, \lVert \tilde{\mathbf x}_v \rVert} \in [-1, 1] .
$$

By Parseval it splits **frequency by frequency**:

$$
\tilde{\mathbf x}_u^{T}\tilde{\mathbf x}_v
= \frac1N \sum_{k=1}^{N-1} X_u[k]\, X_v^{*}[k]
= \sum_{k=1}^{N/2} C_{uv}[k],
\qquad
C_{uv}[k] \triangleq \frac{w_k}{N}\, \lvert X_u[k] \rvert\, \lvert X_v[k] \rvert \cos\!\big(\angle X_u[k] - \angle X_v[k]\big),
$$

where $C_{uv}[k]$ is the **cross-spectrum** of the two voices (the term $k$
gathers the frequencies $k$ and $N-k$).

- An opposition at frequency $k$ ($\angle X_u[k] - \angle X_v[k] = \pi$)
  contributes negatively.
- A quadrature, or energy at different frequencies, contributes nothing.
- An agreement contributes positively.

Two disjoint voices ($\mathbf x_u^{T}\mathbf x_v = 0$) are always
anti-correlated, by $-K_uK_v/N$: occupying different steps is *not*
orthogonality. Orthogonality is the absence of shared spectral energy.

## 2. Examples

### 2.1 One sinusoid

Five crests evenly spaced over the bar (orange curve), read at the 16 steps
(the dots); the 5 largest samples are the ones.

<ThresholdCurve mode="single" :m="5" :k="5" />

The result is $\{0, 3, 6, 10, 13\} = E(5,16)$, `x..x..x...x..x..`. Try:

- move the crest: the pattern rotates (a change of $\varphi$);
- set the sinusoid to 4 periods and keep 4: $\{0, 4, 8, 12\} = E(4,16)$;
- 3 periods, keep 3: `x....x.....x....` (3 does not divide 16, so the gaps
  are 5-6-5, as in chapter 2).

### 2.2 Two sinusoids: data that are not projected lines

Add a second, weaker sinusoid. The sum is no longer regular, and its 5 largest
samples form a set that no single sinusoid gives: here
$\{0, 3, 6, 10, 12\}$, `x..x..x...x.x...`, the projection of
$\mathbf h_{(5)} + 0.42\,\mathbf h_{(8)}$, a sinusoid of 5 periods plus one of
8 periods (period 2 steps) at 0.42 of its amplitude. Its code is
$\mathcal K = \{5, 8\}$, of sparsity 2.

<ThresholdCurve mode="sum" :m="5" :offset="3" :m2="8" :amp2="0.42" :offset2="0" :k="5" />

### 2.3 A modulated sinusoid

Phase modulation (section 1.3), here at rate $r = 2$ and displacement at most
$D = 0.35$ step. The dashed curve is the unmodulated carrier, $E(5,16)$; the
orange one is warped.

<ThresholdCurve mode="warp" :m="5" :k="5" :r="2" :disp="0.35" :psi="5.288" />

The last crest, at 12.8, moves just below 12.5 and lands on step 12 instead of
13: **$E(5,16) = \{0, 3, 6, 10, 13\}$ becomes $\{0, 3, 6, 10, 12\}$**, the set
of section 2.2. Set the displacement back to 0 to hear the difference. The
latent is still five evenly spaced points (chapter 2), perturbed by a smooth
deformation of time (chapter 10), which is also what a beat tracker estimates
at the scale of a whole piece (chapter 13).

On the corpus of section 2.5, with $r \in \{1, 2, 3\}$ and $D \le 1.5$ step,
**18 of the 21 voices that are not projected lines** are exactly a modulated
sinusoid, and for 17 of them no crest moves by more than one step; the other
three need just under 2 steps. Largest crest displacements:

| data | largest displacement $D$ (steps) | known as |
|---|---|---|
| $\{0, 3, 6, 10, 12\}$ | 0.13 (0.35 with the carrier phase of the figure above) | son clave |
| $\{0, 3, 7, 10, 12\}$ | 0.25 | rumba clave |
| $\{0, 3, 6, 10, 14\}$ | 0.37 | gahu bell |
| $\{0, 7, 10\}$ | 0.87 | boom-bap kick |

A set of ones is then five numbers: $K$, a phase, and the rate, depth and
phase of the warp.

Amplitude modulation (dotted envelope). With a shallow envelope
($\alpha = 0.4$) one crest sinks below the threshold: keep 4 ones and
$E(5,16)$ loses its last one.

<ThresholdCurve mode="warp" :m="5" :k="4" :am="0.4" :q="1" :chi="2.094" />

With a deep envelope ($\alpha > 1$) a trough of the carrier becomes a crest:
here a sixth one appears at step 8.

<ThresholdCurve mode="warp" :m="5" :k="6" :am="1.1" :q="1" :chi="0" />

### 2.4 Two voices, one sinusoid

The same sinusoid read by two voices, one on its **crests**, the other on its
**troughs** (gains $+1$ and $-1$). With 2 periods per bar, the crests give
$\{0, 8\}$ and the troughs $\{4, 12\}$.

<ThresholdCurve mode="pair" :m="2" :k="2" :kBottom="2" :amp2="0" />

The two voices are in **phase opposition** on the same latent: the smallest
instance of the bank of section 1.4.

### 2.5 A corpus of 31 ensembles

The library ships a corpus of 31 one-bar ensembles, 26 on $\mathbb{Z}_{16}$
and 5 on $\mathbb{Z}_{12}$, with 75 non-trivial voices ($0 < K < N$). They are
textbook versions of common patterns, simplified and written from common
practice: read them as a first test bench (their names are in section 4.2).
On this corpus:

- **72 % of the voices have sparsity 1**, and 46 of them lie on a *dyadic*
  frequency $k \in \{1, 2, 4, 8\}$ (periods 16, 8, 4 and 2 steps) with phase 0
  or $\pi$. Such a voice is described by two choices: *which frequency*, and
  *on its crests or on its troughs*.
- The other voices need 2 or 3 frequencies, for instance
  $\mathcal K = \{5, 8\}$, $\{5, 7\}$, $\{5, 6, 8\}$.

**Skeleton and colour.** For each ensemble, take the smallest frequency set
$\mathcal K$ shared by all its voices. It splits into the **dyadic skeleton**
$\{1, 2, 4, 8\}$ and at most one or two **colour** frequencies. The table
lists the ensembles with a single colour (or none); sets on $\mathbb{Z}_{16}$
unless marked $\mathbb{Z}_{12}$, in the order of the last column:

| colour | shared frequency sets $\mathcal K$ | known as |
|---|---|---|
| none | {2, 8}; {2, 4} ×2; {2, 4, 8}; {1, 8}; {1, 4}; {1, 2, 4, 8}; on $\mathbb{Z}_{12}$: {2, 4} ×2; {2} | rock; house, techno; disco; one drop; steppers; Motown; shuffle, jazz; 12/8 blues |
| 5 | {2, 5} ×2; {2, 5, 8} ×2; {4, 5, 8} ×2; on $\mathbb{Z}_{12}$: {4, 5} | pop, trap; funk, boom bap; bossa nova, son montuno; bembé |
| 3 | {3, 8} ×2; {2, 3, 8}; on $\mathbb{Z}_{12}$: {1, 3} | half-time, shiko; drum and bass; waltz |
| 6 | {6}; {6, 8}; {4, 6} | tresillo; habanera; dembow |

The frequency $k = 5$ is a pulse of period $16/5 = 3.2$ steps. The frequency
$k = 6$ has period $16/6 \approx 2.67$ steps: its 6 crests, projected onto the
grid, give $E(6,16)$, with gaps 3-3-2-3-3-2. The frequency $k = 3$ is a pulse
of about 5.3 steps, close to 6 steps. An ensemble is a dyadic skeleton plus a
colour, and the colour is a single number.

### 2.6 The shared bank on the corpus

| bank $\mathcal K$ | grid | readouts | known as |
|---|---|---|---|
| {2} | $\mathbb{Z}_{12}$ | $+\mathbf h_{(2)}$ and $-\mathbf h_{(2)}$: a single oscillator for the whole ensemble | 12/8 blues (kick, snare) |
| {2, 4} | $\mathbb{Z}_{16}$ | $+\mathbf h_{(4)}$; $-\mathbf h_{(4)}$ (between its crests); $+\mathbf h_{(4)} - \mathbf h_{(2)}$ (steps 4 and 12) | house (kick; open hat; clap on beats 2 and 4) |
| {2, 8} | $\mathbb{Z}_{16}$ | $+\mathbf h_{(2)}$; $-\mathbf h_{(2)}$; $+\mathbf h_{(8)}$ | rock (kick; snare; hat) |
| {2, 5, 8} | $\mathbb{Z}_{16}$ | the readouts of {2, 8} plus the colour $\mathbf h_{(5)}$, read by one voice only | boom bap (the colour is read by the kick) |

**The phases really are shared.** Over the 31 ensembles, the shared bank needs
76 oscillators in total; letting every voice choose its own phase on the same
frequencies would need 75; coding every voice separately would need 101. A
single ensemble needs two phases at the same frequency (two at $k = 4$, two at
$k = 5$): two of its voices disagree on the phase of the colour (section 4.2).

**Play with it.** Choose an ensemble, listen, then change the gains, the
numbers of ones $K_v$, or the oscillators themselves. Bars show each voice's
latent $\mathbf s_v = \mathbf H\boldsymbol\theta_v$; blue bars are its ones;
orange dots are the original data. The widget labels the voices and the
presets with the names of section 4.

<GrooveLatent preset="rock beat" />

The default ensemble is the bank $\{k = 2, k = 8\}$ of the table, with
$\mathbf x_1 =$ `x.......x.......`, $\mathbf x_2 =$ `....x.......x...`,
$\mathbf x_3 =$ `x.x.x.x.x.x.x.x.` (the first three rows of the widget).
Some experiments:

1. **Add $\mathbf h_{(5)}$ to the bank $\{k = 2, k = 8\}$.** Press
   "+ oscillator" (it adds the oscillator at $k = 5$) and set $K_1 = 3$. Then
   move only the gain $\theta_1$ of $\mathbf x_1$ on $\mathbf h_{(5)}$ and the
   crest position of $\mathbf h_{(5)}$:

   | gain of $\mathbf x_1$ on $\mathbf h_{(5)}$ | crest of $\mathbf h_{(5)}$ at step | $\mathbf x_1$ | known as |
   |---|---|---|---|
   | +0.15 | 0.1 | `x.......x.x.....` | rock "3-and", Motown |
   | +0.80 | 0.3 | `x......x..x.....` | boom bap, trap, pop |
   | +0.65 | 0.0 | `x.....x...x.....` | linear funk |

   The *gain* of the colour says how far the voice departs from the skeleton;
   its *phase* says where the departure lands.
2. **Swap the half bars.** Reverse the signs of the gains of $\mathbf x_1$ and
   $\mathbf x_2$ on $\mathbf h_{(2)}$: the two voices exchange their half bars.
3. **Crests against troughs.** In the ensemble on the bank $\{2, 4\}$ of the
   table, the voice between the crests reads $-\mathbf h_{(4)}$. Set its gain
   to $+1$: it falls back onto the voice $+\mathbf h_{(4)}$.

Exploring this space systematically, the latent of the bank
$\{k = 2, k = 8\}$ plus a colour oscillator $\mathbf h_{(5)}$ (gain and phase)
generates **51 distinct sets** for $\mathbf x_1$, with 2 to 4 ones. Among them
are the three sets of the table above and `x.......x.x.....`.

### 2.7 Complementarity on the corpus

Three regimes of the correlation $r_{uv}$ of section 1.5 appear in the corpus
(pairs on $\mathbb Z_{16}$):

| regime | $r_{uv}$ | example pair $\mathbf x_u$ / $\mathbf x_v$ | known as |
|---|---|---|---|
| **complementary** | minimal for the given $K_u, K_v$ (no common one) | `x.......x.......` / `....x.......x...` ($r = -0.143$); `x...x...x...x...` / `..x...x...x...x.` | kick / snare in every backbeat; kick / open hat in house; every pair in linear funk |
| **orthogonal** | $0$ | `x..xx..xx..xx..x` / `x.x.x.x.x.x.x.x.`: $r = 0$ **exactly**, with 4 common ones, because the spectra are disjoint ($k = 4$ against $k = 8$) | bossa nova kick / hat |
| **reinforcing** | $> 0$ | `x...x...x...x...` / `....x.......x...` ($r = 0.655$) | house kick / clap, one-drop kick / rim, swing ride / kick |

The cross-spectrum gives each relation a signature. For the complementary
pair `x.......x.......` / `....x.......x...`, $C_{uv}[k]$ is negative at
$k = 2$ and $k = 6$ (the voices split the half bars) and positive at $k = 4$
and $k = 8$ (they share the grid of period 4). For the pair
`x...x...x...x...` / `..x...x...x...x.`, the only opposition is at $k = 4$:
on the crests against between the crests.

<GrooveLatent preset="bossa nova" />

### 2.8 Against real drummers

The corpus above is a set of textbook idealisations. The same measures were run
on the **Groove MIDI Dataset** (human drummers recorded to a metronome, CC BY
4.0): 18,461 bars in 4/4 from 439 performances and 18 style labels, each bar
analysed with all onsets and with the loud onsets only (velocity ≥ 50).

| hypothesis | real bars (loud onsets) | verdict | known as |
|---|---|---|---|
| sparsity 1 per voice | 34–50 % (72 % in the corpus); **sparsity ≤ 2: 71–84 %** | weakened: one more frequency | |
| skeleton + at most one colour | 71 % of bars | confirmed for 2/3 | |
| the colour identifies the style label | $k = 6$ for the label where $k = 5$ was expected; $k = 5$ for two other labels; $k = 3$ for two more | partly refuted | funk (by $k = 6$, not 5); New Orleans and afrobeat ($k = 5$); rock and pop ($k = 3$) |
| voices share their phases | 72 % of performances exactly; shared bank −35 % against voice-by-voice coding | confirmed | |
| the two lowest drum voices are complementary | 76 % disjoint; opposition at $k = 2$ and $k = 6$, agreement at $k = 8$ | confirmed | kick and snare |
| velocity = value of the latent | quiet onsets vs empty steps: AUC 0.48 (chance) | **refuted** | ghost notes |
| a performance = one latent + variations | 3–4 shared oscillators explain ~40 % of bars, 2.4–3× more than random bars of the same $K_v$ | confirmed for a core | |
| variations = warps of the core | warp ≤ 1 step explains 15 % of variant bars (6 % for random ones); but 85 % of variations add or remove ones | true but marginal | fills |
| variations = small amplitude and phase modulation of the core | 33 % of variant bars (8 % for random ones); 69 % of single removals; additions 19 % | confirmed for removals and displacements | |

The quiet onsets deserve a sentence of their own. Two thirds of them fall on
the odd steps of $\mathbb Z_{16}$. They are not low values of the same latent
but a **separate voice in opposition to $\mathbf h_{(8)}$**: they read its
troughs. In the bank model they are an extra readout, not an amplitude.

Full results: `analysis/GROOVE_MIDI.md` in the repository.

### 2.9 Limits and open questions

- A performance is not a loop: drummers rarely repeat a bar exactly (a median
  26 distinct bars out of 36). One bank per performance explains a core
  (about 40 % of bars with 3–4 oscillators); the variations around it are not
  low-dimensional in this representation, and are better described as small
  perturbations of the core. A small amplitude and phase modulation of the
  core latent explains a third of them (four times more than for random bars)
  and most removed ones; added ones, mostly on the odd steps of
  $\mathbb Z_{16}$, need a second layer.
- On 16 steps the spectral code is not shorter **in bits** than an optimal
  enumeration of the ones. Its sparsity is structural (few, interpretable
  parameters); a prior learned on many ensembles would be needed to turn it
  into compression.
- The same model applies to pitch on $\mathbb{Z}_{12}$: are several pitch
  voices readouts of one shared bank?

## 3. Algorithms

Each estimator above is an argmin; the library computes it as follows.

- **Projection onto $\mathcal B_{N,K}$.** Sort the samples and keep the $K$
  largest. The projection is declared undefined when the $K$-th and
  $(K+1)$-th samples tie (within a margin), so that every reported code is
  unambiguous.
- **Sparse code: exhaustive search over frequency sets.** For increasing
  sizes $\lvert \mathcal K \rvert = 1, 2, \ldots$, test every subset of
  $\{1, \ldots, N/2\}$ and stop at the first size for which
  $P_{\mathcal B_{N,K}}(\mathbf P_{\mathcal K}\mathbf x) = \mathbf x$. Among
  the minimal sets, keep the one with the largest
  $\sum_{k \in \mathcal K} \lvert X[k] \rvert$. The shared set of an ensemble
  is the same search with the condition imposed on every voice.
- **Gains: linear programming.** For a fixed bank $\mathbf H$, the gains of
  voice $v$ solve
  $$
  \min_{\boldsymbol\theta_v, \tau_v} \lVert \boldsymbol\theta_v \rVert_1
  \quad\text{s.t.}\quad
  [\mathbf H\boldsymbol\theta_v]_n \ge \tau_v + 1 \text{ if } x_v[n] = 1,
  \qquad
  [\mathbf H\boldsymbol\theta_v]_n \le \tau_v - 1 \text{ otherwise},
  $$
  a linear programme (unit margin, $\ell_1$ norm for sparse readouts); it is
  infeasible exactly when the voice is not separable.
- **Bank: exhaustive search over candidate oscillators.** The candidates are
  the pairs $(k, \varphi)$ with $\varphi = -\angle X_v[k] \bmod \pi$ for every
  voice with $\lvert X_v[k] \rvert \ge 0.2\,K_v$, plus $\varphi = 0$ for every
  $k$ (phases modulo $\pi$: the sign is carried by the gains). Banks are
  tried by increasing $L$; among the banks of minimal $L$ for which every
  voice is feasible, the one with the fewest non-zero gains, then the
  smallest total $\ell_1$ norm, is kept.
- **Gains: least squares.** Replacing the linear programme by the orthogonal
  projector $\mathbf P_{\mathbf H} = \mathbf H(\mathbf H^{T}\mathbf H)^{-1}\mathbf H^{T}$
  (Kay's linear model) states the whole model with projectors only:
  $\mathbf x_v = P_{\mathcal B_{N,K_v}}(\mathbf P_{\mathbf H}\tilde{\mathbf x}_v)$.
  Chapter 14 compares the two on the corpus.
- **Warp: grid search.** For $r \in \{1, 2, 3\}$, offsets $n_0$ in steps of
  0.05, displacements $D$ from 0 to 1.5 in steps of 0.01 and 120 phases
  $\psi$, keep the smallest $D$ whose projection returns $\mathbf x$ (with a
  margin between the $K$-th and $(K+1)$-th samples). Dense data
  ($K > N/2$) are coded through their complement.
- **Correlation and cross-spectrum.** One FFT per voice, then
  $C_{uv}[k]$ for $k = 1, \ldots, N/2$; their sum equals
  $\tilde{\mathbf x}_u^{T}\tilde{\mathbf x}_v$.

## 4. Link with music theory

### 4.1 The sets of the examples

| object (section) | known as |
|---|---|
| an ensemble of voices on one bar | a groove; each voice is an instrument of the drum kit (kick, snare, hats, clap, rim, ride, bell, clave) |
| $E(5,16) = \{0, 3, 6, 10, 13\}$ (2.1) | bossa-nova bass drum |
| $E(4,16) = \{0, 4, 8, 12\}$ (2.1) | four on the floor |
| rotation by a change of $\varphi$ (2.1) | metric displacement |
| $\{0, 3, 6, 10, 12\}$, code $\{5, 8\}$ (2.2) | son clave; $\mathbf h_{(8)}$ is the eighth-note grid |
| $E(5,16) \to \{0, 3, 6, 10, 12\}$ by phase modulation (2.3) | the bossa nova becomes the son clave |
| $\{0, 3, 7, 10, 12\}$, $\{0, 3, 6, 10, 14\}$, $\{0, 7, 10\}$ (2.3) | rumba clave, gahu bell, boom-bap kick: claves and timelines |
| amplitude modulation removing or adding ones (2.3) | how a drummer varies a groove around its core (section 2.8) |
| a sixth one at step 8 (2.3) | a hit on beat 3 |
| $\{0, 8\}$ and $\{4, 12\}$, gains $\pm 1$ on $\mathbf h_{(2)}$ (2.4) | kick and snare of the rock backbeat |

### 4.2 The corpus

- **Styles.** The 31 ensembles are textbook versions of rock, dance, funk and
  hip-hop, reggae, Latin and Brazilian grooves, African timelines and ternary
  grooves; the tables of sections 2.5 to 2.7 give the name of each.
- **Skeleton.** The dyadic frequencies $k = 1, 2, 4, 8$ on $\mathbb Z_{16}$
  are the bar, the half bar, the beat and the eighth note: the metre itself.
  "On its crests or on its troughs" is *on the beat or off the beat*.
- **Colours.** $k = 5$ is the quintuple pulse heard against the beat in funk
  and the bossa nova. The gaps 3-3-2-3-3-2 of $k = 6$ are the 3+3+2 of the
  tresillo. $k = 3$, close to a period of 6 steps, is the dotted-quarter feel
  of half-time and drum'n'bass.
- **Two phases at one frequency.** The only ensemble whose bank needs two
  phases at the same frequency is son montuno, where the clave and the bell
  disagree. That fits the role of the clave: it is the instrument that sets
  the direction of the pattern ("3-2" or "2-3").
- **The 51 sets of $\mathbf x_1$.** They include the kicks of rock,
  drum'n'bass, Motown, linear funk and trap / boom bap / pop. Styles are
  regions of a continuous latent space, and a **fill** is a short trajectory
  in it.
- **Complementarity.** The backbeat is the complementary regime of the kick
  and the snare: they agree on the beat grid ($k = 4$, $k = 8$) and split the
  half bars ($k = 2$, $k = 6$). In house, the kick and the open hat oppose
  each other at $k = 4$ only: on-beat against off-beat.

### 4.3 Human performances

- **Ghost notes** are the quiet onsets of section 2.8. They fall mostly on the
  "e" and "a" of the beat (the odd sixteenths), in opposition to the
  eighth-note grid. **Accents** are the loud onsets (velocity ≥ 50).
- The style labels of the Groove MIDI Dataset give the results of the colour
  row: funk is coloured by $k = 6$ (not 5); $k = 5$ belongs to New Orleans and
  afrobeat; $k = 3$ to rock and pop.

### 4.4 Prior work, and what seems new

Most ingredients of this chapter are established; their combination, as far as
a literature search can tell, is not.

**Known.**

- The discrete Fourier transform of rhythms and pitch-class sets, with
  coefficients read as degrees of periodicity: Lewin, Quinn, Amiot (*Music
  Through Fourier Space*, 2016), and Yust's periodicity-based analyses of
  rhythm (for instance in Steve Reich).
- Maximally even sets are the maximisers of $\lvert X[K] \rvert$ (Amiot), and
  Euclidean rhythms are maximally even (Toussaint; Demaine et al.).
- Rhythms and scales built as sums of regular polygons, and "perfect balance"
  ($X[1] = 0$): Milne, Herff, Bulger and colleagues (XronoMorph).
- In practice, a fixed per-step map read through a moving density threshold:
  the Grids drum sequencer by Mutable Instruments (with a map learned from
  drum loops), which is the single-latent model of section 1.4 without the
  Fourier structure.
- Learned latent spaces of grooves: GrooVAE, trained on the Groove MIDI
  Dataset (Gillick et al.).

**Not found in the literature** (which does not mean it does not exist):

- the explicit statement that a Euclidean rhythm is the projection of one
  sinusoid onto $\mathcal B_{N,K}$, and the resulting sparse code with its
  sparsity;
- the Euclidean-plus-warp description, where a single phase-modulated carrier
  generates the claves and timelines;
- a **bank of oscillators shared by all instruments**, read through signed
  gains fitted by linear programming, with phase opposition as a negative
  gain;
- complementarity between instruments measured as a centred inner product
  **split frequency by frequency** (the cross-spectrum is classical signal
  processing; its use for drum-voice interaction seems not to be);
- the test of all this on human performances, including the negative results
  (velocity and ghost notes).

Each element is simple. Their interest lies in the combination: one
vocabulary (sinusoids, projections, phases) for one instrument, for an
ensemble, and for the variations of a performance. Before any publication, a
proper literature review is needed, starting with Yust's *Organized Time* and
the work of Amiot and Milne on rhythm.

## In code

```python
from latentgrid.corpus import PATTERNS, voices
from latentgrid.groove import fit_groove
from latentgrid.spectral import sparse_code, correlation, cross_spectrum

rock = voices(next(e for e in PATTERNS if e["name"] == "rock beat"))
model = fit_groove(rock)
print("\n".join(model.describe()))
# h2 (crest at step 0.00): kick +2, snare −2
# h8 (crest at step 0.00): kick +0.71, snare +0.71, hat +1

correlation(rock["kick"], rock["snare"])      # -0.143: the minimum for K = 2, 2
cross_spectrum(rock["kick"], rock["snare"])   # {2: -0.5, 4: 0.5, 6: -0.5, 8: 0.25, ...}
```
