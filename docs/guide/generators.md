# 5. Event generators

Chapter 2 started from $K$ evenly spaced points and sent them to the grid.
But the latent of chapter 1 is a continuous signal, and a curve has no
points to round. Who decides where the events are? This chapter gives the
decision to the grid itself: the grid is a clock, and at each step a small
machine reads the latent and lets an event through, or not. Latent and
machine are written together as one model with a state.

## Step 1: a state and a decision

The grid of $N$ steps sends one pulse per step, $n = 0, \ldots, N - 1$. The
latent is a continuous signal $s(t)$, with the time $t$ counted in steps;
at pulse $n$ only its sample $s[n] = s(n)$ is read. A decision reads this
sample and lets the pulse pass, $x[n] = 1$ and there is an event, or blocks
it, $x[n] = 0$.

<GateDiagram />

Now write the three boxes as equations. Nothing in a sample says where it
comes from or where it goes: what has to be carried from one pulse to the
next? The answer is a **state**, and the whole chain is a *state-space
model*, in three lines:

$$
\begin{aligned}
\mathbf s[n] &= \mathbf A\, \mathbf s[n-1] && \text{the latent moves,} \\
z[n] &= g\big(z[n-1],\, s[n]\big) && \text{the decision remembers,} \\
x[n] &= h\big(z[n-1],\, s[n]\big) && \text{the decision answers.}
\end{aligned}
$$

**The latent.** Its state is a vector $\mathbf s[n]$ whose first entry is
the sample $s[n]$; the matrix $\mathbf A$ moves it by one step.

Take the latent used in all this chapter, a sinusoid with $K$ periods per
cycle of $N$ steps. Between two pulses its angle grows by
$\omega = 2\pi K/N$. Its state is a point of the circle of radius 1, and
$\mathbf A$ is the matrix that turns a point by $\omega$:

$$
\mathbf s[n] = \begin{bmatrix} \cos(\omega n) \\ \sin(\omega n) \end{bmatrix} ,
\qquad
\mathbf A = \begin{bmatrix} \cos\omega & -\sin\omega \\ \sin\omega & \cos\omega \end{bmatrix} ,
\qquad
\mathbf s[0] = \begin{bmatrix} 1 \\ 0 \end{bmatrix} .
$$

The first entry is the sample, $s[n] = \cos(\omega n)$. The second entry
is not heard, but it is needed: a cosine alone does not say whether it is
going up or down, the pair does. The matrix holds the frequency, through
$\omega$; the starting point $\mathbf s[0]$ holds the phase. For $N = 16$
and $K = 5$, $\omega = 2\pi \cdot 5/16$: the point makes $5/16$ of a
turn at each pulse, and is back at its start after 16 pulses and 5 turns.

**The decision.** It reads $s[n]$ and may keep a memory $z[n]$ of the
earlier pulses. Choosing a decision is choosing the two functions $g$ and
$h$. The next steps study the two simplest choices.

## Step 2: a detector of tops

The events should sit where the latent is highest. A top cannot be seen in
one sample: the decision has to compare it with its neighbours. Its memory
is therefore the last two samples read,

$$
z[n] = \big(s[n-1],\, s[n]\big) .
$$

At pulse $n$ it holds three samples in a row. If the middle one is not
below the one before and is above the new one, the middle step was a top:

$$
x[n-1] = \begin{cases} 1 & \text{if } s[n-2] \le s[n-1] \text{ and } s[n-1] > s[n] , \\ 0 & \text{otherwise.} \end{cases}
$$

The answer given at pulse $n$ is about step $n - 1$: the detector knows a
top one pulse late. The steps are on a circle: before step $0$ comes step
$N - 1$.

The same three samples give the bottoms too. A top or a bottom is a step
where the difference between neighbours changes sign, that is where the
product $(s[n-1] - s[n-2])\,(s[n] - s[n-1])$ is negative or zero; the sign
of the last difference then says which of the two it is.

Take for latent the sinusoid of step 1, with $K$ periods per cycle and a
crest at $t = \varphi$,

$$
s(t) = \cos\!\big(2\pi K\,(t - \varphi)/N\big) .
$$

Here is the rule at work on it, pulse by pulse, for $N = 16$, $K = 5$ and
$\varphi = 0$:

<DetectorDiagram part="tops" />

Its crests are at $t = \varphi + n\,N/K$, $n = 0, \ldots, K - 1$: the $K$
evenly spaced points of chapter 2. Around each crest, the highest sample is
the one of the nearest step. The detector therefore writes each crest at its
nearest step: it does the projection of chapter 2, and the events are the
set $\mathcal M_K$. With $N = 16$, $K = 5$, $\varphi = 0$:
$\mathcal M_5 = \{0, 3, 6, 10, 13\}$, `x..x..x...x..x..`.

<ThresholdCurve mode="single" tops :m="5" :level="-1.5" />

The number of events is the number of crests: nothing has to be tuned.

## Step 3: a level chooses among the tops

With one sinusoid all the crests have the same height. Add a second, weaker
sinusoid: the tops now clearly differ. Give the detector a level $\lambda$: a top is
an event only if its sample reaches $\lambda$. One condition is added to the
rule of step 2,

$$
x[n-1] = 1 \quad \text{if } s[n-2] \le s[n-1], \ \ s[n-1] > s[n] \ \text{ and } \ s[n-1] \ge \lambda .
$$

<ThresholdCurve mode="sum" tops :m="5" :m2="2" :amp2="0.6" :offset2="0.8" :level="-1.5" />

Raise $\lambda$ from $-1.5$ to $1.4$. The tops leave one by one, and no
remaining event moves: `x..x...x..x..x..`, `x..x......x.....`,
`x.........x.....`, `x...............`. The latent says **where** the
events may be, the level says **how many** pass. The number of events is an
output of the model, not a parameter.

## Step 4: without a memory, a gate

The simplest decision has no memory at all. It compares the sample with the
level. One function says it, the **unit step**, which answers 1 for a
number that is positive or zero and 0 for a negative one:

$$
\operatorname{step}(v) = \begin{cases} 1 & \text{if } v \ge 0 , \\ 0 & \text{otherwise,} \end{cases}
\qquad\qquad
x[n] = \operatorname{step}\big(s[n] - \lambda\big) .
$$

The decision is then one formula, with no case to list: subtract the level,
apply the step.

<DetectorDiagram part="gate" />

Start with the simplest case, one sinusoid with $K$ periods. Which level
gives back the projection of chapter 2? A step $n$ belongs to
$\mathcal M_K$ when one of the $K$ even points is within half a step of it.
On the sinusoid, half a step is $K/(2N)$ of a period on each side of a
crest, and there the curve is at height $\cos(\pi K/N)$. So

$$
\mathcal M_K = \Big\{\, n \;:\; \operatorname{step}\big(\cos(2\pi K (n - \varphi)/N) - \cos(\pi K / N)\big) = 1 \Big\} .
$$

The projection is a gate on one sinusoid, and its level is not tuned: $K$
and $N$ give it. For $N = 16$ and $K = 5$, $\lambda = \cos(5\pi/16) = 0.556$
and the gate writes `x..x..x...x..x..`. (If an even point falls exactly
half-way between two steps, the gate keeps both; the rule of chapter 2
keeps the upper one.)

These sets are the Euclidean rhythms of chapter 3. The rhythms listed by <Cite k="toussaint2005" /> are therefore all the same small machine: one
sinusoid, one step function, and two integers $K$ and $N$ that set both the
frequency and the level.

<ThresholdCurve mode="single" :m="5" :level="0.56" />

Now leave this case. Lower the level and neighbouring steps pass together;
raise it and events leave: the gate with a free level, or with several
sinusoids added before it, writes sets that no projection gives.

The two decisions differ on one point. A top is above the sample that
follows it, and that one then cannot be a top: the detector never writes two neighbouring events: at most $N/2$
events per cycle. The gate has no such limit. On $N = 12$ steps, a sinusoid
of 5 periods gives 5 events to the detector, `x.x..x.x..x.`, and 7 to the
gate with $\lambda = -0.2$, `x.xx.x.x.xx.`: the set $\mathcal M_7$. Chapter 13
uses the gate, with several sinusoids added before it.

The decisions of this framework, side by side:

| decision | memory $z[n]$ | an event when |
|---|---|---|
| gate on one sinusoid, level $\cos(\pi K/N)$ | none | $n$ is in the projection $\mathcal M_K$ (a Euclidean rhythm) |
| gate, free level | none | $\operatorname{step}(s[n] - \lambda) = 1$ |
| detector of tops | the last two samples | the middle one of three samples is a top, and reaches $\lambda$ |
| integrate and fire (library) | a sum of past samples | the sum reaches $\lambda$; it is then reduced |

In all of this the latent was given in advance. Chapter 6 keeps the same
chain and lets the events build the latent.

## In music

| object | known as |
|---|---|
| the clock | the *pulse* of a piece; the clock of a sequencer |
| the decision without a memory | a *gate* |
| the level $\lambda$ | the density of a part, from sparse to busy |

*Sources. The state equation is the one of <Cite k="kalman1960" />, here without noise; the decision with a memory is a finite-state machine in the sense of <Cite k="mealy1955" />, and a neuron with a threshold written as a recurrent network has the same form <Cite k="neftci2019" />. In music, a hidden position that advances along the bar and emits the events is the model of <Cite k="whiteley2006" />, and <Cite k="cemgil2003" /> write the reading of a played rhythm on a grid as a state-space model. Finding the tops of a sequence from the sign of its differences is classical, see <Cite k="kedem1986" />; comparing a sample with a level is the threshold detector of <Cite k="kay1998" />. A pulse that passes or not according to the phase of an oscillation is a model of neuroscience <Cite k="fries2005" />. That one sinusoid gives an even set follows from <Cite k="amiot2007" />; these sets are the Euclidean rhythms of <Cite k="toussaint2005" />, and the level $\cos(\pi K/N)$ that makes the gate equal to the projection is written here. Other decisions with a memory exist (integrate and fire: <Cite k="glass1979" />, <Cite k="lazar2004" />; the sigma-delta modulator: <Cite k="gray1987" />) and are in the library. Proposed here, to our knowledge: reading the musical grid as the clock of such a decision. Full list in the [references](/references).*
