import itertools

import numpy as np
import pytest

from latentgrid import (as_pattern, bjorklund, evenness, fit_even, is_rotation, maximally_even,
                        metric_weights, project, reflect, rotate, swap_distance, syncopation,
                        to_string)
from latentgrid.pitch import (SCALES, Key, diatonic_collection, fifths_centroid, identify_scale, key_candidates,
                              match_chord, pc_profile, roman_numeral)
from latentgrid.pattern import from_onsets, nearest_maximally_even


# ------------------------------------------------------------------ projection
def test_known_euclidean_rhythms():
    assert to_string(bjorklund(3, 8)) == "x..x..x."  # tresillo
    assert to_string(bjorklund(5, 8)) == "x.xx.xx."  # cinquillo
    assert to_string(bjorklund(5, 16)) == "x..x..x..x..x..."


@pytest.mark.parametrize("rule", ["round", "floor", "ceil"])
def test_projection_equals_bjorklund_up_to_rotation(rule):
    for n in range(1, 33):
        for k in range(0, n + 1):
            for phase in (0.0, 0.37, 1.9):
                p = maximally_even(k, n, phase, rule)
                assert p.sum() == k
                assert is_rotation(p, bjorklund(k, n)), (k, n, phase, rule)


def test_diatonic_is_seven_in_twelve():
    p = maximally_even(7, 12)
    assert to_string(p) == "x.xx.x.x.xx."  # D dorian written on C: 0 2 3 5 7 9 10
    assert (0, "dorian") in identify_scale(p)
    assert is_rotation(maximally_even(5, 12), from_onsets(SCALES["major pentatonic"], 12))
    assert is_rotation(maximally_even(6, 12), from_onsets(SCALES["whole tone"], 12))
    assert is_rotation(maximally_even(8, 12), from_onsets(SCALES["octatonic"], 12))


def test_phase_sweep_visits_every_transposition():
    seen = {tuple(maximally_even(7, 12, ph)) for ph in np.linspace(0, 12, 1201, endpoint=False)}
    assert len(seen) == 12


def test_residual_bounded():
    pr = project(np.random.default_rng(0).uniform(0, 16, 100), 16)
    assert np.all(np.abs(pr.residual) <= 0.5)


# --------------------------------------------------------------------- Fourier
def test_evenness_max_only_for_maximally_even():
    n, k = 12, 5
    best = max(evenness(from_onsets(c, n)) for c in itertools.combinations(range(n), k))
    assert best == pytest.approx(1.0)
    for c in itertools.combinations(range(n), k):
        p = from_onsets(c, n)
        if evenness(p) > 1 - 1e-9:
            assert is_rotation(p, bjorklund(k, n))


def test_fit_even_recovers_phase():
    p = maximally_even(5, 16, phase=2.3)
    fit = fit_even(p)
    assert fit.swaps == 0
    assert np.array_equal(fit.nearest, p)
    son = as_pattern("x..x..x...x.x...")  # son clave: one move from the bossa-nova pattern
    near, d = nearest_maximally_even(son)
    assert d == 1 and to_string(near) == "x..x..x...x..x.."
    # the least-squares latent fit is not the swap-nearest projection
    assert fit_even(son).swaps == 2


def test_swap_distance_and_symmetries():
    a = as_pattern("x..x..x...x..x..")
    assert swap_distance(a, as_pattern("x..x..x...x.x...")) == 1
    assert np.array_equal(reflect(reflect(a)), a)


def test_metric_weights_and_syncopation():
    w = metric_weights(16)
    assert w[0] == 0 and w[8] == -1 and w[4] == -2 and w[2] == -3 and w[1] == -4
    assert syncopation(as_pattern("x...x...x...x...")) == 0
    assert syncopation(as_pattern("x..x..x.........")) > 0


# ----------------------------------------------------------------------- pitch
def test_key_and_signature():
    for tonic, sharps in [(0, 0), (7, 1), (2, 2), (5, -1), (10, -2)]:
        prof = pc_profile(np.array(SCALES["major"]) + tonic)
        prof[tonic % 12] += 2
        assert key_candidates(prof)[0] == Key(tonic, "major", key_candidates(prof)[0].score)
        assert diatonic_collection(prof) == sharps
        flat = pc_profile(np.array(SCALES["major"]) + tonic)
        assert abs(fifths_centroid(flat) - (sharps + 2)) < 1e-9


def test_chords():
    assert match_chord(pc_profile([60, 64, 67])).label == "C"
    assert match_chord(pc_profile([57, 60, 64])).label == "Am"
    assert match_chord(pc_profile([55, 59, 62, 65])).label == "G7"
    k = Key(0, "major", 1.0)
    assert roman_numeral(7, "7", k) == "V7"
    assert roman_numeral(9, "m", k) == "vi"


def test_phase_sweep_is_circle_of_fifths():
    prev = maximally_even(7, 12, 0.0)
    changes = []
    for ph in np.arange(0.0, 12 / 7 + 1e-9, 0.001):
        p = maximally_even(7, 12, ph)
        if not np.array_equal(p, prev):
            diff = np.flatnonzero(p != prev)
            assert len(diff) == 2  # one note moved...
            d = int(abs(diff[1] - diff[0]))
            assert d in (1, 11)  # ...by one semitone
            changes.append(diatonic_collection(p) - diatonic_collection(prev))
            prev = p
    assert all(c in (1, -11) for c in changes) and len(changes) == 12


def test_dyad_root_from_bass():
    prof = pc_profile([57, 60]) + pc_profile([45])  # A-C with A in the bass
    assert match_chord(prof, bass=9).label == "Am"
    assert match_chord(pc_profile([53, 57, 60]), bass=5).label == "F"


def test_dyad_in_context():
    ctx = pc_profile([57, 60, 64, 67, 71, 62, 66])  # piece without F
    assert match_chord(pc_profile([48, 57, 60]), bass=0, context=ctx).label == "Am"


def test_track_name_decoding():
    from latentgrid.midi import _fix_text
    cyr = "Дорожка 1".encode("cp1251").decode("latin-1")
    assert _fix_text(cyr) == "Дорожка 1"
    assert _fix_text(cyr.encode("utf-8").decode("latin-1")) == "Дорожка 1"
    assert _fix_text("Clé".encode("latin-1").decode("latin-1")) == "Clé"
    assert _fix_text("Piano") == "Piano"


def test_voice_leading():
    from latentgrid.pitch import voice_leading
    assert voice_leading([7, 11, 2, 5], [0, 4, 7])[0] == 4   # G7 -> C: B->C, F->E, D->C or E
    assert voice_leading([0, 4, 7], [9, 0, 4])[0] == 2       # C -> Am: G->A
    assert voice_leading([0, 4, 7], [0, 4, 7])[0] == 0


def test_euclidean_is_one_sinusoid():
    from latentgrid.spectral import reconstructs, sparse_code
    for n in range(2, 25):
        for k in range(1, n):
            p = maximally_even(k, n, 0.37)
            assert reconstructs(p, (min(k, n - k),))
            assert sparse_code(p).sparsity == 1
    son = as_pattern("x..x..x...x.x...")
    assert sparse_code(son).sparsity >= 2


def test_phase_opposition_rock():
    from latentgrid.spectral import interactions
    inter = interactions({"kick": as_pattern("x.......x......."), "snare": as_pattern("....x.......x...")})[0]
    assert inter["coincidence"] == 0 and 2 in inter["opposition_harmonics"]


def test_orthogonality_parseval():
    from latentgrid.spectral import centered_inner, correlation, cross_spectrum
    k, s = as_pattern("x.......x......."), as_pattern("....x.......x...")
    cs = cross_spectrum(k, s)
    assert abs(sum(cs.values()) - centered_inner(k, s)) < 1e-12
    assert centered_inner(k, s) == -0.25 and cs[2] < 0 and cs[4] > 0
    assert correlation(k, k) == pytest.approx(1.0)


def test_groove_model_rock_and_bossa():
    from latentgrid.corpus import PATTERNS, voices
    from latentgrid.groove import fit_groove, threshold
    from latentgrid.spectral import correlation
    rock = next(e for e in PATTERNS if e["name"] == "rock beat")
    m = fit_groove(voices(rock))
    assert sorted(o.m for o in m.bank) == [2, 8]
    s = m.render()
    for v, p in voices(rock).items():
        assert np.array_equal(threshold(s[v], int(p.sum())), p)
    g = m.gains
    j2 = [o.m for o in m.bank].index(2)
    assert g["kick"][j2] > 0 > g["snare"][j2]  # phase opposition = opposite gains
    bossa = voices(next(e for e in PATTERNS if e["name"] == "bossa nova"))
    assert abs(correlation(bossa["kick"], bossa["hat"])) < 1e-12  # orthogonal yet 4 shared onsets
    assert int((bossa["kick"] & bossa["hat"]).sum()) == 4


def test_warp_code_bossa_to_clave():
    from latentgrid.spectral import warp_code
    assert warp_code(as_pattern("x..x..x...x..x.."))[2] == 0.0  # Euclidean: no warp
    r, off, D, psi = warp_code(as_pattern("x..x..x...x.x..."))  # son clave
    assert 0 < D <= 0.5


def test_progressions_on_the_latent_circle():
    import numpy as np
    from latentgrid.progression import (cell, cell_of_root, chord, chord_cycle, latent_path,
                                        root_of_cell, stacked_root, trajectory, trajectory_cells)
    # the cell formula and the root map hold for every theta
    for th in np.linspace(-3, 3, 601):
        assert stacked_root(chord(th)) == root_of_cell(cell(th))
    assert all(root_of_cell(cell_of_root(r)) == r for r in range(7))
    assert len(chord_cycle(3, 7)) == 7 and len(chord_cycle(4, 7)) == 7
    # constant-velocity paths
    assert set(trajectory_cells([0, 1, 2, 3, 4, 5, 6, 0]).steps) == {1}
    assert trajectory_cells([0, 2, 4, 6, 1, 3, 5, 0]).winding == 2
    # arcs A -> B -> C -> A is one positive turn; the traditional reading follows
    t = trajectory_cells([0, 2, 5, 0])
    assert t.winding == 1 and t.arcs == ["A", "B", "C", "A"] and t.roman == ["I", "IV", "V", "I"]
    assert trajectory(["I", "vi", "IV", "V", "I"]).winding == 1
    assert trajectory(["I", "V", "vi", "IV", "I"]).winding == 0
    assert trajectory(["I", "IV", "I", "V", "IV", "I"]).winding == -1
    assert set(trajectory(["vi", "V", "IV", "iii"]).steps) == {-3}
    # the continuous latent path projects onto the progression, cell by cell
    tr = trajectory_cells([0, 1, 2, 5, 7])
    seen = []
    for th in latent_path(tr, samples_per_chord=8):
        c = cell(th)
        if not seen or seen[-1] != c:
            seen.append(c)
    assert seen == [0, 1, 2, 3, 4, 5, 6, 0]


def test_billboard_degree_mapping():
    from latentgrid.billboard import diatonic_degree, parse
    assert diatonic_degree(0, "maj", "major") == 0      # I
    assert diatonic_degree(0, "min", "minor") == 5      # i = vi of the relative major
    assert diatonic_degree(7, "min", "minor") == 2      # v = iii of the relative major
    assert diatonic_degree(10, "maj", "minor") == 4     # bVII in minor = V of the relative major
    assert diatonic_degree(10, "maj", "major") is None  # bVII is not diatonic in major


def test_projectors_and_receivers():
    from latentgrid.projectors import (bank_receiver, centre, energy_split, fourier_basis,
                                       harmonic_receiver, projector, psk_decision, slice_topk)
    from latentgrid.spectral import sparse_code
    P = projector(fourier_basis(16, [2, 5]))
    assert np.allclose(P @ P, P) and np.allclose(P, P.T)          # orthogonal projector
    x = centre(as_pattern("x..x..x...x.x..."))
    e_in, e_out = energy_split(x, P)
    assert abs(e_in + e_out - x @ x) < 1e-9                         # Pythagoras
    # Euclidean = projection on one harmonic + decision; spectral code = projector + slicer
    for k, n in [(5, 16), (3, 8), (7, 12)]:
        p = maximally_even(k, n, 0.37)
        assert np.array_equal(harmonic_receiver(p, [min(k, n - k)]), p)
    son = as_pattern("x..x..x...x.x...")
    assert np.array_equal(harmonic_receiver(son, sparse_code(son).H), son)
    # the grid as an n-PSK constellation: rounding = hard decision, residual = phase error
    q, err = psk_decision([0.0, 3.2, 6.4, 9.6, 12.8], 16)
    assert q.tolist() == [0, 3, 6, 10, 13] and np.allclose(err, [0, 0.2, 0.4, -0.4, -0.2])
    # rock beat with a two-oscillator bank, orthogonal readout
    t = np.arange(16)
    U = np.array([np.cos(2 * np.pi * 2 * t / 16), np.cos(np.pi * t)]).T
    for s in ("x.......x.......", "....x.......x...", "x.x.x.x.x.x.x.x."):
        assert np.array_equal(bank_receiver(as_pattern(s), U), as_pattern(s))
    assert slice_topk([0.1, 0.9, 0.5, 0.2], 2).tolist() == [0, 1, 1, 0]


def test_line_staircase_is_the_euclidean_pattern():
    from latentgrid.grid import line_pattern, staircase
    for n in range(1, 25):
        for k in range(0, n + 1):
            for phi in (0.0, 0.13, 0.5, 0.77):
                p = line_pattern(k, n, phi)
                assert set(p.tolist()) <= {0, 1} and p.sum() == k
                assert is_rotation(p, bjorklund(k, n))
    c = staircase(5, 16)
    y = 5 * np.arange(17) / 16
    assert np.all(np.abs(c - y) <= 0.5)        # each sample projected onto Z


def test_projected_line_is_generated_by_inverse_of_k():
    # E(K, N) is a rotation of {0, g, 2g, ..., (K-1)g} mod N with g = K^{-1} mod N (gcd(K, N) = 1)
    from math import gcd
    for n in range(2, 40):
        for k in range(1, n):
            if gcd(k, n) != 1:
                continue
            g = pow(k, -1, n)
            gen = from_onsets([(i * g) % n for i in range(k)], n)
            assert is_rotation(gen, bjorklund(k, n)), (k, n)


def test_event_generators():
    from latentgrid.generators import generate, sinusoids
    rng = np.random.default_rng(1)
    for n in (8, 12, 16):
        for m in range(1, n // 2 + 1):
            for _ in range(20):
                phi = float(rng.uniform(0, 1))
                s = sinusoids(n, [(m, 1.0, phi)])
                peaks = generate(s, n, "peaks")
                top = generate(s, n, "top_k", k=m)
                cross = generate(s, n, "crossing")
                # one sinusoid: K largest samples = projected peaks = E(m, n) up to rotation
                assert peaks.count == m and cross.count == m
                assert np.array_equal(peaks.pattern, top.pattern)
                assert is_rotation(peaks.pattern, bjorklund(m, n))
                assert is_rotation(cross.pattern, bjorklund(m, n))
                assert np.all(np.abs(cross.projection.residual) <= 0.5)
    # maxima above a level: the level removes events but never moves them; K <= highest frequency
    s2 = sinusoids(16, [(5, 1.0, 0.1), (3, 0.6, 0.0)])
    allp = generate(s2, 16, "peaks", level=-np.inf)
    for lam in (0.0, 0.5, 1.0, 1.4):
        e = generate(s2, 16, "peaks", level=lam)
        assert e.count <= allp.count <= 5
        assert all(np.any(np.isclose(t, allp.times)) for t in e.times)
    # integrate and fire on a constant rate = evenly spaced times = E(K, N)
    for n in (8, 12, 16):
        for k in range(1, n + 1):
            e = generate(sinusoids(n, [(0, 1.0, 0.0)]), n, "fire", k=k)
            assert e.count == k and is_rotation(e.pattern, bjorklund(k, n))
    s = sinusoids(16, [(5, 1.0, 0.0), (8, 0.42, 0.0)])
    assert generate(s, 16, "threshold", level=2.0).count == 0
    assert generate(s, 16, "random", rng=0).pattern.shape == (16,)


# ----------------------------------------------------------------------- sound
def test_sound_cost_minima():
    from fractions import Fraction

    from latentgrid.sound import cost_minima, shared_fraction, sound_cost
    ratios = [r for r, _ in cost_minima()]
    for target in (5 / 4, 4 / 3, 3 / 2, 5 / 3):
        assert min(abs(r - target) for r in ratios) < 1e-3
    assert sound_cost(2.0) < sound_cost(1.5) < sound_cost(4 / 3) < sound_cost(1.08)
    assert shared_fraction(3, 2) == Fraction(2, 3)


def test_grid_error_records():
    from latentgrid.sound import grid_error, grid_errors, record_grids
    assert record_grids() == [1, 2, 3, 5, 7, 12, 19, 31, 34, 53]
    assert record_grids(ratios=(1.5,)) == [1, 2, 3, 5, 7, 12, 29, 41, 53]
    assert list(grid_errors(12)[0]) == [4, 5, 7, 9]
    assert abs(grid_error(12) - 13.03) < 0.01


def test_grid_cost_records():
    from latentgrid.sound import SIMPLE_RATIOS, grid_cost, grid_costs, holds_ratios, record_costs, sound_cost
    assert not holds_ratios(5) and holds_ratios(7)
    assert [N for N in range(1, 13) if holds_ratios(N)] == [7, 9, 10, 11, 12]
    for H in (6, 8, 12):
        assert record_costs(H=H) == [7, 9, 11, 12, 34, 41, 46, 53]
    assert list(grid_costs(12)[0]) == [4, 5, 7, 9]
    assert abs(grid_cost(12) - 0.357) < 1e-3
    assert abs(sum(sound_cost(r) for r in SIMPLE_RATIOS) - 0.347) < 1e-3



def test_three_sets_of_sounds():
    from latentgrid.sound import chain, JUST_RATIOS, ratio_errors
    th = lambda pts, r: 1000 * ratio_errors(pts, r)[1]
    e = th(chain(7), 1.5); assert (np.abs(e) < 0.05).sum() == 6 and np.isclose(np.abs(e).max(), 75.2, atol=0.05)
    e = th(chain(12), 1.5); assert (np.abs(e) < 0.05).sum() == 11 and np.isclose(np.abs(e).max(), 19.6, atol=0.05)
    assert np.isclose(np.abs(th(chain(12), 1.25)).max(), 17.9, atol=0.05)
    j = np.log2(JUST_RATIOS)
    assert (np.abs(th(j, 1.5)) < 0.05).sum() == 5 and (np.abs(th(j, 1.25)) < 0.05).sum() == 3
    assert np.allclose(np.abs(th(np.arange(12) / 12, 1.5)), 1.6, atol=0.05)
    assert np.allclose(np.abs(th(np.arange(12) / 12, 1.25)), 11.4, atol=0.05)
