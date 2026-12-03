# 9. The Fourier view

Chapters 2 to 8 built even sets. This chapter goes the other way: given any
pattern, how even is it, and with which offset? The tool is the Fourier
transform, which chapter 4 used to split a periodic sound into components,
now applied to the pattern $x[n]$ of chapter 2 (1 on the occupied
steps, 0 elsewhere).

## Step 1: one arrow per event

To test whether a pattern repeats $k$ times per turn, wrap the $N$ steps $k$
times around a circle: step $n$ goes to the angle $-2\pi k n / N$. Draw an
arrow of length 1 at the angle of each event and add the arrows:

$$
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j 2\pi k n / N} , \qquad j = \sqrt{-1} .
$$

This is the **Fourier transform** of the pattern, and $k$ is a frequency
index. Events spaced by $N/k$ steps land on the same angle, so their arrows
add up. Events placed otherwise point in different directions and partly
cancel. The length $\lvert X[k] \rvert$ is at most the number of events, and
it is large when the pattern is close to a regular one of period $N/k$.

## Step 2: evenness is the length of $X[K]$

For a pattern with $K$ events, look at the index $k = K$. $K$ evenly spaced
points would give $K$ aligned arrows, of total length $K$. Sending each
point to the grid, with its error $\varepsilon[n]$, turns its arrow by
$2\pi K \varepsilon[n] / N$, and the sum shrinks. The smaller the errors, the
longer the sum: the patterns that keep $\lvert X[K] \rvert$ largest are
exactly the sets $\mathcal M_K$ of chapter 2 (Amiot, 2007). Dividing by that
maximum gives a number between 0 and 1, the **evenness**:

$$
\eta = \frac{\lvert X[K] \rvert}{\lvert X[K] \rvert \ \text{of}\ \mathcal M_K} .
$$

Click the dots to build a pattern. The orange bar is $\lvert X[K] \rvert$,
where $K$ is the current number of events.

<PatternFourier :n="12" init="x.x.xx.x.x.x" />

The seven-event pattern shown is $\mathcal M_7$ of chapter 8: its evenness
is 1. Remove or move a dot and the orange bar drops. Press "make it even"
and it returns to its maximum.

## Step 3: read a pattern

The other bars say which periods a pattern contains. Listen to each pattern
as you change it.

<PatternFourier :n="16" init="x..x..x...x.x..." />

This five-event pattern on 16 steps is one step away from $\mathcal M_5$:
its evenness is $0.848$. Move the dot at 12 to 13 and it becomes 1.

Now try `x...x...x...x...`. Four events spaced by 4 steps: every bar is zero
except $k = 0, 4, 8, 12$. The pattern is a pure pulse of period 4.

## Step 4: the angle of $X[K]$ gives the offset

$X[K]$ is an arrow, so it also has an angle, $\arg X[K]$. For $K$ evenly
spaced points with offset $\varphi$, all the arrows sit at the angle
$-2\pi K \varphi / N$. Reading the angle backwards gives an estimate of the
offset from the data alone:

$$
\hat\varphi = -\frac{N}{2\pi K}\, \arg X[K] \pmod{N/K} .
$$

One complex number thus answers the two questions of the opening: its
length says how even the pattern is, its angle says where the even points
sit. This is the first step of analysis, going from the data back to the
latent.

## In music

| object | known as |
|---|---|
| evenness 1 | maximal evenness: Euclidean rhythms, diatonic and pentatonic scales |
| $\lvert X[k] \rvert$, $k = 1, \ldots, 6$, on 12 steps | Quinn's six qualities of a chord |
| $k = 5$ on 12 steps | diatonicity; the circle of fifths |
| angle of $X[5]$ | the key signature |
| `x...x...x...x...` | four on the floor |
| `x..x..x...x.x...`, evenness $0.848$ | son clave |
| energy at a period that does not divide the cycle | a reading of syncopation |

*Sources. Evenness measured by $\lvert X[K] \rvert$ is due to <Cite k="quinn2006" /> and <Cite k="amiot2007,amiot2016" />; <Cite k="yust2018" /> and <Cite k="milne2015,milne2017" /> apply Fourier transforms to rhythm. Nothing in this chapter is new. Full list in the [references](/references).*

*The detailed version of this chapter (projectors, theorem, offset estimator,
worked values, code) is in the [notes](/notes/fourier-full).*
