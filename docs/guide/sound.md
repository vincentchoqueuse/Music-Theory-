# 4. Periodic sounds and scales

Chapter 3 put a grid on time. The height of a sound is also a real number,
its frequency, and an instrument can only hold a finite set of them. Which
ones? This chapter finds what makes two sounds go well together, a simple
ratio of frequencies, and builds a set of 12 sounds on it: the grid of pitch
used in the rest of the site.

## Step 1: period and frequency

A string or a column of air, once set in motion, comes back to the same
state every $T$ seconds. Its sound is **periodic**, with **period** $T$ and
**frequency** $f = 1/T$, in hertz. The ear hears $f$ as a height, the
*pitch*: low for a small $f$, high for a large one. A sound with a definite
frequency is a *note*.

<HarmonicSound />

## Step 2: a sum of sinusoids

The three signals above have the same period but not the same shape, and
they do not sound alike. A signal of frequency $f$ is a sum of sinusoids at
the multiples of $f$ (Fourier):

$$
y(t) = \sum_{k=1}^{H} a[k] \, \sin\!\big(2\pi\, k f\, t + \psi[k]\big) .
$$

On a frequency axis the sound is a set of lines at $f, 2f, 3f, \ldots$ The
amplitudes $a[k]$ depend on the instrument. The positions of the lines do
not.

<HarmonicSound spectrum />

## Step 3: two sounds together

Play two sounds, of frequencies $f$ and $\rho f$. A line of one and a line
of the other coincide, are far apart, or are close but distinct. In the
last case their sum beats and sounds rough. When $\rho = p/q$ is a
fraction, line $p$ of the first sound and line $q$ of the second coincide,
and so do their multiples: the smaller $p$ and $q$, the more lines
coincide.

<TwoSounds />

At $\rho = 2$ every line of the second sound falls on a line of the first.
At $\rho = 3/2$, the next simplest fraction, one line in two does. A set of
sounds should contain these two ratios.

## Step 4: a chain of 3/2, the Pythagorean scale

Two sounds in the ratio 2 are treated as the same note, one *octave* apart:
it is enough to choose sounds in one doubling. With the position
$v = \log_2(f / f_0)$, a ratio becomes a distance and one doubling becomes
one turn of a circle. Distances are given in thousandths of a turn.

The oldest construction repeats the ratio $3/2$, dividing by 2 each time
the sound leaves the turn. Sound $n$ has the frequency

$$
f[n] = f_0 \left(\tfrac{3}{2}\right)^{n} 2^{-\lfloor n \log_2 (3/2) \rfloor} , \qquad n = 0, \ldots, K - 1 .
$$

This is the *Pythagorean scale*.

<ChainCircle />

The chain never closes: a power of 3 is never a power of 2. It comes
closest after 12 ratios: sound $n = 12$ falls 19.6 beside the first one.
This gap is the *Pythagorean comma*. With $K = 12$, every sound has its $3/2$ in the
set except the last, which misses it by one comma.

## Step 5: twelve equal steps

A piece should be able to start from any sound, so the set should look the
same from every sound: the circle is cut into 12 equal angles. The comma is
spread over the 12 links of the chain, 1.6 each, and

$$
f[r] = f_0\, 2^{\,r/12} , \qquad r = 0, \ldots, 11 .
$$

One step is a *semitone*, and the set is called *equal temperament*. The
$3/2$ is no longer exact, but it is missed by 1.6 from every sound instead
of 19.6 from one.

<ScaleCircle />

Each of the 12 sounds has a name. Seven have a name of their own,
C D E F G A B. The five others are named after a neighbour, with ♯
(*sharp*) for $+1$ and ♭ (*flat*) for $-1$. By convention $r = 9$ is at
440 Hz.

| $r$ | name | name in French | chain of $3/2$ (Hz) | equal steps (Hz) |
|---|---|---|---|---|
| 0 | C | do | 261.63 | 261.63 |
| 1 | C♯ or D♭ | do♯ or ré♭ | 279.38 | 277.18 |
| 2 | D | ré | 294.33 | 293.66 |
| 3 | D♯ or E♭ | ré♯ or mi♭ | 314.31 | 311.13 |
| 4 | E | mi | 331.12 | 329.63 |
| 5 | F | fa | 353.59 | 349.23 |
| 6 | F♯ or G♭ | fa♯ or sol♭ | 372.51 | 369.99 |
| 7 | G | sol | 392.44 | 392.00 |
| 8 | G♯ or A♭ | sol♯ or la♭ | 419.07 | 415.30 |
| 9 | A | la | 441.49 | 440.00 |
| 10 | A♯ or B♭ | la♯ or si♭ | 471.46 | 466.16 |
| 11 | B | si | 496.68 | 493.88 |

After 12 steps the circle starts again one octave higher. A position on the
whole axis is $n = 12\,q + r$ (chapter 2), the table is $q = 4$, and

$$
f[n] = 440 \cdot 2^{\,(n - 57)/12} .
$$

This is the grid of pitch. Any frequency $f$ has a position
$u = 57 + 12 \log_2(f / 440)$ in steps and is sent to the nearest one,
$P(u)$, with an error $\varepsilon$, as in chapter 2.

<KeySet :steps="[0,1,2,3,4,5,6,7,8,9,10,11,12]" label="one key per step: white for the seven plain names, black for the five others" />

On a written *score*, the five lines (the *staff*) hold the seven plain
names, one per line or space. A ♯ or a ♭ is written beside the note.

<StaffSteps />

## In music

| object | known as |
|---|---|
| the frequency $f$ of a periodic sound | its *pitch*; the sound is a *note* |
| the component at $f$ / at $2f, 3f, \ldots$ | the *fundamental* / the *harmonics* |
| the amplitudes $a[k]$ | the *timbre* of the instrument |
| two notes heard together | an *interval*, *consonant* when lines coincide, *dissonant* when they beat |
| the ratio 2 / $3/2$ / $5/4$ | an *octave* / a *perfect fifth* / a *major third* |
| a set of sounds in one doubling | a *scale* |
| chains of 5 / 7 / 12 sounds | pentatonic / diatonic / chromatic scale |
| sounds placed so that $5/4$ is exact too, from one sound only | *just intonation* (Zarlino, 1558) |
| 12 equal steps / one step | *equal temperament* (*gamme tempérée*) / a *semitone* |
| $q$ and $r$ in $n = 12\,q + r$ | the octave number and the name of the note |
| the five lines of the written score | the *staff* |

*Sources. The decomposition of a periodic signal is due to <Cite k="fourier1822" />. <Cite k="helmholtz1863" /> explained why simple frequency ratios blend by the coincidence of harmonics and the beating of those that are close, and compares the constructions of scales. The logarithmic model of sensation is due to <Cite k="fechner1860" />. The reference 440 Hz is the standard <Cite k="iso16" />. Nothing in this chapter is new. Full list in the [references](/references).*
