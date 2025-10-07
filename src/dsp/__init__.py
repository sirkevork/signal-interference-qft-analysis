"""Classical DSP modules for signal synthesis, FFT band-pass filtering, and plotting."""

from .filtering import (
    bandpass_filter_fft,
    build_bandpass_mask,
    compute_fft,
    compute_reconstruction_metrics,
)
from .signals import SignalBundle, generate_interference_signals

__all__ = [
    "SignalBundle",
    "generate_interference_signals",
    "compute_fft",
    "build_bandpass_mask",
    "bandpass_filter_fft",
    "compute_reconstruction_metrics",
]
