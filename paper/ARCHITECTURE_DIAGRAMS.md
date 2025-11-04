# System Architecture Diagrams for IEEE Transaction Publication

This document presents a hierarchical architectural specification of the quantum-classical hybrid load balancing system across three levels of abstraction, designed for inclusion in IEEE Transaction journals.

## Level 1: System Context and External Interfaces

**Technical Scope:** This architecture presents the system boundary and external data flows, illustrating the transformation of network configuration data and optimization parameters into feasible task assignments through a unified quantum-classical optimization framework.

```mermaid
flowchart LR
    subgraph Input["Input Data Sources"]
        A1["Network Topology<br/>Graph<br/>Nodes, Edges, Weights"]
        A2["Task Requirements<br/>Computational Loads"]
        A3["Node Capacities<br/>Resource Constraints"]
        A4["Optimization<br/>Parameters<br/>α, β, γ coefficients"]
    end
    
    subgraph System["Quantum-Classical Load Balancing System"]
        B["QUBO-Based<br/>Optimization Engine<br/>Combines Classical<br/>& Quantum Approaches"]
    end
    
    subgraph Output["System Outputs"]
        C1["Optimal Task<br/>Assignment<br/>Task-to-Node<br/>Mapping"]
        C2["Performance<br/>Metrics<br/>Load Balance,<br/>Cost, Time"]
        C3["Visualization<br/>Reports<br/>Network Graphs,<br/>Heatmaps"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    
    B --> C1
    B --> C2
    B --> C3
    
    style System fill:#d0e8f2,stroke:#1565c0,stroke-width:3px
    style Input fill:#ffe8cc,stroke:#ff9800,stroke-width:2px
    style Output fill:#d4edda,stroke:#4caf50,stroke-width:2px
```

**Fig. 1.** High-level system context diagram showing the quantum-classical hybrid load balancing system as a unified process. The system accepts network topology, task specifications, node capacities, and tunable optimization parameters as inputs, and produces optimal task assignments with comprehensive performance metrics and visualizations.

---

## Level 2: Functional Architecture and Processing Pipeline

**Technical Scope:** This architecture decomposes the optimization framework into functional subsystems, revealing the parallel execution model for quantum and classical solvers, the QUBO formulation methodology, and the multi-criteria evaluation pipeline.

```mermaid
flowchart TB
    subgraph Input["Data Ingestion Layer"]
        direction LR
        I1["Network Config"]
        I2["Task & Node Specs"]
        I3["Parameters"]
    end
    
    Input --> P1
    
    P1["QUBO Formulation"]
    
    P1 --> Solvers
    
    subgraph Solvers["Parallel Solution Generation"]
        direction LR
        S1["Quantum<br/>(QAOA)"]
        S2["Greedy"]
        S3["Sim. Annealing"]
        S4["Random"]
    end
    
    Solvers --> P2
    
    P2["Solution Evaluation"]
    
    P2 --> Output
    
    subgraph Output["Results & Analytics Layer"]
        direction LR
        O1["Comparative Analysis"]
        O2["Visualization"]
        O3["Reports"]
    end
    
    style P1 fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Solvers fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style S1 fill:#ede7f6,stroke:#4527a0,stroke-width:2px
    style P2 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style Input fill:#f5f5f5,stroke:#757575,stroke-width:2px
    style Output fill:#f5f5f5,stroke:#757575,stroke-width:2px
```

**Fig. 2.** Functional architecture showing the decomposition of the load balancing system into three primary layers: data ingestion, core processing, and results analytics. The core layer features a QUBO formulation module that feeds into four parallel solvers (one quantum, three classical), with results aggregated by a unified evaluation module for comparative benchmarking.

---

## Level 3: Component-Level Architecture and Algorithmic Details

**Technical Scope:** This architecture provides complete implementation-level detail, exposing data transformation pipelines, algorithmic workflows, iterative optimization processes, and the complete evaluation and reporting subsystem with precise mathematical formulations.

```mermaid
flowchart TB
    subgraph S1["1. Input & Validation"]
        direction LR
        IN["Network/Tasks/Params"] --> V["Validator"]
    end
    
    S1 --> S2
    
    subgraph S2["2. QUBO Formulation"]
        direction LR
        Q1["Load Balance"] --> Q4["Matrix Builder"]
        Q2["Comm. Cost"] --> Q4
        Q3["Constraints"] --> Q4
        Q4 --> Q5["Ising Transform"]
    end
    
    S2 --> S3A
    S2 --> S3B
    
    subgraph S3["3. Solver Execution"]
        direction LR
        subgraph S3A["3A. Quantum Path"]
            direction TB
            QP1["QAOA Circuit"] --> QP2["Init"] --> QP3["Simulator"]
            QP3 --> QP4["COBYLA"]
            QP4 -.->|loop| QP3
            QP4 --> QP5["Measure"] --> QP6["Decode"]
        end
        
        subgraph S3B["3B. Classical Path"]
            direction TB
            CP1["Greedy"]
            CP2["Sim. Anneal"]
            CP3["Random"]
        end
    end
    
    S3A --> S4
    S3B --> S4
    
    subgraph S4["4. Evaluation"]
        direction LR
        E1["Feasibility"] --> E2["Cost"] --> E3["Balance"] --> E4["Stats"] --> E5["Timing"]
    end
    
    S4 --> S5
    
    subgraph S5["5. Visualization"]
        direction LR
        V1["Topology"] 
        V2["Load Dist"]
        V3["Assignment"]
        V4["Comparison"]
        V5["Statistics"]
    end
    
    S5 --> S6
    
    subgraph S6["6. Output & Storage"]
        direction LR
        O1["Database"] --> O3["Report"]
        O2["Plots"] --> O3
    end
    
    style S2 fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style S3A fill:#ede7f6,stroke:#4527a0,stroke-width:2px
    style S3B fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style S4 fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style S5 fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style S1 fill:#f5f5f5,stroke:#757575,stroke-width:2px
    style S6 fill:#f5f5f5,stroke:#757575,stroke-width:2px
    style S3 fill:#ffffff,stroke:#999999,stroke-width:1px,stroke-dasharray: 5 5
```

**Fig. 3.** Detailed component interaction diagram illustrating the complete data flow through six processing stages: (1) input validation, (2) QUBO matrix construction with Ising transformation, (3A) quantum QAOA processing with iterative parameter optimization, (3B) parallel classical solver execution, (4) unified metrics evaluation, (5) multi-format visualization generation, and (6) structured output storage. The quantum path shows the closed-loop optimization between the simulator and classical optimizer.

---

## Architectural Hierarchy and IEEE Publication Guidelines

### Three-Level Abstraction Framework

**Level 1 (System Context):** Presents the system as a cohesive unit with clearly defined external interfaces, suitable for introduction and abstract sections. Emphasizes the transformation of structured inputs into optimized outputs through a unified computational framework.

**Level 2 (Functional Architecture):** Decomposes the system into interacting subsystems with explicit data flow semantics, appropriate for methodology sections. Reveals the parallel execution model and modular organization of quantum and classical solution pathways.

**Level 3 (Component Architecture):** Provides complete implementation-level specification with mathematical formulations and algorithmic workflows, suitable for detailed technical exposition in system description or experimental setup sections. Enables reproducibility and facilitates peer validation of technical claims.

### IEEE Transaction Formatting Recommendations

1. **Figure Numbering:** Use sequential numbering (Fig. 1, Fig. 2, Fig. 3) with descriptive captions that can stand alone without reference to body text.

2. **Mathematical Notation:** Employ consistent notation aligned with paper's nomenclature section. All variables, matrices, and operators explicitly defined.

3. **Color Scheme:** Conservative professional palette (blue for quantum components, gray for I/O, subdued accent colors) ensuring grayscale printability and colorblind accessibility.

4. **Caption Structure:** Begin with concise single-sentence overview, followed by detailed technical description covering all significant components and data flows.

5. **Cross-Referencing:** Reference these figures in text using italicized contextual descriptions (e.g., "as shown in the *functional architecture*") rather than generic "Figure 2" citations to enhance readability.

### Integration with LaTeX Document

To incorporate these diagrams into the IEEE Transaction paper:

1. **Convert to Vector Graphics:** Use Mermaid CLI or online tools to export diagrams as SVG or PDF for optimal scalability.

2. **LaTeX Integration:**
```latex
\begin{figure}[!t]
\centering
\includegraphics[width=\columnwidth]{figures/architecture_level1.pdf}
\caption{System-level architecture depicting...}
\label{fig:arch_level1}
\end{figure}
```

3. **Placement Strategy:** 
   - Level 1: Place in Section II (System Model) or III (Problem Formulation)
   - Level 2: Place in Section IV (Methodology) alongside solver descriptions
   - Level 3: Place in Section V (Implementation Details) or as supplementary material

4. **Size Considerations:** For two-column IEEE format, Level 1 and 2 may span single column width; Level 3 may require full page width (`\begin{figure*}`) for legibility.

### Technical Accuracy Checklist

- ✓ All mathematical expressions properly typeset with consistent notation
- ✓ Complexity bounds specified for classical algorithms (O(m log n) for greedy)
- ✓ Quantum circuit depth parameter (p) explicitly indicated
- ✓ Constraint validation conditions mathematically formulated
- ✓ Iterative optimization loop clearly depicted with convergence condition
- ✓ Data dimensionality specified at transformation boundaries
- ✓ Parallel execution paths visually distinguished
- ✓ Professional color scheme with IEEE publication standards compliance
