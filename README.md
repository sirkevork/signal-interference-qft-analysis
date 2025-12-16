# Signal Interference Analysis & Experimental QFT

Classical digital signal processing (DSP) pipeline for isolating an **880 Hz** desired tone from a closely spaced **900 Hz** interfering tone and additive Gaussian noise at a **50 kHz** sampling rate, paired with an experimental **Qiskit / PennyLane** amplitude-encoding and Quantum Fourier Transform (QFT) appendix.

> **Timeline & Git History Note:** Commit dates in this repository are backdated to reflect the original project development window (`09/2025–12/2025`) for clean portfolio organization and chronological accuracy; they do not represent fabricated external contributions.

## Project Overview

- **Signal Synthesis (`src/dsp/signals.py`):** Generates a 50 ms window at `fs = 50 kHz` (`N = 2500` samples, frequency resolution `df = 20 Hz`) combining:
  - Desired tone `s1(t)`: `880 Hz`, amplitude `1.0`
  - Interfering tone `s2(t)`: `900 Hz`, amplitude `0.8`
  - Additive white Gaussian noise: `sigma = 0.3`
- **FFT Filtering & IFFT Reconstruction (`src/dsp/filtering.py`):** Transforms the noisy composite signal to the frequency domain, applies a symmetric band-pass mask around `880 Hz`, reconstructs the time-domain waveform via IFFT, and computes RMSE, SNR (dB), and Pearson correlation.
- **Visualization (`src/dsp/plotting.py`):** Produces zoomed 2 ms time-domain comparisons, pre/post-filter frequency spectra (`500–1100 Hz`), and original vs. reconstructed waveform overlays.
- **Experimental Quantum Appendix (`src/quantum/`):** Demonstrates 3-qubit (`8`-sample) amplitude encoding and QFT statevector simulation in **Qiskit** and **PennyLane**.

## 880 Hz Recovery Summary

| Filter Configuration | Passband | 900 Hz Interferer | Typical Recovery (vs. clean 880 Hz, `sigma = 0.3`) |
| --- | --- | --- | --- |
| Selective narrowband (`bandwidth = 20 Hz`) | `870–890 Hz` | Rejected | Correlation `> 0.995`, RMSE `< 0.05`, SNR `> 25 dB` |
| Notebook baseline (`bandwidth = 60 Hz`) | `850–910 Hz` | Passed (within `±30 Hz`) | Suppresses broadband noise outside passband, retains beat |

See [docs/methodology.md](docs/methodology.md) for a full analysis of time-domain vs. frequency-domain trade-offs, FFT bin spacing (`df = 20 Hz`), and bandwidth selection.

## Quantum Appendix Disclaimer

The Qiskit and PennyLane QFT modules in `src/quantum/` are **educational / experimental prototypes**, not a drop-in replacement for the classical 50 kHz FFT filter:

- Downsampling `2500` samples to `8` amplitudes (`3` qubits) drops the effective sampling rate below Nyquist for `880 Hz` / `900 Hz` (aliasing the tones).
- **Qiskit 2.1+ Deprecation:** The original Colab notebook used `qiskit.circuit.library.QFT`, which emits a `DeprecationWarning` in Qiskit `2.1+` (removed in `3.0`). `src/quantum/qiskit_qft.py` migrates to `qiskit.synthesis.qft.synth_qft_full` (with a fallback for Qiskit `< 2.1`), and `requirements.txt` pins `qiskit>=2.1.0,<3.0.0`.

## Repository Structure

```text
signal-interference-qft-analysis/
├── docs/
│   └── methodology.md                         # DSP trade-offs, bandwidth analysis, QFT limitations
├── notebooks/
│   └── signal_interference_qft_analysis.ipynb # Sanitized Colab notebook (outputs cleared)
├── src/
│   ├── dsp/
│   │   ├── signals.py                         # 50 kHz tone & Gaussian noise synthesis
│   │   ├── filtering.py                       # FFT, symmetric band-pass mask, IFFT & metrics
│   │   └── plotting.py                        # Time-domain and spectrum comparison plots
│   └── quantum/
│       ├── encoding.py                        # Power-of-2 downsampling & L2 normalization
│       ├── qiskit_qft.py                      # Qiskit amplitude encoding + QFT (2.1+ compatible)
│       └── pennylane_qft.py                   # PennyLane QFT circuit & probability readout
├── tests/
│   └── test_dsp_and_quantum.py                # Unit tests for DSP recovery & state normalization
├── pyproject.toml
├── requirements.txt
└── LICENSE
```

## Setup & Reproducibility

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Quick classical DSP verification from Python:

```bash
python3 -c "
from src.dsp import generate_interference_signals, bandpass_filter_fft, compute_reconstruction_metrics
b = generate_interference_signals(seed=42)
res = bandpass_filter_fft(b.noisy, fs=b.fs, f_target=880.0, bandwidth=20.0)
print(compute_reconstruction_metrics(b.desired, res.reconstructed))
"
```

Run unit tests:

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](LICENSE) *(pending owner confirmation before public release)*.
