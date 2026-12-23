"""Audio-only readout under a known half-second segmentation."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
from .sound import dry, pcm, SR
from .controller import PARITY

FRAMES = SR // 2
RIDGE = 0.1
SPLITS = {
    'fit': [(r, s) for r in range(40, 64, 2) for s in (3, 5, 7, 10)],
    'test': [(r, s) for r in range(41, 65, 2) for s in (3, 5, 7, 10)],
    'range': [(r, s) for r in (36, 37, 38, 39, 64, 65, 66, 67, 68, 69, 70, 71) for s in (1, 8, 11, 12)],
    'transfer': [(r, s) for r in range(41, 65, 2) for s in (2, 4, 6, 9)]
}
FREQ = np.fft.rfftfreq(FRAMES, 1 / SR)
BINS = np.rint(12 * np.log2(np.maximum(1, FREQ) / 55)).astype(int)
KEEP = (BINS >= 0) & (BINS < 90)


def features(x: np.ndarray) -> np.ndarray:
    """Summaries of the mix only. No root, bit, condition or channel labels."""
    if x.shape != (FRAMES,):
        raise ValueError(f"Expected {FRAMES} samples per slot")
    energy = x.reshape(20, -1)
    power = np.mean(energy**2, axis=1)
    spec = np.abs(np.fft.rfft(x))**2
    bands = np.bincount(BINS[KEEP], weights=spec[KEEP], minlength=90)
    b = np.sqrt(bands / max(1e-18, bands.sum()))
    ac = np.correlate(b, b, mode='full')[90:114]
    t = np.sqrt(power / max(1e-18, power.sum()))
    # 20 normalised time energies, 24 spectral lags, and 2 absolute/shape cues.
    # Secondary readout: autocorrelation of a 5 ms RMS envelope.
    u = np.sqrt(np.mean(x.reshape(100, -1)**2, axis=1))
    u /= max(1e-12, np.linalg.norm(u))
    lag = np.correlate(u, u, mode='full')[100:150]
    return np.r_[t, ac, np.sqrt(np.mean(power)), np.max(np.abs(x)), lag]


@lru_cache(maxsize=32)
def bank(split: str, mode: str, channel: str = 'clean') -> np.ndarray:
    """Exhaustively render the four conditional waveforms in each context."""
    if channel not in ('clean', 'solo', 'echo', 'quiet', 'late'):
        raise ValueError("Invalid channel")
    table = []
    for root, step in SPLITS[split]:
        cells = []
        for k in range(4):
            x = dry(root, step, k, mode, FRAMES, solo=(channel == 'solo'))
            if channel == 'echo':
                delay = int(0.09 * SR)
                x = (x + .45 * np.pad(x[:-delay], (delay, 0))) / 1.45
            elif channel == 'late':
                shift = int(.04 * SR)
                x = np.pad(x[:-shift], (shift, 0))
            elif channel == 'quiet':
                x = x * 0.5
            cells.append(features(pcm(x) / 32767.))
        table.append(cells)
    return np.array(table)


def fit(mode: str, probe: str = "mixed") -> tuple[np.ndarray, float]:
    """Fixed ridge, then calibrate training conditional means to +1 and -1."""
    table = bank('fit', mode)
    X = table.reshape(-1, table.shape[-1])
    lo, hi = {'mixed': (0, 46), 'env': (0, 20), 'lag': (46, 96)}[probe]
    X = X[:, lo:hi]
    y = np.tile(PARITY, len(table))
    center = X.mean(axis=0)
    z = X - center
    w = np.linalg.solve(z.T @ z + RIDGE * np.eye(z.shape[1]), z.T @ y)
    slope = np.mean((z @ w) * y)
    if abs(slope) < 1e-10:
        raise ValueError("Degenerate calibration")
    w = w / slope
    intercept = -float(center @ w)
    w = np.pad(w, (lo, table.shape[-1] - hi))
    return w, intercept


def readout(x: np.ndarray, model: tuple[np.ndarray, float]) -> float:
    """Unclipped estimate of signed coupling, mono PCM at 120 beats/min."""
    w, intercept = model
    if x.ndim != 1 or len(x) == 0 or len(x) % FRAMES:
        raise ValueError("Expected complete half-second slots")
    return float(np.mean([features(v) @ w + intercept for v in x.reshape(-1, FRAMES)]))


def response(scores: np.ndarray) -> tuple[float, float]:
    """Intercept and slope of the expected output against the coupling C."""
    return float(scores.mean()), float(np.mean(scores * PARITY))


def moments(scores: np.ndarray, c: float) -> tuple[float, float]:
    """Exact mean and variance for one independent measurement per context."""
    p = (1 + c * PARITY) / 4
    m = scores @ p
    v = np.maximum(0., scores**2 @ p - m**2)
    return float(m.mean()), float(v.sum() / len(m)**2)
