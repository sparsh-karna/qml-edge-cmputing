# Paper Quick Reference Guide

## Document Information

**Title:** Quantum Approximate Optimization for Load Balancing in Edge Computing: A QUBO-Based Approach with QAOA

**Format:** Single-column journal article (11pt, A4)

**Estimated Length:** 20 pages

**Date:** October 16, 2025

## Paper Structure at a Glance

### Section Breakdown

| Section | Pages | Content |
|---------|-------|---------|
| Abstract | 0.5 | Problem statement, methodology, key results |
| Introduction | 2 | Motivation, related work, contributions |
| Problem Formulation | 2 | Mathematical definition, objective functions |
| QUBO Transformation | 3 | Constraint encoding, matrix construction, proofs |
| QAOA Algorithm | 2.5 | Ising mapping, circuit structure, optimization |
| Classical Baselines | 1.5 | Greedy, simulated annealing, random |
| Experimental Setup | 1.5 | Topologies, parameters, metrics |
| Results and Analysis | 5 | Performance tables, topology analysis, figures |
| Discussion | 2 | Scalability, quantum advantage, future directions |
| Conclusion | 1 | Summary and future work |

## Key Mathematical Content

### Core Equations

1. **Load Balancing Objective** (Eq. 3)
   ```
   f_balance(x) = Σᵢ (Uᵢ - Ū)²
   ```

2. **Communication Cost** (Eq. 5)
   ```
   f_comm(x) = Σ_{(i,k)∈E} w_ik |Uᵢ - Uₖ|
   ```

3. **Constraint Penalty** (Eq. 6)
   ```
   f_constraint(x) = β Σⱼ (1 - Σᵢ x_ij)²
   ```

4. **Complete QUBO** (Eq. 8)
   ```
   f_QUBO(x) = γ·f_balance(x) + α·f_comm(x) + β·f_constraint(x)
   ```

5. **QAOA State** (Eq. 14)
   ```
   |ψ(γ,β)⟩ = U_B(β_p)U_C(γ_p)···U_B(β_1)U_C(γ_1)|+⟩^⊗n
   ```

### Theorems and Proofs

- **Lemma 1:** Penalty method ensures constraint satisfaction
- **Proof:** By contradiction, showing infeasible solutions have higher cost

## Tables

### Table 1: Performance Comparison
- 6 network topologies
- 3 algorithms (Greedy, Random, Simulated Annealing)
- Metrics: Cost, Imbalance, Avg Util, Time, Feasibility

### Table 2: QUBO Statistics
- Variables count
- Linear and quadratic terms
- QUBO density
- Constant offset

### Table 3: Computational Complexity
- Time complexity
- Space complexity
- Quantum resource requirements

### Table 4: Related Work Comparison
- Prior quantum optimization approaches
- Problem sizes
- Benchmarking quality

## Figures

### Network Topologies (6 figures)
1. Small Geometric (n=5, m=10)
2. Medium Hierarchical (n=12, m=25)
3. Dense Mesh (n=10, m=30)
4. Star Bottleneck (n=15, m=40)
5. Clustered Regions (n=18, m=50)
6. Scale-Free Large (n=20, m=45) - if available

### Performance Visualizations
- Load distribution comparisons
- Assignment heatmaps (Greedy vs SA vs Random)
- Utilization histograms
- Performance comparison bar charts

## Experimental Results Summary

### Problem Sizes
- **Smallest:** 50 QUBO variables (5 nodes × 10 tasks)
- **Largest:** 900 QUBO variables (18 nodes × 50 tasks)
- **Most Complex:** 404,500 quadratic terms (Scale-Free)

### Key Findings
- Greedy achieves imbalance as low as 0.007
- 100% constraint feasibility across all experiments
- QAOA limited to ~20 qubits on current hardware
- Network topology impacts QUBO density (0.257 - 1.001)

### Performance Rankings
1. **Best Cost:** Greedy (all topologies)
2. **Best Time:** Random < Greedy << Simulated Annealing
3. **Best Imbalance:** Greedy (0.007 - 0.029)

## Citations (28 total)

### Core QAOA (4)
- Farhi 2014 - Original QAOA paper
- Zhou 2018 - Performance analysis
- Farhi 2022 - Infinite size analysis
- Blekos 2024 - Comprehensive review

### QUBO Formulation (3)
- Glover 2018 - QUBO tutorial
- Lucas 2014 - Ising formulations
- Fujii 2025 - Parameter optimization

### Quantum Networks (5)
- Mastroianni 2024 - Cloud/edge allocation
- Suryotrisongko 2022 - Load balancing survey
- Do 2023 - Edge node placement
- Panigrahy 2025 - Distributed allocation
- Keyela 2025 - RAN slicing

### NISQ Algorithms (4)
- Preskill 2018 - NISQ era definition
- Bharti 2022 - NISQ algorithms review
- Moll 2018 - Variational algorithms
- Nannicini 2019 - Hybrid heuristics

### Advanced QAOA (4)
- Yu 2022 - Adaptive bias fields
- Lee 2022 - Parameter fixing
- Kim 2024 - Distributed QAOA
- He 2025 - Fault-tolerant QAOA

### Applications (3)
- Kurowski 2023 - Job shop scheduling
- Silva 2023 - Distribution networks
- Cattelan 2024 - Routing problems
- Rathore 2025 - HPC load balancing

### Classical Methods (2)
- Ahmed 2021 - Edge computing survey
- Vardoyan 2022 - Network utility

### Optimization (2)
- Sweke 2020 - Stochastic gradient descent
- Choi 2019 - QAOA tutorial

## Writing Style

### Mathematical Notation
- Sets: Calligraphic (𝒩, 𝒯, ℰ)
- Matrices: Bold uppercase (Q, H)
- Vectors: Bold lowercase (x, γ, β)
- Scalars: Italic (n, m, α, β, γ)

### Algorithm Presentation
- Pseudocode using `algorithmic` package
- Line numbers for reference
- Clear input/output specifications
- Complexity analysis included

### Figure Guidelines
- Width: 0.48\textwidth for side-by-side
- Width: 0.8\textwidth for full-width
- Captions: Descriptive with key insights
- Labels: fig:topology_name

### Citation Style
- IEEE format (numerical, e.g., [1], [2,3])
- In-text: "as shown by Farhi et al. \cite{Farhi2014}"
- URLs included for arXiv papers

## Compilation Notes

### Required Packages
```latex
amsmath, amssymb, amsthm      % Mathematics
algorithm, algorithmic         % Algorithms
graphicx, subcaption          % Figures
booktabs, multirow            % Tables
hyperref, cite                % References
```

### Build Process
1. pdflatex main.tex (generate aux files)
2. bibtex main (process citations)
3. pdflatex main.tex (include citations)
4. pdflatex main.tex (resolve references)

### Common Issues
- **Missing figures:** Check relative paths to test_results_20251015_221733/
- **Bibliography errors:** Ensure all \cite{} keys match .bib entries
- **Overfull hbox:** Long equations may need manual line breaks

## Customization Tips

### Add Your Institution
```latex
\author{
  Your Name\\
  \textit{Department of Computer Science}\\
  \textit{Your University}\\
  \texttt{yourname@university.edu}
}
```

### Change Page Layout
```latex
\usepackage[margin=0.75in]{geometry}  % Tighter margins
```

### Add More Results
```latex
\subsection{Additional Topology}
% Add your results here
```

### Include Appendix
```latex
\appendix
\section{Supplementary Material}
% Additional proofs, data, etc.
```

## Future Enhancements

Potential additions to strengthen the paper:

1. **Appendix with QUBO Matrix Example**
   - Show explicit matrix for small instance (n=2, m=3)

2. **Algorithmic Complexity Proofs**
   - Detailed analysis of greedy algorithm

3. **Parameter Sensitivity Study**
   - Vary α, β, γ and show impact on solution quality

4. **QAOA Circuit Diagram**
   - Visual representation of quantum circuit for p=1

5. **Comparison with Gurobi/CPLEX**
   - Optimal solutions from commercial solvers

6. **Real Hardware Results**
   - IBM Quantum or IonQ experimental data

7. **Error Analysis**
   - Impact of quantum noise on solution quality

8. **Scalability Projections**
   - Extrapolate to 1000+ qubit systems

## Paper Checklist

Before submission, verify:

- [ ] All figures render correctly
- [ ] All citations are present in bibliography
- [ ] No "??" references in compiled PDF
- [ ] Tables are properly formatted
- [ ] Equations are numbered consistently
- [ ] Abstract is self-contained
- [ ] Contribution list is clear
- [ ] Future work is specific
- [ ] Acknowledgments included (if applicable)
- [ ] Author information updated (remove "Anonymous")
- [ ] Page numbers added (if required by venue)
- [ ] Two-column format (if required by venue)

## Target Venues

Suitable for submission to:

### Quantum Computing Journals
- Quantum (open access)
- npj Quantum Information
- Quantum Science and Technology
- Physical Review A

### Computer Science Journals
- ACM Transactions on Quantum Computing
- IEEE Transactions on Quantum Engineering
- IEEE Access (open access)

### Conferences
- QCE (IEEE Quantum Week)
- AQIS (Asian Quantum Information Science)
- QIP (Quantum Information Processing)
- TQC (Theory of Quantum Computation)

### Interdisciplinary
- Scientific Reports
- Nature Communications (if results strengthen)
- Physical Review Research

---

**Document Version:** 1.0  
**Last Updated:** October 16, 2025
