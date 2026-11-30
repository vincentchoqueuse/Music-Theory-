# 12. Grooves in Fourier space

Chapter 2 built the set $\mathcal M_K$ by rounding $K$ evenly spaced points,
and chapter 8 wrote any pattern as a sum of sinusoids. Two things are still
missing: patterns that are not of the form $\mathcal M_K$, and a link
between the patterns of instruments that play together. This chapter takes
sinusoids as the latent: one gives $\mathcal M_K$ again, and a few, shared,
give the patterns of several instruments.

## Step 1: one sinusoid and a threshold

Take a sinusoid with $K$ periods over the $N$ steps of the cycle,

$$
s(t) = \cos\!\big(2\pi K\,(t - \varphi)/N\big) ,
$$

sampled at the steps, $s[n] = s(n)$. Its crests are at
$t = \varphi + n\,N/K$: the $K$ evenly spaced points of chapter 2. Apply a
**threshold** to the samples, $x[n] = 1$ if $s[n] \ge \lambda$, with the
level $\lambda$ set to let $K$ samples pass. In each period the sample that
passes is the one nearest the crest, so the events are the crests sent to the
nearest grid point: the set $\mathcal M_K$.

With $N = 16$, $K = 5$, $\varphi = 0$, the five samples above the threshold
(dashed line) give $\mathcal M_5 = \{0, 3, 6, 10, 13\}$,
`x..x..x...x..x..`.

<ThresholdCurve mode="single" :m="5" :k="5" />

Move the crest: the pattern rotates. Try 3 periods and $K = 3$: gaps 5-6-5.

## Step 2: a second sinusoid

Many patterns are not of the form $\mathcal M_K$. The simplest change is to
add a second sinusoid. Here the one of 5 periods has a crest at step 3, and a
weaker one of 8 periods is added. The five samples above the threshold become
$\{0, 3, 6, 10, 12\}$, `x..x..x...x.x...`, which no single sinusoid gives.

<ThresholdCurve mode="sum" :m="5" :offset="3" :m2="8" :amp2="0.42" :offset2="0" :k="5" />

## Step 3: crests that move or shrink

Instead of adding a sinusoid, deform the first one. Let its crests drift
slightly (dashed: the regular curve). The last crest, at 12.8, slides below
12.5 and lands on step 12: the set of step 2. Set the displacement to 0 to
compare.

<ThresholdCurve mode="warp" :m="5" :k="5" :r="2" :disp="0.35" :psi="5.288" />

Or change the heights of the crests with a slow envelope. Here the level is
**fixed**, $\lambda = 0.6$, and nothing else is touched: the envelope sinks
one crest below the level and its event disappears, leaving 4. Set the depth
to 0 and the fifth event comes back.

<ThresholdCurve mode="warp" :m="5" :level="0.6" :am="0.4" :q="1" :chi="2.094" />

With a fixed threshold, the number of events is an output of the model: the
latent decides how many pass. A deeper envelope turns a trough into a small
crest at step 8; with the level lowered to let 6 samples pass, a new event
appears there:

<ThresholdCurve mode="warp" :m="5" :k="6" :am="1.1" :q="1" :chi="0" />

## Step 4: two voices, one sinusoid

Two voices (one per instrument, chapter 6) can read the same sinusoid
differently. With 2 periods, one voice sets its threshold near the top and
gets the crests $\{0, 8\}$; the other thresholds from below and gets the
troughs $\{4, 12\}$.
The two sets never meet.

<ThresholdCurve mode="pair" :m="2" :k="2" :kBottom="2" :amp2="0" />

## Step 5: a shared bank

In general the voices share a small **bank** of sinusoids, the columns of a
matrix $\mathbf H$, and each voice mixes them with its own vector of
**gains** $\boldsymbol\theta$,

$$
\mathbf s = \mathbf H\, \boldsymbol\theta ,
$$

then applies its own threshold, set for its own number of events $K$. A positive gain reads the crests of a
sinusoid, a negative gain its troughs.

The first ensemble has three voices and two sinusoids, of 2 and 8 periods. The *bass drum* (or *kick*, the lowest drum) reads the crests of the
first, $\{0, 8\}$; the *snare* (a sharp, bright drum) reads its troughs,
$\{4, 12\}$; the *hi-hat* (a pair of small cymbals, a short tick) reads only
the second and plays every other step. Listen, then add a sinusoid of 5
periods and raise the first voice's gain on it: that voice leaves the regular
pattern.

<GrooveLatent preset="rock beat" />

Such a set of voices, repeated cycle after cycle, is called a *groove*. A
proposal for reading it: two voices complement each other when their gains
have opposite signs on a shared sinusoid; voices on different sinusoids are
unrelated, even if they coincide on some steps. Compare the voices here:

<GrooveLatent preset="bossa nova" />

On a corpus of 31 textbook ensembles, most voices (72 %) need a single
sinusoid, and the instruments share the positions of the crests. Recorded
drummers often need one more sinusoid, but the sharing still holds.

## In music

| object | known as |
|---|---|
| a set of voices on one bar | a groove |
| voices reading the crests / the troughs / every other step | bass drum (kick) / snare / hi-hat |
| $\{0, 3, 6, 10, 13\}$, `x..x..x...x..x..` | bossa-nova bass drum |
| $\{0, 3, 6, 10, 12\}$, `x..x..x...x.x...` | son clave |
| sinusoids of 1, 2, 4, 8 periods | bar, half bar, beat, eighth note (half a beat) |
| crests and troughs of the sinusoid of 2 periods | the *backbeat* |
| an event added or removed (step 3) | variation of a groove, *fill* |

A sinusoid of 5, 6 or 3 periods can be read as the colour of a style.

*Sources. Fourier descriptions of rhythm are due to <Cite k="amiot2016" />, <Cite k="yust2018" /> and <Cite k="milne2015" />; the corpus of recorded drummers is from <Cite k="gillick2019" />. Proposed here, to our knowledge: one bank of sinusoids shared by several instruments, each read through a threshold. Full list in the [references](/references).*

*The detailed version of this chapter (sparse spectral code, oscillator bank,
cross-spectrum, corpus and Groove MIDI results, prior work) is in the
[notes](/notes/grooves-full).*
