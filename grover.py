"""
Grover's Quantum Search Algorithm — Qiskit Implementation
=========================================================
Implements oracle construction, diffusion operator (amplitude amplification),
and full simulation via Qiskit's Aer statevector/qasm simulators.
"""

import math
import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator
from qiskit.compiler import transpile


def build_oracle(num_qubits: int, target_state: str) -> QuantumCircuit:
    """
    Build a phase oracle that marks the target state with a phase flip.
    |target⟩ → -|target⟩, all others unchanged.
    Uses multi-controlled-Z via X gates around a multi-Toffoli.
    """
    qr = QuantumRegister(num_qubits, "q")
    oracle = QuantumCircuit(qr, name="Oracle")

    # Flip qubits where target bit is '0' (so all-ones state is the target)
    for i, bit in enumerate(reversed(target_state)):
        if bit == "0":
            oracle.x(qr[i])

    # Apply multi-controlled Z (phase flip on |111...1⟩)
    # Decompose as H + multi-controlled X + H on last qubit
    oracle.h(qr[num_qubits - 1])
    if num_qubits == 1:
        oracle.x(qr[0])
    elif num_qubits == 2:
        oracle.cx(qr[0], qr[1])
    else:
        control_qubits = list(range(num_qubits - 1))
        oracle.mcx(control_qubits, num_qubits - 1)
    oracle.h(qr[num_qubits - 1])

    # Unflip qubits (restore)
    for i, bit in enumerate(reversed(target_state)):
        if bit == "0":
            oracle.x(qr[i])

    return oracle


def build_diffusion_operator(num_qubits: int) -> QuantumCircuit:
    """
    Build Grover's diffusion operator (inversion about the mean).
    2|s⟩⟨s| - I  where |s⟩ is the uniform superposition.
    """
    qr = QuantumRegister(num_qubits, "q")
    diffusion = QuantumCircuit(qr, name="Diffusion")

    diffusion.h(qr)
    diffusion.x(qr)

    # Multi-controlled Z
    diffusion.h(qr[num_qubits - 1])
    if num_qubits == 1:
        diffusion.x(qr[0])
    elif num_qubits == 2:
        diffusion.cx(qr[0], qr[1])
    else:
        control_qubits = list(range(num_qubits - 1))
        diffusion.mcx(control_qubits, num_qubits - 1)
    diffusion.h(qr[num_qubits - 1])

    diffusion.x(qr)
    diffusion.h(qr)

    return diffusion


def optimal_iterations(num_qubits: int) -> int:
    """
    Compute optimal number of Grover iterations: ⌊π/4 · √N⌋
    where N = 2^n is the search space size.
    """
    N = 2 ** num_qubits
    return max(1, math.floor(math.pi / 4 * math.sqrt(N)))


def build_grover_circuit(num_qubits: int, target_state: str, iterations: int) -> QuantumCircuit:
    """
    Assemble the full Grover circuit:
    1. Initialize uniform superposition (H^⊗n)
    2. Apply Oracle + Diffusion × iterations
    3. Measure
    """
    qr = QuantumRegister(num_qubits, "q")
    cr = ClassicalRegister(num_qubits, "c")
    circuit = QuantumCircuit(qr, cr)

    # Step 1: Hadamard on all qubits → uniform superposition
    circuit.h(qr)
    circuit.barrier()

    oracle = build_oracle(num_qubits, target_state)
    diffusion = build_diffusion_operator(num_qubits)

    # Step 2: Grover iterations
    for _ in range(iterations):
        circuit.compose(oracle, inplace=True)
        circuit.barrier()
        circuit.compose(diffusion, inplace=True)
        circuit.barrier()

    # Step 3: Measure
    circuit.measure(qr, cr)

    return circuit


def run_grover_simulation(num_qubits: int, target_state: str, num_shots: int = 1024) -> dict:
    """
    Run Grover's algorithm simulation using Qiskit Aer.
    Returns measurement counts and probability distribution.
    """
    iterations = optimal_iterations(num_qubits)
    circuit = build_grover_circuit(num_qubits, target_state, iterations)

    simulator = AerSimulator()
    compiled = transpile(circuit, simulator)
    job = simulator.run(compiled, shots=num_shots)
    result = job.result()
    counts = result.get_counts(compiled)

    # Normalize to probabilities and fill missing states
    N = 2 ** num_qubits
    all_states = [format(i, f"0{num_qubits}b") for i in range(N)]
    probabilities = {}
    for state in all_states:
        probabilities[state] = round(counts.get(state, 0) / num_shots, 6)

    return {
        "counts": dict(counts),
        "probabilities": probabilities,
        "iterations": iterations,
        "circuit_depth": circuit.depth(),
        "num_qubits": num_qubits,
        "target_state": target_state,
    }


def get_circuit_diagram(num_qubits: int, target_state: str) -> str:
    """Return ASCII circuit diagram as a string."""
    iterations = optimal_iterations(num_qubits)
    circuit = build_grover_circuit(num_qubits, target_state, iterations)
    return circuit.draw(output="text", fold=120).__str__()


def get_algorithm_steps(num_qubits: int, target_state: str) -> list:
    """Return human-readable explanation of each algorithm step."""
    N = 2 ** num_qubits
    iterations = optimal_iterations(num_qubits)
    initial_amplitude = round(1 / math.sqrt(N), 4)
    target_amplitude_after = round(math.sin((2 * iterations + 1) * math.asin(1 / math.sqrt(N))), 4)

    return [
        {
            "step": 1,
            "title": "Initialize Uniform Superposition",
            "description": f"Apply Hadamard gate to all {num_qubits} qubits. Each of the {N} states gets equal amplitude {initial_amplitude}.",
            "math": f"|ψ⟩ = (1/√{N}) Σ|x⟩",
            "gate": "H⊗n"
        },
        {
            "step": 2,
            "title": "Apply Phase Oracle",
            "description": f"The oracle flips the phase of target state |{target_state}⟩. All other amplitudes remain unchanged.",
            "math": f"Oracle: |{target_state}⟩ → -|{target_state}⟩",
            "gate": "Uf"
        },
        {
            "step": 3,
            "title": "Apply Diffusion Operator",
            "description": f"Inversion about the mean amplifies the marked state's amplitude. This is the key quantum speedup mechanism.",
            "math": "D = 2|ψ⟩⟨ψ| - I",
            "gate": "Ds"
        },
        {
            "step": 4,
            "title": f"Repeat {iterations} Times",
            "description": f"Optimal iterations = ⌊π/4 · √{N}⌋ = {iterations}. Each iteration rotates the state closer to |{target_state}⟩.",
            "math": f"k = ⌊(π/4)√N⌋ = {iterations}",
            "gate": "×k"
        },
        {
            "step": 5,
            "title": "Measure",
            "description": f"After {iterations} iterations, amplitude of |{target_state}⟩ ≈ {target_amplitude_after}. Probability of correct result ≈ {round(target_amplitude_after**2 * 100, 1)}%.",
            "math": f"P(|{target_state}⟩) ≈ sin²((2k+1)·arcsin(1/√N))",
            "gate": "M"
        }
    ]
