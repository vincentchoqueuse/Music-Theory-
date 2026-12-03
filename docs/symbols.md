# Symbols

Each symbol is defined in the chapter where it is first used. This table gathers them.

| symbol | meaning | defined in |
|---|---|---|
| $u$ | a real value, in steps | chapter 2 |
| $P(u) = \lfloor u \rceil$ | projection: the grid point nearest to $u$ | chapter 2 |
| $\varepsilon$ | error of the projection, $\varepsilon = u - P(u)$ | chapter 2 |
| $N$, $n$ | number of steps of a grid; $n$ is the only index of the site: it numbers the $N$ steps, $n = 0, \ldots, N-1$, or the $K$ events, $n = 0, \ldots, K-1$ (the range is always written) | chapter 2 |
| $\mathbb Z$, $\mathbb Z_N$ | the lattice of integers; the same read as a circle of $N$ steps | chapter 2 |
| $K$ | number of events | chapter 2 |
| $\varphi$ | offset of a latent | chapter 2 |
| $\mathcal M_K$ | a set of $K$ points of the grid; $\lvert \mathcal M_K \rvert = K$ | chapter 2 |
| $x[n]$ | the same set written as a pattern: 1 if $n \in \mathcal M_K$, else 0 | chapter 2 |
| $q$, $r$ | number of turns and remainder of a position, $n = qN + r$ | chapter 2 |
| weight of a step | number of final zeros of $r$ in base 2 | chapter 3 |
| $T$, $f$ | period of a sound and its frequency $f = 1/T$, in hertz | chapter 4 |
| $a[k]$ | amplitude of the component of frequency $k f$ of a periodic sound | chapter 4 |
| $\rho$ | ratio of two frequencies | chapter 4 |
| $f_0$ | the reference frequency, in hertz | chapter 4 |
| $v$ | perceived height, $v = \log_2(f / f_0)$ | chapter 4 |
| $s(t)$, $\lambda$ | the latent, a continuous signal; the level of the decision that creates the events | chapter 5 |
| $\mathbf s[n]$, $\mathbf A$ | state of the latent at pulse $n$ (first entry $s[n]$) and the matrix that moves it by one step | chapter 5 |
| $\operatorname{step}(v)$ | unit step: 1 if $v \ge 0$, else 0; the gate is $x[n] = \operatorname{step}(s[n] - \lambda)$ | chapter 5 |
| $\omega$ | angle of one step for a sinusoid with $K$ periods, $2\pi K/N$ | chapter 16 |
| $z[n]$ | memory of the decision after pulse $n$ | chapter 5 |
| $\omega_k$, $\mathbf A_k$ | angle of one step for $k$ turns per cycle, $2\pi k/N$, and the matrix that turns a point by this angle | chapter 6 |
| $\mathbf z_k[n]$, $\alpha$ | state of the oscillator of frequency $k$ (turns per cycle), a point of the plane; factor by which it shrinks at each step | chapter 6 |
| $\beta$, $\mathbf g_m$, $\mathbf A(\omega)$ | general model of oscillators: gain of the push, the two read-out weights of oscillator $m$, the matrix that turns by $\omega$ | chapter 6 |
| $\hat x[n]$ | expectation of a bank of oscillators at step $n$: an estimate of $x[n]$ made before it | chapter 6 |
| $X[k]$ | Fourier transform of $x[n]$, frequency index $k$ | chapter 9 |
| $\eta$ | evenness of a pattern, between 0 and 1 | chapter 9 |
