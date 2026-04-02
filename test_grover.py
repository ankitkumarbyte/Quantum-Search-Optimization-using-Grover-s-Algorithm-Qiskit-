"""
Unit tests for Grover's algorithm implementation.
Run with: pytest tests/ -v
"""
import math
import pytest
from grover import (
    build_oracle,
    build_diffusion_operator,
    build_grover_circuit,
    optimal_iterations,
    run_grover_simulation,
    get_algorithm_steps,
)


# ── optimal_iterations ────────────────────────────────────────
class TestOptimalIterations:
    def test_1_qubit(self):
        assert optimal_iterations(1) == 1

    def test_2_qubits(self):
        # N=4, k = floor(pi/4 * 2) = floor(1.57) = 1
        assert optimal_iterations(2) == 1

    def test_3_qubits(self):
        # N=8, k = floor(pi/4 * sqrt(8)) = floor(2.22) = 2
        assert optimal_iterations(3) == 2

    def test_4_qubits(self):
        # N=16, k = floor(pi/4 * 4) = floor(3.14) = 3
        assert optimal_iterations(4) == 3

    def test_positive(self):
        for n in range(1, 7):
            assert optimal_iterations(n) >= 1


# ── Oracle ────────────────────────────────────────────────────
class TestOracle:
    def test_circuit_has_correct_num_qubits(self):
        for n in range(1, 5):
            target = "0" * n
            oracle = build_oracle(n, target)
            assert oracle.num_qubits == n

    def test_all_zeros_target(self):
        oracle = build_oracle(3, "000")
        assert oracle.num_qubits == 3

    def test_all_ones_target(self):
        oracle = build_oracle(3, "111")
        assert oracle.num_qubits == 3

    def test_mixed_target(self):
        oracle = build_oracle(4, "1010")
        assert oracle.num_qubits == 4


# ── Diffusion Operator ────────────────────────────────────────
class TestDiffusionOperator:
    def test_returns_correct_qubit_count(self):
        for n in range(1, 6):
            diff = build_diffusion_operator(n)
            assert diff.num_qubits == n


# ── Grover Circuit ────────────────────────────────────────────
class TestGroverCircuit:
    def test_circuit_has_measurements(self):
        circuit = build_grover_circuit(3, "101", 2)
        assert circuit.num_clbits == 3

    def test_circuit_depth_positive(self):
        circuit = build_grover_circuit(3, "101", 2)
        assert circuit.depth() > 0

    def test_circuit_qubit_count(self):
        for n in range(2, 5):
            target = "1" * n
            circuit = build_grover_circuit(n, target, 1)
            assert circuit.num_qubits == n


# ── Simulation ────────────────────────────────────────────────
class TestRunGroverSimulation:
    """
    These tests run real Qiskit simulations.
    The target state should dominate the probability distribution.
    """

    @pytest.mark.parametrize("num_qubits,target_state", [
        (2, "01"),
        (2, "11"),
        (3, "101"),
        (3, "010"),
        (4, "1001"),
    ])
    def test_target_dominates(self, num_qubits, target_state):
        result = run_grover_simulation(num_qubits, target_state, num_shots=2048)
        target_prob = result["probabilities"][target_state]
        # Target should have significantly higher probability than uniform (1/N)
        uniform = 1.0 / (2 ** num_qubits)
        assert target_prob > uniform * 3, (
            f"Target prob {target_prob:.3f} not much higher than uniform {uniform:.3f}"
        )

    def test_probabilities_sum_to_one(self):
        result = run_grover_simulation(3, "110", num_shots=1024)
        total = sum(result["probabilities"].values())
        assert abs(total - 1.0) < 0.02  # Allow for rounding

    def test_all_states_present(self):
        result = run_grover_simulation(3, "100", num_shots=1024)
        expected_states = {format(i, "03b") for i in range(8)}
        assert set(result["probabilities"].keys()) == expected_states

    def test_returns_correct_iterations(self):
        result = run_grover_simulation(3, "001", num_shots=1024)
        assert result["iterations"] == optimal_iterations(3)

    def test_circuit_depth_returned(self):
        result = run_grover_simulation(3, "111", num_shots=1024)
        assert result["circuit_depth"] > 0

    def test_high_success_probability_3_qubits(self):
        """3-qubit Grover should achieve ~97% success rate."""
        result = run_grover_simulation(3, "101", num_shots=4096)
        target_prob = result["probabilities"]["101"]
        assert target_prob > 0.85, f"Expected >85% success, got {target_prob:.2%}"


# ── Algorithm Steps ───────────────────────────────────────────
class TestGetAlgorithmSteps:
    def test_returns_five_steps(self):
        steps = get_algorithm_steps(3, "101")
        assert len(steps) == 5

    def test_steps_have_required_fields(self):
        steps = get_algorithm_steps(3, "101")
        required = {"step", "title", "description", "math", "gate"}
        for step in steps:
            assert required.issubset(step.keys())

    def test_step_numbers_sequential(self):
        steps = get_algorithm_steps(4, "1010")
        assert [s["step"] for s in steps] == [1, 2, 3, 4, 5]
