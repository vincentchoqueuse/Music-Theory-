"""Spectral / shared-oscillator study of the Groove MIDI Dataset.

Run: uv run python scripts/gmd_study.py      (a few minutes)
Writes analysis/gmd_study.json, summarised in analysis/GROOVE_MIDI.md.

Bars: 'beat' files in 4/4 whose onsets fit a 16-step grid better than a
12-step one (439 of 491). Voices: kick, snare, and the time-keeper (hi-hat,
or ride when the ride has more hits in the bar). Two versions of each bar:
all hits, and accents only (velocity >= 50, which removes ghost notes).
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from latentgrid import midi
from latentgrid.analysis import infer_grid
from latentgrid.gmd import PITCH_TO_CLASS, ROOT, bars_of, metadata
from latentgrid.groove import fit_groove
from latentgrid.pattern import metric_weights, to_string
from latentgrid.spectral import correlation, cross_spectrum, ensemble_code, sparse_code
from latentgrid.grid import bjorklund
from latentgrid.pattern import rotation_offset

OUT = Path("analysis/gmd_study.json")
ACCENT = 50
DYADIC = {1, 2, 4, 8}
rng = np.random.default_rng(0)


def binary_rows():
    rows = [r for r in metadata() if r["beat_type"] == "beat" and r["time_signature"] == "4-4"]
    keep = []
    for r in rows:
        s = midi.load(ROOT / r["midi_filename"])
        on = [n.start for n in s.notes if n.pitch in PITCH_TO_CLASS]
        if infer_grid(on, steps_per_beat=4).rms_beats <= infer_grid(on, steps_per_beat=3).rms_beats:
            keep.append(r)
    return keep


def voices_of(bar, accents: bool):
    keeper = "ride" if bar.pattern["ride"].sum() > bar.pattern["hihat"].sum() else "hihat"
    out = {}
    for name, c in (("kick", "kick"), ("snare", "snare"), ("timekeeper", keeper)):
        p = bar.pattern[c].copy()
        if accents:
            p = (bar.velocity[c] >= ACCENT).astype(int)
        out[name] = p
    return out, keeper


@lru_cache(maxsize=None)
def code(s: str) -> tuple:
    p = np.array([1 if c == "x" else 0 for c in s])
    return sparse_code(p).H


@lru_cache(maxsize=None)
def ens(key: tuple) -> tuple:
    V = {i: np.array([1 if c == "x" else 0 for c in s]) for i, s in enumerate(key)}
    return ensemble_code(V)


def main():
    rows = binary_rows()
    print(len(rows), "binary files")
    bars = []
    for r in rows:
        bars.extend(bars_of(r))
    print(len(bars), "bars")
    res: dict = {"files": len(rows), "bars": len(bars)}
    w = metric_weights(16)

    for variant in ("all", "accents"):
        acc = variant == "accents"
        L = defaultdict(Counter)
        eucl = Counter()
        colour = Counter()
        colour_style = defaultdict(Counter)
        ks_rho, ks_regime, kt_regime = [], Counter(), Counter()
        sig = defaultdict(list)
        for b in bars:
            V, _ = voices_of(b, acc)
            for v, p in V.items():
                k = int(p.sum())
                if 0 < k < 16:
                    h = code(to_string(p))
                    L[v][len(h)] += 1
                    if rotation_offset(p, bjorklund(k, 16)) is not None:
                        eucl[v] += 1
                else:
                    L[v]["trivial"] += 1
            key = tuple(to_string(V[v]) for v in ("kick", "snare", "timekeeper"))
            H = ens(key)
            c = tuple(m for m in H if m not in DYADIC)
            colour[str(c)] += 1
            colour_style[b.style][str(c)] += 1
            # orthogonality kick / snare and kick / timekeeper
            for (a, bb, reg) in (("kick", "snare", ks_regime), ("kick", "timekeeper", kt_regime)):
                pa, pb = V[a], V[bb]
                ka, kb = int(pa.sum()), int(pb.sum())
                if not (0 < ka < 16 and 0 < kb < 16):
                    continue
                r = correlation(pa, pb)
                coinc = int((pa & pb).sum())
                if abs(r) < 0.05:
                    reg["orthogonal"] += 1
                elif coinc == 0:
                    reg["complementary (disjoint)"] += 1
                elif r < 0:
                    reg["partly complementary"] += 1
                else:
                    reg["reinforcing"] += 1
                if a == "kick" and bb == "snare":
                    ks_rho.append(r)
                    cs = cross_spectrum(pa, pb)
                    for m, v_ in cs.items():
                        sig[m].append(v_)
        res[variant] = {
            "sparsity": {v: dict(c) for v, c in L.items()},
            "euclidean_rotation": dict(eucl),
            "colour": dict(colour.most_common(15)),
            "colour_by_style": {s: dict(c.most_common(5)) for s, c in colour_style.items()
                                if sum(c.values()) >= 200},
            "kick_snare_rho": {"median": float(np.median(ks_rho)), "p10": float(np.percentile(ks_rho, 10)),
                               "p90": float(np.percentile(ks_rho, 90))},
            "kick_snare_regime": dict(ks_regime),
            "kick_timekeeper_regime": dict(kt_regime),
            "kick_snare_cross_spectrum_mean": {m: float(np.mean(v)) for m, v in sig.items()},
        }
        print(variant, "done")

    # shared oscillators + velocity test, on each file's most frequent accent ensemble
    by_file = defaultdict(list)
    for b in bars:
        by_file[b.file].append(b)
    fits = []
    auc_lat, auc_met, rho_lat, rho_met = [], [], [], []
    for f, fb in by_file.items():
        keys = Counter(tuple(to_string(voices_of(b, True)[0][v]) for v in ("kick", "snare", "timekeeper"))
                       for b in fb)
        key, count = keys.most_common(1)[0]
        V = {v: np.array([1 if c == "x" else 0 for c in s]) for v, s in zip(("kick", "snare", "timekeeper"), key)}
        if any(not (0 < p.sum() < 16) for p in V.values()):
            continue
        model = fit_groove(V, max_size=6)
        if model is None:
            fits.append({"file": f, "J": None})
            continue
        H_free = ens(key)
        sumL = sum(len(code(s)) for s in key)
        fits.append({"file": f, "style": fb[0].style, "J": len(model.bank), "free": len(H_free), "sumL": sumL,
                     "bars_with_modal": count, "bars": len(fb)})
        # velocity vs latent: bars whose accents equal the modal ensemble
        sig = model.render()
        for b in fb:
            Vb, keeper = voices_of(b, True)
            if tuple(to_string(Vb[v]) for v in ("kick", "snare", "timekeeper")) != key:
                continue
            for v, cls in (("snare", "snare"), ("timekeeper", keeper)):
                s = sig[v]
                full, vel = b.pattern[cls], b.velocity[cls]
                ghosts = np.flatnonzero((full == 1) & (vel < ACCENT))
                silent = np.flatnonzero(full == 0)
                if len(ghosts) and len(silent):
                    auc_lat.append(np.mean([[1.0 if s[g] > s[q] else 0.5 if s[g] == s[q] else 0.0
                                             for q in silent] for g in ghosts]))
                    auc_met.append(np.mean([[1.0 if w[g] > w[q] else 0.5 if w[g] == w[q] else 0.0
                                             for q in silent] for g in ghosts]))
                on = np.flatnonzero(full == 1)
                if len(on) >= 4 and np.ptp(vel[on]) > 0:
                    from scipy.stats import spearmanr
                    rho_lat.append(spearmanr(vel[on], s[on]).statistic)
                    rho_met.append(spearmanr(vel[on], w[on]).statistic)
    ok = [x for x in fits if x["J"] is not None]
    res["shared_oscillators"] = {
        "files": len(fits), "fitted": len(ok),
        "J_total": sum(x["J"] for x in ok), "free_total": sum(x["free"] for x in ok),
        "sumL_total": sum(x["sumL"] for x in ok),
        "J_minus_free": dict(Counter(x["J"] - x["free"] for x in ok)),
        "J_hist": dict(Counter(x["J"] for x in ok)),
        "modal_share": float(np.mean([x["bars_with_modal"] / x["bars"] for x in ok])),
    }
    res["ghosts_vs_latent"] = {
        "cases": len(auc_lat),
        "auc_latent": float(np.mean(auc_lat)) if auc_lat else None,
        "auc_metric": float(np.mean(auc_met)) if auc_met else None,
        "velocity_spearman_latent": float(np.nanmean(rho_lat)) if rho_lat else None,
        "velocity_spearman_metric": float(np.nanmean(rho_met)) if rho_met else None,
        "spearman_cases": len(rho_lat),
    }
    OUT.write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str)[:4000])


if __name__ == "__main__":
    main()
