"""Finite modal synthesis of a picked stiff string. All oscillator phases reset."""
from __future__ import annotations
from functools import lru_cache
import wave
import numpy as np
from .score import Note, pair

SR = 24000
STIFFNESS = 0.000085


def hz(midi: int) -> float:
    return 440 * 2 ** ((midi - 69) / 12)


@lru_cache(maxsize=256)
def string(midi: int, p: float, length: int, voice: int, sr: int = SR) -> np.ndarray:
    """Triangular displacement projected onto sine modes, sampled at a pickup.

    A weak frequency tilt mimics velocity sensitivity. The short attack and
    release are deliberate windowing choices. Each string is peak normalised.
    """
    if length < 48 or not 0 < p < 1 or not 0 <= midi <= 110 or sr < 12000:
        raise ValueError("Unsupported note")
    t = np.arange(length) / sr
    n = np.arange(1, 33, dtype=float)
    f = hz(midi) * n * np.sqrt((1 + STIFFNESS * n**2) / (1 + STIFFNESS))
    n, f = n[f < 0.45 * sr], f[f < 0.45 * sr]
    if not len(n):
        raise ValueError("Fundamental out of band")
    r = (0.18, 0.14)[voice]
    amp = np.sin(np.pi * n * p) * np.sin(np.pi * n * r) / n**1.55
    decay = 2.35 + 0.22 * n + 0.016 * n**2
    y = np.zeros_like(t)
    for a, d, freq in zip(amp, decay, f):
        y += a * np.cos((2 * np.pi * freq) * t) * np.exp(-d * t)
    fade = min(round(sr * 0.052), length // 3)
    y *= 1 - np.exp(-t / 0.0015)
    y[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))**2
    y /= max(np.max(np.abs(y)), 1e-12)
    y.setflags(write=False)
    return y


def layer(note: Note, frames: int) -> np.ndarray:
    x = np.zeros(frames)
    start, length = round(frames * note.start), round(frames * note.duration)
    x[start:start + length] = note.gain * string(note.midi, note.pluck, length, note.voice)
    return x


def dry(root: int, step: int, k: int, mode: str = 'full', frames: int = SR//2,
        solo: bool = False) -> np.ndarray:
    a, b = pair(root, step, k, mode)
    x = layer(a, frames)
    if not solo:
        x += layer(b, frames)
    return x * 0.5


def perform(rows: list[dict], bpm: float = 100., mode: str = 'full',
            concert: bool = False) -> np.ndarray:
    """Dry mono at one event per quarter or a stereo performance with tails."""
    if not rows or not 40 <= bpm <= 220:
        raise ValueError("Require a score and tempo 40..220")
    frames = round(SR * 60 / bpm)
    if not concert:
        return np.concatenate([dry(r['root'], r['step'], r['outcome'], mode, frames) for r in rows])
    out = np.zeros((frames * len(rows) + 3 * SR, 2))
    for i, row in enumerate(rows):
        notes = pair(row['root'], row['step'], row['outcome'], mode)
        for note in notes:
            start = i * frames + round(frames * note.start)
            duration = round(frames * note.duration * (2.7 if i == len(rows) - 1 else 1.55))
            x = string(note.midi, note.pluck, duration, note.voice)
            pan = np.array([0.89, 0.45]) if note.voice == 0 else np.array([0.45, 0.89])
            acc = (1, .77, .87, .70)[i % 4]
            out[start:start+duration] += x[:, None] * pan * note.gain * acc
    # Gentle cross-channel echoes, no feedback. These are absent in the benchmark.
    tail = out.copy()
    for seconds, gain in ((.043, .115), (.077, .08), (.375 * 60/bpm, .145),
                          (.75 * 60/bpm, .10), (1.5 * 60/bpm, .045)):
        delay = round(seconds * SR)
        out[delay:] += tail[:-delay, ::-1] * gain
    out[-SR:] *= np.linspace(1, 0, SR)[:, None]
    return out * (0.88 / max(np.abs(out).max(), 1e-12))


def pcm(x: np.ndarray) -> np.ndarray:
    if not np.isfinite(x).all() or np.max(np.abs(x)) > 1:
        raise ValueError("Non-finite or out-of-range audio")
    return np.rint(x * 32767).astype('<i2')


def write_wav(path, x: np.ndarray) -> None:
    with wave.open(str(path), 'wb') as stream:
        stream.setparams((1 if x.ndim == 1 else x.shape[1], 2, SR, 0, 'NONE', ''))
        stream.writeframes(pcm(x).tobytes())


def read_mono(path) -> np.ndarray:
    with wave.open(str(path), 'rb') as stream:
        if (stream.getnchannels(), stream.getframerate(), stream.getsampwidth()) != (1, SR, 2):
            raise ValueError("Require dry mono PCM16 at 24 kHz")
        return np.frombuffer(stream.readframes(stream.getnframes()), '<i2') / 32767.
