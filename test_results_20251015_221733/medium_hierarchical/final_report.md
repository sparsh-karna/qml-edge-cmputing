# Quantum Load Balancing - Experiment Report

**Date:** 2025-10-15T22:17:43.133398

## Experiment Configuration

- **Nodes:** 12
- **Tasks:** 25
- **Penalty Weights:** α=0.1, β=2.0, γ=1.0
- **Random Seed:** 42

## Results Summary

| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |
|--------|------|-----------|----------|----------|---------|
| GREEDY | 0.2435 | 0.0322 | 0.1302 | 0.0006 | ✓ |
| RANDOM | 0.5263 | 0.0718 | 0.1181 | 0.0001 | ✓ |
| SIMULATED_ANNEALING | 0.4158 | 0.0881 | 0.1222 | 0.7716 | ✓ |

## Best Solution

**Winner:** GREEDY

## Visualizations

- Network Topology: `plots/network_topology.png`
- Load Distribution: `plots/load_distribution.png`
- Performance Comparison: `plots/performance_comparison.png`
- Summary Plot: `plots/summary.png`

## Conclusions

The experiment successfully compared classical and quantum approaches to the edge computing load balancing problem. See visualizations for detailed analysis.
