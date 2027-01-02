"""
Fast checks of the pure functions: no audio, no dataset, no models.  Run: python -m unittest discover -s tests
Expected values are worked out by hand from the definitions in ADR-023 and DRONE_METHOD.md, not copied from output.
"""
import ast
import csv
import glob
import json
import os
import subprocess
import sys
import unittest

import numpy as np

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
sys.path.insert(0, SCRIPTS)
import beta_recognize as B                                                                          # noqa: E402
import beta_server as S                                                                             # noqa: E402
import fast_pyin                                                                                    # noqa: E402
import outside_split                                                                                # noqa: E402
import s72_features as S72                                                                          # noqa: E402
import sandbox_better_scores as X                                                                   # noqa: E402
import sandbox_outside_ragas as O                                                                   # noqa: E402
import sealed_set_2 as Z                                                                             # noqa: E402
import sandbox_tonic_common as T                                                                    # noqa: E402
import v150_models as V                                                                             # noqa: E402


class SecondSealedSet(unittest.TestCase):
    """SEALED_SET_2.md: no raga of ours, none of the 34 opened ones, and nothing of it in a library."""
    BENCH = os.path.join(os.path.dirname(SCRIPTS), "docs", "benchmark")

    def rows(self, name):
        with open(os.path.join(self.BENCH, name), encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))

    def test_only_new_ragas(self):
        for r in self.rows("sealed_set_2.csv"):
            self.assertIsNone(Z.verdict([r["raga_as_labelled"]]), r["title"])
        opened = {Z.raga_of(r["raga"]) for r in self.rows("outside_ragas_split.csv")}
        self.assertFalse(opened & Z.sealed_ragas())
        self.assertFalse(Z.OURS & Z.sealed_ragas())

    def test_nothing_sealed_in_a_library_or_plan(self):
        held = {r["entry"] for r in self.rows("sealed_set_2.csv")}
        for path in glob.glob(os.path.join(self.BENCH, "*.csv")):
            for r in self.rows(os.path.basename(path)):
                if os.path.basename(path) != "sealed_set_2.csv" and "source_entry" in r and not r.get("status", "").startswith("held back"):
                    self.assertNotIn(r["source_entry"], held, path)
                    self.assertNotIn(Z.raga_of(r.get("raga_label") or r.get("raga") or ""), Z.sealed_ragas(), path)


class MelodySurface(unittest.TestCase):
    """TDMS: pitch now against pitch 13 frames earlier, 120 bins of 10 cents, smoothed (BETTER_SCORES.md)."""
    def test_held_note_peaks_on_its_own_bin(self):
        f = np.full(40, 200 * 2 ** (305 / 1200))                 # 305 cents above Sa: bin 30
        s = X.surface(f, np.ones(40, bool), 200.0)
        self.assertEqual(np.unravel_index(s.argmax(), s.shape), (30, 30))
        self.assertAlmostEqual(s.sum(), 1, 9)

    def test_direction_is_kept(self):
        f = np.r_[np.full(13, 200 * 2 ** (105 / 1200)), np.full(13, 200 * 2 ** (505 / 1200))]           # bin 10, then bin 50
        s = X.surface(f, np.ones(26, bool), 200.0)
        self.assertEqual(np.unravel_index(s.argmax(), s.shape), (50, 10))                              # now, earlier

    def test_unpitched_frames_do_not_count(self):
        f = np.r_[np.full(40, 205.0), np.full(40, 300.0)]
        v = np.r_[np.ones(40, bool), np.zeros(40, bool)]
        np.testing.assert_allclose(X.surface(f, v, 200.0), X.surface(f[:40], v[:40], 200.0))

    def test_distance_to_itself_is_zero(self):
        s = X.surface(np.full(40, 205.0), np.ones(40, bool), 200.0)
        self.assertAlmostEqual(X.distances(s, np.sqrt(s).ravel()[None])[0], 0, 9)

    def test_ratio_uses_the_second_raga_not_the_second_clip(self):
        from sandbox_better_scores import ratio
        roots = np.sqrt(np.array([[.7, .3], [.69, .31], [.2, .8]]))
        raga = np.array(["a", "a", "b", "c"])
        here, gone = ratio(np.array([.7, .3]), "b", raga, np.vstack([roots, np.sqrt([[.1, .9]])]), skip=0)
        d = [-np.log(np.sqrt(np.array([.7, .3]) * np.array(q)).sum()) for q in ([.69, .31], [.2, .8])]
        self.assertEqual(here[0], "a")
        self.assertAlmostEqual(here[1], d[0] / d[1], 9)
        self.assertEqual(gone[0], "a")                           # with b removed, c is the second raga
        self.assertGreater(here[1], gone[1])


class SpreadHistogram(unittest.TestCase):
    def test_frame_on_a_bin_edge_is_halved(self):
        pcd = S72.features(np.zeros(4))[0]                       # Sa itself: 5 cents either side of the edge between bins 71 and 0
        self.assertAlmostEqual(pcd[71], .5, 6)
        self.assertAlmostEqual(pcd[0], .5, 6)

    def test_frame_inside_a_bin_stays_there(self):
        self.assertAlmostEqual(S72.features(np.full(4, 10.0))[0][0], 1, 6)          # 5 to 15 cents, bin 0 is 0 to 16.67

    def test_octaves_fold(self):
        a, b = S72.features(np.full(4, 110.0)), S72.features(np.full(4, 1310.0))
        for x, y in zip(a, b):
            np.testing.assert_allclose(x, y)

    def test_one_step_up(self):
        _, up, down = S72.features(np.repeat([10.0, 210.0], 5))  # two steady notes, each inside one bin
        total = 1 + 72 * 72 * .01
        self.assertAlmostEqual(up[0, 12], 1.01 / total, 6)
        self.assertAlmostEqual(down[0, 12], .01 / (total - 1), 6)

    def test_short_notes_are_not_steady(self):
        self.assertEqual(len(S72._steady_notes(np.repeat([10.0, 210.0], 4))), 0)

    def test_refuses_off_grid_empty_and_nan(self):
        for bad in ([0, 5.0], [], [0, np.nan], [0, 10.0004]):
            with self.assertRaises(ValueError):
                S72.features(bad)


class Scoring(unittest.TestCase):
    def setUp(self):
        self.cents = np.tile(np.repeat([10.0, 210.0, 410.0, 710.0], 10), 6)

    def test_identical_models_cannot_be_told_apart(self):
        m = V.average([V.features(self.cents)])
        r = V.score(self.cents, {"a": m, "b": m})
        self.assertEqual((r["tier"], r["margin"]), ("UNKNOWN", 0))

    def test_own_model_beats_a_shifted_one(self):
        m = {k: V.average([V.features(self.cents + d)]) for k, d in (("own", 0), ("other", 100))}
        self.assertEqual(V.score(self.cents, m)["ranking"][0][0], "own")

    def test_too_short(self):
        with self.assertRaises(ValueError):
            V.score(self.cents[:199], {})


class Pitch(unittest.TestCase):
    def test_fold(self):
        np.testing.assert_allclose(T.fold(np.array([600.0, 700.0, -700.0])), [-600, -500, 500])

    def test_sa_to_hz(self):
        self.assertAlmostEqual(B.sa_to_hz("A"), 220)
        self.assertAlmostEqual(B.sa_to_hz("D#"), 155.563, 3)
        for bad in ("H", "49", ""):
            with self.assertRaises(ValueError):
                B.sa_to_hz(bad)

    def test_gate_keeps_steady_drops_silence(self):
        f0 = np.r_[np.full(40, 220.0), np.full(40, np.nan)]
        keep, cents = T.gate_repaired(f0, 220.0, ~np.isnan(f0))
        self.assertTrue(keep[:30].all())
        self.assertFalse(keep[40:].any())
        np.testing.assert_allclose(cents[keep], 0, atol=1e-9)

    def test_distinct_notes(self):
        self.assertEqual(B.distinct_notes(np.full(50, 700.0)), 1)
        self.assertEqual(B.distinct_notes(np.repeat([0.0, 1200.0, 300.0, 700.0], 50)), 3)     # the octave is the same note
        self.assertEqual(B.distinct_notes(np.repeat([740.0, 760.0, 1190.0, 10.0], 50)), 2)    # wavering across a semitone border, and across Sa, adds none
        self.assertEqual(B.distinct_notes(np.repeat([500.0, 590.0, 700.0], [6, 6, 400])), 1)  # a slide into a note adds none
        self.assertEqual(B.distinct_notes(np.repeat([0.0, 200.0, 400.0], 50)), 2)             # a known limit: neighbouring notes share a region (BETA.md)
        self.assertEqual(B.distinct_notes(np.zeros(0)), 0)

    def test_held_note_is_refused_before_scoring(self):
        f0 = np.full(400, 330.0)
        r = B.recognise_pitch(f0, np.ones(400, bool), 220.0, {})
        self.assertEqual((r["status"], r["distinct_notes"]), ("couldnt_process", 1))
        json.dumps(r)                                                                         # the server sends it as JSON

    def test_fast_pyin_equals_librosa(self):
        import librosa
        t = np.arange(22050) / 22050
        y = np.sin(2 * np.pi * (200 * t + 30 * t * t)) * (t < .7)
        for a, b in zip(fast_pyin.pyin(y, fmin=65, fmax=800, sr=22050), librosa.pyin(y, fmin=65, fmax=800, sr=22050)):
            np.testing.assert_array_equal(a, b)


class Server(unittest.TestCase):
    def test_only_this_computer_or_its_own_page(self):
        self.assertTrue(S.local_request("127.0.0.1:8770", None))
        self.assertTrue(S.local_request("192.168.1.5:8770", "http://192.168.1.5:8770"))
        self.assertFalse(S.local_request("evil.example:8770", None))
        self.assertFalse(S.local_request("127.0.0.1:8770", "http://evil.example"))


class OutsideRagas(unittest.TestCase):
    def test_cutoff_names_at_most_five_percent(self):
        v = np.arange(1, 101) / 100                                                 # 100 takes: the 5 smallest may be named
        self.assertAlmostEqual(O.cutoff(v), .055)
        self.assertEqual(int((np.arange(1, 20) / 20 <= O.cutoff(np.arange(1, 20) / 20)).sum()), 0)     # 5% of 19 takes is less than one
        self.assertLess(O.cutoff(np.full(40, 1.5)), 1)                             # an outside clip nearest of all is never named

    def test_outside_clips_compete_only_for_second_place(self):
        raga, d = np.array(["A", "A", "B"]), np.array([.2, .1, .4])
        self.assertEqual(O.value(d, raga), ("A", .25))
        self.assertEqual(O.value(d, raga, np.array([.2, .9])), ("A", .5))
        self.assertEqual(O.value(d, raga, np.array([.05])), ("A", 2.))

    def test_the_committed_split_is_the_seeded_one(self):
        with open(outside_split.OUT, encoding="utf-8", newline="") as fh:
            got = list(csv.DictReader(fh))
        self.assertEqual(got, [{k: str(v) for k, v in r.items()} for r in outside_split.split()])
        self.assertEqual(sum(r["half"] == "sealed" for r in got), 17)


class Repository(unittest.TestCase):
    def test_importing_production_scripts_makes_no_folder(self):
        code = ("import os, sys; sys.path.insert(0, sys.argv[1]); made = []; real = os.makedirs; "
                "os.makedirs = lambda p, *a, **k: made.append(str(p)) if 'pcd_results' in str(p) else real(p, *a, **k); "
                "import aggregate_all_v12, batch_evaluate, batch_evaluate_random, extract_pitch_batch_v12 as E; "
                "assert not made, made; assert os.path.samefile(E.BASE_DIR, os.path.dirname(sys.argv[1]))")
        r = subprocess.run([sys.executable, "-c", code, SCRIPTS], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_one_time_edits_stop_first(self):
        old = glob.glob(os.path.join(SCRIPTS, "archive", "one_time_edits", "*.py")) + [os.path.join(SCRIPTS, "_cleanup_duplicates.py")]
        self.assertEqual(len(old), 17)
        for p in old:
            with open(p, encoding="utf-8-sig") as fh:
                first = ast.parse(fh.read()).body[:2]
            self.assertIsInstance(first[0], ast.Import, p)
            self.assertIn("SWARAGAM_RUN_ONE_TIME_EDIT", ast.dump(first[1]), p)
            self.assertIn("exit", ast.dump(first[1].body[0]), p)


if __name__ == "__main__":
    unittest.main()
