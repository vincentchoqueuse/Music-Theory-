# 16. Projections

Every chapter used the same operation: send something to the nearest element
of a set. Chapter 2 did it for one value and the integers. This last chapter
writes the operation once, for any set, and shows that three sets, chained,
rebuild the objects of the site.

## Step 1: one operation, any set

Stack $N$ values into a vector $\mathbf u = [u[0], \ldots, u[N-1]]^T$ and
choose a set $\mathcal C$ of allowed vectors. The **projection** onto
$\mathcal C$ is the allowed vector closest to $\mathbf u$:

$$
P_{\mathcal C}(\mathbf u) = \arg\min_{\mathbf c \,\in\, \mathcal C}
\lVert \mathbf u - \mathbf c \rVert ,
$$

where $\lVert \cdot \rVert$ is the usual length of a vector. What it leaves
behind, $\mathbf u - P_{\mathcal C}(\mathbf u)$, is the error. Only
$\mathcal C$ changes from one chapter to the next.

## Step 2: three sets

**The integers.** The projection rounds each value: it is $P(u)$ of
chapter 2.

**A subspace.** Choose a few elementary signals, for instance the cosine and
the sine of frequency $k$, $\cos(2\pi k n / N)$ and $\sin(2\pi k n / N)$, for
each $k$ in a small set $\mathcal K$ of frequencies. Put them as the columns
of a matrix $\mathbf H$. The allowed vectors are all their weighted sums, and
the projection is a matrix product:

$$
\mathbf P_{\mathbf H} = \mathbf H (\mathbf H^{T}\mathbf H)^{-1}\mathbf H^{T} .
$$

It keeps the part of $\mathbf u$ that these signals can explain, here the
periodicities listed in $\mathcal K$, and removes the rest.

**The patterns with $K$ ones.** Call $\mathcal B_{N,K}$ the set of all
patterns of $N$ steps with exactly $K$ ones. The closest one to $\mathbf u$
puts its ones on the $K$ largest samples of $\mathbf u$: it is the gate
of chapter 5, with its level set for $K$ events.

## Step 3: chain them

Start from a pattern $\mathbf x$, the vector of the $x[n]$. Subtract its mean
$\bar x = K/N$, which only says how many events there are. Project onto the
frequencies $\mathcal K$, then decide:

$$
\hat{\mathbf x} = P_{\mathcal B_{N,K}}\big(\mathbf P_{\mathbf H}\,(\mathbf x - \bar x\,\mathbf 1)\big) ,
$$

with $\mathbf 1$ the vector of ones. If $\hat{\mathbf x} = \mathbf x$, the
few numbers kept by $\mathbf P_{\mathbf H}$ describe the whole pattern.

In the widget, the grey bars are the centred pattern, the orange curve its
projection onto the chosen frequencies, and the second row thresholds that
curve, with the level (dashed) set for $K$ events. The readout says whether the chain gives the
pattern back.

<ReceiverChain />

Try these:

- **Five evenly spaced events, frequency 5 only.** The pattern comes back
  exactly: one cosine and one sine, two numbers, are enough.
- **Move one event, keep frequency 5.** One event is misplaced. Add
  frequency 8: exact again.
- **A cluster.** Its energy spreads over all frequencies, and no small set
  $\mathcal K$ recovers it.

## Step 4: projector or margin?

Chapter 13 described several voices with one shared matrix $\mathbf H$, a
*bank* whose columns are oscillators. There the weights were found by linear
programming, which does not minimise a distance: it maximises the *margin*,
the gap between the samples that must become ones and those that must become
zeros. Is the plain projector $\mathbf P_{\mathbf H}$ enough?

On the corpus of chapter 13, with the same banks, the projector recovers 70
of the 75 voices. And the smallest banks that work with the projector alone
need 75 oscillators in total, against 76: the projector is just as
economical. The several-voice model can therefore be written with projections
only.

## Step 5: one machine for the latent and the grid

Chapter 5 wrote the latent as a state moved by a matrix,
$\mathbf s[n] = \mathbf A\,\mathbf s[n-1]$, read by a decision. The grid
stayed a separate object, given in advance. It need not be.

**The latent is a rotation.** For a sinusoid with $K$ periods per cycle, the
state is a point of the unit circle, and $\mathbf A$ turns it by the angle
$\omega = 2\pi K/N$:

$$
\mathbf s[n] = \begin{bmatrix} \cos \omega (n - \varphi) \\ \sin \omega (n - \varphi) \end{bmatrix},
\qquad
\mathbf A = \begin{bmatrix} \cos\omega & -\sin\omega \\ \sin\omega & \cos\omega \end{bmatrix} .
$$

The number of events is in $\mathbf A$, the offset $\varphi$ in the first
state $\mathbf s[0]$.

**The grid is a faster rotation.** The sinusoid $\cos(2\pi t)$, one period
per step, has its crests at the integers. A detector of tops that follows it
in continuous time sends one pulse per step: it is the clock. Grid and
latent are then the same object at two speeds, $N$ and $K$ periods per
cycle, and the projection of chapter 2 moves each crest of the slow sinusoid
to the nearest crest of the fast one.

**The weights are slower clocks.** Take five clocks, with 16, 8, 4, 2 and 1
periods per cycle of 16 steps. Step 8 carries a crest of four of them, step
4 of three, an odd step of one only. The number of clocks with a crest on a
step, minus one, is the weight of chapter 3. For 12 steps, the clocks 12, 6,
3, 1 and the clocks 12, 4, 2, 1 give the two metres. Only the crests count:
adding the five sinusoids and reading the sum does not give the weights.

## In music and telecom

| projection | known as, in telecom | known as, in music |
|---|---|---|
| rounding, applied to phases | hard decision on a PSK constellation | "quantise" in a sequencer |
| $\mathbf P_{\mathbf H}$ | least-squares receiver | keep only some periodicities |
| $P_{\mathcal B_{N,K}}$ | decision for a $K$-of-$N$ code | play the $K$ strongest places |
| margin readout | maximum-margin detector | |

*Sources. Orthogonal projectors and the linear model follow <Cite k="kay1993" />. The state equation of step 5 is the one of <Cite k="kalman1960" />. The reading of the musical objects as chained projections, and of the grid as a clock of the same kind as the latent, are proposals of this site. Full list in the [references](/references).*

*The detailed version of this chapter (projector properties, the table of
compositions, the full telecom dictionary) is in the
[notes](/notes/projections-full).*
