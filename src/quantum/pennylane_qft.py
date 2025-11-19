"""Experimental PennyLane Quantum Fourier Transform (QFT) circuit."""

from __future__ import annotations

import numpy as np


def run_pennylane_qft(psi: np.ndarray) -> dict[str, object]:
    """Prepare normalized amplitudes `psi` via `qml.StatePrep` and apply a manual QFT."""
    import pennylane as qml

    psi = np.asarray(psi, dtype=float)
    n_samples = len(psi)
    if n_samples < 2 or (n_samples & (n_samples - 1)) != 0:
        raise ValueError("len(psi) must be a power of 2 >= 2.")

    num_qubits = int(np.log2(n_samples))
    dev = qml.device("default.qubit", wires=num_qubits)

    def _qft(wires: range) -> None:
        n = len(wires)
        for i in range(n):
            qml.Hadamard(wires=wires[i])
            for j in range(i + 1, n):
                qml.ControlledPhaseShift(np.pi / (2 ** (j - i)), wires=[wires[j], wires[i]])
        for i in range(n // 2):
            qml.SWAP(wires=[wires[i], wires[n - i - 1]])

    @qml.qnode(dev)
    def expval_circuit(state):
        qml.StatePrep(state, wires=range(num_qubits))
        _qft(range(num_qubits))
        return [qml.expval(qml.PauliZ(i)) for i in range(num_qubits)]

    @qml.qnode(dev)
    def probs_circuit(state):
        qml.StatePrep(state, wires=range(num_qubits))
        _qft(range(num_qubits))
        return qml.probs(wires=range(num_qubits))

    return {
        "z_expectation": np.asarray(expval_circuit(psi), dtype=float),
        "probabilities": np.asarray(probs_circuit(psi), dtype=float),
        "circuit_text": str(qml.draw(expval_circuit)(psi)),
    }
