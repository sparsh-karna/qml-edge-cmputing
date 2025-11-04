# Quick Reference Card

## Network Topologies

| Command | Description |
|---------|-------------|
| `--topology geometric` | Spatial proximity (radius=0.4) |
| `--topology hierarchical` | Edge-fog-cloud (levels=3) |
| `--topology mesh` | Partial mesh (mesh-prob=0.3) |
| `--topology star` | Central hub topology |
| `--topology clustered` | Regional clusters (clusters=3) |
| `--topology scale_free` | Power-law degree (m=2) |
| `--topology small_world` | High clustering (k=4, p=0.3) |

## Quick Commands

```bash
# Default (quantum-ready: 3 nodes × 4 tasks)
python src/main.py

# Specific topology
python src/main.py --topology hierarchical --nodes 8 --tasks 20

# Predefined scenario
python src/main.py --scenario quantum-ready-tiny

# Classical solvers only (faster)
python src/main.py --no-quantum

# Custom heterogeneity
python src/main.py --task-heterogeneity 0.8 --capacity-heterogeneity 0.6
```

## Test Suite Commands

```bash
# List scenarios
python run_test_suite.py --list

# Quick test (4 scenarios, classical)
python run_test_suite.py --quick

# Specific scenarios
python run_test_suite.py --scenarios 0 1 2

# With quantum (ONLY for scenarios 0-1!)
python run_test_suite.py --scenarios 0 1 --quantum

# All classical scenarios
python run_test_suite.py --scenarios 2 3 4 5 6 7 8 9 10 11
```

## Scenario Index

| # | Name | Nodes×Tasks | Quantum? | Purpose |
|---|------|-------------|----------|---------|
| 0 | Quantum-Ready Tiny | 3×6 (18) | ✅ Yes | Quantum testing |
| 1 | Quantum-Ready Small | 4×5 (20) | ✅ Yes | Quantum limit |
| 2 | Small Geometric | 5×10 (50) | ❌ No | Classical baseline |
| 3 | Medium Hierarchical | 12×25 (300) | ❌ No | Realistic edge |
| 4 | Dense Mesh | 10×30 (300) | ❌ No | High connectivity |
| 5 | Star Bottleneck | 15×40 (600) | ❌ No | Congestion test |
| 6 | Clustered Regions | 18×50 (900) | ❌ No | Geo-distributed |
| 7 | Scale-Free Large | 20×60 (1200) | ❌ No | Internet-like |
| 8 | Small World | 16×45 (720) | ❌ No | P2P networks |
| 9 | Stress: Overloaded | 8×80 (640) | ❌ No | Resource pressure |
| 10 | Stress: Sparse | 20×40 (800) | ❌ No | Limited routing |
| 11 | Stress: Heterogeneous | 12×50 (600) | ❌ No | Extreme variation |

## Output Files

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

test_results_*/
├── comprehensive_results.csv
├── summary_report.md
└── [scenario_folders]/
```

## Typical Workflows

### 1. Quick Demo
```bash
python src/main.py --scenario quantum-ready-tiny
```

### 2. Classical Comparison
```bash
python run_test_suite.py --quick
```

### 3. Topology Exploration
```bash
for topo in geometric hierarchical mesh star clustered; do
  python src/main.py --topology $topo --nodes 8 --tasks 20 --no-quantum
done
```

### 4. Stress Testing
```bash
python run_test_suite.py --scenarios 9 10 11
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Quantum OOM | Use scenarios 0-1 only, or --no-quantum |
| Slow execution | Add --no-quantum, reduce --maxiter |
| All infeasible | Increase --beta, reduce tasks |
| Test suite timeout | Use --scenarios with subset |

## Key Metrics

- **Total Cost**: Objective function value (lower is better)
- **Load Imbalance**: Variance in utilization (lower is better)
- **Feasible**: 100% = all constraints satisfied
- **Solver Time**: Execution time in seconds

## Parameter Defaults

```
nodes: 3
tasks: 4
topology: geometric
alpha: 0.1      # Edge cost weight
beta: 2.0       # Constraint penalty
gamma: 1.0      # Load variance
task_heterogeneity: 0.5
capacity_heterogeneity: 0.5
```
