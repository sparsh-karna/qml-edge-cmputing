"""
Visualization Module for Load Balancing Results
Creates plots for:
1. Network topology
2. Load distribution across nodes
3. Performance comparison (classical vs quantum)
4. Energy convergence
5. Utilization heatmaps
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional
import networkx as nx
import os


# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class LoadBalancingVisualizer:
    """Visualization tools for load balancing analysis."""
    
    def __init__(self, output_dir: str = 'results/plots'):
        """
        Initialize visualizer.
        
        Args:
            output_dir: Directory to save plots
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def plot_network_topology(self, 
                             graph: nx.Graph,
                             assignment: Optional[np.ndarray] = None,
                             node_capacities: Optional[Dict] = None,
                             save_name: str = 'network_topology.png'):
        """
        Visualize edge network topology.
        
        Args:
            graph: NetworkX graph
            assignment: Assignment matrix (optional, for coloring)
            node_capacities: Node capacities for sizing
            save_name: Filename to save plot
        """
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Get positions
        pos = nx.get_node_attributes(graph, 'pos')
        
        # Calculate node sizes based on capacity
        if node_capacities is not None:
            node_sizes = [node_capacities[n] * 50 for n in graph.nodes()]
        else:
            node_sizes = [300] * graph.number_of_nodes()
        
        # Calculate node colors based on load (if assignment provided)
        if assignment is not None:
            task_loads = np.sum(assignment, axis=1)  # Tasks per node
            node_colors = task_loads
            cmap = plt.cm.YlOrRd
        else:
            node_colors = 'skyblue'
            cmap = None
        
        # Draw network
        nx.draw_networkx_nodes(graph, pos, node_size=node_sizes, 
                              node_color=node_colors, cmap=cmap,
                              alpha=0.8, ax=ax)
        
        nx.draw_networkx_edges(graph, pos, alpha=0.3, ax=ax)
        
        # Add labels
        nx.draw_networkx_labels(graph, pos, font_size=10, 
                               font_weight='bold', ax=ax)
        
        # Add edge weights
        edge_labels = nx.get_edge_attributes(graph, 'weight')
        edge_labels = {k: f'{v:.2f}' for k, v in edge_labels.items()}
        nx.draw_networkx_edge_labels(graph, pos, edge_labels, 
                                    font_size=8, ax=ax)
        
        ax.set_title('Edge Network Topology', fontsize=16, fontweight='bold')
        ax.axis('off')
        
        if assignment is not None:
            plt.colorbar(plt.cm.ScalarMappable(cmap=cmap), 
                        ax=ax, label='Tasks Assigned')
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def plot_load_distribution(self,
                              results: Dict[str, Tuple[np.ndarray, Dict]],
                              node_capacities: np.ndarray,
                              task_loads: np.ndarray,
                              save_name: str = 'load_distribution.png'):
        """
        Compare load distribution across different solvers.
        
        Args:
            results: Dictionary of {solver_name: (assignment, metadata)}
            node_capacities: Array of node capacities
            task_loads: Array of task loads
            save_name: Filename to save plot
        """
        n_solvers = len(results)
        fig, axes = plt.subplots(2, (n_solvers + 1) // 2, figsize=(15, 8))
        axes = axes.flatten() if n_solvers > 1 else [axes]
        
        for idx, (solver_name, (assignment, metadata)) in enumerate(results.items()):
            ax = axes[idx]
            
            # Calculate node loads and utilizations
            node_loads = assignment @ task_loads
            utilizations = node_loads / node_capacities
            
            # Create bar chart
            nodes = np.arange(len(node_capacities))
            # Normalize colors safely (avoid division by zero)
            max_util = utilizations.max() if utilizations.max() > 0 else 1.0
            bars = ax.bar(nodes, utilizations, alpha=0.7, 
                         color=plt.cm.viridis(utilizations / max_util))
            
            # Add capacity line
            ax.axhline(y=1.0, color='red', linestyle='--', 
                      linewidth=2, label='Full Capacity')
            
            # Add average utilization line
            avg_util = np.mean(utilizations)
            ax.axhline(y=avg_util, color='green', linestyle=':', 
                      linewidth=2, label=f'Avg: {avg_util:.2f}')
            
            ax.set_xlabel('Node ID', fontweight='bold')
            ax.set_ylabel('Utilization', fontweight='bold')
            ax.set_title(f'{solver_name.upper()}\nStd: {np.std(utilizations):.3f}',
                        fontweight='bold')
            ax.legend(fontsize=8)
            ax.grid(axis='y', alpha=0.3)
            ax.set_ylim(0, max(1.2, utilizations.max() * 1.1))
        
        # Hide extra subplots
        for idx in range(n_solvers, len(axes)):
            axes[idx].axis('off')
        
        plt.suptitle('Load Distribution Comparison', 
                    fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def plot_performance_comparison(self,
                                   results: Dict[str, Tuple[np.ndarray, Dict]],
                                   evaluations: Dict[str, Dict],
                                   save_name: str = 'performance_comparison.png'):
        """
        Compare performance metrics across solvers.
        
        Args:
            results: Dictionary of solver results
            evaluations: Dictionary of evaluation metrics
            save_name: Filename to save plot
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        solvers = list(results.keys())
        
        # Extract metrics
        costs = [evaluations[s]['total_cost'] for s in solvers]
        imbalances = [evaluations[s]['load_imbalance'] for s in solvers]
        times = [results[s][1]['solve_time'] for s in solvers]
        feasible = [evaluations[s]['feasible'] for s in solvers]
        
        # Plot 1: Total Cost
        ax = axes[0, 0]
        bars = ax.bar(solvers, costs, alpha=0.7, color='steelblue')
        for i, (bar, feas) in enumerate(zip(bars, feasible)):
            if not feas:
                bar.set_color('red')
                bar.set_alpha(0.4)
        ax.set_ylabel('Total Cost', fontweight='bold')
        ax.set_title('Total Objective Cost', fontweight='bold')
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', alpha=0.3)
        
        # Plot 2: Load Imbalance
        ax = axes[0, 1]
        ax.bar(solvers, imbalances, alpha=0.7, color='coral')
        ax.set_ylabel('Load Imbalance (Variance)', fontweight='bold')
        ax.set_title('Load Imbalance Metric', fontweight='bold')
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', alpha=0.3)
        
        # Plot 3: Solve Time
        ax = axes[1, 0]
        ax.bar(solvers, times, alpha=0.7, color='mediumseagreen')
        ax.set_ylabel('Time (seconds)', fontweight='bold')
        ax.set_title('Computation Time', fontweight='bold')
        ax.tick_params(axis='x', rotation=45)
        ax.set_yscale('log')
        ax.grid(axis='y', alpha=0.3)
        
        # Plot 4: Utilization Statistics
        ax = axes[1, 1]
        avg_utils = [evaluations[s]['avg_utilization'] for s in solvers]
        std_utils = [evaluations[s]['std_utilization'] for s in solvers]
        
        x = np.arange(len(solvers))
        ax.bar(x, avg_utils, alpha=0.7, color='mediumpurple', 
              yerr=std_utils, capsize=5, label='Avg ± Std')
        ax.set_ylabel('Utilization', fontweight='bold')
        ax.set_title('Utilization Statistics', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(solvers, rotation=45)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.suptitle('Solver Performance Comparison', 
                    fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def plot_assignment_heatmap(self,
                               assignment: np.ndarray,
                               solver_name: str,
                               save_name: str = 'assignment_heatmap.png'):
        """
        Visualize task-to-node assignment as heatmap.
        
        Args:
            assignment: Assignment matrix (nodes x tasks)
            solver_name: Name of solver
            save_name: Filename to save plot
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        sns.heatmap(assignment, annot=True, fmt='d', cmap='YlGnBu',
                   cbar_kws={'label': 'Assignment'},
                   linewidths=0.5, ax=ax)
        
        ax.set_xlabel('Task ID', fontweight='bold')
        ax.set_ylabel('Node ID', fontweight='bold')
        ax.set_title(f'Task Assignment - {solver_name.upper()}', 
                    fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def plot_utilization_histogram(self,
                                  results: Dict[str, Tuple[np.ndarray, Dict]],
                                  node_capacities: np.ndarray,
                                  task_loads: np.ndarray,
                                  save_name: str = 'utilization_histogram.png'):
        """
        Plot histogram of node utilizations for each solver.
        
        Args:
            results: Dictionary of solver results
            node_capacities: Node capacities
            task_loads: Task loads
            save_name: Filename to save plot
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        for solver_name, (assignment, metadata) in results.items():
            node_loads = assignment @ task_loads
            utilizations = node_loads / node_capacities
            
            ax.hist(utilizations, alpha=0.5, bins=15, 
                   label=solver_name.upper(), edgecolor='black')
        
        ax.set_xlabel('Utilization', fontweight='bold')
        ax.set_ylabel('Frequency', fontweight='bold')
        ax.set_title('Node Utilization Distribution', 
                    fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def plot_energy_convergence(self,
                               energies: List[float],
                               solver_name: str = 'QAOA',
                               save_name: str = 'energy_convergence.png'):
        """
        Plot energy convergence during optimization.
        
        Args:
            energies: List of energy values over iterations
            solver_name: Name of solver
            save_name: Filename to save plot
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        iterations = range(1, len(energies) + 1)
        ax.plot(iterations, energies, marker='o', linewidth=2, 
               markersize=4, color='steelblue', label='Energy')
        
        # Add best energy line
        best_energy = min(energies)
        ax.axhline(y=best_energy, color='red', linestyle='--', 
                  linewidth=2, label=f'Best: {best_energy:.4f}')
        
        ax.set_xlabel('Iteration', fontweight='bold')
        ax.set_ylabel('Energy', fontweight='bold')
        ax.set_title(f'Energy Convergence - {solver_name}', 
                    fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")
    
    def create_summary_plot(self,
                           results: Dict[str, Tuple[np.ndarray, Dict]],
                           evaluations: Dict[str, Dict],
                           node_capacities: np.ndarray,
                           task_loads: np.ndarray,
                           graph: nx.Graph,
                           save_name: str = 'summary.png'):
        """
        Create comprehensive summary plot with all key metrics.
        
        Args:
            results: Solver results
            evaluations: Evaluation metrics
            node_capacities: Node capacities
            task_loads: Task loads
            graph: Network graph
            save_name: Filename to save plot
        """
        fig = plt.figure(figsize=(18, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Network Topology (top-left)
        ax1 = fig.add_subplot(gs[0, 0])
        pos = nx.get_node_attributes(graph, 'pos')
        nx.draw_networkx(graph, pos, node_size=300, node_color='skyblue',
                        with_labels=True, font_size=8, ax=ax1)
        ax1.set_title('Network Topology', fontweight='bold')
        ax1.axis('off')
        
        # 2. Cost Comparison (top-middle)
        ax2 = fig.add_subplot(gs[0, 1])
        solvers = list(results.keys())
        costs = [evaluations[s]['total_cost'] for s in solvers]
        ax2.bar(solvers, costs, alpha=0.7, color='steelblue')
        ax2.set_ylabel('Total Cost')
        ax2.set_title('Cost Comparison', fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Time Comparison (top-right)
        ax3 = fig.add_subplot(gs[0, 2])
        times = [results[s][1]['solve_time'] for s in solvers]
        ax3.bar(solvers, times, alpha=0.7, color='coral')
        ax3.set_ylabel('Time (s)')
        ax3.set_title('Solve Time', fontweight='bold')
        ax3.tick_params(axis='x', rotation=45)
        ax3.set_yscale('log')
        
        # 4-6. Load distributions for different solvers (middle row)
        for idx, solver in enumerate(solvers[:3]):
            ax = fig.add_subplot(gs[1, idx])
            assignment = results[solver][0]
            node_loads = assignment @ task_loads
            utilizations = node_loads / node_capacities
            
            ax.bar(range(len(utilizations)), utilizations, alpha=0.7)
            ax.axhline(y=np.mean(utilizations), color='red', 
                      linestyle='--', linewidth=1)
            ax.set_title(f'{solver.upper()}', fontweight='bold', fontsize=10)
            ax.set_ylabel('Utilization')
            ax.set_xlabel('Node ID')
            ax.set_ylim(0, 1.2)
        
        # 7. Utilization stats (bottom-left)
        ax7 = fig.add_subplot(gs[2, 0])
        avg_utils = [evaluations[s]['avg_utilization'] for s in solvers]
        std_utils = [evaluations[s]['std_utilization'] for s in solvers]
        x = np.arange(len(solvers))
        ax7.bar(x, avg_utils, yerr=std_utils, alpha=0.7, 
               color='mediumseagreen', capsize=5)
        ax7.set_xticks(x)
        ax7.set_xticklabels(solvers, rotation=45)
        ax7.set_ylabel('Utilization')
        ax7.set_title('Avg Utilization ± Std', fontweight='bold')
        
        # 8. Imbalance comparison (bottom-middle)
        ax8 = fig.add_subplot(gs[2, 1])
        imbalances = [evaluations[s]['load_imbalance'] for s in solvers]
        ax8.bar(solvers, imbalances, alpha=0.7, color='mediumpurple')
        ax8.set_ylabel('Load Imbalance')
        ax8.set_title('Load Imbalance', fontweight='bold')
        ax8.tick_params(axis='x', rotation=45)
        
        # 9. Feasibility (bottom-right)
        ax9 = fig.add_subplot(gs[2, 2])
        feasible = [1 if evaluations[s]['feasible'] else 0 for s in solvers]
        violations = [evaluations[s]['constraint_violations'] for s in solvers]
        ax9.bar(solvers, violations, alpha=0.7, color='tomato')
        ax9.set_ylabel('Constraint Violations')
        ax9.set_title('Constraint Violations', fontweight='bold')
        ax9.tick_params(axis='x', rotation=45)
        
        plt.suptitle('Quantum Load Balancing - Complete Summary', 
                    fontsize=18, fontweight='bold')
        
        plt.savefig(os.path.join(self.output_dir, save_name), dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Saved: {save_name}")


if __name__ == "__main__":
    # Example usage
    print("Visualization module ready.")
    print("Use LoadBalancingVisualizer class to create plots.")
