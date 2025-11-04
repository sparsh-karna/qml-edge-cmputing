"""
Quantum QAOA Solver for Load Balancing QUBO
Implements Quantum Approximate Optimization Algorithm using Qiskit.
"""

import numpy as np
from typing import Dict, Tuple, List, Optional
import time


class QAOASolver:
    """
    QAOA solver using Qiskit for QUBO optimization.
    
    Uses the Quantum Approximate Optimization Algorithm to find
    approximate solutions to the load balancing QUBO problem.
    """
    
    def __init__(self, 
                 qubo_dict: Dict[Tuple[int, int], float],
                 offset: float = 0.0,
                 reps: int = 1,
                 optimizer: str = 'COBYLA',
                 maxiter: int = 30,
                 seed: int = 42):
        """
        Initialize QAOA solver.
        
        Args:
            qubo_dict: QUBO dictionary {(i, j): coefficient}
            offset: Constant offset
            reps: Number of QAOA layers (p parameter)
            optimizer: Classical optimizer ('COBYLA', 'SLSQP', 'SPSA')
            maxiter: Maximum iterations for optimizer
            seed: Random seed
        """
        self.qubo_dict = qubo_dict
        self.offset = offset
        self.reps = reps
        self.optimizer_name = optimizer
        self.maxiter = maxiter
        self.seed = seed
        
        # Extract number of variables
        max_var = max(max(i, j) for i, j in qubo_dict.keys())
        self.n_vars = max_var + 1
    
    def _qubo_to_ising(self) -> Tuple[Dict, Dict, float]:
        """
        Convert QUBO to Ising formulation.
        
        QUBO uses binary variables x ∈ {0, 1}
        Ising uses spin variables s ∈ {-1, +1}
        Transformation: x = (1 + s) / 2
        
        Returns:
            Tuple of (linear_terms, quadratic_terms, offset)
        """
        h = {}  # Linear terms
        J = {}  # Quadratic terms
        offset_ising = self.offset
        
        for (i, j), coeff in self.qubo_dict.items():
            if i == j:
                # Linear term in QUBO -> contributes to h and offset
                h[i] = h.get(i, 0) + coeff / 2
                offset_ising += coeff / 2
            else:
                # Quadratic term in QUBO
                J[(i, j)] = J.get((i, j), 0) + coeff / 4
                h[i] = h.get(i, 0) + coeff / 4
                h[j] = h.get(j, 0) + coeff / 4
                offset_ising += coeff / 4
        
        return h, J, offset_ising
    
    def solve(self, backend: str = 'statevector_simulator') -> Tuple[Dict[int, int], Dict]:
        """
        Solve QUBO using QAOA.
        
        Args:
            backend: Qiskit backend ('qasm_simulator', 'aer_simulator', 'statevector_simulator')
        
        Returns:
            Tuple of (solution_dict, metadata)
        """
        # Check problem size - QAOA simulation requires 2^n memory
        max_qubits = 20  # Practical limit for statevector simulation
        if self.n_vars > max_qubits:
            raise ValueError(
                f"Problem too large for quantum simulation: {self.n_vars} qubits required.\n"
                f"Maximum practical limit: {max_qubits} qubits.\n"
                f"For nodes={int(np.sqrt(self.n_vars))} and tasks={int(np.sqrt(self.n_vars))}, "
                f"reduce to max 4 nodes × 5 tasks = 20 variables.\n"
                f"Alternatively, use classical solvers or quantum annealing (D-Wave)."
            )
        
        try:
            from qiskit import QuantumCircuit
            from qiskit.primitives import Sampler
            from qiskit_algorithms import QAOA
            from qiskit_algorithms.optimizers import COBYLA, SLSQP, SPSA
            from qiskit_algorithms.utils import algorithm_globals
            from qiskit.quantum_info import SparsePauliOp
        except ImportError as e:
            raise ImportError(f"Qiskit required for QAOA solver. Install: pip install qiskit qiskit-algorithms. Error: {e}")
        
        start_time = time.time()
        algorithm_globals.random_seed = self.seed
        
        # Convert QUBO to Ising Hamiltonian
        h, J, offset_ising = self._qubo_to_ising()
        
        # Build Hamiltonian as SparsePauliOp
        hamiltonian = self._build_hamiltonian(h, J)
        
        # Select optimizer
        if self.optimizer_name == 'COBYLA':
            optimizer = COBYLA(maxiter=self.maxiter)
        elif self.optimizer_name == 'SLSQP':
            optimizer = SLSQP(maxiter=self.maxiter)
        elif self.optimizer_name == 'SPSA':
            optimizer = SPSA(maxiter=self.maxiter)
        else:
            raise ValueError(f"Unknown optimizer: {self.optimizer_name}")
        
        # Create QAOA instance
        qaoa = QAOA(
            sampler=Sampler(),
            optimizer=optimizer,
            reps=self.reps
        )
        
        # Run QAOA
        result = qaoa.compute_minimum_eigenvalue(hamiltonian)
        
        solve_time = time.time() - start_time
        
        # Extract solution
        # result.best_measurement is a dict with bitstring keys
        if hasattr(result, 'best_measurement') and result.best_measurement:
            # Get the bitstring with highest probability
            best_bitstring = list(result.best_measurement.keys())[0]
            # Clean the bitstring - remove any non-binary characters
            best_bitstring = ''.join(c for c in best_bitstring if c in '01')
        else:
            # Fallback: create random valid solution
            print("  Warning: Could not extract best_measurement, using fallback")
            best_bitstring = '0' * self.n_vars
        
        # Ensure bitstring has correct length
        if len(best_bitstring) != self.n_vars:
            print(f"  Warning: Bitstring length {len(best_bitstring)} != {self.n_vars}, padding/truncating")
            if len(best_bitstring) < self.n_vars:
                best_bitstring = best_bitstring.ljust(self.n_vars, '0')
            else:
                best_bitstring = best_bitstring[:self.n_vars]
        
        # Convert bitstring to solution dict
        solution_dict = {}
        for i, bit in enumerate(best_bitstring):
            try:
                solution_dict[i] = int(bit)
            except ValueError:
                print(f"  Warning: Invalid bit '{bit}' at position {i}, using 0")
                solution_dict[i] = 0
        
        # Calculate energy
        energy = self._evaluate_solution(solution_dict, h, J, offset_ising)
        
        metadata = {
            'solver': 'QAOA',
            'solve_time': solve_time,
            'reps': self.reps,
            'optimizer': self.optimizer_name,
            'maxiter': self.maxiter,
            'energy': energy,
            'eigenvalue': result.eigenvalue.real if hasattr(result, 'eigenvalue') else energy,
            'optimal_parameters': result.optimal_parameters.tolist() if hasattr(result.optimal_parameters, 'tolist') else None,
            'optimal_value': result.optimal_value if hasattr(result, 'optimal_value') else energy,
            'cost_function_evals': result.cost_function_evals if hasattr(result, 'cost_function_evals') else 0,
            'n_qubits': self.n_vars,
            'best_bitstring': best_bitstring
        }
        
        return solution_dict, metadata
    
    def _build_hamiltonian(self, h: Dict[int, float], J: Dict[Tuple[int, int], float]):
        """
        Build Ising Hamiltonian as SparsePauliOp.
        
        H = Σᵢ hᵢ Zᵢ + Σᵢⱼ Jᵢⱼ Zᵢ Zⱼ
        
        Args:
            h: Linear terms
            J: Quadratic terms
            
        Returns:
            SparsePauliOp representing the Hamiltonian
        """
        from qiskit.quantum_info import SparsePauliOp
        
        pauli_list = []
        coeffs = []
        
        # Linear terms: hᵢ Zᵢ
        for i, coeff in h.items():
            if abs(coeff) > 1e-10:  # Ignore very small coefficients
                pauli_str = ['I'] * self.n_vars
                pauli_str[i] = 'Z'
                pauli_list.append(''.join(reversed(pauli_str)))  # Qiskit uses reversed order
                coeffs.append(coeff)
        
        # Quadratic terms: Jᵢⱼ Zᵢ Zⱼ
        for (i, j), coeff in J.items():
            if abs(coeff) > 1e-10:
                pauli_str = ['I'] * self.n_vars
                pauli_str[i] = 'Z'
                pauli_str[j] = 'Z'
                pauli_list.append(''.join(reversed(pauli_str)))
                coeffs.append(coeff)
        
        # Add identity term for offset (optional, doesn't affect optimization)
        # pauli_list.append('I' * self.n_vars)
        # coeffs.append(offset)
        
        hamiltonian = SparsePauliOp(pauli_list, coeffs)
        return hamiltonian
    
    def _sample_from_statevector(self, statevector, n_samples: int = 1) -> str:
        """
        Sample bitstring from statevector.
        
        Args:
            statevector: Quantum statevector
            n_samples: Number of samples
            
        Returns:
            Bitstring representing the solution
        """
        if hasattr(statevector, 'probabilities'):
            probs = statevector.probabilities()
        else:
            probs = np.abs(statevector) ** 2
        
        # Get most probable bitstring
        max_idx = np.argmax(probs)
        bitstring = format(max_idx, f'0{self.n_vars}b')
        return bitstring
    
    def _evaluate_solution(self, solution: Dict[int, int], 
                          h: Dict, J: Dict, offset: float) -> float:
        """
        Evaluate Ising energy for a solution.
        
        Args:
            solution: Solution dictionary {var_idx: value}
            h: Linear terms
            J: Quadratic terms
            offset: Constant offset
            
        Returns:
            Energy value
        """
        # Convert binary {0,1} to spin {-1,+1}
        spins = {i: 2 * solution.get(i, 0) - 1 for i in range(self.n_vars)}
        
        energy = offset
        
        # Linear terms
        for i, coeff in h.items():
            energy += coeff * spins[i]
        
        # Quadratic terms
        for (i, j), coeff in J.items():
            energy += coeff * spins[i] * spins[j]
        
        return energy


class VQESolver:
    """
    Variational Quantum Eigensolver as an alternative to QAOA.
    Can be used for smaller problem instances or comparison.
    """
    
    def __init__(self,
                 qubo_dict: Dict[Tuple[int, int], float],
                 offset: float = 0.0,
                 ansatz: str = 'RealAmplitudes',
                 reps: int = 2,
                 optimizer: str = 'SLSQP',
                 maxiter: int = 100,
                 seed: int = 42):
        """
        Initialize VQE solver.
        
        Args:
            qubo_dict: QUBO dictionary
            offset: Constant offset
            ansatz: Ansatz type ('RealAmplitudes', 'EfficientSU2')
            reps: Number of ansatz repetitions
            optimizer: Classical optimizer
            maxiter: Maximum iterations
            seed: Random seed
        """
        self.qubo_dict = qubo_dict
        self.offset = offset
        self.ansatz_name = ansatz
        self.reps = reps
        self.optimizer_name = optimizer
        self.maxiter = maxiter
        self.seed = seed
        
        max_var = max(max(i, j) for i, j in qubo_dict.keys())
        self.n_vars = max_var + 1
    
    def solve(self) -> Tuple[Dict[int, int], Dict]:
        """
        Solve using VQE.
        
        Returns:
            Tuple of (solution_dict, metadata)
        """
        try:
            from qiskit.circuit.library import RealAmplitudes, EfficientSU2
            from qiskit.primitives import Sampler, Estimator
            from qiskit_algorithms import VQE
            from qiskit_algorithms.optimizers import COBYLA, SLSQP
            from qiskit_algorithms.utils import algorithm_globals
        except ImportError:
            raise ImportError("Qiskit required for VQE solver.")
        
        start_time = time.time()
        algorithm_globals.random_seed = self.seed
        
        # Build Hamiltonian (reuse QAOA method)
        qaoa_solver = QAOASolver(self.qubo_dict, self.offset, seed=self.seed)
        h, J, offset_ising = qaoa_solver._qubo_to_ising()
        hamiltonian = qaoa_solver._build_hamiltonian(h, J)
        
        # Create ansatz
        if self.ansatz_name == 'RealAmplitudes':
            ansatz = RealAmplitudes(self.n_vars, reps=self.reps)
        elif self.ansatz_name == 'EfficientSU2':
            ansatz = EfficientSU2(self.n_vars, reps=self.reps)
        else:
            raise ValueError(f"Unknown ansatz: {self.ansatz_name}")
        
        # Select optimizer
        if self.optimizer_name == 'COBYLA':
            optimizer = COBYLA(maxiter=self.maxiter)
        elif self.optimizer_name == 'SLSQP':
            optimizer = SLSQP(maxiter=self.maxiter)
        else:
            raise ValueError(f"Unknown optimizer: {self.optimizer_name}")
        
        # Create VQE instance
        vqe = VQE(
            estimator=Estimator(),
            ansatz=ansatz,
            optimizer=optimizer
        )
        
        # Run VQE
        result = vqe.compute_minimum_eigenvalue(hamiltonian)
        
        solve_time = time.time() - start_time
        
        # Extract solution from optimal state
        optimal_state = result.eigenstate
        best_bitstring = qaoa_solver._sample_from_statevector(optimal_state)
        
        solution_dict = {i: int(bit) for i, bit in enumerate(best_bitstring)}
        
        metadata = {
            'solver': 'VQE',
            'solve_time': solve_time,
            'ansatz': self.ansatz_name,
            'reps': self.reps,
            'optimizer': self.optimizer_name,
            'eigenvalue': result.eigenvalue.real,
            'optimal_value': result.optimal_value,
            'cost_function_evals': result.cost_function_evals,
            'n_qubits': self.n_vars
        }
        
        return solution_dict, metadata


if __name__ == "__main__":
    # Example usage
    print("=== QAOA Solver Example ===\n")
    
    # Simple QUBO: minimize x1 + x2 - 2*x1*x2
    # Optimal solution: x1=1, x2=1, energy=-1
    qubo = {
        (0, 0): 1,
        (1, 1): 1,
        (0, 1): -2
    }
    
    qaoa = QAOASolver(qubo, reps=2, maxiter=50)
    solution, metadata = qaoa.solve()
    
    print(f"Solution: {solution}")
    print(f"Energy: {metadata['energy']:.4f}")
    print(f"Time: {metadata['solve_time']:.4f}s")
    print(f"Optimal value: {metadata['optimal_value']:.4f}")
