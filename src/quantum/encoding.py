"""Downsampling and L2 amplitude normalization for quantum state preparation."""

from __future__ import annotations

import numpy as np


def downsample_and_normalize(
    signal: np.ndarray,
    num_samples: int = 8,
) -> tuple[np.ndarray, np.ndarray, int]:
    """Uniformly downsample a 1-D classical signal to a power-of-2 length and L2-normalize.

    Returns:
        `(signal_small, psi, num_qubits)` where `np.sum(np.abs(psi)**2) == 1.0`.
    """
    if num_samples < 2 or (num_samples & (num_samples - 1)) != 0:
        raise ValueError(f"num_samples must be a power of 2 >= 2; got {num_samples}")
    if len(signal) < num_samples:
        raise ValueError(f"signal length ({len(signal)}) is shorter than num_samples ({num_samples})")

    indices = np.linspace(0, len(signal) - 1, num_samples, dtype=int)
    signal_small = np.asarray(signal[indices], dtype=float)

    norm = float(np.linalg.norm(signal_small))
    if norm == 0.0:
        raise ValueError("Cannot amplitude-encode a zero-norm signal vector.")

    psi = signal_small / norm
    num_qubits = int(np.log2(num_samples))
    return signal_small, psi, num_qubits
