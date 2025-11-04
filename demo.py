"""
Quick Demo Script
Runs a small-scale example to verify installation.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def run_demo():
    """Run a minimal demo."""
    print("\n" + "="*60)
    print("  QUANTUM LOAD BALANCING - QUICK DEMO")
    print("="*60 + "\n")
    
    print("Testing imports...")
    try:
        import numpy as np
        print("✓ NumPy")
        
        import networkx as nx
        print("✓ NetworkX")
        
        import matplotlib.pyplot as plt
        print("✓ Matplotlib")
        
        from network_generator import EdgeNetworkGenerator
        print("✓ Network Generator")
        
        from qubo_encoder import QUBOEncoder
        print("✓ QUBO Encoder")
        
        from classical_solvers import GreedySolver
        print("✓ Classical Solvers")
        
        print("\nAll core modules loaded successfully!")
        
    except ImportError as e:
        print(f"\n✗ Import Error: {e}")
        print("\nPlease install dependencies:")
        print("  pip install -r requirements.txt")
        return False
    
    print("\n" + "-"*60)
    print("Running mini experiment (3 nodes, 5 tasks, classical only)...")
    print("-"*60 + "\n")
    
    try:
        # Generate small network
        print("[1/4] Generating network...")
        generator = EdgeNetworkGenerator(n_nodes=3, n_tasks=5, seed=42)
        graph = generator.generate_topology()
        task_loads = generator.generate_tasks()
        capacities = generator.node_capacities
        print(f"  ✓ Network: {len(graph.nodes)} nodes, {len(task_loads)} tasks")
        
        # Encode QUBO
        print("\n[2/4] Encoding QUBO...")
        encoder = QUBOEncoder(3, 5, task_loads, capacities, graph)
        Q, offset = encoder.encode_qubo()
        stats = encoder.get_qubo_stats()
        print(f"  ✓ QUBO: {stats['n_variables']} variables, {stats['n_qubo_terms']} terms")
        
        # Solve with Greedy
        print("\n[3/4] Solving with Greedy algorithm...")
        capacities_array = np.array([capacities[i] for i in range(3)])
        greedy = GreedySolver(3, 5, task_loads, capacities_array)
        assignment, metadata = greedy.solve()
        print(f"  ✓ Solution found in {metadata['solve_time']:.4f}s")
        
        # Evaluate
        print("\n[4/4] Evaluating solution...")
        evaluation = encoder.evaluate_solution(assignment)
        print(f"  ✓ Cost: {evaluation['total_cost']:.4f}")
        print(f"  ✓ Feasible: {evaluation['feasible']}")
        print(f"  ✓ Avg Utilization: {evaluation['avg_utilization']:.4f}")
        
        print("\n" + "="*60)
        print("  DEMO COMPLETED SUCCESSFULLY! ✨")
        print("="*60)
        print("\nNext steps:")
        print("  1. Run full experiment: python src/main.py")
        print("  2. Try different sizes: python src/main.py --nodes 5 --tasks 10")
        print("  3. Read the docs: cat README.md")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_demo()
    sys.exit(0 if success else 1)
