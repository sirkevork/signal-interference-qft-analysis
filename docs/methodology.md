# Methodology: Classical DSP & Experimental QFT Analysis

## 1. Signal Model & Sampling Resolution

The synthetic receiver signal is modeled at $f_s = 50\,\text{kHz}$ over a window $T = 0.05\,\text{s}$ ($N = 2500$ samples):

$$S(t) = A_1 \sin(2\pi f_1 t) + A_2 \sin(2\pi f_2 t) + \varepsilon(t)$$

- Desired signal: $f_1 = 880\,\text{Hz}$, $A_1 = 1.0$
- Interfering tone: $f_2 = 900\,\text{Hz}$, $A_2 = 0.8$
- Additive white Gaussian noise: $\varepsilon(t) \sim \mathcal{N}(0, 0.3^2)$

Because $T = 0.05\,\text{s}$, the Discrete Fourier Transform (DFT/FFT) bin spacing is:

$$\Delta f = \frac{f_s}{N} = \frac{1}{T} = 20\,\text{Hz}$$

Both $880\,\text{Hz}$ (bin $44$) and $900\,\text{Hz}$ (bin $45$) fall **exactly on integer FFT bins**, meaning zero spectral leakage for the pure sinusoids under rectangular windowing.

## 2. Time-Domain vs. Frequency-Domain Trade-Offs

- **Time domain:** Two sinusoids separated by only $20\,\text{Hz}$ produce a slow beat envelope ($f_{\text{beat}} = |f_2 - f_1| = 20\,\text{Hz}$), making it visually and algorithmically difficult to separate $s_1(t)$ from $s_2(t)$ and broadband Gaussian noise in a short $2\,\text{ms}$ window.
- **Frequency domain (FFT):** Narrowband tones concentrate all their energy into single frequency bins, whereas white Gaussian noise spreads its variance uniformly across all $N$ bins. A band-pass mask centered on $f_1$ suppresses both out-of-band interference and ~99% of broadband noise power before IFFT reconstruction.
- **Brick-wall FFT masking caveat:** Ideal rectangular frequency-domain masking corresponds to circular convolution with a $\text{sinc}$ kernel in time. For non-periodic or finite-support real-world signals (where tones do not align cleanly on FFT bins), a windowed FIR/IIR filter (e.g., Butterworth or Parks-McClellan) is preferred to avoid ringing and edge discontinuities.

## 3. Bandwidth Choice: 60 Hz vs. 20 Hz

A critical subtlety in the exploratory notebook is the passband width:

- **Notebook prototype (`bandwidth = 60 Hz`, i.e., `880 ± 30 Hz` = `[850, 910] Hz`):** Because the interfering tone sits at `900 Hz` (only `20 Hz` away from `880 Hz`), a `±30 Hz` mask suppresses broadband Gaussian noise outside `[850, 910] Hz` **but still passes the `900 Hz` interferer**.
- **Selective recovery (`bandwidth = 20 Hz`, i.e., `880 ± 10 Hz` = `[870, 890] Hz`):** Because $\Delta f = 20\,\text{Hz}$, setting `bandwidth < 40 Hz` isolates bin $44$ (`880 Hz`) while zeroing bin $45$ (`900 Hz`), recovering the desired `880 Hz` waveform with correlation `> 0.995` and SNR `> 25 dB` even in the presence of $\sigma = 0.3$ noise.

`src/dsp/filtering.py` defaults to `bandwidth = 20.0` Hz for clean 880 Hz recovery while allowing the caller to pass `bandwidth = 60.0` Hz to reproduce the original notebook comparison.

## 4. Experimental Quantum Appendix & Downsampling Limitations

The second half of the notebook demonstrates **amplitude encoding** and the **Quantum Fourier Transform (QFT)** in Qiskit and PennyLane as an educational parallel to the classical FFT:

1. **Severe Downsampling & Aliasing:** Reducing $N = 2500$ samples ($f_s = 50\,\text{kHz}$) down to `num_q_samples = 8` ($n = 3$ qubits) lowers the effective sampling rate to $\approx 160\,\text{Hz}$ (Nyquist limit $\approx 80\,\text{Hz}$). Both `880 Hz` and `900 Hz` are heavily aliased far beyond Nyquist, so the 3-qubit QFT output probabilities represent the DFT of the 8-point subsampled vector rather than the true `880 Hz` / `900 Hz` physical spectrum.
2. **State Preparation & Readout Overhead:** Amplitude encoding an arbitrary length-$N$ classical vector requires $O(N)$ gates in general, and measuring the full QFT spectrum requires repeated shots, which negates asymptotic speedup for classical spectral estimation.
3. **Qiskit 2.1+ API Deprecation:** `qiskit.circuit.library.QFT` is deprecated as of Qiskit `2.1` and scheduled for removal in Qiskit `3.0`. `src/quantum/qiskit_qft.py` uses `qiskit.synthesis.qft.synth_qft_full` on Qiskit `2.1+` with a fallback for older versions.
