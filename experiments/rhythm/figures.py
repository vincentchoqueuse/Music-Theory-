"""Figures that explain the oscillator model. Plain SVG, written by hand (no plotting library in the project).

Run:  uv run python experiments/rhythm/figures.py      -> analysis/rhythm/figures/*.svg
Figure 3 reads analysis/rhythm/sparse_results.json (numbers printed by sparse.py).
"""
from __future__ import annotations

import collections
import json

import numpy as np
from scipy.special import expit

from banks import N, ROOT, split, to_string
from coupled import timeline
from evaluate import W
from generate import P, RHO, ROT, fit
from interactions import PARTS, joint
from resonators import KS

OUT = ROOT / "analysis/rhythm/figures"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
FONT = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, [f'<rect width="{w}" height="{h}" fill="{SURF}"/>']

    def text(self, x, y, s, size=13, fill=INK, anchor="start", weight="400"):
        self.items.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>')

    def line(self, x1, y1, x2, y2, stroke=GRID, width=1, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, fill, rx=0, opacity=1.0):
        self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" rx="{rx}" fill-opacity="{opacity:.3f}"/>')

    def path(self, pts, stroke, width=2):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        self.items.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>')

    def dot(self, x, y, r, fill):
        self.items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{SURF}" stroke-width="2"/>')

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">' + "".join(self.items) + "</svg>")


def simulate(coef, pattern, heard=4, alone=3, mask=None):
    """Play `pattern` (one mask per part) `heard` times, then let the machine run. Records everything for part 0."""
    seed = np.tile(timeline(np.array([pattern])), (heard, 1))
    z = np.zeros((P, len(KS)), complex)
    hist = np.zeros((2, P))
    rec = {"x": [], "amp": [], "prob": [], "osc": []}
    for t in range(len(seed) + alone * N):
        x = np.zeros(P)
        for p in range(P):
            fc = (ROT * z[p]).real * (1 if mask is None or p else mask)
            f = [(W[t % N] == v) * 1.0 for v in range(5)] + list(fc) + [hist[0, p], hist[1, p]]
            for q in range(P):
                if q != p:
                    f += ([x[q]] if q < p else []) + [hist[0, q], hist[1, q]]
            u = float(np.dot(coef[p], f))
            x[p] = seed[t, p] if t < len(seed) else float(u > 0)
            if p == 0:
                rec["prob"].append(expit(u))
                rec["osc"].append(coef[p][5:5 + len(KS)] * fc)
        rec["amp"].append(np.abs(z[0]).copy())
        rec["x"].append(x[0])
        z = RHO * ROT[None, :] * z + x[:, None]
        hist = np.array([x, hist[0]])
    return {k: np.array(v) for k, v in rec.items()}


def figure_machine(coef, pattern, name):
    heard, alone = 4, 3
    r = simulate(coef, pattern, heard, alone)
    T = len(r["x"])
    s = Svg(900, 560)
    x0, x1 = 150, 880
    sx = lambda t: x0 + (t + 0.5) * (x1 - x0) / T
    s.text(20, 28, "One part of the kit as a bank of oscillators", 17, weight="600")
    s.text(20, 48, f"Kick pattern {to_string(pattern[0])}: heard 4 times (grey), then the machine plays alone (blue)", 13, INK2)
    for b in range(heard + alone + 1):
        xb = x0 + b * N * (x1 - x0) / T
        s.line(xb, 70, xb, 520, GRID, 1)
    xh = x0 + heard * N * (x1 - x0) / T
    s.line(xh, 62, xh, 528, INK2, 1.5, "4 4")
    s.text(xh - 8, 76, "heard", 12, INK2, "end")
    s.text(xh + 8, 76, "alone", 12, INK2)
    # events
    s.text(20, 110, "events x[n]", 13, weight="600")
    s.text(20, 127, "1 = a stroke", 11, INK2)
    for t in range(T):
        if r["x"][t]:
            s.rect(sx(t) - 3, 92, 6, 34, "#8a8984" if t < heard * N else BLUE, 2)
    s.line(x0, 127, x1, 127, GRID)
    # oscillator amplitudes
    s.text(20, 170, "oscillators", 13, weight="600")
    s.text(20, 187, "|z_k|: how strongly", 11, INK2)
    s.text(20, 201, "oscillator k is excited", 11, INK2)
    top, rowh = 150, 22
    amax = r["amp"].max()
    for k in range(len(KS)):
        s.text(x0 - 8, top + k * rowh + 15, f"k = {k}", 11, INK2, "end")
        for t in range(T):
            s.rect(x0 + t * (x1 - x0) / T, top + k * rowh, (x1 - x0) / T + 0.4, rowh - 2, BLUE, 0, 0.04 + 0.96 * r["amp"][t, k] / amax)
    # probability
    base, hgt = 510, 120
    s.text(20, 400, "decision", 13, weight="600")
    s.text(20, 417, "probability of a stroke", 11, INK2)
    s.text(20, 431, "at the next step", 11, INK2)
    for v in (0, 0.5, 1):
        s.line(x0, base - v * hgt, x1, base - v * hgt, GRID if v != 0.5 else INK2, 1, "" if v != 0.5 else "3 3")
        s.text(x0 - 8, base - v * hgt + 4, f"{v:g}", 11, INK2, "end")
    s.text(x1, base - 0.5 * hgt - 6, "gate: stroke above 1/2", 11, INK2, "end")
    s.path([(sx(t), base - r["prob"][t] * hgt) for t in range(T)], BLUE, 2)
    for b in range(heard + alone):
        s.text(x0 + (b + 0.5) * N * (x1 - x0) / T, 545, f"bar {b + 1}", 11, INK2, "middle")
    s.save(name)


def figure_memory(coef, pattern, name):
    """What the oscillators forecast for the next bar, when only the m strongest are kept."""
    r = simulate(coef, pattern, 6, 0)
    T = len(r["x"])
    s = Svg(900, 520)
    s.text(20, 28, "What a few oscillators remember of a rhythm", 17, weight="600")
    s.text(20, 48, f"Kick pattern {to_string(pattern[0])}. Bars: forecast of the oscillators for each step of the next bar; dots: the real strokes", 13, INK2)
    # contributions over the last bar heard, ranked by energy
    contrib = np.zeros((len(KS), N))
    state = simulate(coef, pattern, 6, 1)
    contrib = state["osc"][6 * N:7 * N].T  # k x N, forecasts while the machine plays the 7th bar alone
    order = np.argsort(-np.abs(contrib).sum(1))
    x0, x1 = 170, 880
    cw = (x1 - x0) / N
    for row, m in enumerate((1, 2, 3, 9)):
        keep = order[:m]
        f = contrib[keep].sum(0)
        mid = 120 + row * 100
        scale = 34 / max(np.abs(contrib.sum(0)).max(), 1e-9)
        s.text(20, mid - 6, f"{m} oscillator{'s' if m > 1 else ''}", 13, weight="600")
        s.text(20, mid + 11, "k = " + ", ".join(str(int(k)) for k in sorted(keep)) if m < 9 else "all nine", 11, INK2)
        s.line(x0, mid, x1, mid, INK2, 1)
        for q in range(N):
            v = f[q] * scale
            s.rect(x0 + q * cw + 6, mid - max(v, 0), cw - 12, abs(v), BLUE if v > 0 else "#b9b8b2", 3)
            if pattern[0] >> q & 1:
                s.dot(x0 + (q + 0.5) * cw, mid - 46, 5, INK)
    for q in range(N):
        s.text(x0 + (q + 0.5) * cw, 500, str(q), 11, INK2, "middle")
    s.text(x0 - 8, 500, "step", 11, INK2, "end")
    s.save(name)


def figure_count(name):
    d = json.load(open(ROOT / "analysis/rhythm/sparse_results.json"))
    m = d["m"]
    core, rnd = np.mean(d["core"], 1), np.mean(d["random"], 1)
    s = Svg(900, 430)
    s.text(20, 28, "How many oscillators does a rhythm need?", 17, weight="600")
    s.text(20, 48, "Each part of a piece may use only m of the 9 oscillators (held-out pieces, mean of kick, snare, hi-hat)", 13, INK2)
    xs = lambda v, x0, x1: x0 + v / 9 * (x1 - x0)
    # left: bits
    x0, x1, y0, y1 = 70, 410, 380, 100
    s.text(x0, 82, "bits per bar for the three parts (48 = no model)", 12, weight="600")
    for v in (20, 25, 30, 35):
        y = y0 - (v - 20) / 18 * (y0 - y1)
        s.line(x0, y, x1, y)
        s.text(x0 - 8, y + 4, str(v), 11, INK2, "end")
    pts = [(xs(a, x0, x1), y0 - (b - 20) / 18 * (y0 - y1)) for a, b in zip(m, d["bits"])]
    s.path(pts, BLUE)
    for (px, py), a, b in zip(pts, m, d["bits"]):
        s.dot(px, py, 4.5, BLUE)
        if a in (0, 1, 2, 3, 9):
            s.text(px + 8, py - 8, f"{b:.1f}", 11, INK)
    # right: held
    X0, X1 = 520, 860
    s.text(X0, 82, "pattern still played after 8 bars alone", 12, weight="600")
    for v in (0, 25, 50, 75, 100):
        y = y0 - v / 100 * (y0 - y1)
        s.line(X0, y, X1, y)
        s.text(X0 - 8, y + 4, f"{v}%", 11, INK2, "end")
    for vals, col, lab in ((core, BLUE, "real rhythms"), (rnd, ORANGE, "random patterns")):
        pts = [(xs(a, X0, X1), y0 - v / 100 * (y0 - y1)) for a, v in zip(m, vals)]
        s.path(pts, col)
        for px, py in pts:
            s.dot(px, py, 4.5, col)
        s.text(pts[3][0] + 4, pts[3][1] + (-14 if col == BLUE else 22), lab, 12, INK, "start")
    for a in m:
        for xa, xb in ((x0, x1), (X0, X1)):
            s.text(xs(a, xa, xb), y0 + 18, str(a), 11, INK2, "middle")
    s.text((x0 + x1) / 2, y0 + 38, "oscillators per part, m", 12, INK2, "middle")
    s.text((X0 + X1) / 2, y0 + 38, "oscillators per part, m", 12, INK2, "middle")
    s.save(name)


def figure_models(name):
    rows = [("one probability per step", 38.9, False), ("clock only (metric weights)", 39.1, False), ("Markov chain on the last 8 steps", 28.8, False),
            ("play the previous bar again, with errors", 28.4, False), ("previous bar + last 4 steps", 25.3, False),
            ("sections of the piece (stored patterns)", 23.3, False), ("free autoregression, 32 steps", 22.5, False),
            ("oscillators, 2 per part", 24.6, True), ("oscillators, 3 per part", 23.2, True), ("oscillators, all 9 + recovery + coupling", 22.1, True)]
    s = Svg(900, 440)
    s.text(20, 28, "Bits needed to write one bar of kick, snare and hi-hat", 17, weight="600")
    s.text(20, 48, "Pieces not used for the fit; 48 bits = no model; lower is better", 13, INK2)
    x0, x1 = 330, 840
    for v in (0, 10, 20, 30, 40):
        x = x0 + v / 40 * (x1 - x0)
        s.line(x, 70, x, 410)
        s.text(x, 426, str(v), 11, INK2, "middle")
    for i, (lab, v, ours) in enumerate(rows):
        y = 80 + i * 33
        s.text(x0 - 10, y + 15, lab, 12, INK, "end", "600" if ours else "400")
        s.rect(x0, y + 2, v / 40 * (x1 - x0), 20, BLUE if ours else "#a9a8a2", 4)
        s.text(x0 + v / 40 * (x1 - x0) + 8, y + 16, f"{v:.1f}", 12, INK)
    s.save(name)


if __name__ == "__main__":
    pieces, M = joint()
    train = set(np.unique(pieces[split(pieces)]).tolist())
    data = {nm: timeline(M[pieces == nm]) for nm in np.unique(pieces) if (pieces == nm).sum() >= 8}
    coef = fit(data, train)
    mask = lambda s_: int(sum(1 << q for q, c in enumerate(s_) if c == "x"))
    pattern = (mask("x..x..x...x..x.."), mask("....x.......x..."), mask("x.x.x.x.x.x.x.x."))
    figure_machine(coef, pattern, "1_machine.svg")
    figure_memory(coef, pattern, "2_memory.svg")
    figure_count("3_how_many.svg")
    figure_models("4_models.svg")
    print("written to", OUT)
