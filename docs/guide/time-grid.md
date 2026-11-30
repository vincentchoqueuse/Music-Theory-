# 3. The time grid

Chapter 2 defined the projection $P(u)$ onto a uniform grid and its error
$\varepsilon$, on abstract values. Music places events on two axes: **when**
a sound happens, and **how high** it is. Each axis needs its grid, and a
grid has a size: how many steps, and why that number? This chapter answers
for time, by building the grid from halvings; chapters 4 and 4 answer for
frequency. No musical knowledge is assumed.

## Step 1: a uniform grid on time

Music usually repeats a short cycle of fixed duration (a *bar*). Cut the
cycle into $N$ equal steps of duration $\Delta$. An event played at time $t$
has position $u = t / \Delta$ and is sent to the nearest step $P(u)$, with an
error $\varepsilon$, exactly as in chapter 2.

How many steps? The simplest way to subdivide a duration is to cut it in
two, and to do it again. The usual choice is four halvings, $N = 16 = 2 \cdot 2 \cdot 2 \cdot 2$:
for a cycle of 2 seconds, steps of $0.125$ s.

Five events played by hand, on 16 steps of $0.125$ s, land on steps 0, 3, 6,
10 and 12. The errors, at most $0.08$ step, are the timing the grid discards.
Listen to the events as played, then on the grid.

<GridRuler mode="time" />

## Step 2: the sixteen steps in base 2

Since 16 is four halvings, write each step $r = 0, \ldots, 15$ of the cycle with four binary digits,

$$
r = 8\,b_3 + 4\,b_2 + 2\,b_1 + b_0 , \qquad b_3, b_2, b_1, b_0 \in \{0, 1\} .
$$

Each digit answers one halving: $b_3$ says in which half of the cycle the
step lies, $b_2$ in which half of that half, and so on. A step whose writing
ends with zeros sits exactly on the boundary of several halvings. Count
these final zeros and call the result the **weight** of the step:

<BinarySteps />

The weight orders the steps: step 0 (`0000`) first, then step 8 (`1000`),
then 4 and 12, then the other even steps, then the odd ones. Listeners tend
to hear heavy steps as points of support. This single number gives the
rhythmic vocabulary of musicians:

| binary writing of $r$ | weight | steps | known as |
|---|---|---|---|
| `0000` | 4 | 0 | the *downbeat*, the strong beat of the bar |
| `1000` | 3 | 8 | the half-strong beat (beat 3) |
| `?100` | 2 | 4, 12 | the weak beats (beats 2 and 4) |
| `??10` | 1 | 2, 6, 10, 14 | the *off-beats*, said "and" |
| `???1` | 0 | odd steps | the sixteenth notes, said "e" and "a" |

The first two digits, $b_3 b_2$, number the four **beats** of the cycle, the
pulse one taps with the foot; the last two give the place inside the beat.
This is how musicians count aloud: "1 e and a, 2 e and a, …". Step
$r = 10$ is `1010`: beat 3, place "and".

The same four digits give the **durations** of musical notation. Each digit
has a place value, 8, 4, 2 or 1 steps, and each place value has a name:

| duration in steps | fraction of the cycle | name | name in French |
|---|---|---|---|
| $16 = 2^4$ | 1 | whole note | ronde |
| $8 = 2^3$ | 1/2 | half note | blanche |
| $4 = 2^2$ | 1/4 | quarter note | noire |
| $2 = 2^1$ | 1/8 | eighth note | croche |
| $1 = 2^0$ | 1/16 | sixteenth note | double croche |

The English names are simply the fractions. A duration that is not a power
of 2 is written as a sum, like any number in base 2: 3 steps is $2 + 1$, a
*dotted* eighth note (the dot adds half of the value); 6 steps is $4 + 2$, a
dotted quarter note. The weight of a step is then the longest of these
durations that can start there on its own grid: a half note on step 8, a
quarter note on steps 4 and 12, and so on.

An event on a light step, with silence on the heavier step that follows, is
a *syncopation*; chapter 9 measures it with these weights.

Other cycles are cut with other bases. A cycle of 12 steps can be
$2 \cdot 2 \cdot 3$ or $3 \cdot 2 \cdot 2$: same steps, different weights.
This choice of bases is called the *metre*.

## Step 3: a line projected on the time grid

The grid is ready; put the latent of chapter 2 on it. The straight line

$$
s[n] = \varphi + \frac{K}{N}\, n , \qquad n = 0, 1, 2, \ldots
$$

climbs by $K$ per cycle of $N = 16$ steps. Project it, $P(s[n])$: each time
the staircase climbs there is an event,
$x[n] = P(s[n]) - P(s[n-1])$. The result is $K$ events per cycle, spread as
evenly as 16 steps allow: a set $\mathcal M_K \subset \mathbb Z_{16}$, here
a **rhythm**. Listen to three cycles; the soft low tick marks the four beats
of each cycle.

<LineProjection :n="16" :k="5" :phi="0.5" sound />

With $K = 4$ the events fall exactly on the beats: 4 divides 16 and the
error is zero. With $K = 5$ they cannot: the events are at steps
$\{0, 4, 7, 10, 13\}$, with gaps 4, 3, 3, 3, 3, and the rhythm leaves the
beats. Try $K = 3$ and $K = 7$. The offset $\varphi$ rotates the rhythm
around the cycle.

Rhythms obtained this way are called *Euclidean rhythms*; many traditional
rhythms are of this form (Toussaint, 2005).

The time axis now has its grid, a circle of 16 steps, each with a weight,
and its first patterns.

## In music

| object | known as |
|---|---|
| one cycle of 16 steps | one bar of 4/4 in sixteenth notes |
| $q$ and $r$ in $n = 16\,q + r$ | the bar number and the step in the bar |
| number of final zeros of $r$ in base 2 | metric weight: strong beat, weak beat, off-beat |
| place values 16, 8, 4, 2, 1 of the binary digits | whole, half, quarter, eighth, sixteenth note |
| a duration $2^a + 2^{a-1}$ | a dotted note |
| the list of bases, $2 \cdot 2 \cdot 2 \cdot 2$ or $2 \cdot 2 \cdot 3$ | the metre (4/4, 6/8, 3/4) |
| $\mathcal M_K \subset \mathbb Z_{16}$ | a Euclidean rhythm |
| `x...x...x...x...` / `x..x..x...x.x...` | four on the floor / son clave |
| $\varepsilon$ on the time axis | micro-timing |

*Sources. Euclidean rhythms are due to <Cite k="toussaint2005" />. The weights of the steps follow <Cite k="longuet-higgins1984" />. Nothing in this chapter is new. Full list in the [references](/references).*

*The detailed version of this chapter is in the [notes](/notes/grids-full).*
