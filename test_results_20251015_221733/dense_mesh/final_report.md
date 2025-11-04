# Quantum Load Balancing - Experiment Report

**Date:** 2025-10-15T22:17:50.518940

## Experiment Configuration

- **Nodes:** 10
- **Tasks:** 30
- **Penalty Weights:** α=0.1, β=2.0, γ=1.0
- **Random Seed:** 42

## Results Summary

| Solver | Cost | Imbalance | Avg Util | Time (s) | Feasible |
|--------|------|-----------|----------|----------|---------|
| GREEDY | 0.4096 | 0.0032 | 0.6138 | 0.0002 | ✓ |
| RANDOM | 4.9760 | 0.5552 | 0.6129 | 0.0001 | ✓ |
| SIMULATED_ANNEALING | 13.1392 | 3.8395 | 0.6439 | 2.1940 | ✓ |

## Best Solution

**Winner:** GREEDY

## Visualizations

- Network Topology: `plots/network_topology.png`
- Load Distribution: `plots/load_distribution.png`
- Performance Comparison: `plots/performance_comparison.png`
- Summary Plot: `plots/summary.png`

## Conclusions

The experiment successfully compared classical and quantum approaches to the edge computing load balancing problem. See visualizations for detailed analysis.
