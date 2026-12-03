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


def test_gate_on_one_sinusoid_gives_the_even_set():
    """Chapter 5: a sinusoid with K periods read at the N steps, behind a level, gives M_K."""
    from latentgrid.generators import sinusoids, threshold_pattern
    for n in (8, 12, 16):
        for k in range(1, n):
            for phi in (0.013, 0.21, 0.37, 0.62):
                s = sinusoids(n, [(k, 1.0, phi)])(np.arange(n))
                top = np.sort(s)[::-1]
                assert top[k - 1] - top[k] > 1e-9  # a level exists that lets exactly K samples pass
                x = threshold_pattern(s, 0.5 * (top[k - 1] + top[k]))
                assert x.sum() == k and is_rotation(x, maximally_even(k, n))
    s = sinusoids(16, [(5, 1.0, 0.0)])(np.arange(16))
    assert to_string(threshold_pattern(s, 0.5)) == "x..x..x...x..x.."
    assert [int(threshold_pattern(s, lam).sum()) for lam in (0.0, 0.2, 0.5, 0.95)] == [8, 7, 5, 1]


def test_top_detector():
    """Chapter 5: the two-state detector of tops gives M_K from one sinusoid, with no level, for K < N/2."""
    from latentgrid.generators import sinusoids, top_pattern
    for n in (8, 12, 16):
        for k in range(1, (n + 1) // 2):
            for phi in (0.0, 0.013, 0.21, 0.37, 0.5, 0.62):
                s = np.cos(2 * np.pi * k * (np.arange(n) - phi) / n)
                x = top_pattern(s)
                assert x.sum() == k and is_rotation(x, maximally_even(k, n)), (n, k, phi)
                assert not np.any(x & np.roll(x, 1))  # never two neighbours
    n = np.arange(16)
    assert to_string(top_pattern(np.cos(2 * np.pi * 5 * n / 16))) == "x..x..x...x..x.."
    s = np.cos(2 * np.pi * 5 * n / 16) + 0.6 * np.cos(2 * np.pi * 2 * (n - 0.8) / 16)
    got = [to_string(top_pattern(s, lam)) for lam in (-9, 0.6, 1.0, 1.4)]
    assert got == ["x..x...x..x..x..", "x..x......x.....", "x.........x.....", "x..............."]
    assert to_string(top_pattern([0, 1, 1, 0, 0, 2, 0, 0])) == "..x..x.."  # flat top: its last step


def test_top_detector_follows_its_equations():
    """Chapter 5, step 2: d[n] = +1 / -1 / d[n-1], and x[n-1] = 1 if d[n-1] = +1 and s[n] < s[n-1].

    Checked against the definition of a top written without a state: a step whose next sample
    is lower and whose nearest different sample before it is lower too.
    """
    from latentgrid.generators import top_pattern
    rng = np.random.default_rng(0)

    def by_equations(s, lam=-np.inf):
        n = len(s)
        d = -1
        for c in range(n):  # one turn to reach the periodic state
            d = 1 if s[c] > s[c - 1] else -1 if s[c] < s[c - 1] else d
        x = np.zeros(n, dtype=int)
        for c in range(n):
            if d == 1 and s[c] < s[c - 1] and s[c - 1] >= lam:
                x[(c - 1) % n] = 1
            d = 1 if s[c] > s[c - 1] else -1 if s[c] < s[c - 1] else d
        return x

    def by_definition(s, lam=-np.inf):
        n = len(s)
        x = np.zeros(n, dtype=int)
        for m in range(n):
            before = next((s[(m - q) % n] for q in range(1, n) if s[(m - q) % n] != s[m]), None)
            if before is not None and before < s[m] and s[(m + 1) % n] < s[m] and s[m] >= lam:
                x[m] = 1
        return x

    for trial in range(2000):
        n = int(rng.integers(3, 25))
        s = rng.integers(0, 4, n).astype(float) if trial % 2 else rng.standard_normal(n)  # with and without ties
        lam = -np.inf if trial % 3 else float(rng.uniform(-1, 2))
        x = top_pattern(s, lam)
        assert np.array_equal(x, by_equations(s, lam)), (s, lam)
        assert np.array_equal(x, by_definition(s, lam)), (s, lam)
        assert not np.any(x & np.roll(x, 1))
    assert top_pattern(np.ones(8)).sum() == 0  # a constant has no top
    # one sinusoid, fine sweep of the phase: always the projection of the K crests
    for n in (8, 12, 16):
        for k in range(1, (n + 1) // 2):
            for phi in np.linspace(0, n / k, 201)[:-1] + 1e-4:
                s = np.cos(2 * np.pi * k * (np.arange(n) - phi) / n)
                want = np.zeros(n, dtype=int)
                want[np.floor(phi + np.arange(k) * n / k + 0.5).astype(int) % n] = 1
                assert np.array_equal(top_pattern(s), want), (n, k, phi)


def test_state_space_form_of_the_chain():
    """Chapter 5, step 1: s[n] = A s[n-1] gives the samples of the sinusoid; the decisions read its first entry."""
    from latentgrid.generators import sinusoid_state, top_pattern, threshold_pattern
    for n, k, phi in [(16, 5, 0.0), (16, 5, 0.37), (12, 5, 0.2), (16, 3, 1.1), (12, 7, 0.0)]:
        a, state = sinusoid_state(k, n, phi)
        s = []
        for _ in range(n):
            s.append(state[0])
            state = a @ state
        want = np.cos(2 * np.pi * k * (np.arange(n) - phi) / n)
        assert np.allclose(s, want)
        assert np.allclose(state, sinusoid_state(k, n, phi)[1])  # after N steps the state is back
        if k < n / 2:
            assert np.array_equal(top_pattern(np.array(s)), top_pattern(want))
    a, state = sinusoid_state(5, 16)
    s = np.array([(np.linalg.matrix_power(a, m) @ state)[0] for m in range(16)])
    assert to_string(top_pattern(s)) == "x..x..x...x..x.."
    assert to_string(threshold_pattern(s, 0.5)) == "x..x..x...x..x.."
    # the clock as a sinusoid: the crests of cos(2 pi t) are the integers, so the nearest crest is P(u)
    t = np.linspace(0, 16, 16 * 200, endpoint=False)
    c = np.cos(2 * np.pi * t)
    crests = t[(c > np.roll(c, 1)) & (c >= np.roll(c, -1))]
    assert np.allclose(crests, np.arange(16))


def test_weights_are_counts_of_clocks():
    """Chapter 16, step 5: weight of a step = number of clocks with a crest on it (the count, not the sum)."""
    from latentgrid.pattern import metric_weights
    for n, div in [(16, [2, 2, 2, 2]), (12, [2, 2, 3]), (12, [3, 2, 2]), (12, [2, 3, 2]), (8, [2, 2, 2]), (9, [3, 3])]:
        clocks = list(np.cumprod([1] + div))  # periods per cycle, slow to fast
        r = np.arange(n)
        count = sum(((r * m) % n == 0).astype(int) for m in clocks)
        assert np.array_equal(count - count.max(), metric_weights(n, div)), (n, div)
    count16 = sum(((np.arange(16) * m) % 16 == 0).astype(int) for m in (1, 2, 4, 8, 16))
    assert list(count16[[0, 8, 4, 2, 1]] - 1) == [4, 3, 2, 1, 0]
    assert sorted(np.cumprod([1, 2, 2, 3])) == [1, 2, 4, 12] and sorted(np.cumprod([1, 3, 2, 2])) == [1, 3, 6, 12]
    total = sum(np.cos(2 * np.pi * m * np.arange(16) / 16) for m in (1, 2, 4, 8, 16))
    assert total[1] > total[6]  # the sum ranks odd step 1 above even step 6: it is not the weight


def test_window_top_detector():
    """Chapter 5, step 2: three samples in a row, s[n-2] <= s[n-1] > s[n]; the product of differences says the same."""
    from latentgrid.generators import top_pattern, window_top_pattern
    for n in (8, 12, 16):
        for k in range(1, (n + 1) // 2):
            for phi in list(np.linspace(0, n / k, 400, endpoint=False)) + [0.5, 1.5]:
                s = np.round(np.cos(2 * np.pi * k * (np.arange(n) - phi) / n), 12)
                x = window_top_pattern(s)
                assert np.array_equal(x, top_pattern(s)), (n, k, phi)
                assert x.sum() == k and is_rotation(x, maximally_even(k, n))
    rng = np.random.default_rng(1)
    for _ in range(2000):
        s = rng.standard_normal(int(rng.integers(3, 25)))
        lam = float(rng.uniform(-1, 2))
        x = window_top_pattern(s, lam)
        assert np.array_equal(x, top_pattern(s, lam))
        before, after = s - np.roll(s, 1), np.roll(s, -1) - s
        assert np.array_equal(window_top_pattern(s), ((before * after <= 0) & (after < 0)).astype(int))
        assert np.array_equal(window_top_pattern(-s), ((before * after <= 0) & (after > 0)).astype(int))  # bottoms
    n = np.arange(16)
    assert to_string(window_top_pattern(np.cos(2 * np.pi * 5 * n / 16))) == "x..x..x...x..x.."
    s = np.cos(2 * np.pi * 5 * n / 16) + 0.6 * np.cos(2 * np.pi * 2 * (n - 0.8) / 16)
    got = [to_string(window_top_pattern(s, lam)) for lam in (-9, 0.6, 1.0, 1.4)]
    assert got == ["x..x...x..x..x..", "x..x......x.....", "x.........x.....", "x..............."]
    assert to_string(window_top_pattern(np.cos(2 * np.pi * 5 * np.arange(12) / 12))) == "x.x..x.x..x."
    assert to_string(window_top_pattern([3, 2, 2, 1, 0, 1])) == "x.x..." and to_string(top_pattern([3, 2, 2, 1, 0, 1])) == "x....."


def test_oscillator_bank_is_a_comb():
    """All the frequencies with equal gains: the bank says 'the same step, one cycle before, two cycles before...'."""
    from latentgrid.oscillators import forecasts
    rng = np.random.default_rng(0)
    n, rho = 16, 0.97
    x = (rng.random(5 * n) < 0.3).astype(float)
    f = forecasts(x, n, rho)  # k = 0..8; k and n - k give the same real part
    total = f[:, 0] + 2 * f[:, 1:8].sum(1) + f[:, 8]
    want = np.array([n * sum(rho ** (n * c - 1) * x[t - n * c] for c in range(1, 6) if t - n * c >= 0) for t in range(len(x))])
    assert np.allclose(total, want)


def test_one_oscillator_remembers_the_even_set():
    """Chapter 5 as a special case: one oscillator, no damping, charged by M_K, forecasts its K events."""
    from latentgrid.oscillators import forecasts
    for n, k in [(16, 5), (16, 3), (12, 5), (16, 7)]:
        e = maximally_even(k, n)
        f = forecasts(np.tile(e, 4), n, 1.0, ks=[k])[-n:, 0]
        assert set(np.argsort(-f)[:k]) == set(np.flatnonzero(e)), (n, k)


def test_oscillator_model_learns_and_holds_a_rhythm():
    from latentgrid.oscillators import OscillatorModel
    rng = np.random.default_rng(1)
    bars = [np.array([[c == "x" for c in p] for p in pats], float).T for pats in (
        ("x.......x.x.....", "....x.......x...", "x.x.x.x.x.x.x.x."),
        ("x..x..x...x..x..", "....x.......x...", "x...x...x...x..."),
        ("x...x...x...x...", "....x..x....x...", "..x...x...x...x."))]
    def piece(bar):
        X = np.tile(bar, (24, 1))
        flip = rng.random(X.shape) < 0.03
        return np.abs(X - flip)
    train = [piece(b) for b in bars for _ in range(3)]
    model = OscillatorModel().fit(train)
    bits = model.code_length([piece(b) for b in bars])
    assert bits.shape == (3,) and (bits < 8).all()  # 16 bits per part without a model
    for b in bars:
        assert model.holds(b).all()
    out = model.run(np.tile(bars[0], (4, 1)), 2, hard=False, temperature=0.5, rng=np.random.default_rng(2))
    assert out.shape == (32, 3) and set(np.unique(out)) <= {0.0, 1.0}


def test_oscillator_machine_of_chapter_6():
    """Every number of chapter 6 that does not need recordings."""
    from latentgrid.oscillators import drive, fewest_oscillators, half_life, holds_pattern, play
    P = lambda s: np.array([c == "x" for c in s], int)
    bossa = P("x..x..x...x..x..")
    rho = half_life(16)
    assert round(rho, 3) == 0.979 and abs(rho ** 32 - 0.5) < 1e-12

    def distance(pattern, k, cycles=3):
        z = 0j
        for t in range(cycles * 16):
            z = rho * np.exp(2j * np.pi * k / 16) * z + pattern[t % 16]
        return abs(z)

    assert round(distance(bossa, 5), 2) == 7.81 and round(distance(bossa, 1), 2) == 0.62
    # the excitation settles: one cycle keeps rho^16 of the distance and the five pushes add 3.54
    assert [round(distance(bossa, 5, c), 2) for c in (1, 2, 3, 4, 8, 60)] == [3.54, 6.04, 7.81, 9.06, 11.33, 12.08]
    assert round(rho ** 16, 3) == 0.707 and round(distance(bossa, 5, 1) / (1 - rho ** 16), 2) == 12.08
    assert [round(distance(bossa, 5, c) - distance(bossa, 5, c - 1), 2) for c in (2, 3, 4)] == [2.50, 1.77, 1.25]
    z, late = 0j, []
    for step in range(60 * 16):
        z = rho * np.exp(2j * np.pi * 5 / 16) * z + bossa[step % 16]
        late.append(abs(z))
    assert round(min(late[-16:]), 2) == 11.94 and round(max(late[-16:]), 2) == 12.93 and round(late[-1], 2) == 12.08
    # all the oscillators: the same step in the cycles before
    x = np.tile(bossa, 6).astype(float)
    want = np.array([(1 - rho ** 16) * sum(rho ** (16 * (c - 1)) * x[t - 16 * c] for c in range(1, 7) if t >= 16 * c) for t in range(len(x))])
    assert np.allclose(drive(x), want)
    # a few oscillators
    y = drive(np.tile(bossa, 12), ks=[0, 5])[-16:]
    assert [round(v, 2) for v in y[bossa == 1]] == [0.95, 0.91, 0.79, 0.75, 0.90] and round(y[7], 2) == 0.59 and round(y[9], 2) == 0.62
    assert not holds_pattern(bossa, [0, 5]) and holds_pattern(bossa, [0, 5, 6])
    # one cycle of the decision, after four cycles heard
    y = drive(np.tile(bossa, 5), ks=[0, 5, 6])[-16:]
    assert [round(float(v), 2) + 0.0 for v in y] == [0.98, -0.12, -0.05, 0.90, -0.02, 0.04, 0.65, 0.21, 0.08, 0.36, 0.54, 0.03, 0.03, 0.92, -0.08, -0.09]
    assert np.array_equal(play(bossa, [0, 5, 6], 4, 1), bossa)
    assert round(float(drive(np.tile(bossa, 5), ks=[0, 5])[-16:][9]), 2) == 0.52
    assert np.array_equal(play(bossa, [0, 5], 4, 1), P("x..x..x..xx..x.."))
    # listening time
    for heard, value, joins in ((1, 0.29, False), (2, 0.50, True), (3, 0.65, True)):
        assert round(drive(np.tile(bossa, heard + 1))[-16:][0], 2) == value
        assert np.array_equal(play(bossa, None, heard, 1), bossa) == joins
    table = {"x...x...x...x...": (0, 4), "x.x.x.x.x.x.x.x.": (0, 8), "....x.......x...": (0, 2, 4), "x..x..x...x..x..": (0, 5, 6),
             "x..x...x..x.x...": (0, 5, 7), "x..x..x...x.x...": (0, 3, 5, 7), "x..x..x...xx....": (0, 2, 3, 5, 6)}
    for s, ks in table.items():
        assert fewest_oscillators(P(s)) == ks, s
    rng = np.random.default_rng(0)
    sizes = [len(fewest_oscillators(np.isin(np.arange(16), rng.choice(16, 5, replace=False)).astype(int))) for _ in range(200)]
    assert (sizes.count(3), sizes.count(4), sum(v >= 5 for v in sizes)) == (16, 61, 123)


def test_projection_is_a_gate_on_one_sinusoid():
    """Chapter 5, step 4: M_K = {n : cos(2 pi K (n - phi) / N) >= cos(pi K / N)}."""
    from latentgrid.generators import projection_level, threshold_pattern
    from latentgrid.grid import maximally_even
    assert round(projection_level(5, 16), 3) == 0.556 and round(projection_level(7, 12), 3) == -0.259
    rng = np.random.default_rng(0)
    for n in (12, 16):
        steps = np.arange(n)
        for k in range(1, n + 1):
            for phi in rng.uniform(0, n, 200):
                gate = threshold_pattern(np.cos(2 * np.pi * k * (steps - phi) / n), projection_level(k, n))
                assert np.array_equal(gate, maximally_even(k, n, phi)), (n, k, phi)
    s = np.cos(2 * np.pi * 5 * np.arange(16) / 16)
    assert "".join("x" if v else "." for v in threshold_pattern(s, projection_level(5, 16))) == "x..x..x...x..x.."
