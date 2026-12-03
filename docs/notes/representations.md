# How compact is a bar of drums?

Chapter 6 ends on a machine fitted to real drummers, and on a number: 22
bits per bar instead of 48. This note explains how such a number is
measured, and uses the same measure for another question: can a bar, or a
whole piece, be written with a few even sets? It is a report of
experiments, with their limits; the scripts are in `experiments/rhythm/` of
the repository.

## The data

The recordings are the drum performances of <Cite k="gillick2019" />: 471
pieces, 20 416 bars. Three parts of the kit are kept, bass drum, snare drum
and hi-hat, each read on 16 steps. A bar is therefore 48 values, each 0 or
1.

The pieces are split in two halves. Every number that a method needs is
learned on the first half (10 591 bars); every result below is measured on
the second half (9 825 bars). The split is by piece, never by bar, so a
method cannot have seen another bar of the piece it is judged on.

## Step 1: the measure, bits per bar

How good is a description of a bar? A description that is good at one
thing, say the number of exact bars, can be poor at another. One measure
covers all cases: the number of bits needed to write the bar once the
description is known.

A model gives a probability $p(\mathbf x)$ to every bar $\mathbf x$. Coding
theory says that the bar can then be written with

$$
L(\mathbf x) = -\log_2 p(\mathbf x) \quad \text{bits.}
$$

A model that knows nothing gives the same probability $2^{-48}$ to every
bar: 48 bits, one per step. A model that has found a regularity gives more
probability to the bars that are played, and they cost less. The **bits per
bar** of a model is the mean of $L(\mathbf x)$ over the held-out bars.
Lower is better; 48 is the starting point.

Two properties make this measure fair. Everything is paid: a method that
describes a bar with parameters must write the parameters too. And a method
cannot gain by being vague: the probabilities of all the bars sum to 1, so
what is given to one bar is taken from the others.

## Step 2: an example, one part of one bar

The first description tested is the one of chapter 7: a part is the union
of a few even sets $\mathcal M_K$. Each even set, with its rotation, is
called an **atom**. Real bars are not exactly such unions, so the code has
three terms:

$$
L = \underbrace{L_{\text{count}}}_{\text{how many atoms}} + \underbrace{L_{\text{atoms}}}_{\text{which ones}} + \underbrace{L_{\text{gaps}}}_{\text{events missing or added}} .
$$

The cost of an atom is $-\log_2$ of its frequency in the first half of the
pieces: a common atom is cheap. A missing event and an added event each
have a probability, learned too. Here are three bars of the hi-hat, all
coded with the atom $\mathcal M_8$, `x.x.x.x.x.x.x.x.`:

| hi-hat bar | count | atom | gaps | total |
|---|---|---|---|---|
| `x.x.x.x.x.x.x.x.` | 0.63 | 1.41 | 1.43 | 3.5 bits |
| `x.x.x.x...x.x.x.` (one event missing) | 0.63 | 1.41 | 4.84 | 6.9 bits |
| `x.x.x.x.x.x.x.xx` (one event added) | 0.63 | 1.41 | 6.28 | 8.3 bits |

The atom costs 1.41 bits because many bars use it; a rare atom costs up to
8 bits. The gaps cost 1.43 bits even when there is none: this is the price
of saying "no gap". Without any atom, the first bar costs 8.5 bits.

## Step 3: a control on chance

A rich description can write anything cheaply, music or not. To see it,
each measure is repeated on bars that are not music:

- **shuffled bars**: each part keeps its number of events, placed at random
  steps;
- **permuted steps**, when the description is per piece: the 16 steps of a
  piece are permuted once, so its bars are still copies of each other, but
  the pattern is no longer a musical one.

A description that has found something musical is cheap on the music and
expensive on these controls. One that is equally cheap on both has only
found that bars repeat.

## Step 4: one bar at a time

Each bar is coded alone, the atoms being chosen for it.

| description of a bar | bits per bar | shuffled bars | bars written exactly |
|---|---|---|---|
| no model | 48 | 48 | |
| no atom, gaps only | 39.1 | 46.9 | 5 % |
| one even set per part | 35.2 | 48.6 | 27 % |
| up to two even sets per part | 33.7 | 48.9 | 32 % |
| one of the most frequent patterns (learned) | 33.2 | 52.2 | 43 % |

The line "no atom" only knows how often each kind of step is played; it is
the floor of this table. Atoms bring 4 to 6 bits, no more. Two bars out of
three are not exactly a union of atoms, and their gaps are expensive. A
bar alone is not the right level of description: bars vary too much.

## Step 5: one pattern per piece

Now the atoms are chosen once for a whole piece, and each bar of the piece
is coded as this pattern with gaps. The atoms are paid once and shared by
all the bars.

| description of a piece | bits per bar | permuted steps | atoms per part |
|---|---|---|---|
| no atom, gaps only | 39.1 | 46.4 | 0 |
| one even set per part | 30.9 | 37.1 | 0.8 to 0.9 |
| up to four even sets per part | 27.8 | 30.4 | 1.3 to 1.6 |
| the list of the steps played | 27.4 | 28.3 | 3.2 to 5.3 |

This is much better: 11 bits are gained. But the last two lines say
something that must be read carefully. Listing the steps played costs the
same number of bits as the even sets. The reason is that the pattern is
paid once and divided by the number of bars of the piece: its form hardly
weighs. What weighs is the gaps, bar after bar.

The even sets win on two other counts. They need 1.3 to 1.6 atoms per part
where the list needs 3 to 5 positions: a piece is summed up by four or
five triples (part, $K$, rotation). And they are a little selective: on
permuted steps their cost rises by 2.6 bits, against 0.9 for the list. A
third atom is almost never useful.

The atoms most used are the expected ones: `x...x...x...x...` on the bass
drum, `....x.......x...` on the snare drum, `x.x.x.x.x.x.x.x.` on the
hi-hat.

## Step 6: with time

The descriptions above ignore the order of the bars. The machines of
chapter 6 do the opposite: they predict each step from what was played
before. For comparison, on the same data and with the same measure:

| description | bits per bar |
|---|---|
| no model | 48 |
| a bar alone, even sets | 33.7 |
| one pattern per piece, even sets | 27.8 |
| "the same as the bar before", with gaps | 28.4 |
| oscillators on the grid, fitted (chapter 6) | 22.1 |
| oscillators, every number learned (chapter 6) | 21.8 |
| a recurrent network with 36 000 weights, for reference | 21.2 |

Three levels appear, and they do not answer the same question. A bar alone
is poorly described by a few atoms. A piece is well summed up by a few
atoms, and what remains is the variation from bar to bar. A model that
follows time explains part of this variation, and comes within one bit of a
network with a hundred times more numbers.

## What can be said, and what cannot

- A piece of drums has a short description, a few even sets. The argument
  for them is that they are few and readable.
- It cannot be said that they compress better than a plain list of steps:
  in bits the two are equal.
- More than 20 bits per bar remain in every model tried, the network
  included. This is what the drummer varies, and nothing here describes it.

Limits of these experiments: one corpus, mostly rock and funk, where the
binary metre dominates; the atoms are found by a greedy search, so the
costs are upper bounds; each training was run once, and differences below
one bit are not established.

## Related work

Describing drum patterns with a few learned basis patterns goes back to the
"eigenrhythms" of <Cite k="ellis2004" />, a principal component analysis of
100 aligned drum patterns. For binary data the natural version factorises
the logarithm of the odds instead of the data <Cite k="collins2001" />; the
gate on a sum of sinusoids of chapter 5 has this form, with a fixed
dictionary. Low-dimensional spaces of drum patterns are also built from
judgments of similarity <Cite k="gomezmarin2020" />, and learned by
autoencoders, which give the best reconstructions but codes without a
meaning of their own (<Cite k="roberts2018" />; <Cite k="gillick2019" />).
In the comparisons found, these methods are judged by reconstruction, not
in bits with every parameter paid.

*Sources. The code length $-\log_2 p$ and the principle of paying the model with the data follow the minimum description length of <Cite k="rissanen1978" />. The recordings are those of <Cite k="gillick2019" />. Proposed here: the measure of unions of even sets in bits, per bar and per piece, with a control on permuted steps. Full list in the [references](/references).*
