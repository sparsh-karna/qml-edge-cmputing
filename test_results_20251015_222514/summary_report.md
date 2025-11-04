# Quantum Load Balancing Test Suite - Summary Report

**Generated:** 2025-10-15 22:25:19

## Overview

- **Total Scenarios:** 1
## Performance Summary

### Average Cost by Solver

| Solver | Avg Cost | Min Cost | Max Cost |
|--------|----------|----------|----------|
| greedy | 0.0850 | 0.0850 | 0.0850 |
| random | 1.5555 | 1.5555 | 1.5555 |
| simulated_annealing | 0.1993 | 0.1993 | 0.1993 |

### Average Load Imbalance by Solver

| Solver | Avg Imbalance | Min Imbalance | Max Imbalance |
|--------|---------------|---------------|---------------|
| greedy | 0.0070 | 0.0070 | 0.0070 |
| random | 0.7152 | 0.7152 | 0.7152 |
| simulated_annealing | 0.0379 | 0.0379 | 0.0379 |

## Scenario Results

| Scenario | Nodes | Tasks | Topology | Time (s) |
|----------|-------|-------|----------|----------|
| Small Geometric | 5 | 10 | geometric | 4.91 |

## Detailed Results

### Small Geometric

- **Topology:** geometric
- **Network Size:** 5 nodes, 10 tasks
- **Status:** ✅ SUCCESS
- **Runtime:** 4.91s

**Solver Performance:**

- **greedy:**
  - Cost: 0.0850
  - Load Imbalance: 0.0070
  - Feasible: True
- **random:**
  - Cost: 1.5555
  - Load Imbalance: 0.7152
  - Feasible: True
- **simulated_annealing:**
  - Cost: 0.1993
  - Load Imbalance: 0.0379
  - Feasible: True

