# Quantum Load Balancing Paper

## LaTeX Research Paper: Quantum Approximate Optimization for Edge Computing Load Balancing

This directory contains a comprehensive research paper on quantum optimization for edge computing load balancing using QUBO formulation and QAOA.

### Paper Structure

- **Title:** Quantum Approximate Optimization for Load Balancing in Edge Computing: A QUBO-Based Approach with QAOA
- **Format:** Single-column journal article
- **Length:** ~20 pages with figures and tables
- **Mathematical Content:** Rigorous QUBO formulation, QAOA algorithm derivation, complexity analysis

### Contents

```
paper/
├── main.tex                    # Main LaTeX source file
├── README.md                   # This file
├── compile.sh                  # Compilation script
└── figures/                    # Figures from test results (linked)
```

### Sections Overview

1. **Abstract** - Comprehensive summary of problem, methodology, and results
2. **Introduction** - Motivation, related work, and contributions
3. **Problem Formulation** - Mathematical definition of load balancing problem
4. **QUBO Transformation** - Detailed QUBO encoding with proofs
5. **QAOA Algorithm** - Quantum circuit construction and parameter optimization
6. **Classical Baselines** - Greedy and simulated annealing algorithms
7. **Experimental Setup** - Six network topologies, parameters, metrics
8. **Results and Analysis** - Comprehensive performance evaluation
9. **Discussion** - Scalability, quantum advantage prospects, hybrid approaches
10. **Conclusion** - Summary and future work

### Key Features

#### Mathematical Rigor

- Complete QUBO formulation with constraint encoding
- Lemma proving constraint satisfaction via penalty method
- Ising Hamiltonian transformation
- QAOA circuit depth analysis
- Complexity comparison

#### Experimental Results

All results from `test_results_20251015_221733/`:

- **Small Geometric** (n=5, m=10): 50 variables
- **Medium Hierarchical** (n=12, m=25): 300 variables
- **Dense Mesh** (n=10, m=30): 300 variables, 23,970 quadratic terms
- **Star Bottleneck** (n=15, m=40): 600 variables
- **Clustered Regions** (n=18, m=50): 900 variables, 103,200 quadratic terms
- **Scale-Free Large** (n=20, m=45): 900 variables, 404,500 quadratic terms

#### Figures and Tables

- **Table 1:** Performance comparison across all topologies
- **Table 2:** QUBO statistics (variables, terms, density)
- **Table 3:** Computational complexity comparison
- **Table 4:** Comparison with prior work
- **Figures:** Network topologies, load distributions, assignment heatmaps, performance comparisons

### Compilation Instructions

#### Prerequisites

Install a LaTeX distribution:

**macOS:**
```bash
brew install --cask mactex
```

**Ubuntu/Debian:**
```bash
sudo apt-get install texlive-full
```

**Windows:**
Download and install [MiKTeX](https://miktex.org/)

#### Required LaTeX Packages

The paper uses standard packages (included in most distributions):
- amsmath, amssymb, amsthm
- algorithm, algorithmic
- graphicx, subcaption
- booktabs, multirow
- hyperref, cite

#### Compile the Paper

**Option 1: Using the compilation script**
```bash
cd paper
chmod +x compile.sh
./compile.sh
```

**Option 2: Direct compilation (if script fails)**
```bash
cd paper
/Library/TeX/texbin/pdflatex main.tex
bibtex main
/Library/TeX/texbin/pdflatex main.tex
/Library/TeX/texbin/pdflatex main.tex
```

**Note:** If you have TeX Live 2025 basic, the path might be:
```bash
/usr/local/texlive/2025basic/bin/universal-darwin/pdflatex main.tex
```

The output will be `main.pdf`.

#### Quick Compilation (for drafts)

```bash
pdflatex main.tex
```

Note: This will not include citations. Use full compilation for final version.

### Viewing the PDF

**macOS:**
```bash
open main.pdf
```

**Linux:**
```bash
xdg-open main.pdf
```

**Windows:**
```bash
start main.pdf
```

### Paper Highlights

#### Novel Contributions

1. **Complete QUBO Formulation** - Three-component objective with mathematical proofs
2. **Parameter Analysis** - Guidelines for α, β, γ penalty coefficients
3. **Comprehensive Benchmarking** - 6 topologies, 3 algorithms, multiple metrics
4. **Scalability Analysis** - Up to 900 QUBO variables analyzed

#### Key Results

- Greedy algorithm achieves load imbalance as low as 0.007
- QUBO formulation achieves 100% constraint feasibility
- QAOA requires problem decomposition for practical deployment
- Network topology significantly impacts QUBO density (0.257 - 1.001)

#### Mathematical Equations

The paper includes:
- 50+ numbered equations
- Constraint encoding proofs
- QAOA circuit construction
- Ising transformation
- Complexity analysis

### Citations

The paper includes 28 citations from:
- Core QAOA papers (Farhi et al., Zhou et al.)
- QUBO formulation (Glover et al., Lucas)
- Quantum networks (Mastroianni et al., Do et al.)
- NISQ algorithms (Preskill, Bharti et al.)
- Recent advances (He et al. 2025, Keyela et al. 2025)

All citations are properly formatted in IEEE style.

### Figures Reference

Figures are linked from the test results directory:
```
../test_results_20251015_221733/{topology}/plots/
```

Available plots for each topology:
- `network_topology.png` - Network graph visualization
- `load_distribution.png` - Node utilization distribution
- `performance_comparison.png` - Algorithm comparison
- `assignment_*.png` - Task assignment heatmaps
- `utilization_histogram.png` - Utilization distribution

### Customization

#### Change Figure Paths

If you move the test results, update figure paths in `main.tex`:
```latex
\includegraphics[width=\textwidth]{path/to/your/plots/network_topology.png}
```

#### Adjust Layout

Change margins:
```latex
\usepackage[margin=1in]{geometry}  % Change to margin=0.75in for tighter layout
```

#### Add Authors

Replace anonymous authors section:
```latex
\author{
  Your Name\\
  \textit{Your Institution}\\
  \texttt{your.email@institution.edu}
}
```

### Paper Metrics

- **Pages:** ~20 (with figures and tables)
- **Words:** ~8,000
- **Equations:** 50+
- **Figures:** 15+
- **Tables:** 4
- **References:** 28

### License

This paper references the MIT-licensed quantum load balancing codebase.

### Contact

For questions about the paper or implementation, please refer to the main project repository.

---

**Last Updated:** October 16, 2025
