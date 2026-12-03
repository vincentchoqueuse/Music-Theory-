# 10. Distances to evenness

Chapter 2 built the most even way to place $K$ points on a grid of $N$
steps: the set $\mathcal M_K$. Real patterns are rarely that even, and part
of their character lies in how they differ. This chapter measures how far
any pattern is from $\mathcal M_K$, then adds a second measure that depends
on where the cycle starts.

## Step 1: the reference family

Changing the offset $\varphi$ only turns $\mathcal M_K$ around the circle:
for given $K$ and $N$, all the sets $\mathcal M_K$ are rotations of one
another. Call this reference family $\mathcal E_{K,N}$. For $N = 16$ and
$K = 5$ it holds the 16 rotations of `x..x..x...x..x..`.

## Step 2: count the moves

Take any set $\mathcal A \subset \mathbb Z_N$ with
$\lvert \mathcal A \rvert = K$. Slide its points, one step at a time, until
the set belongs to the reference family. The smallest number of moves is the
**distance to evenness**:

$$
D(\mathcal A) = \min_{\mathcal M_K \in\, \mathcal E_{K,N}}
\ \sum_{n=0}^{K-1} \lvert a[n] - m[n] \rvert_N ,
$$

where $a[n]$ and $m[n]$ are the points of $\mathcal A$ and of $\mathcal M_K$,
paired in the cheapest way, and $\lvert a - m \rvert_N$ is the number of
steps between $a$ and $m$ by the shorter way around the circle. $D = 0$
means already even.

| pattern, $N = 16$, $K = 5$ | $D$ |
|---|---|
| `x..x..x...x..x..` | 0 |
| `x..x..x...x.x...` | 1 |
| `x...x.x...x.x...` | 2 |
| `xxxxx...........` | 12 |

The second pattern is the first with its last point moved from 13 to 12: one
move. Reading $D$ as *tension*, the feeling that a pattern pulls away from
rest, is a proposal, not a law of perception.

## Step 3: a second measure, tied to the origin

Every rotation of a pattern has the same $D$. Yet step 0, the start of the
cycle, is heard as the strongest. Chapter 3 gave each step a **weight**: the
number of zeros that end its writing in base 2. Step 0 has weight 4, step 8
weight 3, steps 4 and 12 weight 2, the other even steps 1, the odd ones 0.

For each point, take the strongest empty step before the next point. If it is
stronger than the step the point sits on, add the difference of weights. The
total $S$ is high when events fall on weak steps and leave strong steps
silent just after, a situation called *syncopation*.

| pattern | $D$ | $S$ |
|---|---|---|
| `x...x...x...x...` | 0 | 0 |
| `x..x..x...x..x..` | 0 | 6 |
| `..x...x...x...x.` | 0 | 7 |
| `xxxxx...........` | 12 | 1 |

The two measures disagree. The third pattern, the first one rotated by two
steps, is perfectly even and has the largest $S$. The last one, a single
block, is the farthest from evenness and has almost no syncopation. Tension
then has at least two axes: one inside the pattern, one relative to the
origin.

## Step 4: the same distance, another target

Nothing forces the target to be even. On the pitch grid $N = 12$, a *chord*
is a set of steps sounded together. Take
$\mathcal A = \{7, 11, 2, 5\}$ and a target $\mathcal B = \{0, 4, 7\}$, and
send each point of $\mathcal A$ to the nearest point of $\mathcal B$:

$$
P_{\mathcal B}(a) = \arg\min_{b \in \mathcal B} \lvert a - b \rvert_N .
$$

Step 7 stays, 11 goes to 0, 2 goes to 0 or 4, and 5 goes to 4: a total of
$0 + 1 + 2 + 1 = 4$ steps. The points 11 and 5, half a circle apart (a
*tritone*), move by one step in opposite directions.

## In music

| object | known as |
|---|---|
| `x..x..x...x..x..` | bossa-nova bass drum |
| `x..x..x...x.x...` | son clave (3-2) |
| `x...x.x...x.x...` | shiko |
| `x...x...x...x...` / `..x...x...x...x.` | the beats / the off-beats |
| $D$ | Toussaint's swap distance |
| weights of the steps | metric hierarchy |
| $S$ | syncopation, as measured by Longuet-Higgins and Lee |
| $\{7, 11, 2, 5\} \to \{0, 4, 7\}$ | the chord G7 resolving to C major (voice leading) |

*Sources. The distance by moves of one step is the swap distance of <Cite k="toussaint2013" />; the weights of the steps follow <Cite k="longuet-higgins1984" />; the distance between chords is the voice leading of <Cite k="tymoczko2011" />. The reading of these distances as tension is a proposal. Full list in the [references](/references).*

*The detailed version of this chapter (Fourier unevenness, latent residual,
metric weights, voice leading) is in the [notes](/notes/tension-full).*
