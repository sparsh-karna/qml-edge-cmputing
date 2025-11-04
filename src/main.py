"""
Main Orchestration Script for Quantum Load Balancing
Coordinates all modules to run complete experiment pipeline.
"""

import sys
import os
import json
import time
import numpy as np
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from network_generator import EdgeNetworkGenerator, create_default_network
from qubo_encoder import QUBOEncoder
from classical_solvers import (GreedySolver, RandomSolver, SimulatedAnnealingSolver,
                               compare_classical_solvers)
from quantum_solver import QAOASolver, VQESolver
from visualize import LoadBalancingVisualizer


class LoadBalancingExperiment:
    """
    Main experiment controller for quantum load balancing.
    """
    
    def __init__(self, 
                 n_nodes: int = 5,
                 n_tasks: int = 10,
                 topology_type: str = "geometric",
                 alpha: float = 0.1,
                 beta: float = 2.0,
                 gamma: float = 1.0,
                 seed: int = 42,
                 output_dir: str = 'results',
                 **topology_kwargs):
        """
        Initialize experiment.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks
            topology_type: Network topology type
            alpha: Edge cost weight
            beta: Constraint penalty
            gamma: Load variance scaling
            seed: Random seed
            output_dir: Output directory for results
            **topology_kwargs: Additional topology parameters
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.topology_type = topology_type
        self.topology_kwargs = topology_kwargs
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.seed = seed
        self.output_dir = output_dir
        
        # Create output directories
        os.makedirs(f'{output_dir}/plots', exist_ok=True)
        os.makedirs(f'{output_dir}/logs', exist_ok=True)
        
        # Initialize components
        self.graph = None
        self.task_loads = None
        self.node_capacities = None
        self.encoder = None
        self.visualizer = LoadBalancingVisualizer(output_dir=f'{output_dir}/plots')
        
        # Results storage
        self.results = {}
        self.evaluations = {}
        self.metadata = {
            'experiment_time': datetime.now().isoformat(),
            'n_nodes': n_nodes,
            'n_tasks': n_tasks,
            'topology_type': topology_type,
            'alpha': alpha,
            'beta': beta,
            'gamma': gamma,
            'seed': seed
        }
    
    def step1_generate_network(self):
        """Generate edge network topology and tasks."""
        print("\n" + "="*60)
        print("STEP 1: Generating Edge Network Topology")
        print("="*60)
        
        generator = EdgeNetworkGenerator(
            n_nodes=self.n_nodes,
            n_tasks=self.n_tasks,
            seed=self.seed
        )
        
        self.graph = generator.generate_topology(
            topology_type=self.topology_type,
            **self.topology_kwargs
        )
        self.task_loads = generator.generate_tasks(
            min_load=self.topology_kwargs.get('min_load', 1),
            max_load=self.topology_kwargs.get('max_load', 5),
            task_heterogeneity=self.topology_kwargs.get('task_heterogeneity', 0.5)
        )
        self.node_capacities = generator.node_capacities
        
        # Save network
        generator.save_topology('data/topology.gpickle')
        generator.save_config('data/network_config.json')
        
        stats = generator.get_network_stats()
        print(f"\nNetwork Statistics:")
        print(f"  Nodes: {stats['n_nodes']}")
        print(f"  Tasks: {stats['n_tasks']}")
        print(f"  Edges: {stats['n_edges']}")
        print(f"  Total Capacity: {stats['total_capacity']}")
        print(f"  Total Load: {stats['total_load']}")
        print(f"  Connected: {stats['is_connected']}")
        print(f"  Density: {stats['density']:.3f}")
        
        return stats
    
    def step2_encode_qubo(self):
        """Encode problem as QUBO."""
        print("\n" + "="*60)
        print("STEP 2: Encoding QUBO Problem")
        print("="*60)
        
        # Convert node_capacities dict to array
        capacities_array = np.array([self.node_capacities[i] for i in range(self.n_nodes)])
        
        self.encoder = QUBOEncoder(
            n_nodes=self.n_nodes,
            n_tasks=self.n_tasks,
            task_loads=self.task_loads,
            node_capacities=self.node_capacities,
            graph=self.graph,
            alpha=self.alpha,
            beta=self.beta,
            gamma=self.gamma
        )
        
        self.qubo_dict, self.qubo_offset = self.encoder.encode_qubo()
        
        stats = self.encoder.get_qubo_stats()
        print(f"\nQUBO Statistics:")
        print(f"  Variables: {stats['n_variables']}")
        print(f"  QUBO Terms: {stats['n_qubo_terms']}")
        print(f"  Linear Terms: {stats['n_linear_terms']}")
        print(f"  Quadratic Terms: {stats['n_quadratic_terms']}")
        print(f"  Density: {stats['density']:.4f}")
        print(f"  Offset: {stats['offset']:.4f}")
        print(f"  Penalty Weights: α={self.alpha}, β={self.beta}, γ={self.gamma}")
        
        self.metadata['qubo_stats'] = stats
        
        return stats
    
    def step3_solve_classical(self):
        """Solve using classical methods."""
        print("\n" + "="*60)
        print("STEP 3: Solving with Classical Methods")
        print("="*60)
        
        capacities_array = np.array([self.node_capacities[i] for i in range(self.n_nodes)])
        
        # Greedy
        print("\n[1/3] Running Greedy Solver...")
        greedy = GreedySolver(self.n_nodes, self.n_tasks, 
                             self.task_loads, capacities_array)
        assignment, metadata = greedy.solve(minimize_variance=True)
        self.results['greedy'] = (assignment, metadata)
        print(f"  Completed in {metadata['solve_time']:.4f}s")
        
        # Random
        print("\n[2/3] Running Random Solver...")
        random_solver = RandomSolver(self.n_nodes, self.n_tasks,
                                    self.task_loads, capacities_array)
        assignment, metadata = random_solver.solve()
        self.results['random'] = (assignment, metadata)
        print(f"  Completed in {metadata['solve_time']:.4f}s")
        
        # Simulated Annealing
        print("\n[3/3] Running Simulated Annealing...")
        try:
            sa = SimulatedAnnealingSolver(self.qubo_dict, self.qubo_offset, 
                                         num_reads=100, seed=self.seed)
            solution_dict, metadata = sa.solve()
            
            # Convert to assignment matrix
            assignment = self.encoder.decode_solution(solution_dict)
            self.results['simulated_annealing'] = (assignment, metadata)
            print(f"  Completed in {metadata['solve_time']:.4f}s")
            print(f"  Energy: {metadata['energy']:.4f}")
        except Exception as e:
            print(f"  Error: {e}")
            print("  Skipping Simulated Annealing")
    
    def step4_solve_quantum(self, run_qaoa: bool = True, run_vqe: bool = False):
        """Solve using quantum methods."""
        print("\n" + "="*60)
        print("STEP 4: Solving with Quantum Methods")
        print("="*60)
        
        if run_qaoa:
            print("\n[1/2] Running QAOA Solver...")
            try:
                qaoa = QAOASolver(
                    self.qubo_dict,
                    self.qubo_offset,
                    reps=2,
                    optimizer='COBYLA',
                    maxiter=50,
                    seed=self.seed
                )
                solution_dict, metadata = qaoa.solve()
                
                # Convert to assignment matrix
                assignment = self.encoder.decode_solution(solution_dict)
                self.results['qaoa'] = (assignment, metadata)
                print(f"  Completed in {metadata['solve_time']:.4f}s")
                print(f"  Energy: {metadata['energy']:.4f}")
                print(f"  Qubits: {metadata['n_qubits']}")
                print(f"  Cost Evaluations: {metadata['cost_function_evals']}")
            except Exception as e:
                print(f"  Error: {e}")
                print("  Skipping QAOA")
                import traceback
                traceback.print_exc()
        
        if run_vqe:
            print("\n[2/2] Running VQE Solver...")
            try:
                vqe = VQESolver(
                    self.qubo_dict,
                    self.qubo_offset,
                    reps=2,
                    optimizer='SLSQP',
                    maxiter=50,
                    seed=self.seed
                )
                solution_dict, metadata = vqe.solve()
                
                assignment = self.encoder.decode_solution(solution_dict)
                self.results['vqe'] = (assignment, metadata)
                print(f"  Completed in {metadata['solve_time']:.4f}s")
            except Exception as e:
                print(f"  Error: {e}")
                print("  Skipping VQE")
    
    def step5_evaluate_results(self):
        """Evaluate all solutions."""
        print("\n" + "="*60)
        print("STEP 5: Evaluating Results")
        print("="*60)
        
        for solver_name, (assignment, metadata) in self.results.items():
            evaluation = self.encoder.evaluate_solution(assignment)
            self.evaluations[solver_name] = evaluation
            
            print(f"\n{solver_name.upper()}:")
            print(f"  Total Cost: {evaluation['total_cost']:.4f}")
            print(f"  Load Imbalance: {evaluation['load_imbalance']:.4f}")
            print(f"  Avg Utilization: {evaluation['avg_utilization']:.4f}")
            print(f"  Std Utilization: {evaluation['std_utilization']:.4f}")
            print(f"  Feasible: {evaluation['feasible']}")
            print(f"  Violations: {evaluation['constraint_violations']}")
    
    def step6_visualize(self):
        """Generate all visualizations."""
        print("\n" + "="*60)
        print("STEP 6: Generating Visualizations")
        print("="*60)
        
        capacities_array = np.array([self.node_capacities[i] for i in range(self.n_nodes)])
        
        # Network topology
        print("\n[1/6] Plotting network topology...")
        self.visualizer.plot_network_topology(
            self.graph,
            save_name='network_topology.png'
        )
        
        # Load distribution
        print("[2/6] Plotting load distribution...")
        self.visualizer.plot_load_distribution(
            self.results,
            capacities_array,
            self.task_loads,
            save_name='load_distribution.png'
        )
        
        # Performance comparison
        print("[3/6] Plotting performance comparison...")
        self.visualizer.plot_performance_comparison(
            self.results,
            self.evaluations,
            save_name='performance_comparison.png'
        )
        
        # Utilization histogram
        print("[4/6] Plotting utilization histogram...")
        self.visualizer.plot_utilization_histogram(
            self.results,
            capacities_array,
            self.task_loads,
            save_name='utilization_histogram.png'
        )
        
        # Assignment heatmaps
        print("[5/6] Plotting assignment heatmaps...")
        for solver_name, (assignment, _) in self.results.items():
            self.visualizer.plot_assignment_heatmap(
                assignment,
                solver_name,
                save_name=f'assignment_{solver_name}.png'
            )
        
        # Summary plot
        print("[6/6] Creating summary plot...")
        self.visualizer.create_summary_plot(
            self.results,
            self.evaluations,
            capacities_array,
            self.task_loads,
            self.graph,
            save_name='summary.png'
        )
    
    def _convert_to_json_serializable(self, obj):
        """Recursively convert NumPy types to native Python types."""
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, dict):
            return {key: self._convert_to_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_json_serializable(item) for item in obj]
        else:
            return obj
    
    def step7_save_results(self):
        """Save all results to JSON."""
        print("\n" + "="*60)
        print("STEP 7: Saving Results")
        print("="*60)
        
        # Prepare results for JSON serialization
        results_json = {}
        for solver_name, (assignment, metadata) in self.results.items():
            results_json[solver_name] = {
                'assignment': assignment.tolist(),
                'metadata': self._convert_to_json_serializable(metadata),
                'evaluation': self._convert_to_json_serializable(self.evaluations[solver_name])
            }
        
        # Save complete results
        output_file = f'{self.output_dir}/logs/results.json'
        with open(output_file, 'w') as f:
            json.dump({
                'metadata': self._convert_to_json_serializable(self.metadata),
                'results': results_json
            }, f, indent=2)
        
        print(f"\nResults saved to {output_file}")
        
        # Generate markdown report
        self._generate_report()
    
    def _generate_report(self):
        """Generate markdown summary report."""
        report_file = f'{self.output_dir}/final_report.md'
        
        with open(report_file, 'w') as f:
            f.write("# Quantum Load Balancing - Experiment Report\n\n")
            f.write(f"**Date:** {self.metadata['experiment_time']}\n\n")
            
            f.write("## Experiment Configuration\n\n")
            f.write(f"- **Nodes:** {self.n_nodes}\n")
            f.write(f"- **Tasks:** {self.n_tasks}\n")
            f.write(f"- **Penalty Weights:** α={self.alpha}, β={self.beta}, γ={self.gamma}\n")
            f.write(f"- **Random Seed:** {self.seed}\n\n")
            
            f.write("## Results Summary\n\n")
            f.write("| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |\n")
            f.write("|--------|------|-----------|----------|----------|---------|\n")
            
            for solver_name in self.results.keys():
                eval = self.evaluations[solver_name]
                meta = self.results[solver_name][1]
                f.write(f"| {solver_name.upper()} | "
                       f"{eval['total_cost']:.4f} | "
                       f"{eval['load_imbalance']:.4f} | "
                       f"{eval['avg_utilization']:.4f} | "
                       f"{meta['solve_time']:.4f} | "
                       f"{'✓' if eval['feasible'] else '✗'} |\n")
            
            f.write("\n## Best Solution\n\n")
            best_solver = min(self.evaluations.keys(), 
                            key=lambda s: self.evaluations[s]['total_cost'])
            f.write(f"**Winner:** {best_solver.upper()}\n\n")
            
            f.write("## Visualizations\n\n")
            f.write("- Network Topology: `plots/network_topology.png`\n")
            f.write("- Load Distribution: `plots/load_distribution.png`\n")
            f.write("- Performance Comparison: `plots/performance_comparison.png`\n")
            f.write("- Summary Plot: `plots/summary.png`\n\n")
            
            f.write("## Conclusions\n\n")
            f.write("The experiment successfully compared classical and quantum approaches ")
            f.write("to the edge computing load balancing problem. See visualizations for detailed analysis.\n")
        
        print(f"Report saved to {report_file}")
    
    def run_complete_experiment(self, run_quantum: bool = True):
        """Run complete experimental pipeline."""
        print("\n" + "="*70)
        print(" "*10 + "QUANTUM LOAD BALANCING EXPERIMENT")
        print("="*70)
        
        start_time = time.time()
        
        try:
            # Run all steps
            self.step1_generate_network()
            self.step2_encode_qubo()
            self.step3_solve_classical()
            
            if run_quantum:
                self.step4_solve_quantum(run_qaoa=True, run_vqe=False)
            
            self.step5_evaluate_results()
            self.step6_visualize()
            self.step7_save_results()
            
            total_time = time.time() - start_time
            
            print("\n" + "="*70)
            print(f"EXPERIMENT COMPLETED SUCCESSFULLY in {total_time:.2f}s")
            print("="*70)
            print(f"\nResults directory: {self.output_dir}/")
            print(f"  - Plots: {self.output_dir}/plots/")
            print(f"  - Logs: {self.output_dir}/logs/")
            print(f"  - Report: {self.output_dir}/final_report.md")
            
        except Exception as e:
            print(f"\n\nERROR: Experiment failed: {e}")
            import traceback
            traceback.print_exc()
            raise


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Quantum Load Balancing Experiment')
    parser.add_argument('--nodes', type=int, default=2, help='Number of edge nodes (default: 2 for quantum compatibility)')
    parser.add_argument('--tasks', type=int, default=4, help='Number of tasks (default: 4 for quantum compatibility)')
    parser.add_argument('--topology', type=str, default='geometric', 
                       choices=['geometric', 'hierarchical', 'mesh', 'star', 'clustered', 
                               'scale_free', 'small_world'],
                       help='Network topology type')
    parser.add_argument('--alpha', type=float, default=0.1, help='Edge cost weight')
    parser.add_argument('--beta', type=float, default=2.0, help='Constraint penalty')
    parser.add_argument('--gamma', type=float, default=1.0, help='Load variance scaling')
    parser.add_argument('--seed', type=int, default=42, help='Random seed')
    parser.add_argument('--no-quantum', action='store_true', help='Skip quantum solvers')
    parser.add_argument('--output', type=str, default='results', help='Output directory')
    
    # Topology-specific parameters
    parser.add_argument('--radius', type=float, default=0.4, help='Radius for geometric topology')
    parser.add_argument('--levels', type=int, default=3, help='Levels for hierarchical topology')
    parser.add_argument('--mesh-prob', type=float, default=0.3, help='Connection probability for mesh')
    parser.add_argument('--clusters', type=int, default=3, help='Number of clusters for clustered topology')
    parser.add_argument('--task-heterogeneity', type=float, default=0.5, help='Task heterogeneity (0-1)')
    parser.add_argument('--capacity-heterogeneity', type=float, default=0.5, help='Capacity heterogeneity (0-1)')
    
    # Test scenario
    parser.add_argument('--scenario', type=str, default=None, 
                       help='Run predefined test scenario (overrides other params)')
    
    args = parser.parse_args()
    
    # If scenario is specified, load it
    if args.scenario:
        from network_generator import create_test_scenarios
        scenarios = create_test_scenarios()
        scenario = next((s for s in scenarios if s['name'].lower().replace(' ', '-') == args.scenario.lower()), None)
        
        if scenario is None:
            print(f"Error: Scenario '{args.scenario}' not found.")
            print("\nAvailable scenarios:")
            for s in scenarios:
                print(f"  - {s['name'].lower().replace(' ', '-')}: {s['description']}")
            return
        
        # Extract scenario parameters
        topology_kwargs = {k: v for k, v in scenario.items() 
                          if k not in ['name', 'description', 'n_nodes', 'n_tasks', 'topology_type']}
        
        experiment = LoadBalancingExperiment(
            n_nodes=scenario['n_nodes'],
            n_tasks=scenario['n_tasks'],
            topology_type=scenario['topology_type'],
            alpha=args.alpha,
            beta=args.beta,
            gamma=args.gamma,
            seed=args.seed,
            output_dir=args.output,
            **topology_kwargs
        )
        
        print(f"\nRunning Scenario: {scenario['name']}")
        print(f"Description: {scenario['description']}")
    else:
        # Build topology kwargs from command line
        topology_kwargs = {
            'radius': args.radius,
            'levels': args.levels,
            'mesh_probability': args.mesh_prob,
            'n_clusters': args.clusters,
            'task_heterogeneity': args.task_heterogeneity,
            'capacity_heterogeneity': args.capacity_heterogeneity
        }
        
        # Create and run experiment
        experiment = LoadBalancingExperiment(
            n_nodes=args.nodes,
            n_tasks=args.tasks,
            topology_type=args.topology,
            alpha=args.alpha,
            beta=args.beta,
            gamma=args.gamma,
            seed=args.seed,
            output_dir=args.output,
            **topology_kwargs
        )
    
    experiment.run_complete_experiment(run_quantum=not args.no_quantum)


if __name__ == "__main__":
    main()
