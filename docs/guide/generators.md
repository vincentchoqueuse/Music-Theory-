# 5. Event generators

Chapter 2 started from $K$ evenly spaced points and sent them to the grid.
But the latent of chapter 1 is a continuous signal, and a curve has no
points to round. What turns a curve into events? This chapter uses one
rule: an event at each maximum of the curve above a threshold, followed by
the projection of chapter 2.

## Step 1: the maxima above a threshold

Write the latent $s(t)$, with the time $t$ counted in steps over one cycle,
$0 \le t < N$. An event is placed at each top of the curve, provided the
curve reaches the level $\lambda$ there:

$$
s'(\tau[n]) = 0 \ \text{(going down)}, \qquad s(\tau[n]) \ge \lambda .
$$

The tops say **when** the events happen. The level says **how many** there
are: moving $\lambda$ removes or restores events but never shifts one.

## Step 2: the events are projected

The times $\tau[n]$ are real numbers. Each one is sent to the nearest step,
$P(\tau[n])$, with an error $\varepsilon[n] = \tau[n] - P(\tau[n])$.

<EventGenerator fixed />

- **One sinusoid** ($m = 5$, second sinusoid at 0). The tops are evenly
  spaced, so the events are the set $\mathcal M_5$ of chapter 2:
  `x...x..x..x..x..`.
- **Raise the second sinusoid to 0.6**, then $\lambda$ from 0 to 1.2. The
  tops now have different heights and leave one by one:
  `x...x..x..x..x..`, `x...x..x..x.....`, `x......x..x.....`,
  `x.........x.....`. No remaining event moves.

The number of events is an output of the model, not a parameter.

## In music

| object | known as |
|---|---|
| the level $\lambda$ | density of a part, from sparse to busy |
| the errors $\varepsilon[n]$ | micro-timing, before quantisation |

*Sources. Detecting the maxima of a signal above a threshold is standard, see <Cite k="kay1998" />. Other decisions exist (level crossing and integrate and fire, the *time encoding machines* of <Cite k="lazar2004" />; the sigma-delta modulator of <Cite k="gray1987" />) and are in the library. Proposed here, to our knowledge: placing such a detector between a musical latent and the grid. Full list in the [references](/references).*
