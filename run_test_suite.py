#!/usr/bin/env python3
"""
Comprehensive Test Suite for Quantum Load Balancing
Runs multiple test scenarios to evaluate solver performance across diverse network topologies.
"""

import os
import sys
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from network_generator import create_test_scenarios, run_test_scenario
from main import LoadBalancingExperiment


def run_test_suite(scenarios_to_run=None, run_quantum=False, output_base='test_results'):
    """
    Run comprehensive test suite across multiple scenarios.
    
    Args:
        scenarios_to_run: List of scenario indices to run (None = all)
        run_quantum: Whether to run quantum solvers
        output_base: Base directory for all test outputs
    """
    # Get all test scenarios
    scenarios = create_test_scenarios()
    
    # Filter scenarios if specified
    if scenarios_to_run:
        scenarios = [scenarios[i] for i in scenarios_to_run]
    
    # Create output directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"{output_base}_{timestamp}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Results storage
    all_results = []
    
    print("="*80)
    print(f"QUANTUM LOAD BALANCING TEST SUITE")
    print(f"Running {len(scenarios)} scenarios")
    print(f"Quantum solvers: {'ENABLED' if run_quantum else 'DISABLED'}")
    print(f"Output directory: {output_dir}")
    print("="*80)
    
    # Run each scenario
    for idx, scenario in enumerate(scenarios, 1):
        print(f"\n{'='*80}")
        print(f"SCENARIO {idx}/{len(scenarios)}: {scenario['name']}")
        print(f"{'='*80}")
        print(f"Description: {scenario['description']}")
        print(f"Configuration:")
        print(f"  - Nodes: {scenario['n_nodes']}, Tasks: {scenario['n_tasks']}")
        print(f"  - Topology: {scenario['topology_type']}")
        print(f"  - Task Heterogeneity: {scenario.get('task_heterogeneity', 0.5):.2f}")
        print(f"  - Capacity Heterogeneity: {scenario.get('capacity_heterogeneity', 0.5):.2f}")
        
        # Create scenario-specific output directory
        scenario_name_safe = scenario['name'].lower().replace(' ', '_').replace(':', '')
        scenario_output = os.path.join(output_dir, scenario_name_safe)
        
        try:
            # Extract parameters
            topology_kwargs = {k: v for k, v in scenario.items() 
                             if k not in ['name', 'description', 'n_nodes', 'n_tasks', 'topology_type']}
            
            # Create and run experiment
            experiment = LoadBalancingExperiment(
                n_nodes=scenario['n_nodes'],
                n_tasks=scenario['n_tasks'],
                topology_type=scenario['topology_type'],
                output_dir=scenario_output,
                **topology_kwargs
            )
            
            # Run experiment
            import time
            start_time = time.time()
            experiment.run_complete_experiment(run_quantum=run_quantum)
            elapsed_time = time.time() - start_time
            
            # Collect results
            scenario_results = {
                'scenario': scenario['name'],
                'n_nodes': scenario['n_nodes'],
                'n_tasks': scenario['n_tasks'],
                'topology_type': scenario['topology_type'],
                'elapsed_time': elapsed_time
            }
            
            # Add solver performances
            for solver_name, evaluation in experiment.evaluations.items():
                scenario_results[f'{solver_name}_cost'] = evaluation.get('total_cost', None)
                scenario_results[f'{solver_name}_imbalance'] = evaluation.get('load_imbalance', None)
                scenario_results[f'{solver_name}_feasible'] = evaluation.get('feasible', None)
                scenario_results[f'{solver_name}_time'] = evaluation.get('solver_time', None)
            
            all_results.append(scenario_results)
            
            print(f"\n✓ Scenario completed in {elapsed_time:.2f}s")
            
        except Exception as e:
            print(f"\n✗ Scenario failed: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Record failure
            scenario_results = {
                'scenario': scenario['name'],
                'n_nodes': scenario['n_nodes'],
                'n_tasks': scenario['n_tasks'],
                'topology_type': scenario['topology_type'],
                'error': str(e)
            }
            all_results.append(scenario_results)
    
    # Save comprehensive results
    results_df = pd.DataFrame(all_results)
    results_csv = os.path.join(output_dir, 'comprehensive_results.csv')
    results_df.to_csv(results_csv, index=False)
    
    # Create summary report
    create_summary_report(results_df, output_dir)
    
    print(f"\n{'='*80}")
    print("TEST SUITE COMPLETE")
    print(f"Results saved to: {output_dir}")
    print(f"Comprehensive CSV: {results_csv}")
    print(f"Summary report: {os.path.join(output_dir, 'summary_report.md')}")
    print("="*80)
    
    return results_df


def create_summary_report(results_df, output_dir):
    """Create markdown summary report."""
    report_path = os.path.join(output_dir, 'summary_report.md')
    
    with open(report_path, 'w') as f:
        f.write("# Quantum Load Balancing Test Suite - Summary Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("## Overview\n\n")
        f.write(f"- **Total Scenarios:** {len(results_df)}\n")
        
        # Check for errors
        if 'error' in results_df.columns:
            failed = results_df['error'].notna().sum()
            f.write(f"- **Successful:** {len(results_df) - failed}\n")
            f.write(f"- **Failed:** {failed}\n\n")
        
        f.write("## Performance Summary\n\n")
        
        # Get solver columns
        solver_cost_cols = [col for col in results_df.columns if col.endswith('_cost')]
        
        if solver_cost_cols:
            f.write("### Average Cost by Solver\n\n")
            f.write("| Solver | Avg Cost | Min Cost | Max Cost |\n")
            f.write("|--------|----------|----------|----------|\n")
            
            for col in solver_cost_cols:
                solver_name = col.replace('_cost', '')
                if results_df[col].notna().any():
                    avg_cost = results_df[col].mean()
                    min_cost = results_df[col].min()
                    max_cost = results_df[col].max()
                    f.write(f"| {solver_name} | {avg_cost:.4f} | {min_cost:.4f} | {max_cost:.4f} |\n")
            
            f.write("\n### Average Load Imbalance by Solver\n\n")
            f.write("| Solver | Avg Imbalance | Min Imbalance | Max Imbalance |\n")
            f.write("|--------|---------------|---------------|---------------|\n")
            
            for col in solver_cost_cols:
                solver_name = col.replace('_cost', '')
                imbalance_col = f"{solver_name}_imbalance"
                if imbalance_col in results_df.columns and results_df[imbalance_col].notna().any():
                    avg_imb = results_df[imbalance_col].mean()
                    min_imb = results_df[imbalance_col].min()
                    max_imb = results_df[imbalance_col].max()
                    f.write(f"| {solver_name} | {avg_imb:.4f} | {min_imb:.4f} | {max_imb:.4f} |\n")
        
        f.write("\n## Scenario Results\n\n")
        f.write("| Scenario | Nodes | Tasks | Topology | Time (s) |\n")
        f.write("|----------|-------|-------|----------|----------|\n")
        
        for _, row in results_df.iterrows():
            scenario = row['scenario']
            nodes = row['n_nodes']
            tasks = row['n_tasks']
            topo = row['topology_type']
            elapsed = row.get('elapsed_time', 'N/A')
            if isinstance(elapsed, float):
                elapsed = f"{elapsed:.2f}"
            f.write(f"| {scenario} | {nodes} | {tasks} | {topo} | {elapsed} |\n")
        
        f.write("\n## Detailed Results\n\n")
        
        for _, row in results_df.iterrows():
            f.write(f"### {row['scenario']}\n\n")
            f.write(f"- **Topology:** {row['topology_type']}\n")
            f.write(f"- **Network Size:** {row['n_nodes']} nodes, {row['n_tasks']} tasks\n")
            
            if 'error' in row and pd.notna(row['error']):
                f.write(f"- **Status:** ❌ FAILED\n")
                f.write(f"- **Error:** {row['error']}\n\n")
            else:
                f.write(f"- **Status:** ✅ SUCCESS\n")
                f.write(f"- **Runtime:** {row.get('elapsed_time', 'N/A'):.2f}s\n\n")
                
                f.write("**Solver Performance:**\n\n")
                for col in solver_cost_cols:
                    solver_name = col.replace('_cost', '')
                    if pd.notna(row.get(col)):
                        cost = row[col]
                        imbalance = row.get(f"{solver_name}_imbalance", 'N/A')
                        feasible = row.get(f"{solver_name}_feasible", 'N/A')
                        time = row.get(f"{solver_name}_time", 'N/A')
                        
                        f.write(f"- **{solver_name}:**\n")
                        f.write(f"  - Cost: {cost:.4f}\n")
                        if isinstance(imbalance, float):
                            f.write(f"  - Load Imbalance: {imbalance:.4f}\n")
                        f.write(f"  - Feasible: {feasible}\n")
                        if isinstance(time, float):
                            f.write(f"  - Time: {time:.4f}s\n")
            
            f.write("\n")
    
    print(f"Summary report created: {report_path}")


def list_scenarios():
    """List all available test scenarios."""
    scenarios = create_test_scenarios()
    
    print("\n" + "="*80)
    print("AVAILABLE TEST SCENARIOS")
    print("="*80)
    
    for idx, scenario in enumerate(scenarios):
        print(f"\n{idx}. {scenario['name']}")
        print(f"   Description: {scenario['description']}")
        print(f"   Configuration:")
        print(f"     - Nodes: {scenario['n_nodes']}, Tasks: {scenario['n_tasks']}")
        print(f"     - Topology: {scenario['topology_type']}")
        if 'task_heterogeneity' in scenario:
            print(f"     - Task Heterogeneity: {scenario['task_heterogeneity']:.2f}")
        if 'capacity_heterogeneity' in scenario:
            print(f"     - Capacity Heterogeneity: {scenario['capacity_heterogeneity']:.2f}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Run comprehensive load balancing test suite')
    parser.add_argument('--list', action='store_true', help='List all available scenarios')
    parser.add_argument('--scenarios', type=int, nargs='+', help='Specific scenario indices to run')
    parser.add_argument('--quantum', action='store_true', help='Run quantum solvers (requires Qiskit)')
    parser.add_argument('--output', type=str, default='test_results', help='Output base directory')
    parser.add_argument('--quick', action='store_true', help='Run only quick scenarios (0-3)')
    
    args = parser.parse_args()
    
    if args.list:
        list_scenarios()
    else:
        scenarios_to_run = args.scenarios
        
        if args.quick and not scenarios_to_run:
            scenarios_to_run = [0, 1, 2, 3]  # Small, medium, dense, star
        
        results = run_test_suite(
            scenarios_to_run=scenarios_to_run,
            run_quantum=args.quantum,
            output_base=args.output
        )
        
        print("\n" + "="*80)
        print("QUICK STATISTICS")
        print("="*80)
        
        # Show best solver for each scenario
        cost_cols = [col for col in results.columns if col.endswith('_cost')]
        if cost_cols:
            print("\nBest Solver by Scenario:")
            for _, row in results.iterrows():
                costs = {col.replace('_cost', ''): row[col] for col in cost_cols if pd.notna(row[col])}
                if costs:
                    best = min(costs, key=costs.get)
                    print(f"  {row['scenario']}: {best} (cost: {costs[best]:.4f})")
