# Quick Start Guide

## Installation & First Run

### Step 1: Install Dependencies

```bash
# Create virtual environment (recommended)
conda create -n quantum-load python=3.10 -y
conda activate quantum-load

# Install packages
pip install -r requirements.txt
```

### Step 2: Verify Installation

```bash
# Run quick demo (3 nodes, 5 tasks, classical only)
python demo.py
```

Expected output:
```
  QUANTUM LOAD BALANCING - QUICK DEMO
✓ NumPy
✓ NetworkX
✓ Matplotlib
✓ Network Generator
✓ QUBO Encoder
✓ Classical Solvers

[1/4] Generating network...
  ✓ Network: 3 nodes, 5 tasks
[2/4] Encoding QUBO...
  ✓ QUBO: 15 variables, 120 terms
[3/4] Solving with Greedy algorithm...
  ✓ Solution found in 0.0012s
[4/4] Evaluating solution...
  ✓ Cost: 1.2345
  ✓ Feasible: True

  DEMO COMPLETED SUCCESSFULLY! ✨
```

### Step 3: Run Full Experiment

```bash
# Default: 5 nodes, 10 tasks, all solvers
python src/main.py

# Classical solvers only (faster)
python src/main.py --no-quantum

# Custom configuration
python src/main.py --nodes 8 --tasks 15 --alpha 0.2
```

### Step 4: View Results

```bash
# Check results directory
ls results/plots/
ls results/logs/

# Read report
cat results/final_report.md

# Open visualization
open results/plots/summary.png  # macOS
```

## Common Commands

```bash
# Small problem (fast, 3 nodes, 6 tasks)
python src/main.py --nodes 3 --tasks 6

# Medium problem (recommended)
python src/main.py --nodes 5 --tasks 10

# Large problem (slow)
python src/main.py --nodes 8 --tasks 15

# Change penalty weights
python src/main.py --beta 3.0 --alpha 0.5

# Different random seed
python src/main.py --seed 123

# Custom output directory
python src/main.py --output my_results
```

## Troubleshooting

### Import Errors

```bash
# If numpy/scipy issues
pip install --upgrade numpy scipy

# If qiskit issues
pip install qiskit==1.1.0 qiskit-algorithms==0.3.0

# If dwave issues
pip install dwave-ocean-sdk==6.4.0
```

### Memory Issues

```bash
# Reduce problem size
python src/main.py --nodes 3 --tasks 5

# Skip quantum solvers
python src/main.py --no-quantum
```

### Visualization Issues

```bash
# Install matplotlib backend
conda install -c conda-forge matplotlib

# Or use pip
pip install matplotlib pillow
```

## Next Steps

1. **Explore modules individually:**
   ```bash
   python src/network_generator.py
   python src/qubo_encoder.py
   python src/classical_solvers.py
   ```

2. **Modify parameters in code:**
   - Edit `src/main.py` for custom experiments
   - Adjust QUBO weights in `QUBOEncoder`
   - Change QAOA parameters in `quantum_solver.py`

3. **Read full documentation:**
   ```bash
   cat README.md
   ```

## File Structure

```
qml-load-balancing/
├── src/
│   ├── main.py                  # Main entry point
│   ├── network_generator.py     # Network topology
│   ├── qubo_encoder.py          # QUBO formulation
│   ├── classical_solvers.py     # Greedy, SA, Random
│   ├── quantum_solver.py        # QAOA, VQE
│   └── visualize.py             # Plotting
├── data/                        # Generated networks
├── results/                     # Output directory
│   ├── plots/                   # Visualizations
│   └── logs/                    # JSON results
├── demo.py                      # Quick test
├── requirements.txt             # Dependencies
└── README.md                    # Full documentation
```

Happy experimenting! 🚀
