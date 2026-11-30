---
layout: home
hero:
  name: Latent Grid
  text: "x = P(s(θ)): a latent, a projection, an error"
  tagline: A signal model of music. A simple continuous signal, the latent, is projected onto a discrete grid. Rhythms, scales, chords and grooves are instances; analysis is the inverse problem.
  actions:
    - theme: brand
      text: The model
      link: /guide/thesis
    - theme: alt
      text: The projection, from a real value
      link: /guide/projection
    - theme: alt
      text: Python library
      link: /library/
features:
  - title: One operator
    details: P(u) is the grid point nearest to a real value u; the error is ε = u − P(u). Applied to a straight line of slope K/N, it gives K events spread as evenly as N steps allow.
  - title: Two grids, derived
    details: 16 steps for time, by halving a cycle four times. 12 steps for height, because a uniform grid on the logarithm of the frequency must approximate the ratios 2 and 3/2.
  - title: The error is structure
    details: When K does not divide N the projection cannot be exact. What is left (two sizes of gap, events off the strong steps, micro-timing) is structured, not random.
  - title: Analysis is an inverse problem
    details: From a MIDI file or a list of chords, estimate the grid, the latent and its parameters. The latentgrid library does it on real corpora.
---

<ModelDiagram />

<LineProjection />
