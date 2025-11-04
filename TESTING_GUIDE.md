# Comprehensive Testing Guide

## Overview

The quantum load balancing system now supports **7 different network topologies** and **12 diverse test scenarios** to thoroughly evaluate solver performance across various network conditions.

## Enhanced Features

### 1. Multiple Network Topologies

The system supports the following topology types:

| Topology | Description | Use Case |
|----------|-------------|----------|
| **geometric** | Random geometric graph based on spatial proximity | Sensor networks, IoT deployments |
| **hierarchical** | Multi-level tree (edge-fog-cloud) | Enterprise edge computing |
| **mesh** | Partial/full mesh connectivity | Redundant critical infrastructure |
| **star** | Central hub with spokes | Traditional client-server |
| **clustered** | Multiple dense regions with sparse inter-connections | Geo-distributed data centers |
| **scale_free** | Power-law degree distribution (Barabási-Albert) | Internet-like topologies |
| **small_world** | High clustering + short paths (Watts-Strogatz) | Social networks, P2P systems |

### 2. Configurable Heterogeneity

**Task Heterogeneity** (0.0 to 1.0):
- **Low (< 0.3)**: Tasks have similar loads (narrow distribution)
- **Medium (0.3-0.7)**: Mixed workload (uniform distribution)
- **High (> 0.7)**: Wide variation with heavy-tail (80/20 rule)

**Capacity Heterogeneity** (0.0 to 1.0):
- Controls variation in node processing capabilities
- Higher values create more challenging resource allocation scenarios

### 3. Test Scenarios

**12 Pre-configured Scenarios:**

1. **Quantum-Ready Tiny** (3×6=18 qubits) - For quantum solver testing
2. **Quantum-Ready Small** (4×5=20 qubits) - Maximum practical quantum size
3. **Small Geometric** - Classical baseline
4. **Medium Hierarchical** - Realistic edge-fog-cloud
5. **Dense Mesh** - High connectivity
6. **Star Bottleneck** - Central congestion testing
7. **Clustered Regions** - Geographic distribution
8. **Scale-Free Large** - Internet-like topology
9. **Small World** - Social network topology
10. **Stress Test: Overloaded** - High resource pressure
11. **Stress Test: Sparse** - Limited routing options
12. **Stress Test: Heterogeneous** - Extreme task variation

## Usage

### Running Individual Scenarios

```bash
# Run specific topology
python src/main.py --topology hierarchical --nodes 12 --tasks 25 --levels 3

# Run predefined scenario
python src/main.py --scenario quantum-ready-tiny --quantum

# Custom configuration
python src/main.py --topology clustered --nodes 15 --tasks 30 \
  --clusters 4 --task-heterogeneity 0.7 --capacity-heterogeneity 0.6
```

### Running Test Suite

```bash
# List all scenarios
python run_test_suite.py --list

# Run all scenarios (classical only)
python run_test_suite.py

# Run quick test (scenarios 0-3)
python run_test_suite.py --quick

# Run with quantum solvers (scenarios 0-1 only!)
python run_test_suite.py --scenarios 0 1 --quantum

# Run specific scenarios
python run_test_suite.py --scenarios 2 3 4 5
```

## Quantum Solver Limitations

**⚠️ IMPORTANT: Quantum simulation memory requirements**

Quantum solvers (QAOA, VQE) require **2^n qubits** in memory where **n = nodes × tasks**.

| Problem Size | Qubits | Memory Required | Feasible? |
|--------------|--------|-----------------|-----------|
| 3 nodes × 6 tasks | 18 | ~2 MB | ✅ Yes |
| 4 nodes × 5 tasks | 20 | ~8 MB | ✅ Yes (limit) |
| 5 nodes × 10 tasks | 50 | ~16 PiB | ❌ No |
| 10 nodes × 20 tasks | 200 | Astronomical | ❌ No |

**Recommendations:**
- Use quantum solvers only for scenarios 0-1 (≤20 qubits)
- For larger problems, use classical solvers (Greedy, SA, Random)
- Alternatively, use quantum annealing hardware (D-Wave) instead of gate-based simulation

## Command-Line Options

```bash
python src/main.py [OPTIONS]

Topology Options:
  --topology {geometric,hierarchical,mesh,star,clustered,scale_free,small_world}
  --nodes N              Number of edge nodes
  --tasks N              Number of tasks to assign
  
Topology-Specific:
  --radius FLOAT         For geometric (default: 0.4)
  --levels INT           For hierarchical (default: 3)
  --mesh-prob FLOAT      For mesh (default: 0.3)
  --clusters INT         For clustered (default: 3)
  
Heterogeneity:
  --task-heterogeneity FLOAT       (0.0-1.0, default: 0.5)
  --capacity-heterogeneity FLOAT   (0.0-1.0, default: 0.5)
  
QUBO Parameters:
  --alpha FLOAT          Edge cost weight (default: 0.1)
  --beta FLOAT           Constraint penalty (default: 2.0)
  --gamma FLOAT          Load variance scaling (default: 1.0)
  
Execution:
  --no-quantum           Skip quantum solvers (faster)
  --scenario NAME        Run predefined scenario
  --seed INT             Random seed (default: 42)
  --output DIR           Output directory (default: results)
```

## Example Workflows

### 1. Quick Classical Comparison
```bash
# Test 3 different topologies, classical solvers only
python run_test_suite.py --scenarios 2 3 4
```

### 2. Quantum vs Classical on Tiny Problem
```bash
# Run quantum-ready scenario with all solvers
python src/main.py --scenario quantum-ready-tiny --quantum
```

### 3. Stress Testing
```bash
# Run all stress test scenarios
python run_test_suite.py --scenarios 9 10 11
```

### 4. Custom Topology Exploration
```bash
# Create custom hierarchical network
python src/main.py --topology hierarchical --nodes 15 --tasks 30 \
  --levels 4 --task-heterogeneity 0.8 --capacity-heterogeneity 0.6 \
  --alpha 0.2 --beta 3.0 --no-quantum
```

## Output Files

Each experiment generates:

```
results/
├── plots/
│   ├── network_topology.png
│   ├── load_distribution.png
│   ├── performance_comparison.png
│   ├── assignment_heatmap.png
│   ├── utilization_histogram.png
│   ├── convergence.png
│   ├── edge_costs.png
│   └── summary.png
├── logs/
│   └── results.json
└── final_report.md
```

Test suite generates:

```
test_results_YYYYMMDD_HHMMSS/
├── comprehensive_results.csv
├── summary_report.md
└── [scenario_name]/
    ├── plots/
    └── logs/
```

## Performance Metrics

The system tracks:

- **Total Cost**: Combined load imbalance + edge costs + penalties
- **Load Imbalance**: Variance in node utilization
- **Edge Cost**: Communication overhead
- **Constraint Satisfaction**: Feasibility (100% = all constraints met)
- **Solver Time**: Execution time in seconds
- **Solution Quality**: Relative performance vs baseline

## Advanced Network Metrics

Enhanced network statistics include:

- **Graph Diameter**: Longest shortest path
- **Average Path Length**: Mean distance between nodes
- **Clustering Coefficient**: Local connectivity density
- **Degree Distribution**: Min/max/std of node degrees
- **Capacity Utilization**: Load-to-capacity ratio
- **Connected Components**: Network fragmentation

## Tips for Best Results

1. **Start Small**: Use scenarios 0-1 for quantum, 2-4 for classical
2. **Incrementally Scale**: Gradually increase problem size
3. **Compare Topologies**: Same parameters, different topology types
4. **Tune QUBO Weights**: Adjust α, β, γ for your specific use case
5. **Monitor Memory**: Watch system memory with large classical problems
6. **Use Reproducible Seeds**: Set --seed for consistent experiments

## Troubleshooting

**Problem:** Quantum solver fails with memory error
- **Solution:** Reduce nodes/tasks to ≤20 total variables, or use --no-quantum

**Problem:** Test suite takes too long
- **Solution:** Use --quick or --scenarios with specific indices

**Problem:** Results show all infeasible solutions
- **Solution:** Increase --beta (constraint penalty) or reduce tasks relative to capacity

**Problem:** Network generation fails
- **Solution:** Check topology-specific parameters (radius, levels, etc.)

## References

- **Network Topologies**: NetworkX documentation
- **QAOA Algorithm**: Qiskit Algorithms documentation
- **QUBO Formulation**: D-Wave Ocean SDK documentation
