# 12. Random latents

Until now the latent was exact: $K$ evenly spaced points, projected onto a
grid of $N$ steps to give the set $\mathcal M_K$ (chapter 2). A human player
is never exact. This chapter adds a small random error to the latent and
looks at what the projection does with it.

## Step 1: add noise before the projection

Shift each of the $K$ points by a random amount $w[n]$:

$$
u[n] = \varphi + n\,\frac NK + w[n], \qquad w[n] \sim \mathcal N(0, \sigma^2),
\qquad n = 0, \ldots, K - 1 .
$$

$\mathcal N(0, \sigma^2)$ is the Gaussian law: errors are centred on zero, and
their typical size is $\sigma$, counted in steps. It is the usual choice for
an error that adds up many small independent causes. The $w[n]$ are drawn
independently, and the projection $P(u[n])$ is unchanged.

## Step 2: the projection absorbs small errors

Each grid point $z$ owns a **cell**: the values from $z - \tfrac12$ to
$z + \tfrac12$, all sent to $z$. As long as the noise leaves a point inside
its cell, the result is exactly the same as without noise.

How much room does each point have? Take $N = 16$, $K = 5$, $\varphi = 0$.
The exact points are $0$, $3.2$, $6.4$, $9.6$, $12.8$ and they project onto
$\mathcal M_5 = \{0, 3, 6, 10, 13\}$, with errors
$\varepsilon = 0$, $0.2$, $0.4$, $-0.4$, $-0.2$. The point at $0$ sits in the
middle of its cell: it has half a step of room on each side. The points at
$6.4$ and $9.6$ sit only $0.1$ step from a border. The fragile points are
those the exact projection already had to move the most.

## Step 3: raise the noise

In the widget, the top line is one random draw of the latent and its
projection. The histogram shows, for each step, how often it is occupied over
3000 draws. Play the latent, then its projection, to hear the difference.
Raise $\sigma$ slowly.

<StochasticGrid :n="16" :k="5" />

- **$\sigma = 0.02$ step**: the pattern never changes. All the noise stays
  inside the cells.
- **$\sigma = 0.1$ step**: the pattern is unchanged only 71 % of the time,
  because of the two fragile points.
- **$\sigma = 0.3$ step**: these two points hesitate between two cells. The
  histogram shows pairs of unequal bars, $0.63$ on step 6 and $0.37$ on
  step 7.
- **$\sigma \gtrsim 2$ steps**: the latent is forgotten. The histogram is
  flat, about $0.28$ on every step, and two points sometimes fall in the same
  cell.

## Step 4: no latent at all

As a point of comparison, remove the structure: draw the five points
uniformly over the 16 steps. Half the time two of them fall in the same cell.
And among the 4368 ways to place 5 points on 16 steps, only 16 are perfectly
even: the rotations of $\mathcal M_5$. A pattern drawn at random is almost
never as even as those of chapter 2. Finding an even pattern in a piece is
therefore a sign of a latent, not an accident.

The model is also read backwards, from a recording. The same pattern is
played over many cycles; for each point, collect the errors $\varepsilon$
between the played time and the grid. Their mean $\hat\mu[n]$ estimates a
systematic shift, and their spread $\hat\sigma[n]$ estimates the noise at
that position.

## In music

| object | known as |
|---|---|
| `x..x..x...x..x..` played with a small $\sigma$ | a drummer playing the bossa-nova bass drum |
| the projection $P(u[n])$ of played times | the "quantise" function of a sequencer |
| adding the noise $w[n]$ back | "humanise" |
| the errors $\varepsilon$ of a player | micro-timing |
| $\hat\mu[n]$ and $\hat\sigma[n]$ for each position | micro-timing profile |
| a systematic delay of the events between the beats | swing |

Swing is not noise: it shows in the means $\hat\mu[n]$, not in the spreads. It
is a change of the latent itself.

*Sources. The data on recorded drummers come from <Cite k="gillick2019" />. The noise model before the projection is a proposal of this site. Full list in the [references](/references).*

*The detailed version of this chapter (survival probability per event, the
uniform null model, other random latents) is in the
[notes](/notes/stochastic-full).*
