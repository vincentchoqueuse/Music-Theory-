# 15. Projections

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
puts its ones on the $K$ largest samples of $\mathbf u$: it is the threshold
on the samples of chapter 12, with its level set for $K$ events.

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

Chapter 12 described several voices with one shared matrix $\mathbf H$, a
*bank* whose columns are oscillators. There the weights were found by linear
programming, which does not minimise a distance: it maximises the *margin*,
the gap between the samples that must become ones and those that must become
zeros. Is the plain projector $\mathbf P_{\mathbf H}$ enough?

On the corpus of chapter 12, with the same banks, the projector recovers 70
of the 75 voices. And the smallest banks that work with the projector alone
need 75 oscillators in total, against 76: the projector is just as
economical. The several-voice model can therefore be written with projections
only.

## In music and telecom

| projection | known as, in telecom | known as, in music |
|---|---|---|
| rounding, applied to phases | hard decision on a PSK constellation | "quantise" in a sequencer |
| $\mathbf P_{\mathbf H}$ | least-squares receiver | keep only some periodicities |
| $P_{\mathcal B_{N,K}}$ | decision for a $K$-of-$N$ code | play the $K$ strongest places |
| margin readout | maximum-margin detector | |

*Sources. Orthogonal projectors and the linear model follow <Cite k="kay1993" />. The reading of the musical objects as chained projections is a proposal of this site. Full list in the [references](/references).*

*The detailed version of this chapter (projector properties, the table of
compositions, the full telecom dictionary) is in the
[notes](/notes/projections-full).*
