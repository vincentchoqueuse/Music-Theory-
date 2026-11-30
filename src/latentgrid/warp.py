"""Beat tracking: recover the latent pulse of a free performance.

A performance recorded without a tempo map is the projection of the score
through an unknown, smooth time warp u -> t(u): latent beat u, real time t.
Estimating the inverse warp t -> u turns the inverse problem back into the
one the rest of the library solves (projection onto a fixed grid).

Pipeline
--------
1. Onset envelope: an impulse train of note onsets, weighted by loudness and
   by the number of notes, with extra weight on the bass, slightly smoothed.
2. Tempo curve: global period from the autocorrelation (with a log-normal
   prior around a comfortable pulse), then a local period in sliding windows,
   constrained near the global one to avoid octave jumps.
3. Beats: dynamic programming (Ellis, 2007). Each beat maximises the onset
   strength it lands on minus a penalty alpha * log(interval / period)^2.
4. Metre: the bar length m in beats and the downbeat phase that maximise the
   bass accent on the first beat of the bar.
5. Dewarp: every note is mapped to latent beats by interpolation between the
   tracked beats; the result is an ordinary Score with a constant tempo.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .midi import Note, Score

HOP = 0.02  # seconds per frame of the onset envelope


# --------------------------------------------------------------- time base
def _tempo_segments(score: Score):
    """(beat, bpm) breakpoints of the tempo map, starting at beat 0."""
    segs = sorted(score.tempos) or [(0.0, 120.0)]
    if segs[0][0] > 0:
        segs = [(0.0, segs[0][1])] + segs
    return segs


def beats_to_seconds(score: Score, beats) -> np.ndarray:
    """MIDI beats -> seconds, following the file's tempo map."""
    b = np.asarray(beats, dtype=float)
    segs = _tempo_segments(score)
    starts = np.array([s for s, _ in segs])
    spb = np.array([60.0 / bpm for _, bpm in segs])
    offsets = np.concatenate([[0.0], np.cumsum(np.diff(starts) * spb[:-1])])
    i = np.clip(np.searchsorted(starts, b, side="right") - 1, 0, len(starts) - 1)
    return offsets[i] + (b - starts[i]) * spb[i]


# ------------------------------------------------------------ onset envelope
def onset_envelope(notes: list[Note], times: np.ndarray, hop: float = HOP,
                   bass_weight: float = 1.0, smooth: float = 0.03) -> np.ndarray:
    """Weighted impulse train of onsets, smoothed by a Gaussian of `smooth` s."""
    n_frames = int(np.ceil(times.max() / hop)) + 2 if len(times) else 1
    env = np.zeros(n_frames)
    if not notes:
        return env
    low = np.quantile([n.pitch for n in notes], 0.25)
    for n, t in zip(notes, times):
        w = n.velocity / 127 * (1 + bass_weight * (n.pitch <= low))
        env[int(round(t / hop))] += w
    k = np.arange(-int(4 * smooth / hop), int(4 * smooth / hop) + 1)
    g = np.exp(-0.5 * (k * hop / smooth) ** 2)
    env = np.convolve(env, g / g.sum(), mode="same")
    return env / (env.std() + 1e-12)


def _autocorr(x: np.ndarray, max_lag: int) -> np.ndarray:
    x = x - x.mean()
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    ac = np.fft.irfft(f * np.conj(f))[: max_lag + 1]
    return ac / (ac[0] + 1e-12)


def _log_prior(lags_s: np.ndarray, center: float, width_oct: float) -> np.ndarray:
    return np.exp(-0.5 * (np.log2(lags_s / center) / width_oct) ** 2)


def global_period(env: np.ndarray, hop: float = HOP, center: float = 0.75,
                  width_oct: float = 1.0, bounds=(0.25, 3.0)) -> float:
    """Dominant pulse period (s): autocorrelation weighted by a log-normal
    prior centred on `center` seconds (80 bpm by default)."""
    lo, hi = int(bounds[0] / hop), int(bounds[1] / hop)
    ac = _autocorr(env, hi)
    lags = np.arange(lo, hi + 1)
    score = ac[lo:hi + 1] * _log_prior(lags * hop, center, width_oct)
    return float(lags[np.argmax(score)] * hop)


def tempo_curve(env: np.ndarray, hop: float = HOP, window: float = 4.0, step: float = 0.5,
                center: float = 0.75, width_oct: float = 1.0, bounds=(0.3, 2.5),
                smoothness: float = 5.0) -> np.ndarray:
    """Local period (s) for every frame, by Viterbi decoding over windows.

    Each window of `window` seconds scores every candidate period by its
    autocorrelation times a log-normal prior; a change of period between two
    consecutive windows costs `smoothness` * (log2 ratio)^2. The decoded path
    is the smoothest sequence of periods that the onsets support: a latent
    tempo that drifts, without octave jumps.
    """
    n = len(env)
    w, s_ = int(window / hop), max(1, int(step / hop))
    lo, hi = int(bounds[0] / hop), int(bounds[1] / hop)
    lags = np.arange(lo, hi + 1)
    prior = _log_prior(lags * hop, center, width_oct)
    centres, obs = [], []
    for c in range(0, n, s_):
        seg = env[max(0, c - w // 2): c + w // 2]
        if len(seg) <= hi + 1 or seg.std() == 0:
            continue
        ac = _autocorr(seg, hi)[lo:hi + 1]
        obs.append(np.clip(ac, 0, None) * prior)
        centres.append(c)
    if not obs:
        return np.full(n, global_period(env, hop, center, width_oct))
    obs = np.array(obs)
    logl = np.log2(lags)
    trans = smoothness * (logl[:, None] - logl[None, :]) ** 2  # [from, to]
    score = obs[0].copy()
    back = np.zeros(obs.shape, dtype=int)
    for t in range(1, len(obs)):
        cand = score[:, None] - trans
        back[t] = np.argmax(cand, axis=0)
        score = cand[back[t], np.arange(len(lags))] + obs[t]
    path = [int(np.argmax(score))]
    for t in range(len(obs) - 1, 0, -1):
        path.append(back[t][path[-1]])
    periods = lags[np.array(path[::-1])] * hop
    return np.interp(np.arange(n), centres, periods)


def track_beats(env: np.ndarray, periods: np.ndarray, hop: float = HOP,
                alpha: float = 30.0) -> np.ndarray:
    """Beat times (s) by dynamic programming over the onset envelope.

    C(i) = env(i) + max_j [C(j) - alpha * log((i - j) / tau_i)^2],
    with j in [i - 2 tau_i, i - tau_i / 2].
    """
    n = len(env)
    tau = np.maximum(periods / hop, 2.0)
    score = env.astype(float).copy()
    back = -np.ones(n, dtype=int)
    for i in range(n):
        j0, j1 = int(i - 2 * tau[i]), int(i - tau[i] / 2)
        if j1 <= 0:
            continue
        j = np.arange(max(0, j0), j1)
        cand = score[j] - alpha * np.log((i - j) / tau[i]) ** 2
        k = int(np.argmax(cand))
        score[i] = env[i] + cand[k]
        back[i] = j[k]
    # end on the best frame within the last period
    last = n - 1 - int(np.argmax(score[::-1][: int(tau[-1]) + 1]))
    beats = [last]
    while back[beats[-1]] >= 0:
        beats.append(back[beats[-1]])
    return np.array(beats[::-1]) * hop


# ------------------------------------------------------------------- metre
@dataclass(frozen=True)
class Meter:
    beats_per_bar: int
    downbeat: int  # index of the first tracked beat that starts a bar
    contrast: dict[int, float]  # accent contrast for each candidate bar length


def estimate_meter(notes: list[Note], times: np.ndarray, beats: np.ndarray,
                   candidates=(2, 3, 4)) -> Meter:
    """Bar length and downbeat that put the bass accents on the first beat."""
    low = np.quantile([n.pitch for n in notes], 0.25)
    acc = np.zeros(len(beats))
    if len(beats) >= 2:
        half = 0.25 * float(np.median(np.diff(beats)))
        for n, t in zip(notes, times):
            i = int(np.argmin(np.abs(beats - t)))
            if abs(beats[i] - t) <= half:
                acc[i] += (n.velocity / 127) * (2.0 if n.pitch <= low else 0.5)
    best, contrast = None, {}
    for m in candidates:
        if len(acc) < 2 * m:
            continue
        cs = []
        for p in range(m):
            on = acc[p::m]
            off = np.delete(acc, np.arange(p, len(acc), m))
            cs.append(on.mean() - off.mean())
        p = int(np.argmax(cs))
        contrast[m] = round(float(cs[p] / (acc.std() + 1e-12)), 3)
        if best is None or contrast[m] > contrast[best[0]]:
            best = (m, p)
    m, p = best if best else (4, 0)
    return Meter(m, p, contrast)


# ------------------------------------------------------------------ dewarp
@dataclass
class Warp:
    beats: np.ndarray  # tracked beat times (s)
    meter: Meter
    period_global: float  # s
    periods_at_beats: np.ndarray  # local period (s) at each beat

    def latent(self, t) -> np.ndarray:
        """Real time (s) -> latent beats, the first downbeat at 0."""
        t = np.asarray(t, dtype=float)
        b = self.beats
        idx = np.arange(len(b), dtype=float)
        u = np.interp(t, b, idx)
        p0, p1 = b[1] - b[0], b[-1] - b[-2]
        u = np.where(t < b[0], (t - b[0]) / p0, u)
        u = np.where(t > b[-1], len(b) - 1 + (t - b[-1]) / p1, u)
        return u - self.meter.downbeat

    @property
    def bpm(self) -> float:
        return 60.0 / float(np.median(np.diff(self.beats)))

    def summary(self) -> dict:
        ibi = np.diff(self.beats)
        q = max(1, len(ibi) // 4)
        return {
            "beats": int(len(self.beats)),
            "median_bpm": round(self.bpm, 1),
            "bpm_range": [round(60 / float(np.quantile(ibi, 0.9)), 1),
                          round(60 / float(np.quantile(ibi, 0.1)), 1)],
            "beat_cv": round(float(ibi.std() / ibi.mean()), 3),
            "tempo_last_over_first": round(float(np.median(ibi[:q]) / np.median(ibi[-q:])), 3),
            "beats_per_bar": self.meter.beats_per_bar,
            "meter_contrast": self.meter.contrast,
        }


def estimate_warp(score: Score, alpha: float = 30.0, center: float = 0.75,
                  period: float | None = None) -> Warp:
    """Track the beats of a score whose MIDI clock is not musical."""
    notes = [n for n in score.notes if n.channel != 9] or score.notes
    times = beats_to_seconds(score, [n.start for n in notes])
    env = onset_envelope(notes, times)
    if period is not None:  # user hint: centre a narrow prior on it
        curve = tempo_curve(env, center=period, width_oct=0.3)
    else:
        curve = tempo_curve(env, center=center)
    p0 = float(np.median(curve))
    beats = track_beats(env, curve, alpha=alpha)
    meter = estimate_meter(notes, times, beats)
    return Warp(beats, meter, p0, np.interp(beats / HOP, np.arange(len(curve)), curve))


def dewarp(score: Score, warp: Warp) -> Score:
    """Re-time every note in latent beats; constant tempo, metre from the warp."""
    t0 = beats_to_seconds(score, [n.start for n in score.notes])
    t1 = beats_to_seconds(score, [n.end for n in score.notes])
    u0, u1 = warp.latent(t0), warp.latent(t1)
    shift = 0.0
    if len(u0) and u0.min() < -0.25:  # anacrusis: add one bar in front
        m = warp.meter.beats_per_bar
        shift = m * np.ceil(-u0.min() / m)
    u0 = np.maximum(u0, -shift)
    notes = [replace(n, start=float(a + shift), duration=float(max(b - a, 1e-3)))
             for n, a, b in zip(score.notes, u0, u1)]
    notes.sort(key=lambda n: (n.start, n.pitch))
    return Score(score.name, score.ticks_per_beat, notes,
                 time_signatures=[(0.0, warp.meter.beats_per_bar, 4)],
                 tempos=[(0.0, warp.bpm)], track_names=score.track_names, programs=score.programs)
