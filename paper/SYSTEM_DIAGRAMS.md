# Quantum Load Balancing System Architecture - Mermaid Diagrams

## 1. Complete System Architecture

```mermaid
graph TB
    subgraph Input["📥 Input Layer"]
        A[Network Topology<br/>Nodes & Edges] 
        B[Task Specifications<br/>Loads & Requirements]
        C[Parameters<br/>α, β, γ]
    end
    
    subgraph Formulation["🔢 Problem Formulation Layer"]
        D[Load Balancing Problem<br/>Multi-Objective Optimization]
        E[Objective Functions<br/>• Load Variance<br/>• Communication Cost<br/>• Constraints]
    end
    
    subgraph QUBO["⚛️ QUBO Encoding Layer"]
        F[QUBO Encoder]
        F --> F1[Load Imbalance Term<br/>γ·Σ(Uᵢ-Ū)²]
        F --> F2[Communication Cost<br/>α·Σwᵢₖ|Uᵢ-Uₖ|]
        F --> F3[Constraint Penalty<br/>β·Σ(1-Σxᵢⱼ)²]
        F1 & F2 & F3 --> G[QUBO Matrix Q<br/>nm×nm variables]
    end
    
    subgraph Solvers["🖥️ Solver Layer"]
        G --> H{Solver Selection}
        
        H -->|Quantum| I[Quantum Solvers]
        H -->|Classical| J[Classical Solvers]
        
        subgraph Quantum["💎 Quantum Branch"]
            I --> I1[Ising Transform<br/>x∈{0,1} → σ∈{-1,+1}]
            I1 --> I2[QAOA Circuit<br/>p layers]
            I2 --> I3[Variational Optimization<br/>COBYLA/SPSA]
            I3 --> I4[Quantum Measurement<br/>Sampling]
        end
        
        subgraph Classical["🔧 Classical Branch"]
            J --> J1[Greedy Heuristic<br/>O(m log m)]
            J --> J2[Simulated Annealing<br/>D-Wave Ocean]
            J --> J3[Random Baseline<br/>Lower Bound]
        end
    end
    
    subgraph Results["📊 Results Layer"]
        I4 & J1 & J2 & J3 --> K[Solution Decoder]
        K --> L[Assignment Matrix<br/>n×m binary]
        L --> M[Performance Metrics]
        M --> M1[Cost Function]
        M --> M2[Load Imbalance]
        M --> M3[Utilization]
        M --> M4[Solve Time]
    end
    
    subgraph Visualization["📈 Visualization Layer"]
        M --> N[Network Topology Plot]
        M --> O[Load Distribution]
        M --> P[Assignment Heatmap]
        M --> Q[Performance Comparison]
    end
    
    A & B & C --> D
    D --> E
    E --> F
    
    style Input fill:#e1f5ff
    style Formulation fill:#fff4e1
    style QUBO fill:#ffe1f5
    style Solvers fill:#e1ffe1
    style Quantum fill:#d4f1f4
    style Classical fill:#f4e4d4
    style Results fill:#f5e1ff
    style Visualization fill:#e1ffe8
```

## 2. QAOA Quantum Circuit Architecture

```mermaid
graph LR
    subgraph Initialization["🔵 Initialization"]
        A[|0⟩⊗n] --> B[Hadamard Gates<br/>H⊗n]
        B --> C[|+⟩⊗n<br/>Uniform Superposition]
    end
    
    subgraph Layer1["🔄 QAOA Layer p=1"]
        C --> D1[Cost Hamiltonian<br/>U_C(γ₁)]
        D1 --> D2[Mixer Hamiltonian<br/>U_B(β₁)]
    end
    
    subgraph CostUnit["⚡ Cost Unitary U_C(γ)"]
        E1[Linear Terms<br/>e^(-iγ·hᵢ·Zᵢ)]
        E2[Quadratic Terms<br/>e^(-iγ·Jᵢⱼ·ZᵢZⱼ)]
        E1 & E2 --> E3[Full Cost Evolution]
    end
    
    subgraph MixerUnit["🔀 Mixer Unitary U_B(β)"]
        F1[X Rotations<br/>∏ᵢ Rₓ(2β)]
        F1 --> F2[Quantum Tunneling<br/>Between States]
    end
    
    D1 -.-> E3
    D2 -.-> F2
    
    subgraph Measurement["📏 Measurement"]
        D2 --> G1[Measure in Z basis<br/>Computational Basis]
        G1 --> G2[Bitstring Samples<br/>x ∈ {0,1}ⁿ]
        G2 --> G3[Classical Post-processing]
    end
    
    subgraph Optimization["🎯 Classical Optimization Loop"]
        G3 --> H1[Compute Cost<br/>⟨ψ|H_C|ψ⟩]
        H1 --> H2[COBYLA Optimizer<br/>Update γ, β]
        H2 -.->|Next Iteration| D1
    end
    
    G3 --> I[Best Solution]
    
    style Initialization fill:#e3f2fd
    style Layer1 fill:#f3e5f5
    style CostUnit fill:#fff9c4
    style MixerUnit fill:#e0f2f1
    style Measurement fill:#fce4ec
    style Optimization fill:#e8f5e9
```

## 3. QUBO Encoding Process

```mermaid
graph TD
    subgraph Problem["📋 Problem Definition"]
        A[n Nodes with Capacities Cᵢ]
        B[m Tasks with Loads Lⱼ]
        C[Network Graph G=(N,E)]
    end
    
    A & B & C --> D[Decision Variables<br/>xᵢⱼ ∈ {0,1}<br/>i=1..n, j=1..m]
    
    D --> E{QUBO Components}
    
    E --> F[Component 1:<br/>Load Balance]
    E --> G[Component 2:<br/>Edge Communication]
    E --> H[Component 3:<br/>Constraints]
    
    F --> F1["Expand: Σᵢ(Σⱼ Lⱼxᵢⱼ/Cᵢ - Ū)²"]
    F1 --> F2["Quadratic: Σᵢ Σⱼ Σₖ (LⱼLₖ/Cᵢ²)xᵢⱼxᵢₖ"]
    F2 --> F3["Linear: -2Ū Σᵢ Σⱼ (Lⱼ/Cᵢ)xᵢⱼ"]
    F3 --> F4["Offset: n·Ū²"]
    
    G --> G1["Edge Cost: Σ₍ᵢ,ₖ₎∈E wᵢₖ|Uᵢ-Uₖ|"]
    G1 --> G2["Linearization with<br/>Auxiliary Variables"]
    
    H --> H1["Expand: β·Σⱼ(1 - Σᵢxᵢⱼ)²"]
    H1 --> H2["Quadratic: β·Σⱼ Σᵢ Σₖ xᵢⱼxₖⱼ"]
    H2 --> H3["Linear: -2β·Σⱼ Σᵢ xᵢⱼ"]
    H3 --> H4["Offset: β·m"]
    
    F4 & G2 & H4 --> I[Combine All Terms]
    
    I --> J["QUBO Matrix Q<br/>nm × nm"]
    J --> J1["Diagonal: Qᵢᵢ<br/>(Linear terms)"]
    J --> J2["Off-diagonal: Qᵢⱼ<br/>(Quadratic terms)"]
    
    J --> K["Total: f(x) = Σᵢ Σⱼ Qᵢⱼxᵢxⱼ + offset"]
    
    style Problem fill:#e3f2fd
    style F fill:#fff9c4
    style G fill:#f3e5f5
    style H fill:#e0f2f1
    style I fill:#ffebee
```

## 4. Classical Solver Comparison

```mermaid
graph LR
    subgraph Input["Input: QUBO Problem"]
        A[QUBO Matrix Q<br/>nm × nm]
    end
    
    A --> B{Solver Type}
    
    subgraph Greedy["🎯 Greedy Algorithm"]
        B --> C1[Sort Tasks by Load<br/>Descending]
        C1 --> C2[Initialize Empty<br/>Assignment]
        C2 --> C3{More Tasks?}
        C3 -->|Yes| C4[Find Node with<br/>Min Utilization]
        C4 --> C5[Assign Task]
        C5 --> C6[Update Loads]
        C6 --> C3
        C3 -->|No| C7[Greedy Solution<br/>O(m log m)]
    end
    
    subgraph SA["🔥 Simulated Annealing"]
        B --> D1[Initialize Random<br/>Assignment]
        D1 --> D2[Set Temperature T₀]
        D2 --> D3{T > Tₓ?}
        D3 -->|Yes| D4[Random Neighbor<br/>Flip Assignment]
        D4 --> D5{Accept?<br/>ΔE or exp(-ΔE/T)}
        D5 -->|Yes| D6[Update Solution]
        D5 -->|No| D7[Keep Current]
        D6 & D7 --> D8[Cool Down<br/>T ← 0.95·T]
        D8 --> D3
        D3 -->|No| D9[SA Solution<br/>O(T·nm)]
    end
    
    subgraph Random["🎲 Random Baseline"]
        B --> E1[For Each Task]
        E1 --> E2[Assign to<br/>Random Node]
        E2 --> E3[Random Solution<br/>O(m)]
    end
    
    C7 & D9 & E3 --> F[Compare Solutions]
    F --> G[Best Assignment]
    
    style Input fill:#e3f2fd
    style Greedy fill:#e8f5e9
    style SA fill:#fff3e0
    style Random fill:#fce4ec
```

## 5. Data Flow Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Generator as Network Generator
    participant Encoder as QUBO Encoder
    participant QSolver as Quantum Solver
    participant CSolver as Classical Solver
    participant Evaluator as Performance Evaluator
    participant Viz as Visualizer
    
    User->>Generator: Define n nodes, m tasks
    Generator->>Generator: Generate topology<br/>(geometric/hierarchical/mesh/etc)
    Generator->>Generator: Assign capacities & loads
    Generator-->>Encoder: Network + Tasks
    
    Encoder->>Encoder: Compute load balance term
    Encoder->>Encoder: Compute edge costs
    Encoder->>Encoder: Compute constraint penalties
    Encoder->>Encoder: Build QUBO matrix Q
    Encoder-->>QSolver: QUBO (if nm ≤ 20)
    Encoder-->>CSolver: QUBO (always)
    
    alt Quantum Path (QAOA)
        QSolver->>QSolver: Convert QUBO → Ising
        QSolver->>QSolver: Build quantum circuit (p layers)
        QSolver->>QSolver: Initialize parameters γ, β
        loop Variational Optimization
            QSolver->>QSolver: Execute circuit
            QSolver->>QSolver: Measure samples
            QSolver->>QSolver: Compute expectation ⟨H_C⟩
            QSolver->>QSolver: Update γ, β (COBYLA)
        end
        QSolver-->>Evaluator: Best bitstring
    end
    
    par Classical Paths
        CSolver->>CSolver: Greedy: sort & assign
        CSolver-->>Evaluator: Greedy solution
    and
        CSolver->>CSolver: SA: anneal & optimize
        CSolver-->>Evaluator: SA solution
    and
        CSolver->>CSolver: Random assignment
        CSolver-->>Evaluator: Random solution
    end
    
    Evaluator->>Evaluator: Decode assignments
    Evaluator->>Evaluator: Compute cost function
    Evaluator->>Evaluator: Compute load imbalance
    Evaluator->>Evaluator: Compute utilization
    Evaluator->>Evaluator: Measure solve time
    Evaluator-->>Viz: All metrics
    
    Viz->>Viz: Plot network topology
    Viz->>Viz: Plot load distribution
    Viz->>Viz: Plot assignment heatmaps
    Viz->>Viz: Plot performance comparison
    Viz-->>User: Results + Visualizations
```

## 6. Scalability Analysis

```mermaid
graph TB
    subgraph ProblemSize["Problem Size Growth"]
        A[n nodes × m tasks]
        A --> B[Variables: nm]
        A --> C[Quadratic Terms: O(n²m + nm²)]
    end
    
    subgraph QuantumLimits["🔬 Quantum Constraints (NISQ)"]
        B --> D{nm ≤ 20?}
        D -->|Yes| E[✓ Small Geometric<br/>n=5, m=10<br/>50 qubits]
        D -->|No| F[✗ Medium+<br/>n≥10, m≥25<br/>300+ qubits]
        
        E --> G[Statevector<br/>Simulation<br/>2⁵⁰ states]
        F --> H[Decomposition<br/>Required]
    end
    
    subgraph ClassicalScaling["💻 Classical Performance"]
        B --> I[Greedy: O(nm log m)]
        B --> J[SA: O(T·nm)]
        B --> K[Exact: O(2^nm)]
        
        I --> L[✓ Fast<br/>μs-ms]
        J --> M[⚠️ Moderate<br/>ms-seconds]
        K --> N[✗ Intractable<br/>nm > 30]
    end
    
    subgraph Solutions["🔧 Scaling Solutions"]
        H --> O[Graph Partitioning]
        H --> P[Quantum Annealing<br/>D-Wave 5000+ qubits]
        H --> Q[Hybrid<br/>Quantum-Classical]
        
        O --> R[Divide into<br/>Subproblems]
        P --> S[Specialized<br/>Hardware]
        Q --> T[Iterative<br/>Refinement]
    end
    
    style ProblemSize fill:#e3f2fd
    style QuantumLimits fill:#f3e5f5
    style ClassicalScaling fill:#e8f5e9
    style Solutions fill:#fff9c4
```

## 7. System Layers Overview

```mermaid
graph TB
    subgraph L1["Layer 1: Input Processing"]
        A1[Network Topology]
        A2[Task Specifications]
        A3[Optimization Parameters]
    end
    
    subgraph L2["Layer 2: Problem Formulation"]
        B1[Load Balancing Objective]
        B2[Communication Cost Model]
        B3[Constraint Definition]
    end
    
    subgraph L3["Layer 3: QUBO Encoding"]
        C1[Variable Mapping xᵢⱼ]
        C2[Matrix Construction Q]
        C3[Penalty Coefficient Selection]
    end
    
    subgraph L4["Layer 4: Optimization"]
        D1[Quantum: QAOA]
        D2[Classical: Greedy/SA]
    end
    
    subgraph L5["Layer 5: Solution Decoding"]
        E1[Bitstring → Assignment]
        E2[Feasibility Check]
        E3[Metric Computation]
    end
    
    subgraph L6["Layer 6: Analysis & Visualization"]
        F1[Performance Metrics]
        F2[Topology Plots]
        F3[Comparative Analysis]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
    
    style L1 fill:#e3f2fd
    style L2 fill:#f3e5f5
    style L3 fill:#fff9c4
    style L4 fill:#e8f5e9
    style L5 fill:#fce4ec
    style L6 fill:#e0f2f1
```

## How to Use These Diagrams

1. **Copy any diagram code** above
2. **Paste into**:
   - GitHub (supports Mermaid natively)
   - [Mermaid Live Editor](https://mermaid.live/)
   - VSCode with Mermaid plugin
   - Notion, GitLab, or other Mermaid-compatible tools

3. **For the paper**: Convert to images using:
   ```bash
   # Using mermaid-cli
   mmdc -i diagram.mmd -o diagram.png
   ```

## Legend

- 🔵 **Blue** - Input/Initialization
- 🟣 **Purple** - Quantum Operations
- 🟢 **Green** - Classical Operations
- 🟡 **Yellow** - Encoding/Processing
- 🔴 **Red** - Output/Results
- ⚡ **Diamonds** - Decision Points
- 📦 **Boxes** - Processing Steps
- ➡️ **Arrows** - Data Flow
