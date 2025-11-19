"""Experimental Qiskit amplitude encoding + Quantum Fourier Transform (QFT).

Qiskit 2.1+ Deprecation Note:
- The original notebook used `from qiskit.circuit.library import QFT`, which emits
  a `DeprecationWarning` in Qiskit 2.1+ (and is scheduled for removal in Qiskit 3.0):
  "Use `qiskit.circuit.library.QFTGate` or `qiskit.synthesis.qft.synth_qft_full` instead."
- This module uses `synth_qft_full` (available in Qiskit 2.1+) when present and falls
  back to `QFT` only on older Qiskit 1.x/2.0 installs.
"""

from __future__ import annotations

import numpy as np


def run_qiskit_qft(psi: np.ndarray) -> dict[str, object]:
    """Initialize a Qiskit circuit with normalized amplitudes `psi` and apply QFT.

    Returns a dictionary containing the circuit, final statevector amplitudes,
    and measurement probabilities.
    """
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    psi = np.asarray(psi, dtype=complex)
    n_samples = len(psi)
    if n_samples < 2 or (n_samples & (n_samples - 1)) != 0:
        raise ValueError("len(psi) must be a power of 2 >= 2.")

    num_qubits = int(np.log2(n_samples))
    qc = QuantumCircuit(num_qubits)
    qc.initialize(psi, range(num_qubits))

    try:
        from qiskit.synthesis.qft import synth_qft_full

        qft_circuit = synth_qft_full(num_qubits, do_swaps=True)
    except ImportError:
        # Fallback for Qiskit < 2.1
        from qiskit.circuit.library import QFT

        qft_circuit = QFT(num_qubits, do_swaps=True)

    qc.append(qft_circuit.to_instruction(), range(num_qubits))
    final_state = Statevector.from_instruction(qc)
    amplitudes = np.asarray(final_state.data)
    probabilities = np.abs(amplitudes) ** 2

    return {
        "circuit": qc,
        "amplitudes": amplitudes,
        "probabilities": probabilities,
        "circuit_text": str(qc.draw("text")),
    }
