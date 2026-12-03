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

## Step 3: quotient and remainder

In the figure ($N = 16$, $K = 5$, $\varphi = 0$) the events fall at

$$
n = 2, 5, 8, 12, 15, \ 18, 21, 24, 28, 31, \ 34, 37, 40, 44, 47 .
$$

Written this way, the repetition is hidden. Divide each position by $N$,
keeping whole numbers. Take $n = 37$: 16 fits 2 times in 37, since
$2 \times 16 = 32$, and 5 are left over. So

$$
37 = 2 \times 16 + 5 .
$$

This is the *Euclidean division* of $n$ by $N$. In general

$$
n = q\,N + r, \qquad 0 \le r < N ,
$$

where the **quotient** $q$ counts the periods already completed and the
**remainder** $r$ is the position inside the current period.

<DivisionRows />

The same division for all the events above:

| quotient $q$ | positions $n$ | remainders $r = n - 16\,q$ |
|---|---|---|
| 0 | 2, 5, 8, 12, 15 | 2, 5, 8, 12, 15 |
| 1 | 18, 21, 24, 28, 31 | 2, 5, 8, 12, 15 |
| 2 | 34, 37, 40, 44, 47 | 2, 5, 8, 12, 15 |

The remainders repeat and only $q$ changes. So $q$ can be dropped: a pattern
is fully described by its remainders.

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

This gives a direct construction, without the line, in three moves. Take
$N = 16$, $K = 5$, $\varphi = 0$.

1. **Place $K$ evenly spaced points.** Their spacing is $N/K = 3.2$ steps.
   Point number $n$ is at $u[n] = \varphi + n\,N/K$, for
   $n = 0, \ldots, K - 1$.
2. **Project each point**, as in step 1: $P(u[n])$, with its error
   $\varepsilon[n]$.
3. **Gather the results** in a set.

| $n$ | $u[n] = \varphi + n\,N/K$ | $P(u[n])$ | $\varepsilon[n]$ |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 1 | 3.2 | 3 | 0.2 |
| 2 | 6.4 | 6 | 0.4 |
| 3 | 9.6 | 10 | −0.4 |
| 4 | 12.8 | 13 | −0.2 |

The set obtained, $\{0, 3, 6, 10, 13\}$, is written $\mathcal M_K$, here
$\mathcal M_5$. The three moves fit in one line:

$$
\mathcal M_K = \big\{\, P\big(\varphi + n\,N/K\big) \,\big\}_{n=0}^{K-1}
\subset \mathbb Z_N .
$$

It has $K$ elements, $\lvert \mathcal M_K \rvert = K$, where
$\lvert\cdot\rvert$ counts the elements of a set. The offset $\varphi$ turns
the set around the circle: the events of the staircase are one of these
sets. In the figure, the regular polygon (orange) becomes a slightly
deformed one (blue).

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

*Sources. The sets $\mathcal M_K$ are the maximally even sets of <Cite k="clough1991" />, who define them with a floor instead of a rounding; on a grid of time they are the Euclidean rhythms of <Cite k="toussaint2005" />. <Cite k="bresenham1965" /> and <Cite k="bjorklund2003" /> compute the same sets with integers only. Added here: the presentation as a projection with an error. Full list in the [references](/references).*

*The detailed version of this chapter (properties, proofs, drift of the
offset) is in the [notes](/notes/projection-full).*
