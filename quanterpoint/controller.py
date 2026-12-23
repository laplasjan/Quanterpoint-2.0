"""A two-qubit software model with an independently coded classical control.

The high bit is the low string (A). The low bit is the upper string (B).
There is a fresh preparation for each event. No QPU access is required.
"""
from __future__ import annotations

import math
import numpy as np

I = np.eye(2)
H = np.array([[1., 1.], [1., -1.]]) / math.sqrt(2)
CX = np.eye(4)[[0, 1, 3, 2]]
HH = np.kron(H, H)
Z1 = np.kron(np.diag([1., -1.]), I)
PARITY = np.array([1., -1., -1., 1.])


def check(phi: float, visibility: float) -> None:
    if not math.isfinite(phi) or not 0 <= visibility <= 1:
        raise ValueError("Require a finite angle and visibility in [0,1]")


def density(phi: float, visibility: float = 1.) -> np.ndarray:
    """Pre-readout state: Bell preparation, phase on A, phase-flip channel."""
    check(phi, visibility)
    phase = np.diag([1, np.exp(1j * phi)])
    psi = np.kron(phase, I) @ CX @ np.kron(H, I)[:, 0]
    rho = np.outer(psi, psi.conj())
    return ((1 + visibility) * rho + (1 - visibility) * (Z1 @ rho @ Z1)) / 2


def probabilities(phi: float, visibility: float = 1.) -> np.ndarray:
    """X/X readout, returned in the order 00,01,10,11."""
    rho = density(phi, visibility)
    p = np.real(np.diag(HH @ rho @ HH.T)).copy()
    p[np.abs(p) < 1e-15] = 0
    return p / p.sum()


def draw(rng: np.random.Generator, phi: float, visibility: float = 1.,
         size: int = 1, method: str = 'matrix') -> np.ndarray:
    """Independent preparations, no collapse carried into the next event."""
    check(phi, visibility)
    if method == 'matrix':
        return rng.choice(4, size=size, p=probabilities(phi, visibility))
    if method == 'matched':
        a = rng.integers(0, 2, size=size)
        flip = rng.random(size) < (1 - visibility * math.cos(phi)) / 2
        return 2 * a + (a ^ flip)
    if method == 'independent':
        return rng.integers(0, 4, size=size)
    raise ValueError(f"Unknown control {method!r}")


def qasm(phi: float) -> str:
    """Pure state (v=1), OpenQASM 2. Read c[1]c[0] as AB."""
    check(phi, 1)
    return ('OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[2];\ncreg c[2];\n'
            'h q[1];\ncx q[1],q[0];\n'
            f'u1({float(phi)!r}) q[1];\nh q[1];\nh q[0];\n'
            'measure q[1] -> c[1];\nmeasure q[0] -> c[0];\n')
