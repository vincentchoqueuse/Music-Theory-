# 6. Oscillators that listen

Chapter 5 ended on a chain in three parts: a latent that turns, a decision
that reads it at each pulse, and the events. One thing was left open. The
latent was **given**, a sinusoid chosen in advance, while a musician who
joins a rhythm has no formula: he listens for a few cycles, then plays. This
chapter changes one thing in the chain, and only one: the events are sent
back to the latent.

<OscillatorLoop />

Nothing else is new. The state that turns is the one of chapter 5, the
decision is its gate, the grid is the clock of chapter 3.

When does this machine generate an event? At each pulse $n$ it does three
things, in this order:

1. **It forecasts.** Before anything is heard at this pulse, its memory
   gives one number, written $\hat x[n]$: how much an event is expected
   now, from 0 (not at all) to about 1 (surely).
2. **It decides.** The gate of chapter 5, with the level $1/2$:
   $x[n] = \operatorname{step}(\hat x[n] - 1/2)$, an event if the forecast
   reaches one half, none otherwise. This is the only rule that generates
   events.
3. **It remembers.** The event of the pulse, $x[n] = 0$ or $1$, is written
   into the memory, which will give the forecast of the next pulses.

The steps below build these three lines, starting from the last one: the
memory (step 1), the forecast (step 2), then the decision and the complete
machine (step 3). In steps 1 and 2 the machine generates nothing yet: it
only listens, and $x[n]$ is a rhythm played to it.

## Step 1: a state that turns, and that the events push

In chapter 5 the state of a sinusoid was a point on a circle, moved at each
pulse by a matrix $\mathbf A$ that turns it by a fixed angle. Write this
matrix for a point that makes $k$ turns per cycle of $N$ steps: the angle of
one step is $\omega_k = 2\pi k / N$, and

$$
\mathbf A_k = \begin{bmatrix} \cos\omega_k & -\sin\omega_k \\ \sin\omega_k & \cos\omega_k \end{bmatrix} .
$$

Call the state $\mathbf z_k[n]$, a point of the plane. Chapter 5 only
turned it. Here two things are added at each pulse:

$$
\mathbf z_k[n] \;=\; \underbrace{\alpha}_{\text{2. shrink}}\; \underbrace{\mathbf A_k\, \mathbf z_k[n-1]}_{\text{1. turn}} \;+\; \underbrace{x[n] \begin{bmatrix} 1 \\ 0 \end{bmatrix}}_{\text{3. push}} .
$$

<OscillatorMoves part="moves" />

1. **It turns** by $k/N$ of a turn, as in chapter 5. After one cycle it has
   made exactly $k$ turns.
2. **It shrinks** by a factor $\alpha$ a little below 1. Without this the
   state would remember everything for ever; with it, what was heard long
   ago fades. On this page $\alpha^{2N} = 1/2$: the memory halves in two
   cycles ($\alpha = 0.979$ for $N = 16$).
3. **It is pushed** by 1 to the right when there is an event, $x[n] = 1$.
   This is the return arrow.

Such a state is called an **oscillator**, and $k$ is its frequency, in turns
per cycle. It is the memory $z[n]$ of the decision of chapter 5, which now
remembers the events.

What does one oscillator keep of a rhythm? Everything depends on **where the
point is when the pushes come**.

<OscillatorMoves part="sum" />

If the point makes whole turns between two events, it is at the same place
at each push: the pushes go the same way and add up. The point ends far
from the centre, and the oscillator is said to be **excited**. If not, the
pushes come from all sides and cancel.

Take the rhythm `x..x..x...x..x..`, the set $\mathcal M_5$ of chapter 2. Its
five events are about $16/5$ steps apart, so the point that makes 5 turns
per cycle makes about one turn between two events. After three cycles, the
oscillator $k = 5$ is at distance $7.81$ from the centre, the oscillator
$k = 1$ at $0.62$.

Does the distance grow for ever if the rhythm goes on? No, and the reason is
the shrinking. Follow the oscillator $k = 5$ cycle by cycle. During one
cycle two things happen to its distance from the centre: the shrinking
leaves $\alpha^N = 0.707$ of it, and the five pushes add $3.54$.

| cycles heard | 1 | 2 | 3 | 4 | 8 | many |
|---|---|---|---|---|---|---|
| distance from the centre | 3.54 | 6.04 | 7.81 | 9.06 | 11.33 | 12.08 |
| gained during the cycle | 3.54 | 2.50 | 1.77 | 1.25 | | 0 |

The gain of a cycle gets smaller each time, because the further the point
is, the more the shrinking takes away. The distance settles where the two
effects balance: what is lost in a cycle, $0.293$ of the distance, equals
what the pushes add, $3.54$. This gives $3.54 / 0.293 = 12.08$, and the point
stays there as long as the rhythm goes on. If the rhythm stops, only the
shrinking remains and the distance halves every two cycles.

<OscillatorListen />

Inside a cycle the distance still moves a little, up at each push and down
between them, between $11.94$ and $12.93$; the table reads it at the end of
each cycle. The dashed line is the top of this range. Move the step slider slowly
and watch each push, then let it run to the end: the curve flattens under
the line. Change the oscillator:
$k = 4$ fits "four on the floor", not the bossa nova. The oscillator $k = 0$
does not turn at all: every push adds up, it simply counts the events, and
it too has a limit.

## Step 2: several oscillators, and what they expect

One oscillator knows one thing about the rhythm: how much of it comes back
$k$ times per cycle, and when. To know more, take one oscillator for each
frequency, $k = 0, 1, \ldots, N/2$. This is a **bank**. Frequencies above
$N/2$ bring nothing new: on the steps of the grid, $k$ turns one way and
$N - k$ turns the other way give the same horizontal position.

The bank must now say something about the future. Each oscillator can: it
knows where it will be at the next pulse if nothing pushes it, it only has
to turn once more. Read its horizontal position there, the first entry of
$\mathbf A_k \mathbf z_k[n-1]$, and add these forecasts.

<BankDiagram />

The sum is written $\hat x[n]$, with a hat because it is an estimate of
$x[n]$ made before hearing it:

$$
\hat x[n] = c \sum_{k=0}^{N/2} w_k\, \big[\mathbf A_k\, \mathbf z_k[n-1]\big]_1 ,
$$

where $[\,\cdot\,]_1$ is the first entry, the weight is $w_k = 2$ except
$w_0 = w_{N/2} = 1$ (an oscillator $k$ also stands for $N - k$), and the
constant $c = (1 - \alpha^N)/(N \alpha^{N-1})$ only sets the scale: it divides by
the limit of step 1, so that the sum cannot grow beyond 1, and 1 means "an
event is expected". $\hat x[n]$ is the **expectation** of the
bank.

What does it look like? With **all** the oscillators the sum has a simple
form:

$$
\hat x[n] = (1 - \alpha^N)\,\big(x[n - N] + \alpha^N x[n - 2N] + \alpha^{2N} x[n - 3N] + \cdots\big) .
$$

The bank looks at the same step one cycle before, two cycles before, and so
on, the recent cycles counting more. For a rhythm that repeats, the
expectation goes to 1 on its events and stays at 0 elsewhere: the complete
bank simply remembers the cycle.

With **a few** oscillators the memory is coarser, and this is the
interesting case. Keep only $k = 0$ and $k = 5$ for `x..x..x...x..x..`. The
expectation is high on the five events ($0.95$, $0.91$, $0.79$, $0.75$,
$0.90$), but also at steps 7 and 9 ($0.59$ and $0.62$). These are the
neighbours of the two events that the projection of chapter 2 had to move
by $0.4$ step: one sinusoid cannot tell step 6 from step 7. Add $k = 6$ and
the doubt disappears.

<OscillatorBank />

Switch the oscillators on and off, and click on the row "heard" to change
the rhythm.

## Step 3: the gate closes the loop

The expectation is a number at each step; the events are zeros and ones.
The missing piece is the decision of chapter 5, the gate, here with the
level $1/2$:

$$
x[n] = \operatorname{step}\big(\hat x[n] - 1/2\big) .
$$

The three lines announced at the top of the page are now complete. At each
pulse $n$, in this order:

$$
\begin{aligned}
\hat x[n] &= c \sum_{k=0}^{N/2} w_k\, \big[\mathbf A_k\, \mathbf z_k[n-1]\big]_1 && \text{forecast, from the past only} \\
x[n] &= \operatorname{step}\big(\hat x[n] - 1/2\big) && \text{decision: an event or not} \\
\mathbf z_k[n] &= \alpha\, \mathbf A_k\, \mathbf z_k[n-1] + x[n] \begin{bmatrix} 1 \\ 0 \end{bmatrix} && \text{memory, for the next pulses}
\end{aligned}
$$

Two lines are linear, a sum and a matrix product, and the only
nonlinearity is the step between them. Read this way the machine is a small
recurrent network: the oscillators are its hidden state, the weights $w_k$
its output layer, the step its activation function. Nothing is learned yet:
the weights are fixed by the formula of step 2.

Here is one cycle of it, with the oscillators $k = 0, 5, 6$, after four
cycles of `x..x..x...x..x..`. The first row is the forecast, the second
the decision:

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $\hat x[n]$ | **0.98** | −0.12 | −0.05 | **0.90** | −0.02 | 0.04 | **0.65** | 0.21 | 0.08 | 0.36 | **0.54** | 0.03 | 0.03 | **0.92** | −0.08 | −0.09 |
| $x[n]$ | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |

The step answers 1 for the five forecasts that reach $1/2$, at steps 0, 3, 6, 10 and 13: the machine
generates the rhythm it heard. With the oscillators $k = 0, 5$ only, the
forecast at step 9 is $0.52$ and the machine adds an event there: it plays
`x..x..x..xx..x..`.

One point remains: where does $x[n]$ come from while the machine listens?
It is used in two phases, and only the second line changes.

<OscillatorLoop mode="switch" />

How long must it listen? After one cycle the expectation on the events is
$0.29$, below the level: the machine stays silent. After two cycles it is
$0.50$, after three $0.65$: the same growth towards a limit as in step 1,
here towards 1. The machine comes in from the second time, like
a musician who waits for the pattern to come round again. Once alone, its
own events keep the oscillators excited, and the rhythm goes on.

<OscillatorMachine />

With all the oscillators the machine repeats what it heard. Choose "fewest"
to see how few are enough, and shorten the listening to hear it fail.

## Step 4: how many oscillators does a rhythm need?

A rhythm is **held** by a set of oscillators if the machine, after four
cycles of listening, still plays it exactly eight cycles later. The smallest
such set measures how simple the rhythm is for this machine:

| rhythm | pattern | fewest oscillators | their frequencies $k$ |
|---|---|---|---|
| four on the floor | `x...x...x...x...` | 2 | 0, 4 |
| eighth notes | `x.x.x.x.x.x.x.x.` | 2 | 0, 8 |
| backbeat | `....x.......x...` | 3 | 0, 2, 4 |
| bossa nova | `x..x..x...x..x..` | 3 | 0, 5, 6 |
| rumba clave | `x..x...x..x.x...` | 3 | 0, 5, 7 |
| son clave | `x..x..x...x.x...` | 4 | 0, 3, 5, 7 |
| soukous | `x..x..x...xx....` | 5 | 0, 2, 3, 5, 6 |

The rhythms made of equal gaps need two oscillators, the counter $k = 0$ and
one that turns once per gap. The even set $\mathcal M_5$ needs three. The
rhythms of chapter 3 that are an even set with events moved need more.

Is this specific to music? Draw 200 patterns of five events at random on 16
steps: 16 are held by three oscillators, 61 need four, and 123 need five or
more. A rhythm held by two or three oscillators is rare by chance and common
in music. This is a proposal for a measure of simplicity, not a law.

## Step 5: one model, from the projection to the listening machine

Chapter 5 turned a state and read it with a gate; this chapter added a
shrinking and a push. Are these two machines, or one? Write the three lines
once more, for $M$ oscillators $m = 0, \ldots, M - 1$, each with its own
angle $\omega_m$ and its own factor $\alpha_m$, with a gain $\beta$ on the
push and a level $\lambda$ in the gate:

$$
\begin{aligned}
\hat x[n] &= \sum_{m=0}^{M-1} \mathbf g_m^{\mathsf T}\, \mathbf A(\omega_m)\, \mathbf z_m[n-1] && \text{forecast} \\
x[n] &= \operatorname{step}\big(\hat x[n] - \lambda\big) && \text{decision} \\
\mathbf z_m[n] &= \alpha_m\, \mathbf A(\omega_m)\, \mathbf z_m[n-1] + \beta\, x[n] \begin{bmatrix} 1 \\ 0 \end{bmatrix} && \text{memory}
\end{aligned}
$$

Here $\mathbf A(\omega)$ is the matrix that turns by the angle $\omega$, and
$\mathbf g_m$ holds two weights: it reads the point along any direction,
that is with a weight and a phase. Everything met so far is this model with
particular numbers:

| case | oscillators | $\alpha_m$ | $\beta$ | start $\mathbf z_m[0]$ | level $\lambda$ |
|---|---|---|---|---|---|
| projection $\mathcal M_K$ (chapter 2), Euclidean rhythm (chapter 3) | one, $K$ turns per cycle | 1 | 0 | on the circle, at the angle of $\varphi$ | $\cos(\pi K/N)$ |
| gate on several sinusoids (chapter 5) | a few | 1 | 0 | amplitudes and phases | free |
| machine of steps 1 to 4 | $k = 0, \ldots, N/2$ | $\alpha^{2N} = 1/2$ | 1 | $\mathbf 0$ | $1/2$ |

With $\beta = 0$ and $\alpha_m = 1$ an oscillator turns alone and for ever:
it is the latent given in advance, and $\mathbf A\,\mathbf z[n-1]$ is simply
its sample at pulse $n$. With $\beta = 1$ and $\alpha_m < 1$ it is built by
the events and forgets them. From the projection to the listening machine
only numbers change, and numbers can be learned.

## Step 6: learning the numbers, on real drummers

The model of step 5 can be fitted to recordings. On the drum performances of <Cite k="gillick2019" />, three parts of the kit are read step by step: bass
drum, snare drum and hi-hat, 16 steps per bar. The step is replaced by
its smooth version, the sigmoid $1/(1 + e^{-v})$, which goes from 0 to 1
without a jump: its output is the probability of an event, and the weights
before it can now be learned. Four things are learned from half of the pieces: one gain
per oscillator, one number per weight of the step (chapter 3), the chance of
two strokes in a row on one part, and the effect of the other parts.

On the other half of the pieces, writing one bar of the three parts then
costs $22.1$ bits instead of 48. And when the machine has heard the most
frequent bar of a piece four times, it still plays it eight bars later for
96 % of the pieces on the bass drum, 92 % on the snare drum and 78 % on the
hi-hat.

This first fit kept the frequencies on the grid and the same $\alpha$
for all. Now free everything: each part gets nine oscillators whose angles
$\omega_m$ and factors $\alpha_m$ are learned with the weights, by gradient
descent, from angles spread evenly and off the grid. The cost goes down to
$21.8$ bits per bar, and the angles do something that was not asked. In
turns per bar, those of the bass drum start at $0.44$, $1.33$, $2.22$,
$3.11$, $4.00$, $4.89$, $5.78$, $6.67$, $7.56$ and end at

$$
0.30,\ 1.26,\ 2.04,\ 2.99,\ 3.98,\ 4.98,\ 6.01,\ 6.99,\ 7.97 .
$$

Seven of the nine are within $0.05$ of an integer: the learned oscillators
come back to the frequencies of the grid. The grid of 16 steps was given to
the model only as the clock of its pulses; its frequencies are found in the
data. (One training run; the other two parts behave the same way.)

How these bits are counted, and how a bar or a piece is written with a few
even sets instead, is the subject of the note
[How compact is a bar of drums?](/notes/representations).

Two limits. With all its oscillators the machine holds almost any pattern:
it explains how a rhythm is kept, not why this one. And more than 20 bits
per bar remain: what the drummer varies from one bar to the next.

The next chapters come back to the grid and to the even sets, now for
several voices at once; the oscillators return in chapter 9, where the
frequencies $k$ become the Fourier view of a pattern.

## In music

| object | known as |
|---|---|
| the oscillators excited by a rhythm | *entrainment*: feeling the pulse of what is played |
| the oscillator $k = 4$ on 16 steps | the *beat*, four pulses per bar |
| a rhythm that the machine holds | a *loop*, an *ostinato* |
| the model of step 5 with $\alpha_m = 1$, $\beta = 0$, one oscillator, $\lambda = \cos(\pi K/N)$ | a *Euclidean rhythm* |
| the bass drum, the snare drum, the hi-hat | the *kick*, the *snare*, the *hat* of a drum kit |

*Sources. A bank of damped oscillators driven by the onsets of a piece is the model of <Cite k="tomic2008" />, and the bank of comb filters of <Cite k="scheirer1998" /> is the case of all the frequencies; both analyse recordings. Oscillators that follow the events of a rhythm go back to <Cite k="large1994" />. A probability of an event that depends on the past events of the same unit and of its neighbours is the model of <Cite k="pillow2008" /> for neurons. The recordings are those of <Cite k="gillick2019" />. Proposed here, to our knowledge: closing the loop on a symbolic grid, and counting the oscillators that a rhythm needs. Full list in the [references](/references).*
