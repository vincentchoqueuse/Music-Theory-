# 7. Several lines on one grid

Chapter 2 projected one line onto the grid and obtained one set of events,
$\mathcal M_K$. Music rarely plays one thing at a time. This chapter puts
several sets on the same grid and asks what is left to choose.

## Step 1: one set per voice

Take the time grid of chapter 3: one cycle of $N = 16$ steps, repeated. A
piece usually has several sources of events running together, for example
several drums. Each source is called a *voice*.

The simplest model gives each voice its own line, hence its own set
$\mathcal M_K$, with its own number of events $K$ and its own offset
$\varphi$. All the voices share the grid: they have the same $N$ and the
same step 0.

## Step 2: what $K$ fixes, what $\varphi$ fixes

For one voice, the two parameters do different jobs.

- $K$ fixes the number of events and the two possible gaps between
  neighbours, $\lfloor N/K \rfloor$ and $\lceil N/K \rceil$ (chapter 2). It
  sets how busy the voice is.
- $\varphi$ only turns the set around the circle. The gaps keep their sizes
  and their order; the whole pattern starts earlier or later. This is a
  **rotation**.

So once the numbers of events are chosen, the only freedom left is how the
voices are rotated against each other.

## Step 3: rotation decides where voices meet

Two voices **meet** on the steps they both occupy. Count them, for two
voices with $\varphi = 0$ on $N = 16$:

- $\mathcal M_4 = \{0, 4, 8, 12\}$ and $\mathcal M_8$ (the even steps) meet
  on 4 steps: every event of the first voice is doubled by the second;
- rotate $\mathcal M_8$ by one step (the odd steps) and they meet nowhere:
  the two voices now alternate.

The same two sets give the two extreme results. With $\mathcal M_7$ against
$\mathcal M_4$, the count is 1 or 2 depending on the rotation: 7 does not
divide 16, so the two voices can neither lock together nor avoid each other
completely.

## Step 4: four voices on sixteen steps

Each row of the sequencer is one voice, set by its number of events and a
rotation in steps. The default stacks 4 events; 2 events rotated by 4;
5 events; and 7 events. Press play to hear the result.

<EuclidSequencer />

Things to try:

- Set a row to 6 events. Since 6 and 16 share the factor 2, the pattern is a
  3-in-8 pattern drawn twice: `x..x.x..x..x.x..`.
- On the third row (5 events), change the rotation: the long gap moves. With
  rotation 10 you get `x..x..x...x..x..`, the set $\mathcal M_5$ of
  chapter 2.
- Put 7 or 9 events on the fourth row against 4 on the first. Two regular
  pulses of different speeds drift against each other and realign only when
  the cycle restarts.

On the time grid, rotation is not neutral. The cycle has a first step, which
the listener feels as its start, so two rotations of the same set are heard
as different patterns. Chapter 10 measures this.

## In music

| object | known as |
|---|---|
| one cycle of the time grid | a bar |
| the superposition of several voices | a groove |
| `x..x..x.` | tresillo |
| `x.xx.xx.` | cinquillo |
| `x.x.x.x..` | aksak rhythm |
| `x.xx.x.xx.x.` | West-African bell pattern |
| `x..x..x...x..x..` | bossa-nova bass drum |
| 4 in 16 / 2 in 16 rotated by 4 | four-on-the-floor kick / backbeat snare |
| 3 against 2, 3 against 4 | polyrhythms |

Drum machines with a "Euclidean" mode set exactly these two numbers for each
voice: the number of events and the rotation.

*Sources. Euclidean rhythms and their rotations are due to <Cite k="toussaint2005,toussaint2013" />. Added here: the reading of several voices as several projected lines. Full list in the [references](/references).*

*The detailed version of this chapter (coincidence table, periods, code) is in
the [notes](/notes/euclidean-full).*
