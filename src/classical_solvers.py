"""
Classical Solvers for Load Balancing QUBO
Implements baseline algorithms for comparison:
1. Greedy Assignment
2. Simulated Annealing (D-Wave Ocean SDK)
3. Random Assignment (for lower bound)
"""

import numpy as np
from typing import Dict, Tuple, List
import time
from collections import defaultdict


class GreedySolver:
    """
    Greedy heuristic for load balancing.
    Assigns each task to the node with minimum current utilization.
    """
    
    def __init__(self, n_nodes: int, n_tasks: int, 
                 task_loads: np.ndarray, node_capacities: np.ndarray):
        """
        Initialize greedy solver.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks
            task_loads: Array of task loads
            node_capacities: Array of node capacities
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.task_loads = np.array(task_loads)
        self.node_capacities = np.array(node_capacities)
    
    def solve(self, minimize_variance: bool = True) -> Tuple[np.ndarray, Dict]:
        """
        Solve using greedy assignment strategy.
        
        Args:
            minimize_variance: If True, assign to node with min utilization
                             If False, assign to first available node
        
        Returns:
            Tuple of (assignment_matrix, metadata)
        """
        start_time = time.time()
        
        assignment = np.zeros((self.n_nodes, self.n_tasks), dtype=int)
        node_loads = np.zeros(self.n_nodes)
        
        # Sort tasks by load (descending) for better greedy performance
        task_order = np.argsort(-self.task_loads)
        
        for task_idx in task_order:
            task_load = self.task_loads[task_idx]
            
            if minimize_variance:
                # Assign to node with minimum current utilization
                utilizations = node_loads / self.node_capacities
                best_node = np.argmin(utilizations)
            else:
                # Simple round-robin
                best_node = task_idx % self.n_nodes
            
            assignment[best_node, task_idx] = 1
            node_loads[best_node] += task_load
        
        solve_time = time.time() - start_time
        
        metadata = {
            'solver': 'Greedy',
            'solve_time': solve_time,
            'strategy': 'min_variance' if minimize_variance else 'round_robin',
            'node_loads': node_loads.tolist()
        }
        
        return assignment, metadata


class RandomSolver:
    """
    Random assignment baseline (lower bound on performance).
    """
    
    def __init__(self, n_nodes: int, n_tasks: int, 
                 task_loads: np.ndarray, node_capacities: np.ndarray,
                 seed: int = 42):
        """
        Initialize random solver.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks
            task_loads: Array of task loads
            node_capacities: Array of node capacities
            seed: Random seed
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.task_loads = np.array(task_loads)
        self.node_capacities = np.array(node_capacities)
        self.seed = seed
    
    def solve(self) -> Tuple[np.ndarray, Dict]:
        """
        Solve using random assignment.
        
        Returns:
            Tuple of (assignment_matrix, metadata)
        """
        start_time = time.time()
        np.random.seed(self.seed)
        
        assignment = np.zeros((self.n_nodes, self.n_tasks), dtype=int)
        
        for task_idx in range(self.n_tasks):
            # Randomly assign to a node
            node = np.random.randint(0, self.n_nodes)
            assignment[node, task_idx] = 1
        
        solve_time = time.time() - start_time
        
        metadata = {
            'solver': 'Random',
            'solve_time': solve_time,
            'seed': self.seed
        }
        
        return assignment, metadata


class SimulatedAnnealingSolver:
    """
    Simulated Annealing solver using D-Wave Ocean SDK.
    """
    
    def __init__(self, qubo_dict: Dict[Tuple[int, int], float], 
                 offset: float = 0.0,
                 num_reads: int = 100,
                 seed: int = 42):
        """
        Initialize SA solver.
        
        Args:
            qubo_dict: QUBO dictionary {(i, j): coefficient}
            offset: Constant offset
            num_reads: Number of annealing runs
            seed: Random seed
        """
        self.qubo_dict = qubo_dict
        self.offset = offset
        self.num_reads = num_reads
        self.seed = seed
    
    def solve(self) -> Tuple[Dict[int, int], Dict]:
        """
        Solve QUBO using simulated annealing.
        
        Returns:
            Tuple of (solution_dict, metadata)
        """
        try:
            from dwave.samplers import SimulatedAnnealingSampler
        except ImportError:
            raise ImportError("dwave-ocean-sdk required for SA solver. Install: pip install dwave-ocean-sdk")
        
        start_time = time.time()
        
        # Create sampler
        sampler = SimulatedAnnealingSampler()
        
        # Sample from QUBO
        response = sampler.sample_qubo(
            self.qubo_dict,
            num_reads=self.num_reads,
            seed=self.seed
        )
        
        solve_time = time.time() - start_time
        
        # Get best solution
        best_sample = response.first.sample
        best_energy = response.first.energy + self.offset
        
        metadata = {
            'solver': 'Simulated Annealing',
            'solve_time': solve_time,
            'num_reads': self.num_reads,
            'energy': best_energy,
            'all_energies': [s.energy + self.offset for s in response.data(['sample', 'energy'])],
            'num_unique_solutions': len(set(response.record.energy))
        }
        
        return best_sample, metadata


class NaiveSolver:
    """
    Naive solver that tries simple assignment patterns.
    Useful for small problem instances to verify correctness.
    """
    
    def __init__(self, n_nodes: int, n_tasks: int,
                 task_loads: np.ndarray, node_capacities: np.ndarray):
        """
        Initialize naive solver.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks
            task_loads: Array of task loads
            node_capacities: Array of node capacities
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.task_loads = np.array(task_loads)
        self.node_capacities = np.array(node_capacities)
    
    def solve_balanced(self) -> Tuple[np.ndarray, Dict]:
        """
        Try to create perfectly balanced assignment (if possible).
        
        Returns:
            Tuple of (assignment_matrix, metadata)
        """
        start_time = time.time()
        
        assignment = np.zeros((self.n_nodes, self.n_tasks), dtype=int)
        
        # Sort tasks and nodes for better balance
        task_order = np.argsort(-self.task_loads)
        
        # Assign tasks in round-robin to balance load
        for idx, task_idx in enumerate(task_order):
            node = idx % self.n_nodes
            assignment[node, task_idx] = 1
        
        solve_time = time.time() - start_time
        
        metadata = {
            'solver': 'Naive Balanced',
            'solve_time': solve_time,
            'strategy': 'round_robin_sorted'
        }
        
        return assignment, metadata


def compare_classical_solvers(n_nodes: int, n_tasks: int,
                              task_loads: np.ndarray,
                              node_capacities: np.ndarray,
                              qubo_dict: Dict = None,
                              offset: float = 0.0) -> Dict[str, Tuple]:
    """
    Run all classical solvers and compare results.
    
    Args:
        n_nodes: Number of nodes
        n_tasks: Number of tasks
        task_loads: Task loads
        node_capacities: Node capacities
        qubo_dict: QUBO dictionary (for SA solver)
        offset: QUBO offset
    
    Returns:
        Dictionary mapping solver name to (assignment, metadata)
    """
    results = {}
    
    # Greedy solver
    print("Running Greedy solver...")
    greedy = GreedySolver(n_nodes, n_tasks, task_loads, node_capacities)
    results['greedy'] = greedy.solve(minimize_variance=True)
    
    # Random solver
    print("Running Random solver...")
    random_solver = RandomSolver(n_nodes, n_tasks, task_loads, node_capacities)
    results['random'] = random_solver.solve()
    
    # Naive balanced solver
    print("Running Naive Balanced solver...")
    naive = NaiveSolver(n_nodes, n_tasks, task_loads, node_capacities)
    results['naive'] = naive.solve_balanced()
    
    # Simulated Annealing (if QUBO provided)
    if qubo_dict is not None:
        print("Running Simulated Annealing solver...")
        try:
            sa = SimulatedAnnealingSolver(qubo_dict, offset, num_reads=100)
            solution_dict, metadata = sa.solve()
            
            # Convert solution dict to assignment matrix
            assignment = np.zeros((n_nodes, n_tasks), dtype=int)
            for var_idx, value in solution_dict.items():
                if value == 1:
                    node_i = var_idx // n_tasks
                    task_j = var_idx % n_tasks
                    assignment[node_i, task_j] = 1
            
            results['simulated_annealing'] = (assignment, metadata)
        except ImportError as e:
            print(f"Skipping SA solver: {e}")
    
    return results


if __name__ == "__main__":
    # Example usage
    n_nodes = 5
    n_tasks = 10
    task_loads = np.random.randint(1, 5, size=n_tasks)
    node_capacities = np.array([15, 12, 18, 14, 16])
    
    print("=== Classical Solver Comparison ===")
    print(f"Nodes: {n_nodes}, Tasks: {n_tasks}")
    print(f"Task loads: {task_loads}")
    print(f"Node capacities: {node_capacities}\n")
    
    results = compare_classical_solvers(n_nodes, n_tasks, task_loads, node_capacities)
    
    for solver_name, (assignment, metadata) in results.items():
        print(f"\n{solver_name.upper()}:")
        print(f"  Time: {metadata['solve_time']:.4f}s")
        print(f"  Assignment:\n{assignment}")
        
        # Calculate utilization
        node_loads = assignment @ task_loads
        utilizations = node_loads / node_capacities
        print(f"  Node loads: {node_loads}")
        print(f"  Utilizations: {utilizations}")
        print(f"  Std dev: {np.std(utilizations):.4f}")
