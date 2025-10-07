"""Synthetic time-domain signal generation (880 Hz desired + 900 Hz interference + Gaussian noise)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SignalBundle:
    """Container for synthesized time-domain signals and sampling parameters."""

    fs: float
    duration: float
    t: np.ndarray
    desired: np.ndarray
    interference: np.ndarray
    combined: np.ndarray
    noisy: np.ndarray
    f_desired: float
    f_interference: float


def generate_interference_signals(
    fs: float = 50_000.0,
    duration: float = 0.05,
    f_desired: float = 880.0,
    f_interference: float = 900.0,
    amp_desired: float = 1.0,
    amp_interference: float = 0.8,
    noise_std: float = 0.3,
    add_noise: bool = True,
    seed: int | None = 42,
) -> SignalBundle:
    """Synthesize a desired tone, a closely spaced interfering tone, and optional Gaussian noise.

    Default parameters match the project notebook:
    - Sampling rate: 50 kHz (`fs = 50_000`)
    - Duration: 50 ms (`duration = 0.05`, giving N = 2500 samples and bin width df = 20 Hz)
    - Desired signal: 880 Hz, amplitude 1.0
    - Interfering signal: 900 Hz, amplitude 0.8
    - Additive white Gaussian noise: sigma = 0.3
    """
    num_samples = int(round(fs * duration))
    t = np.linspace(0.0, duration, num_samples, endpoint=False)

    desired = amp_desired * np.sin(2.0 * np.pi * f_desired * t)
    interference = amp_interference * np.sin(2.0 * np.pi * f_interference * t)
    combined = desired + interference

    if add_noise and noise_std > 0.0:
        rng = np.random.default_rng(seed)
        noise = noise_std * rng.normal(size=num_samples)
        noisy = combined + noise
    else:
        noisy = combined.copy()

    return SignalBundle(
        fs=fs,
        duration=duration,
        t=t,
        desired=desired,
        interference=interference,
        combined=combined,
        noisy=noisy,
        f_desired=f_desired,
        f_interference=f_interference,
    )
