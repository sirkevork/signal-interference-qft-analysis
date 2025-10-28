"""FFT computation, symmetric band-pass masking, IFFT reconstruction, and recovery metrics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class FilterResult:
    """Outputs of frequency-domain band-pass filtering and IFFT reconstruction."""

    freqs: np.ndarray
    fft_before: np.ndarray
    mask: np.ndarray
    fft_after: np.ndarray
    reconstructed: np.ndarray


def compute_fft(signal: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """Return `(freqs, spectrum)` for a 1-D real or complex signal."""
    n = len(signal)
    freqs = np.fft.fftfreq(n, d=1.0 / fs)
    spectrum = np.fft.fft(signal)
    return freqs, spectrum


def build_bandpass_mask(
    freqs: np.ndarray,
    f_target: float,
    bandwidth: float,
) -> np.ndarray:
    """Build a symmetric rectangular band-pass mask centered at +/- f_target.

    Passes bins satisfying `|f - f_target| <= bandwidth / 2` or
    `|f + f_target| <= bandwidth / 2`.

    Note: For 880 Hz desired vs. 900 Hz interference (20 Hz separation),
    `bandwidth < 40.0` (e.g., 20 Hz, i.e., +/- 10 Hz) is required to reject
    the 900 Hz tone; a wider 60 Hz (+/- 30 Hz) mask passes both tones.
    """
    half_bw = bandwidth / 2.0
    mask = np.zeros_like(freqs, dtype=float)
    mask[np.abs(freqs - f_target) <= half_bw] = 1.0
    mask[np.abs(freqs + f_target) <= half_bw] = 1.0
    return mask


def bandpass_filter_fft(
    signal: np.ndarray,
    fs: float,
    f_target: float = 880.0,
    bandwidth: float = 20.0,
) -> FilterResult:
    """Apply an ideal FFT band-pass mask around f_target and reconstruct via IFFT."""
    freqs, fft_before = compute_fft(signal, fs)
    mask = build_bandpass_mask(freqs, f_target=f_target, bandwidth=bandwidth)
    fft_after = fft_before * mask
    reconstructed = np.real(np.fft.ifft(fft_after))
    return FilterResult(
        freqs=freqs,
        fft_before=fft_before,
        mask=mask,
        fft_after=fft_after,
        reconstructed=reconstructed,
    )


def compute_reconstruction_metrics(
    reference: np.ndarray,
    reconstructed: np.ndarray,
) -> dict[str, float]:
    """Compute RMSE, correlation, and SNR (dB) between reference and reconstructed signals."""
    error = reference - reconstructed
    rmse = float(np.sqrt(np.mean(error**2)))
    signal_power = float(np.mean(reference**2))
    noise_power = float(np.mean(error**2))
    snr_db = float(10.0 * np.log10(signal_power / max(noise_power, 1e-15)))
    corr = float(np.corrcoef(reference, reconstructed)[0, 1])
    return {
        "rmse": rmse,
        "snr_db": snr_db,
        "correlation": corr,
    }
