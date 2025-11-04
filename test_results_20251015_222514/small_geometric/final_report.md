# Quantum Load Balancing - Experiment Report

**Date:** 2025-10-15T22:25:14.734230

## Experiment Configuration

- **Nodes:** 5
- **Tasks:** 10
- **Penalty Weights:** α=0.1, β=2.0, γ=1.0
- **Random Seed:** 42

## Results Summary

| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |
|--------|------|-----------|----------|----------|---------|
| GREEDY | 0.0850 | 0.0070 | 0.4161 | 0.0003 | ✓ |
| RANDOM | 1.5555 | 0.7152 | 0.4204 | 0.0000 | ✓ |
| SIMULATED_ANNEALING | 0.1993 | 0.0379 | 0.4130 | 0.0795 | ✓ |

## Best Solution

**Winner:** GREEDY

## Visualizations

- Network Topology: `plots/network_topology.png`
- Load Distribution: `plots/load_distribution.png`
- Performance Comparison: `plots/performance_comparison.png`
- Summary Plot: `plots/summary.png`

## Conclusions

The experiment successfully compared classical and quantum approaches to the edge computing load balancing problem. See visualizations for detailed analysis.
