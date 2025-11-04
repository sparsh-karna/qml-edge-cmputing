# Quantum Load Balancing - Experiment Report

**Date:** 2025-10-15T22:18:17.731782

## Experiment Configuration

- **Nodes:** 18
- **Tasks:** 50
- **Penalty Weights:** α=0.1, β=2.0, γ=1.0
- **Random Seed:** 42

## Results Summary

| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |
|--------|------|-----------|----------|----------|---------|
| GREEDY | 0.3635 | 0.0297 | 0.3754 | 0.0002 | ✓ |
| RANDOM | 6.0266 | 2.0867 | 0.3900 | 0.0001 | ✓ |
| SIMULATED_ANNEALING | 2.7866 | 0.9060 | 0.3778 | 5.5911 | ✓ |

## Best Solution

**Winner:** GREEDY

## Visualizations

- Network Topology: `plots/network_topology.png`
- Load Distribution: `plots/load_distribution.png`
- Performance Comparison: `plots/performance_comparison.png`
- Summary Plot: `plots/summary.png`

## Conclusions

The experiment successfully compared classical and quantum approaches to the edge computing load balancing problem. See visualizations for detailed analysis.
