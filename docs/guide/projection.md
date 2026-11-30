# 2. Projection onto a lattice

Chapter 1 said that music is a simple signal **projected** onto a grid. The
word has no precise meaning yet: what is a grid, where does a value go, and
what is lost on the way? This chapter defines the projection, with no music
yet: first on one value, then on the simplest possible signal, a straight
line. The result is the main object of the site: a set of points on a grid.

## Step 1: one value

A **lattice** is a set of regularly spaced points on a line: all the multiples
of one step $a$, that is $\ldots, -2a, -a, 0, a, 2a, \ldots$ This site also
calls it a **grid**. If values are measured in units of that step, the
lattice is simply the set of integers $\mathbb Z$.

Take any real value $u$, measured in steps, and send it to the nearest
integer:

$$
P(u) = \arg\min_{z \in \mathbb Z} |u - z| = \lfloor u \rceil ,
$$

where $\lfloor u \rceil$ is the rounding of $u$ to the nearest integer (a
value exactly halfway goes up). What is lost is the **error** $\varepsilon = u - P(u)$. It never exceeds half
a step.

<ScalarProjection />

## Step 2: a straight line

Now take a line that climbs by $K$ every $N$ steps, with $K \le N$:

$$
s[n] = \varphi + \frac{K}{N}\, n, \qquad n = 0, 1, 2, \ldots
$$

with $\varphi$ an offset. Project each sample. The line becomes a staircase,
and each time the staircase climbs one step there is an **event**. Write
$x[n]$ for the signal that marks the events:

$$
x[n] = P(s[n]) - P(s[n-1]) ,
$$

equal to 1 at an event and 0 elsewhere (the line climbs by less than one per
step).

<LineProjection />

Follow the line over several periods of $N$ steps. In each period it climbs
by exactly $K$, an integer, and adding an integer does not change a rounding:
$P(s[n] + K) = P(s[n]) + K$. Therefore

$$
x[n + N] = x[n] .
$$

The line $s[n]$ is not periodic, but the events are: $K$ events per period,
always at the same positions within the period, spread as evenly as the grid
allows. The error $\varepsilon[n]$ repeats in the same way.

This periodicity raises two questions. How should a position be **written**,
so that the repetition shows? And how should what repeats be **drawn**? The
next two steps answer them.

## Step 3: writing a position in base $N$

In the figure ($N = 16$, $K = 5$, $\varphi = 0$) the events fall at

$$
n = 2, 5, 8, 12, 15, \ 18, 21, 24, 28, 31, \ 34, 37, 40, 44, 47 .
$$

Written this way, the repetition is hidden. Split each position into two
numbers instead,

$$
n = q\,N + r, \qquad 0 \le r < N ,
$$

where $q$ is the number of periods already completed and $r$, the
**remainder**, is the position inside the period. The events above all have a remainder in
$\{2, 5, 8, 12, 15\}$, whatever $q$.

The split for a few positions, on the two grids used later:

| $n$ | $N = 12$: $q$, $r$ | $N = 16$: $q$, $r$ |
|---|---|---|
| 0 | 0, 0 | 0, 0 |
| 5 | 0, 5 | 0, 5 |
| 12 | 1, 0 | 0, 12 |
| 16 | 1, 4 | 1, 0 |
| 21 | 1, 9 | 1, 5 |
| 37 | 3, 1 | 2, 5 |
| 47 | 3, 11 | 2, 15 |

The pair $(q, r)$ is the number $n$ **written in base $N$**: $r$ is its last
digit, $q$ what comes before. In base $N$, the periodicity is visible at a
glance: the last digits repeat, only $q$ changes. So $q$ can be dropped, and
a pattern is fully described by its remainders.

Musicians do not use numbers for $q$ and $r$: they give each remainder a
**name**. Chapters 3 and 4 give this dictionary, once the two grids are chosen.

## Step 4: drawing the remainder on a circle

The remainder $r$ runs through $0, 1, \ldots, N - 1$ and then comes back to
0: step $N - 1$ and step 0 are neighbours. A segment would hide this, so the
natural drawing is a **circle** of $N$ steps, written
$\mathbb Z_N = \{0, \ldots, N - 1\}$. Going round once is going through one
period.

On this circle, the events of the staircase occupy $K$ positions. Where do
they come from? The staircase climbs each time the line crosses a value
halfway between two integers. The line is straight, so these crossings are
evenly spaced, $N/K$ steps apart, and each event is the first grid step
after a crossing. The events are therefore $K$ evenly spaced points, each
sent to a neighbouring grid point.

This gives a direct definition, without the line: place $K$ evenly spaced
points on the circle and send each one to the nearest grid point. The set
obtained is written $\mathcal M_K$:

$$
\mathcal M_K = \big\{\, P\big(\varphi + n\,N/K\big) \,\big\}_{n=0}^{K-1}
\subset \mathbb Z_N ,
\qquad \lvert \mathcal M_K \rvert = K ,
$$

where $\lvert\cdot\rvert$ counts the elements of a set and $n$ now numbers
the $K$ points, $n = 0, \ldots, K - 1$. The offset $\varphi$ turns the set
around the circle: the events of the staircase are one of these sets. In the
figure, the regular polygon (orange) becomes a slightly deformed one (blue).

<ProjectionCircle :n="16" :k="5" />

Two facts hold for every $K$ and $N$:

- the gaps between neighbours take at most two values,
  $\lfloor N/K \rfloor$ and $\lceil N/K \rceil$;
- when $K$ divides $N$ the errors can all vanish and the gaps are equal;
  otherwise they cannot.

**Two ways to write the same object.** $\mathcal M_K$ lists the occupied
positions. The **pattern** $x[n]$, $n = 0, \ldots, N - 1$, writes one symbol
per step, as the signal of step 2 did: 1 (or `x`) if $n \in \mathcal M_K$,
0 (or `.`) otherwise. For $N = 16$, $K = 5$, $\varphi = 0$:
$\mathcal M_5 = \{0, 3, 6, 10, 13\}$ and $x[n]$ is `x..x..x...x..x..`.

## In music

| set | $\varphi$ | pattern $x[n]$ | known as |
|---|---|---|---|
| $\mathcal M_5 \subset \mathbb Z_{16}$ | 0 | `x..x..x...x..x..` | bossa-nova bass drum |
| $\mathcal M_3 \subset \mathbb Z_{8}$ | 0.3 | `x..x..x.` | tresillo |
| $\mathcal M_7 \subset \mathbb Z_{12}$ | 0.22 | `x.x.xx.x.x.x` | major scale |
| $\mathcal M_5 \subset \mathbb Z_{12}$ | −0.35 | `x.x.x..x.x..` | pentatonic scale |

On the time grid such sets are known as *Euclidean rhythms* (Toussaint,
2005). On the pitch grid they are *scales*: the sets of notes a piece draws
from. Chapters 3 and 4 explain where the grids of 16 and 12 steps come from.

*Sources. The sets $\mathcal M_K$ are the maximally even sets of <Cite k="clough1991" />, who define them with a floor instead of a rounding; on the time grid they are the Euclidean rhythms of <Cite k="toussaint2005" />. <Cite k="bresenham1965" /> and <Cite k="bjorklund2003" /> compute the same sets with integers only. Added here: the presentation as a projection with an error. Full list in the [references](/references).*

*The detailed version of this chapter (properties, proofs, drift of the
offset) is in the [notes](/notes/projection-full).*
