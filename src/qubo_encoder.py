"""
QUBO Encoder for Load Balancing Problem
Converts the edge computing load balancing problem into QUBO formulation:
- Objective: Minimize load imbalance across nodes
- Constraints: Each task assigned to exactly one node
- Edge costs: Inter-node communication penalties
"""

import numpy as np
from typing import Dict, Tuple, List
import networkx as nx


class QUBOEncoder:
    """
    Encode load balancing problem as Quadratic Unconstrained Binary Optimization (QUBO).
    
    Mathematical formulation:
    f(x) = Σᵢ ((Σⱼ Lⱼxᵢⱼ / Cᵢ) - U_avg)² + α Σ_{(i,k)∈E} wᵢₖ|Uᵢ - Uₖ| + β Σⱼ (1 - Σᵢ xᵢⱼ)²
    
    where:
    - xᵢⱼ: binary variable (1 if task j assigned to node i)
    - Lⱼ: load of task j
    - Cᵢ: capacity of node i
    - Uᵢ: utilization of node i
    - wᵢₖ: edge weight between nodes i and k
    - α: edge cost weight
    - β: constraint penalty weight
    """
    
    def __init__(self, 
                 n_nodes: int,
                 n_tasks: int,
                 task_loads: np.ndarray,
                 node_capacities: Dict[int, int],
                 graph: nx.Graph = None,
                 alpha: float = 0.1,
                 beta: float = 2.0,
                 gamma: float = 1.0):
        """
        Initialize QUBO encoder.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks
            task_loads: Array of task loads
            node_capacities: Dictionary of node capacities
            graph: NetworkX graph for edge costs (optional)
            alpha: Edge cost weight
            beta: Constraint penalty weight
            gamma: Load variance scaling factor
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.task_loads = np.array(task_loads)
        self.node_capacities = np.array([node_capacities[i] for i in range(n_nodes)])
        self.graph = graph
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        
        # Total number of binary variables: n_nodes * n_tasks
        self.n_vars = n_nodes * n_tasks
        
    def _get_var_index(self, node_i: int, task_j: int) -> int:
        """
        Convert (node, task) pair to linear variable index.
        
        Args:
            node_i: Node index
            task_j: Task index
            
        Returns:
            Linear index for variable x[i][j]
        """
        return node_i * self.n_tasks + task_j
    
    def _decode_var_index(self, idx: int) -> Tuple[int, int]:
        """
        Convert linear variable index back to (node, task) pair.
        
        Args:
            idx: Linear variable index
            
        Returns:
            Tuple of (node_index, task_index)
        """
        node_i = idx // self.n_tasks
        task_j = idx % self.n_tasks
        return node_i, task_j
    
    def encode_qubo(self) -> Tuple[Dict[Tuple[int, int], float], float]:
        """
        Encode the complete QUBO problem.
        
        Returns:
            Tuple of (Q_dict, offset) where:
            - Q_dict: QUBO matrix as dictionary {(i,j): coefficient}
            - offset: Constant offset term
        """
        Q = {}
        offset = 0.0
        
        # Part 1: Load imbalance objective
        Q_imbalance, offset_imbalance = self._encode_load_imbalance()
        Q = self._merge_qubo_dicts(Q, Q_imbalance)
        offset += offset_imbalance
        
        # Part 2: Constraint penalties (each task assigned exactly once)
        Q_constraints, offset_constraints = self._encode_constraints()
        Q = self._merge_qubo_dicts(Q, Q_constraints)
        offset += offset_constraints
        
        # Part 3: Edge communication costs (if graph provided)
        if self.graph is not None:
            Q_edges, offset_edges = self._encode_edge_costs()
            Q = self._merge_qubo_dicts(Q, Q_edges)
            offset += offset_edges
        
        return Q, offset
    
    def _encode_load_imbalance(self) -> Tuple[Dict[Tuple[int, int], float], float]:
        """
        Encode load imbalance term: Σᵢ ((Σⱼ Lⱼxᵢⱼ / Cᵢ) - U_avg)²
        
        Returns:
            Tuple of (Q_dict, offset)
        """
        Q = {}
        
        # Average utilization target
        total_load = np.sum(self.task_loads)
        total_capacity = np.sum(self.node_capacities)
        U_avg = total_load / total_capacity
        
        # Expand the squared term for each node
        for i in range(self.n_nodes):
            C_i = self.node_capacities[i]
            
            # Quadratic terms: (Lⱼ/Cᵢ) * (Lₖ/Cᵢ) * xᵢⱼ * xᵢₖ
            for j in range(self.n_tasks):
                for k in range(self.n_tasks):
                    idx_j = self._get_var_index(i, j)
                    idx_k = self._get_var_index(i, k)
                    
                    coeff = self.gamma * (self.task_loads[j] * self.task_loads[k]) / (C_i ** 2)
                    
                    if j == k:
                        # Diagonal term: also includes linear part
                        linear_term = -2 * U_avg * self.task_loads[j] / C_i
                        Q[(idx_j, idx_j)] = Q.get((idx_j, idx_j), 0) + coeff + linear_term
                    else:
                        # Off-diagonal term
                        key = tuple(sorted([idx_j, idx_k]))
                        Q[key] = Q.get(key, 0) + coeff
        
        # Offset from U_avg² term
        offset = self.gamma * self.n_nodes * (U_avg ** 2)
        
        return Q, offset
    
    def _encode_constraints(self) -> Tuple[Dict[Tuple[int, int], float], float]:
        """
        Encode constraint penalties: β Σⱼ (1 - Σᵢ xᵢⱼ)²
        
        Ensures each task is assigned to exactly one node.
        
        Returns:
            Tuple of (Q_dict, offset)
        """
        Q = {}
        
        for j in range(self.n_tasks):
            # Expand (1 - Σᵢ xᵢⱼ)² = 1 - 2Σᵢ xᵢⱼ + (Σᵢ xᵢⱼ)²
            
            # Linear terms: -2β xᵢⱼ
            for i in range(self.n_nodes):
                idx = self._get_var_index(i, j)
                Q[(idx, idx)] = Q.get((idx, idx), 0) - 2 * self.beta
            
            # Quadratic terms: β xᵢⱼ xₖⱼ (for i ≠ k)
            for i in range(self.n_nodes):
                for k in range(self.n_nodes):
                    idx_i = self._get_var_index(i, j)
                    idx_k = self._get_var_index(k, j)
                    
                    if i == k:
                        # Diagonal contribution
                        Q[(idx_i, idx_i)] = Q.get((idx_i, idx_i), 0) + self.beta
                    else:
                        # Off-diagonal
                        key = tuple(sorted([idx_i, idx_k]))
                        Q[key] = Q.get(key, 0) + self.beta
        
        # Offset from constant term
        offset = self.beta * self.n_tasks
        
        return Q, offset
    
    def _encode_edge_costs(self) -> Tuple[Dict[Tuple[int, int], float], float]:
        """
        Encode edge communication costs: α Σ_{(i,k)∈E} wᵢₖ|Uᵢ - Uₖ|
        
        Penalizes load imbalance between connected nodes.
        Approximation: |Uᵢ - Uₖ| ≈ (Uᵢ - Uₖ)² for small differences
        
        Returns:
            Tuple of (Q_dict, offset)
        """
        Q = {}
        
        for (i, k) in self.graph.edges():
            w_ik = self.graph[i][k].get('weight', 1.0)
            C_i = self.node_capacities[i]
            C_k = self.node_capacities[k]
            
            # Approximate |Uᵢ - Uₖ|² = (Σⱼ Lⱼxᵢⱼ/Cᵢ - Σⱼ Lⱼxₖⱼ/Cₖ)²
            for j1 in range(self.n_tasks):
                for j2 in range(self.n_tasks):
                    idx_ij1 = self._get_var_index(i, j1)
                    idx_kj2 = self._get_var_index(k, j2)
                    
                    # Terms from expansion
                    coeff_ii = self.alpha * w_ik * (self.task_loads[j1] * self.task_loads[j2]) / (C_i ** 2)
                    coeff_kk = self.alpha * w_ik * (self.task_loads[j1] * self.task_loads[j2]) / (C_k ** 2)
                    coeff_ik = -2 * self.alpha * w_ik * (self.task_loads[j1] * self.task_loads[j2]) / (C_i * C_k)
                    
                    # Add to Q matrix
                    if j1 == j2:
                        Q[(idx_ij1, idx_ij1)] = Q.get((idx_ij1, idx_ij1), 0) + coeff_ii
                        Q[(idx_kj2, idx_kj2)] = Q.get((idx_kj2, idx_kj2), 0) + coeff_kk
                    
                    key_ik = tuple(sorted([idx_ij1, idx_kj2]))
                    Q[key_ik] = Q.get(key_ik, 0) + coeff_ik
        
        return Q, 0.0
    
    @staticmethod
    def _merge_qubo_dicts(Q1: Dict, Q2: Dict) -> Dict:
        """
        Merge two QUBO dictionaries by summing coefficients.
        
        Args:
            Q1: First QUBO dictionary
            Q2: Second QUBO dictionary
            
        Returns:
            Merged QUBO dictionary
        """
        Q_merged = Q1.copy()
        for key, val in Q2.items():
            Q_merged[key] = Q_merged.get(key, 0) + val
        return Q_merged
    
    def decode_solution(self, solution: Dict[int, int]) -> np.ndarray:
        """
        Decode binary solution into assignment matrix.
        
        Args:
            solution: Dictionary mapping variable index to binary value
            
        Returns:
            Assignment matrix of shape (n_nodes, n_tasks)
        """
        assignment = np.zeros((self.n_nodes, self.n_tasks), dtype=int)
        
        for var_idx, value in solution.items():
            if value == 1:
                node_i, task_j = self._decode_var_index(var_idx)
                assignment[node_i, task_j] = 1
        
        return assignment
    
    def evaluate_solution(self, assignment: np.ndarray) -> Dict[str, float]:
        """
        Evaluate the quality of a solution assignment.
        
        Args:
            assignment: Assignment matrix (n_nodes x n_tasks)
            
        Returns:
            Dictionary with evaluation metrics
        """
        # Calculate node utilizations
        node_loads = assignment @ self.task_loads  # Matrix multiplication
        utilizations = node_loads / self.node_capacities
        
        # Calculate metrics
        avg_util = np.mean(utilizations)
        load_imbalance = np.sum((utilizations - avg_util) ** 2)
        
        # Check constraint satisfaction
        tasks_per_node = np.sum(assignment, axis=0)
        feasible = np.all(tasks_per_node == 1)
        
        # Edge costs (if graph available)
        edge_cost = 0.0
        if self.graph is not None:
            for (i, k) in self.graph.edges():
                w_ik = self.graph[i][k].get('weight', 1.0)
                edge_cost += w_ik * abs(utilizations[i] - utilizations[k])
        
        # Total objective
        total_cost = (self.gamma * load_imbalance + 
                     self.alpha * edge_cost + 
                     self.beta * np.sum((tasks_per_node - 1) ** 2))
        
        return {
            'total_cost': total_cost,
            'load_imbalance': load_imbalance,
            'edge_cost': edge_cost,
            'avg_utilization': avg_util,
            'max_utilization': np.max(utilizations),
            'min_utilization': np.min(utilizations),
            'std_utilization': np.std(utilizations),
            'feasible': feasible,
            'constraint_violations': np.sum(np.abs(tasks_per_node - 1)),
            'node_loads': node_loads.tolist(),
            'utilizations': utilizations.tolist()
        }
    
    def get_qubo_stats(self) -> Dict:
        """
        Get statistics about the QUBO formulation.
        
        Returns:
            Dictionary with QUBO statistics
        """
        Q, offset = self.encode_qubo()
        
        return {
            'n_variables': self.n_vars,
            'n_qubo_terms': len(Q),
            'n_linear_terms': sum(1 for (i, j) in Q.keys() if i == j),
            'n_quadratic_terms': sum(1 for (i, j) in Q.keys() if i != j),
            'offset': offset,
            'alpha': self.alpha,
            'beta': self.beta,
            'gamma': self.gamma,
            'density': len(Q) / (self.n_vars * (self.n_vars + 1) / 2)
        }


if __name__ == "__main__":
    # Example usage
    n_nodes = 5
    n_tasks = 10
    task_loads = np.random.randint(1, 5, size=n_tasks)
    node_capacities = {i: np.random.randint(10, 20) for i in range(n_nodes)}
    
    encoder = QUBOEncoder(n_nodes, n_tasks, task_loads, node_capacities)
    Q, offset = encoder.encode_qubo()
    
    stats = encoder.get_qubo_stats()
    print("\n=== QUBO Encoding Statistics ===")
    for key, value in stats.items():
        print(f"{key}: {value}")
