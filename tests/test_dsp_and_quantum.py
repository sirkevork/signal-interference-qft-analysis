"""Unit tests for classical DSP signal filtering and quantum amplitude encoding."""

from __future__ import annotations

import unittest

import numpy as np

from src.dsp.filtering import (
    bandpass_filter_fft,
    build_bandpass_mask,
    compute_reconstruction_metrics,
)
from src.dsp.signals import generate_interference_signals
from src.quantum.encoding import downsample_and_normalize


class TestClassicalDSP(unittest.TestCase):
    def test_signal_generation_parameters(self) -> None:
        bundle = generate_interference_signals(fs=50_000.0, duration=0.05, seed=42)
        self.assertEqual(len(bundle.t), 2500)
        self.assertEqual(bundle.desired.shape, (2500,))
        self.assertEqual(bundle.noisy.shape, (2500,))
        self.assertTrue(np.allclose(bundle.combined, bundle.desired + bundle.interference))

    def test_narrow_bandpass_recovers_880hz_and_rejects_900hz(self) -> None:
        bundle = generate_interference_signals(
            fs=50_000.0,
            duration=0.05,
            f_desired=880.0,
            f_interference=900.0,
            add_noise=True,
            noise_std=0.3,
            seed=42,
        )
        # 20 Hz bandwidth (+/- 10 Hz around 880 Hz) cleanly isolates 880 Hz from 900 Hz
        result = bandpass_filter_fft(bundle.noisy, fs=bundle.fs, f_target=880.0, bandwidth=20.0)
        metrics = compute_reconstruction_metrics(bundle.desired, result.reconstructed)

        self.assertGreater(metrics["correlation"], 0.995)
        self.assertLess(metrics["rmse"], 0.05)
        self.assertGreater(metrics["snr_db"], 25.0)

    def test_wide_60hz_bandpass_passes_both_880hz_and_900hz(self) -> None:
        # Matches the notebook's bandwidth=60 Hz (+/- 30 Hz) behavior documented in methodology.md
        freqs = np.fft.fftfreq(2500, d=1.0 / 50_000.0)
        mask = build_bandpass_mask(freqs, f_target=880.0, bandwidth=60.0)
        idx_880 = int(np.argmin(np.abs(freqs - 880.0)))
        idx_900 = int(np.argmin(np.abs(freqs - 900.0)))
        self.assertEqual(mask[idx_880], 1.0)
        self.assertEqual(mask[idx_900], 1.0)


class TestQuantumEncoding(unittest.TestCase):
    def test_downsample_and_normalize_unit_norm(self) -> None:
        bundle = generate_interference_signals(add_noise=False)
        small, psi, num_qubits = downsample_and_normalize(bundle.combined, num_samples=8)
        self.assertEqual(small.shape, (8,))
        self.assertEqual(psi.shape, (8,))
        self.assertEqual(num_qubits, 3)
        self.assertAlmostEqual(float(np.sum(np.abs(psi) ** 2)), 1.0, places=12)

    def test_downsample_rejects_non_power_of_two(self) -> None:
        signal = np.ones(100)
        with self.assertRaises(ValueError):
            downsample_and_normalize(signal, num_samples=6)


if __name__ == "__main__":
    unittest.main()
