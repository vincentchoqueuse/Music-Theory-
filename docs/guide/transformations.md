# 11. Transformations

Chapter 2 gave a set $\mathcal M_K$ of $K$ points on a grid of $N$ steps, and
chapter 10 two measures on it. A piece does not repeat one set: it varies
it. Which changes keep its character, and which destroy it? This chapter
changes the set, either directly,
after the projection (steps 1 to 3), or through its latent, before the
projection (step 4).

## Step 1: rotation and reflection

The simplest change moves every point by the same number of steps $r$:

$$
n \;\mapsto\; (n + r) \bmod N ,
$$

where $\bmod N$ wraps the result around the circle (16 becomes 0 when
$N = 16$). This is a **rotation**. The **reflection** reads the circle the
other way round, $n \mapsto (-n) \bmod N$.

Both keep every gap between neighbours, so an even set stays even. Take
$\mathcal M_5 = \{0, 3, 6, 10, 13\}$ on $N = 16$, the pattern
`x..x..x...x..x..`:

- rotated by $r = 2$: `..x..x..x...x..x`;
- reflected: the same pattern, which is its own mirror image.

A rotation only changes the position relative to step 0. Over its 16
rotations this pattern keeps $D = 0$ (chapter 10), while its syncopation $S$
takes every value from 5 to 9.

On the pitch grid a rotation is called a *transposition*: the same set,
higher or lower. Rotating $\mathcal M_7 \subset \mathbb Z_{12}$ so that each
of its 7 points in turn sits on step 0 gives 7 different patterns, its
*modes*.

## Step 2: complement

Swap the occupied and the empty steps: the **complement** of a set is
$\mathbb Z_N \setminus \mathcal M_K$, with $N - K$ points. The gaps of one
are the blocks of the other, so the complement of an even set is even. The
complement of the pattern above is `.xx.xx.xxx.xx.xx`, a set
$\mathcal M_{11}$.

## Step 3: multiplication

Rotation adds a constant. One can also multiply:

$$
n \;\mapsto\; (h\, n) \bmod N ,
$$

with $h$ an integer that has no common factor with $N$. This condition
guarantees that two steps never land on the same one: the $N$ steps are only
reordered.

Multiplication does not keep the gaps, so it does not keep evenness. To
measure this, use the *evenness* of chapter 9: $\lvert X[K] \rvert$ divided
by its largest possible value, between 0 and 1. On $N = 12$ with $h = 7$:

- the block $\{0, 1, \ldots, 6\}$, evenness $0.072$, becomes
  $\{0, 7, 2, 9, 4, 11, 6\}$, evenness $1.000$;
- the even set $\{0, 2, 3, 5, 7, 9, 10\}$ becomes the block
  $\{9, 10, 11, 0, 1, 2, 3\}$.

## Step 4: change the latent

The three maps above act on the result. One can also change the latent ($K$,
$\varphi$ or the grid $N$) and project again.

**Change $N$.** Keep three evenly spaced points and change only the grid. The
widget starts at $N = 8$, $K = 3$; set $N$ to 12, then to 16.

<ProjectionCircle :n="8" :k="3" />

On 8 steps the gaps are 3-2-3. On 12 they are 4-4-4 and every error
$\varepsilon$ vanishes. On 16 they are 5-6-5. Only 12 is divisible by 3.

**Change $K$.** Adding one point to the latent moves almost all the points of
the set, not just one. On $N = 16$, $\mathcal M_4$ and $\mathcal M_5$ share
at most 2 steps, whatever their rotations.

## In music

| map | known as, on 12 pitches | known as, on 16 steps |
|---|---|---|
| rotation | transposition | metric displacement |
| rotations of $\{0, 2, 3, 5, 7, 9, 10\}$ that put a point on step 0 | the seven diatonic modes | the rotations of a timeline |
| reflection | inversion (major ↔ minor triad) | retrograde |
| complement | diatonic ↔ pentatonic scale | a rhythm ↔ its rests |
| multiplication by 7 | chromatic order ↔ circle of fifths | |
| $K = 3$ on $N = 8$ or 16, against $N = 12$ | | tresillo, against an even triplet |

Variation and modulation largely consist in applying such maps to a pattern
or to its latent.

*Sources. Rotation, reflection, complement and multiplication of sets are standard tools of mathematical music theory; see <Cite k="amiot2016" /> and <Cite k="tymoczko2011" />. Added here: transforming the latent before the projection. Full list in the [references](/references).*

*The detailed version of this chapter (effect on the DFT, latent
transformations, commutation with the projection) is in the
[notes](/notes/transformations-full).*
