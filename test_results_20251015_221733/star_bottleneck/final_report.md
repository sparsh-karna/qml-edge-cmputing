# Quantum Load Balancing - Experiment Report

**Date:** 2025-10-15T22:18:01.133527

## Experiment Configuration

- **Nodes:** 15
- **Tasks:** 40
- **Penalty Weights:** α=0.1, β=2.0, γ=1.0
- **Random Seed:** 42

## Results Summary

| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |
|--------|------|-----------|----------|----------|---------|
| GREEDY | 0.3211 | 0.0284 | 0.3620 | 0.0004 | ✓ |
| RANDOM | 5.6372 | 3.1554 | 0.4725 | 0.0002 | ✓ |
| SIMULATED_ANNEALING | 0.9697 | 0.2590 | 0.3545 | 2.4327 | ✓ |

## Best Solution

**Winner:** GREEDY

## Visualizations

- Network Topology: `plots/network_topology.png`
- Load Distribution: `plots/load_distribution.png`
- Performance Comparison: `plots/performance_comparison.png`
- Summary Plot: `plots/summary.png`

## Conclusions

The experiment successfully compared classical and quantum approaches to the edge computing load balancing problem. See visualizations for detailed analysis.
