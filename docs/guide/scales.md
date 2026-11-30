# 7. Nested projections

Chapter 4 gave the pitch grid its 12 steps. A piece does not use them all:
which ones does it keep, and which of those does it play together? This
chapter answers both questions with the set $\mathcal M_K$ of chapter 2,
$K$ evenly spaced points sent to a grid: once on the 12 steps, then a
second time, inside the set itself.

## Step 1: seven points on twelve steps

On the pitch grid of chapter 4, each of the 12 steps is a *note*. A piece rarely uses all 12 steps: it draws its notes
from a subset, called a *scale*.

Which subset? Take $\mathcal M_K$ with a $K$ that does not divide 12. The
gaps then take two sizes, so each point has its own surroundings and can be
told from the others. With an even set such as $\mathcal M_6$, every point
looks the same. The usual choice is $K = 7$: it is also the chain of seven sounds linked by
the ratio $3/2$ (chapter 4). With $\varphi = 0.22$,

$$
\mathcal M_7 = \{0, 2, 4, 5, 7, 9, 11\} , \qquad \texttt{x.x.xx.x.x.x}
$$

with gaps of two steps and one step.

<ProjectionCircle :n="12" :k="7" :phase="0.22" mode="pitch" />

Move the offset slowly: one point jumps at a time, and the set keeps six of
its seven points.

## Step 2: the five steps left over

The steps that $\mathcal M_7$ does not use are $\{1, 3, 6, 8, 10\}$. They
are themselves a set $\mathcal M_5$: the complement of an even set is even.

## Step 3: project a second time

Notes played together form a *chord*. Neighbours in $\mathcal M_7$ are only
one or two steps apart, and such close frequencies clash (chapter 4). A chord should therefore spread its points across the set. Spreading
points evenly is what chapter 2 does, so we apply it again, to the 7 elements
of $\mathcal M_7$ instead of the 12 steps.

Number the elements of $\mathcal M_7$ in increasing order,
$m[0] < m[1] < \cdots < m[6]$. Build a set $\mathcal M_3 \subset \mathbb Z_7$
of 3 indices among these 7, with the rule of chapter 2. Then read the
elements at these indices:

$$
m[\mathcal M_3] = \{\, m[d] : d \in \mathcal M_3 \,\} \subset \mathbb Z_{12} .
$$

<NestedDiagram />

$\mathcal M_3$ is even among the 7 indices. But $m[\mathcal M_3]$ is not even
on the 12 steps: its gaps are inherited from the uneven first projection.

## Step 4: three points among seven

With $N = 7$, $K = 3$ and $\varphi = -0.3$, $\mathcal M_3 = \{0, 2, 4\}$:
every other index. Then $m[\mathcal M_3] = \{0, 4, 7\}$, with gaps 4-3-5 on
the twelve steps. Steps 4 and 7 are the nearest to the simple ratios $5/4$
and $3/2$ of chapter 4, at $12 \log_2 \rho = 3.86$ and $7.02$.

<ChordProjection />

The outer circle is $\mathbb Z_{12}$ with $\mathcal M_7$; the inner circle
holds its seven indices. Try:

- **"degree ▶"**: shift the three indices by one, seven times. On the outer
  circle the gaps are 4-3-5 three times, 3-4-5 three times and 3-3-6 once.
- **Four points instead of three**: four kinds of gaps appear.
- **Move the inner offset slowly**: one point jumps at a time, and each set
  keeps two points of the previous one. Chapter 13 follows these paths.

## In music

| object | known as |
|---|---|
| an occupied step / an index $d$ in $\mathcal M_7$ | a note / a degree of the scale |
| $\mathcal M_7 \subset \mathbb Z_{12}$, `x.x.xx.x.x.x` | a scale: the diatonic (major) scale |
| $\mathcal M_5 \subset \mathbb Z_{12}$ | pentatonic scale |
| $\mathcal M_2, \mathcal M_3, \mathcal M_4, \mathcal M_6 \subset \mathbb Z_{12}$ | tritone, augmented triad, diminished seventh, whole-tone scale |
| the 7 starting points of $\mathcal M_7$ / its 12 shifts | the 7 modes / the 12 keys |
| the jump of 7 steps | a fifth; repeating it gives the circle of fifths |
| $m[\mathcal M_3]$ | a chord of three notes, a *triad* |
| gaps 4-3-5 / 3-4-5 / 3-3-6 | major / minor / diminished triad |
| walk of "degree ▶" | C, Dm, Em, F, G, Am, B° |

The kind of a chord is decided by the scale it lives in. This construction is
due to Clough and Douthett (1991) and Douthett (2008); Yust (2013) calls it
*iterated quantization*. See the [references](/references).

*The detailed version of this chapter (symmetries, complement proof, generated
sets, references, code) is in the [notes](/notes/scales-full).*
