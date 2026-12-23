import unittest
import math
import tempfile
from pathlib import Path
import numpy as np
from quanterpoint.controller import density, probabilities, PARITY, draw, qasm
from quanterpoint.score import compose, pair, note, ARCHIVE, MAPS
from quanterpoint.sound import hz, pcm, perform, dry, write_wav, read_mono, SR
from quanterpoint.midi import midi_bytes, vlq
from quanterpoint.probe import bank, SPLITS, fit, features, response, moments, readout


class PhysicalModel(unittest.TestCase):
    def test_density(self):
        for v in (0, .13, 1):
            for phi in np.linspace(-np.pi, np.pi, 17):
                r = density(phi, v)
                np.testing.assert_allclose(r, r.conj().T, atol=1e-14)
                self.assertAlmostEqual(r.trace(), 1)
                self.assertGreaterEqual(np.linalg.eigvalsh(r).min(), -1e-14)
                self.assertAlmostEqual((r @ r).trace().real, (1+v**2)/2)

    def test_probability_grid(self):
        for v in np.linspace(0, 1, 11):
            for phi in np.linspace(0, 2*np.pi, 361):
                p = probabilities(phi, v)
                self.assertLess(np.max(abs(p-(1+PARITY*v*np.cos(phi))/4)), 1e-12)
                self.assertAlmostEqual(p[0]+p[1], .5)
                self.assertAlmostEqual(p[0]+p[2], .5)

    def test_dephasing_and_nonidentification(self):
        np.testing.assert_allclose(probabilities(0, 0), probabilities(np.pi / 2))
        np.testing.assert_allclose(probabilities(0, .5), probabilities(np.pi / 3))

    def test_classical(self):
        for method in ('matched', 'matrix'):
            for phi in (0, .9, math.pi):
                k = draw(np.random.default_rng(42), phi, .8, 60000, method)
                p = np.bincount(k, minlength=4)/len(k)
                self.assertLess(np.max(abs(p-probabilities(phi,.8))), .012)

    def test_inputs(self):
        for phi, v in [(np.nan,1),(1,-.01),(2,1.3)]:
            with self.assertRaises(ValueError):
                density(phi,v)
        with self.assertRaises(ValueError):
            pair(55, 3, 5)
        with self.assertRaises(ValueError):
            compose(0)

    def test_qasm_order(self):
        self.assertIn('cx q[1],q[0]', qasm(.9))
        self.assertIn('measure q[1] -> c[1]', qasm(.9))


class Instrument(unittest.TestCase):
    def test_octaves(self):
        for k in range(4):
            a, b = pair(50, 5, k)
            self.assertEqual(b.midi-a.midi == 12, PARITY[k] == 1)
            self.assertEqual(a.start == b.start, PARITY[k] == 1)
            self.assertEqual(a, note(50, 5, 0, k//2))
            self.assertEqual(b, note(50, 5, 1, k%2))

    def test_mappings(self):
        for mode, changes in zip(MAPS, (1, 2, 1, 1, 5)):
            a, b = [vars(note(50, 5, 0, k, mode)) for k in (0,1)]
            self.assertEqual(sum(a[i] != b[i] for i in a), changes)

    def test_provenance(self):
        self.assertEqual(len(ARCHIVE), 12)
        for row, count in zip(compose(12, form='archive'), ARCHIVE):
            self.assertAlmostEqual((1+math.cos(row['phi']))/2, count/1024)

    def test_pitch_and_audio(self):
        self.assertEqual(hz(69), 440)
        x = dry(57, 3, 0, solo=True)
        peak = np.argmax(abs(np.fft.rfft(x, SR)))
        self.assertLessEqual(abs(peak - 220), 1)
        self.assertEqual(x[0], 0)
        self.assertEqual(x[-1], 0)

    def test_replay(self):
        for form in ('fixed', 'arc', 'archive'):
            rows = compose(8, form=form)
            self.assertEqual(rows, compose(8, form=form))
            x = perform(rows, 120)
            y = perform(rows, 120, concert=True)
            self.assertEqual(x.shape, (4*SR,))
            self.assertEqual(y.shape, (7*SR, 2))
            self.assertTrue(np.all(np.isfinite(y)))
            self.assertLess(abs(pcm(y)).max(), 32767)
            with tempfile.TemporaryDirectory() as d:
                p = Path(d)/'song.wav'
                write_wav(p,x)
                np.testing.assert_array_equal(pcm(x),pcm(read_mono(p)))

    def test_midi(self):
        self.assertEqual(vlq(128), b'\x81\x00')
        self.assertEqual(vlq(16383), b'\xff\x7f')
        m = midi_bytes(compose(8),120,'full')
        self.assertEqual(m[:4], b'MThd')
        self.assertEqual(m.count(b'MTrk'), 3)
        self.assertEqual(m.count(b'\xff\x2f\x00'), 3)


class Inference(unittest.TestCase):
    def test_separation(self):
        for split in ('test','transfer','range'):
            self.assertFalse(set(SPLITS['fit']) & set(SPLITS[split]))
            self.assertEqual(len(set(SPLITS[split])), 48)

    def test_affine_law(self):
        scores = np.random.default_rng(8).normal(size=(3,4))
        a, b = response(scores)
        for c in (-1, -.37, 0, .12, 1):
            mu,var = moments(scores,c)
            self.assertAlmostEqual(mu,a+b*c)
            p = (1+c*PARITY)/4
            vals, probs = [], []
            for k in np.ndindex(4,4,4):
                vals.append(np.mean(scores[np.arange(3),k]))
                probs.append(np.prod(p[list(k)]))
            self.assertAlmostEqual(var, np.average((np.array(vals)-mu)**2,weights=probs))

    def test_lag_and_solo(self):
        for k in range(4):
            x = dry(55,7,k)
            delayed = np.pad(x[:-960],(960,0))
            np.testing.assert_allclose(features(x)[46:],features(delayed)[46:],atol=1e-12)
            np.testing.assert_array_equal(dry(55,7,k,solo=True),dry(55,7,k^1,solo=True))

    def test_training_calibration(self):
        for probe in ('mixed','env','lag'):
            w,b = fit('full',probe)
            a,s = response(bank('fit','full')@w+b)
            self.assertAlmostEqual(a,0)
            self.assertAlmostEqual(s,1)
            with self.assertRaises(ValueError):
                readout(np.zeros(444), (w,b))


if __name__ == '__main__':
    unittest.main()
