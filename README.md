# Quantum-Enhanced Cloud Platform for Dynamic Load Balancing

**Quantum Approximate Optimization Algorithm (QAOA) for Edge Computing Network Load Balancing**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Qiskit](https://img.shields.io/badge/Qiskit-1.1.0-purple.svg)](https://qiskit.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 📋 Overview

This project implements a **quantum-enhanced load-balancing system** for edge computing environments. It reformulates the load-balancing problem as a **Quadratic Unconstrained Binary Optimization (QUBO)** model and solves it using:

- **Quantum Approach:** QAOA (Quantum Approximate Optimization Algorithm) via Qiskit
- **Classical Baselines:** Greedy heuristic, Simulated Annealing, Random assignment

The goal is to evaluate whether quantum optimization can outperform classical heuristics in minimizing network latency and load imbalance across heterogeneous edge nodes.

---

## 🎯 Key Features

- ✅ **Network Topology Generation**: Random geometric graphs with realistic edge node characteristics
- ✅ **QUBO Encoding**: Mathematical formulation with constraint penalties
- ✅ **Quantum Solvers**: QAOA and VQE implementations using Qiskit
- ✅ **Classical Baselines**: Greedy, Random, and Simulated Annealing solvers
- ✅ **Comprehensive Visualization**: Network plots, load distributions, performance comparisons
- ✅ **Automated Benchmarking**: Side-by-side comparison of all solvers

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **macOS, Linux, or Windows**
- **8 GB RAM minimum**

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/qml-load-balancing.git
cd qml-load-balancing

# Create virtual environment (recommended)
conda create -n quantum-load python=3.10 -y
conda activate quantum-load

# Install dependencies
pip install -r requirements.txt
```

### Run the Experiment

```bash
# Run complete experiment with default settings
python src/main.py

# Custom configuration
python src/main.py --nodes 8 --tasks 15 --alpha 0.2 --beta 3.0

# Skip quantum solvers (faster, classical only)
python src/main.py --no-quantum
```

### Expected Output

```
==================================================================
          QUANTUM LOAD BALANCING EXPERIMENT
==================================================================

STEP 1: Generating Edge Network Topology
  ✓ Network created with 5 nodes, 10 tasks
  
STEP 2: Encoding QUBO Problem
  ✓ QUBO matrix: 50 variables, 1,275 terms
  
STEP 3: Solving with Classical Methods
  ✓ Greedy: 0.0023s
  ✓ Random: 0.0001s
  ✓ Simulated Annealing: 0.1234s
  
STEP 4: Solving with Quantum Methods
  ✓ QAOA: 12.45s (Energy: -2.4567)
  
STEP 5: Evaluating Results
  ✓ Best solution: QAOA (Cost: 1.234)
  
STEP 6: Generating Visualizations
  ✓ 10 plots saved to results/plots/
  
STEP 7: Saving Results
  ✓ Results saved to results/logs/results.json
  ✓ Report saved to results/final_report.md

==================================================================
EXPERIMENT COMPLETED SUCCESSFULLY in 15.67s
==================================================================
```

---

## 📊 Results & Visualizations

After running the experiment, you'll find:

### **1. Results Directory Structure**

```
results/
├── plots/
│   ├── network_topology.png          # Edge network visualization
│   ├── load_distribution.png         # Load across nodes for each solver
│   ├── performance_comparison.png    # Cost, time, utilization metrics
│   ├── summary.png                   # Comprehensive overview
│   └── assignment_*.png              # Heatmaps for each solver
├── logs/
│   └── results.json                  # Complete numerical results
└── final_report.md                   # Markdown summary report
```

### **2. Sample Visualizations**

**Network Topology:**
- Nodes sized by capacity
- Edges weighted by communication cost

**Load Distribution:**
- Bar charts showing utilization per node
- Comparison across all solvers

**Performance Comparison:**
- Total cost (objective value)
- Solve time (logarithmic scale)
- Load imbalance variance
- Constraint violations

---

## 🧮 Mathematical Formulation

### Problem Statement

Given:
- $N$ edge nodes with processing capacity $C_i$
- $M$ tasks with load $L_j$
- Binary variable $x_{ij} = 1$ if task $j$ assigned to node $i$

**Objective:**

$$
\min f = \sum_i \left( \frac{\sum_j L_j x_{ij}}{C_i} - \bar{U} \right)^2 + \alpha \sum_{(i,k) \in E} w_{ik} |U_i - U_k| + \beta \sum_j \left(1 - \sum_i x_{ij}\right)^2
$$

Where:
- $U_i = \frac{\sum_j L_j x_{ij}}{C_i}$: Utilization of node $i$
- $\bar{U}$: Average utilization across all nodes
- $w_{ik}$: Communication cost between nodes $i$ and $k$
- $\alpha$: Edge cost weight (default: 0.1)
- $\beta$: Constraint penalty weight (default: 2.0)

### QUBO Encoding

The problem is converted to QUBO form:

$$
H(x) = \sum_{i,j,k,l} Q_{(ij),(kl)} x_{ij} x_{kl} + \sum_{i,j} h_{ij} x_{ij} + \text{offset}
$$

This QUBO is then solved using:
1. **Classical:** Simulated Annealing (D-Wave Ocean SDK)
2. **Quantum:** QAOA (Qiskit)

---

## 🔧 Configuration Options

### Command-Line Arguments

```bash
python src/main.py [OPTIONS]

Options:
  --nodes INT       Number of edge nodes (default: 5)
  --tasks INT       Number of tasks to assign (default: 10)
  --alpha FLOAT     Edge communication cost weight (default: 0.1)
  --beta FLOAT      Constraint penalty weight (default: 2.0)
  --gamma FLOAT     Load variance scaling (default: 1.0)
  --seed INT        Random seed for reproducibility (default: 42)
  --no-quantum      Skip quantum solvers (faster)
  --output PATH     Output directory (default: results)
```

### Example Configurations

```bash
# Small problem (fast)
python src/main.py --nodes 3 --tasks 6

# Medium problem (recommended)
python src/main.py --nodes 5 --tasks 10

# Large problem (slow, 15+ qubits)
python src/main.py --nodes 8 --tasks 15

# High constraint penalty
python src/main.py --beta 5.0

# Emphasize edge costs
python src/main.py --alpha 0.5
```

---

## 📦 Module Documentation

### **1. `network_generator.py`**
Creates random geometric graphs representing edge computing networks.

**Key Classes:**
- `EdgeNetworkGenerator`: Generates topology, assigns capacities, creates tasks

**Example:**
```python
from network_generator import create_default_network

graph, task_loads, capacities = create_default_network(n_nodes=5, n_tasks=10)
```

---

### **2. `qubo_encoder.py`**
Converts load balancing problem to QUBO formulation.

**Key Classes:**
- `QUBOEncoder`: Encodes objective, constraints, edge costs

**Example:**
```python
from qubo_encoder import QUBOEncoder

encoder = QUBOEncoder(n_nodes=5, n_tasks=10, task_loads=loads, 
                     node_capacities=caps, graph=G)
Q, offset = encoder.encode_qubo()
```

---

### **3. `classical_solvers.py`**
Implements baseline classical optimization algorithms.

**Key Classes:**
- `GreedySolver`: Fast heuristic assignment
- `RandomSolver`: Random baseline
- `SimulatedAnnealingSolver`: D-Wave SA solver

**Example:**
```python
from classical_solvers import GreedySolver

solver = GreedySolver(n_nodes, n_tasks, task_loads, capacities)
assignment, metadata = solver.solve()
```

---

### **4. `quantum_solver.py`**
Quantum optimization using Qiskit.

**Key Classes:**
- `QAOASolver`: Quantum Approximate Optimization Algorithm
- `VQESolver`: Variational Quantum Eigensolver

**Example:**
```python
from quantum_solver import QAOASolver

qaoa = QAOASolver(qubo_dict, offset, reps=2, maxiter=50)
solution, metadata = qaoa.solve()
```

---

### **5. `visualize.py`**
Comprehensive plotting utilities.

**Key Classes:**
- `LoadBalancingVisualizer`: Creates all plots

**Example:**
```python
from visualize import LoadBalancingVisualizer

viz = LoadBalancingVisualizer(output_dir='results/plots')
viz.plot_performance_comparison(results, evaluations)
```

---

### **6. `main.py`**
Orchestrates complete experimental pipeline.

**Key Classes:**
- `LoadBalancingExperiment`: Manages workflow

**Example:**
```python
from main import LoadBalancingExperiment

exp = LoadBalancingExperiment(n_nodes=5, n_tasks=10)
exp.run_complete_experiment()
```

---

## 📈 Performance Metrics

The system evaluates solutions using:

| Metric | Description | Goal |
|--------|-------------|------|
| **Total Cost** | Complete objective function value | Minimize |
| **Load Imbalance** | Variance in node utilizations | Minimize |
| **Avg Utilization** | Mean capacity usage | ~0.6-0.8 |
| **Feasibility** | All constraints satisfied | 100% |
| **Solve Time** | Computation time | Minimize |
| **Constraint Violations** | Tasks not assigned exactly once | 0 |

---

## 🔬 Research Applications

### Current Use Cases
- Edge computing resource allocation
- IoT device load balancing
- Content delivery network optimization

### Future Extensions (from PRD)

1. **Adaptive QUBO Penalty Learning**
   - Use ML to predict optimal penalty weights

2. **Topology-Aware Warm-Start QAOA**
   - Generate initial parameters using graph embeddings

3. **Penalty-Free Constraint Encoding**
   - Explore Lagrangian relaxation alternatives

4. **EdgeQOPT Benchmark Suite**
   - Package as open-source library

---

## 🧪 Testing

```bash
# Run individual modules
python src/network_generator.py
python src/qubo_encoder.py
python src/classical_solvers.py
python src/quantum_solver.py

# Run with different parameters
python src/main.py --nodes 4 --tasks 8 --seed 123
```

---

## 📝 Citation

If you use this code in your research, please cite:

```bibtex
@software{quantum_load_balancing_2025,
  author = {Sparsh Karna},
  title = {Quantum-Enhanced Load Balancing for Edge Computing Networks},
  year = {2025},
  url = {https://github.com/yourusername/qml-load-balancing}
}
```

---

## 🐛 Troubleshooting

### Common Issues

**1. Import errors for `qiskit`**
```bash
pip install qiskit==1.1.0 qiskit-algorithms==0.3.0 qiskit-optimization==0.6.0
```

**2. D-Wave import errors**
```bash
pip install dwave-ocean-sdk==6.4.0
```

**3. Matplotlib errors on macOS**
```bash
# If plots don't show, install backend
conda install -c conda-forge matplotlib
```

**4. Out of memory for large problems**
- Reduce `--nodes` or `--tasks`
- Use `--no-quantum` to skip quantum solvers

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file

---

## 🙏 Acknowledgments

- **Qiskit** - IBM Quantum computing framework
- **D-Wave Ocean SDK** - Classical optimization tools
- **NetworkX** - Graph algorithms library

---

## 📧 Contact

**Sparsh Karna**
- GitHub: [@sparshkarna](https://github.com/sparshkarna)
- Email: your.email@example.com

---

## ⭐ Star History

If you find this project helpful, please consider giving it a star!

---

**Happy Quantum Computing! 🚀✨**
