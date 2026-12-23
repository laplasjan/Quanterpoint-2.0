"""Local note maps. Each voice sees only its own bit and a public context."""
from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np
from .controller import draw

MAPS = ('pitch', 'time', 'colour', 'level', 'full')
# D-centred modal cells. Each pair is (relative root, alternative distance).
CELLS = ((0, 7), (7, 3), (3, 7), (5, 5), (0, 3), (10, 5),
         (7, 5), (5, 2), (-2, 5), (3, 4), (5, 7), (0, 10),
         (7, 3), (3, 2), (5, 2), (0, 7))
# Counts of zeros transcribed from the saved 2023-project notebook, 1024 per case.
# Only used to parameterise an optional new composition.
ARCHIVE = (90, 531, 524, 505, 529, 516, 884, 535, 524, 530, 552, 48)


@dataclass(frozen=True)
class Note:
    midi: int
    start: float       # slot fractions
    duration: float
    pluck: float       # fractional distance along the string
    gain: float        # linear peak factor before stereo placement
    voice: int


def note(root: int, step: int, voice: int, bit: int, mode: str = 'full') -> Note:
    if mode not in MAPS or bit not in (0, 1) or voice not in (0, 1):
        raise ValueError("Invalid map, voice or bit")
    if not 28 <= root <= 76 or not 1 <= step <= 12:
        raise ValueError("Invalid root or interval")
    pitch = bit if mode in ('full', 'pitch') else 0
    late = bit if mode in ('full', 'time') else 0
    bright = bit if mode in ('full', 'colour') else 0
    loud = bit if mode in ('full', 'level') else 0
    return Note(root + 12 * voice + step * pitch, 0.03 + 0.21 * late,
                0.85 - 0.23 * late, 0.30 - 0.21 * bright, 0.62 + 0.32 * loud, voice)


def pair(root: int, step: int, outcome: int, mode: str = 'full') -> tuple[Note, Note]:
    if outcome not in range(4):
        raise ValueError("Expected a two-bit integer")
    return (note(root, step, 0, outcome >> 1, mode), note(root, step, 1, outcome & 1, mode))


def compose(n: int = 64, seed: int = 2023, phi: float = 0., visibility: float = 1.,
            method: str = 'matrix', form: str = 'fixed', tonic: int = 50) -> list[dict]:
    """Make a replayable score. The expressive demo uses new, simulated draws."""
    if form not in ('fixed', 'arc', 'archive') or not 1 <= n <= 2048 or not 30 <= tonic <= 66:
        raise ValueError("Choose a supported form, 1..2048 events and tonic 30..66")
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        pos = i / max(n - 1, 1)
        if form == 'archive':
            angle = math.acos(2 * ARCHIVE[(i * 12) // n] / 1024 - 1)
        elif form == 'arc':
            angle = math.pi * (1 - math.cos(2 * math.pi * pos)) / 2
        else:
            angle = phi
        k = int(draw(rng, angle, visibility, method=method)[0])
        base, step = CELLS[i % len(CELLS)]
        rows.append(dict(index=i, root=tonic + base, step=step, outcome=k,
                         phi=angle, visibility=visibility, method=method))
    return rows
