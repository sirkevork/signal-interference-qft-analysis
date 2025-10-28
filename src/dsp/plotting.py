"""Matplotlib visualization helpers for time-domain and frequency-domain signal analysis."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from .filtering import FilterResult
from .signals import SignalBundle


def plot_time_domain_overview(
    bundle: SignalBundle,
    zoom_duration: float = 0.002,
):
    """Plot desired, interfering, combined, and noisy waveforms over a zoomed window."""
    n_zoom = min(int(bundle.fs * zoom_duration), len(bundle.t))
    t_z = bundle.t[:n_zoom]

    fig, axes = plt.subplots(4, 1, figsize=(12, 8), sharex=True)
    series = [
        (bundle.desired[:n_zoom], f"Desired Signal s1(t) - {bundle.f_desired:.0f} Hz"),
        (bundle.interference[:n_zoom], f"Interfering Signal s2(t) - {bundle.f_interference:.0f} Hz"),
        (bundle.combined[:n_zoom], "Combined Signal S(t) = s1(t) + s2(t)"),
        (bundle.noisy[:n_zoom], "Combined Signal with Gaussian Noise"),
    ]
    for ax, (y, title) in zip(axes, series):
        ax.plot(t_z, y)
        ax.set_title(title)
        ax.set_ylabel("Amplitude")
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Time (seconds)")
    fig.tight_layout()
    return fig


def plot_spectrum_comparison(
    result: FilterResult,
    xlim: tuple[float, float] = (500.0, 1100.0),
    label_suffix: str = " (Noisy Input)",
):
    """Plot positive-frequency FFT magnitude before and after band-pass masking."""
    half_n = len(result.freqs) // 2
    freqs_pos = result.freqs[:half_n]

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(freqs_pos, np.abs(result.fft_before[:half_n]), label="Before Filtering" + label_suffix, alpha=0.8)
    ax.plot(freqs_pos, np.abs(result.fft_after[:half_n]), label="After Band-Pass Filtering", alpha=0.85)
    ax.set_title("Frequency Spectrum Before and After Filtering")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude")
    ax.set_xlim(*xlim)
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_reconstruction_comparison(
    bundle: SignalBundle,
    reconstructed: np.ndarray,
    zoom_duration: float = 0.002,
    label_suffix: str = " (Noisy Input)",
):
    """Overlay the original 880 Hz tone against the IFFT-reconstructed waveform."""
    n_zoom = min(int(bundle.fs * zoom_duration), len(bundle.t))
    t_z = bundle.t[:n_zoom]

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(t_z, bundle.desired[:n_zoom], label=f"Original s1(t) ({bundle.f_desired:.0f} Hz)")
    ax.plot(t_z, reconstructed[:n_zoom], label="Reconstructed from Filtered Signal", linestyle="--")
    ax.set_title("Original vs Reconstructed Desired Signal (Time Domain)" + label_suffix)
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Amplitude")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig
