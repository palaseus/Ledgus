# Ledgus Data Flow Diagram

## High-Level Data Flow

```mermaid
graph TB
    subgraph "Blockchain Networks"
        ETH[Ethereum Goerli]
        SOL[Solana Devnet]
        POLY[Polygon Mumbai]
    end
    
    subgraph "Consensus Ingestor"
        ETH_P[Ethereum Parser]
        SOL_P[Solana Parser]
        POLY_P[Polygon Parser]
        CI[Consensus Ingestor]
    end
    
    subgraph "State Mirror"
        SM[State Mirror Manager]
        WASM[WASM Runtime]
        UT[Universal Tokens]
    end
    
    subgraph "Swap Simulator"
        SS[Swap Simulator]
        PF[Path Finder]
        SC[Slippage Calculator]
        RA[Risk Analyzer]
    end
    
    subgraph "Query Layer"
        QL[Query Interface]
        API[REST API]
        UI[User Interface]
    end
    
    ETH --> ETH_P
    SOL --> SOL_P
    POLY --> POLY_P
    
    ETH_P --> CI
    SOL_P --> CI
    POLY_P --> CI
    
    CI --> SM
    SM --> WASM
    WASM --> UT
    
    UT --> SS
    SS --> PF
    PF --> SC
    SC --> RA
    
    RA --> QL
    QL --> API
    API --> UI
```

## Detailed Component Interactions

### 1. Consensus Ingestion Flow

```mermaid
sequenceDiagram
    participant BC as Blockchain
    participant P as Parser
    participant CI as Consensus Ingestor
    participant CS as Chain State
    
    BC->>P: Raw Block Data
    P->>P: Parse Headers
    P->>P: Extract Transactions
    P->>P: Validate Merkle Proofs
    P->>P: Extract Token Transfers
    P->>CI: Parsed Data
    CI->>CI: Calculate Balances
    CI->>CS: Chain State Object
    CS->>CS: Store Deterministic State
```

### 2. State Mirroring Flow

```mermaid
sequenceDiagram
    participant CS as Chain State
    participant SM as State Mirror
    participant WASM as WASM Runtime
    participant UT as Universal Tokens
    
    CS->>SM: Chain State Data
    SM->>SM: Create Universal Tokens
    SM->>WASM: Initialize Runtime
    WASM->>WASM: Process Token Data
    WASM->>UT: Universal Token Objects
    UT->>UT: Store in Memory
    UT->>SM: Query Results
```

### 3. Swap Simulation Flow

```mermaid
sequenceDiagram
    participant Q as Query Request
    participant SS as Swap Simulator
    participant PF as Path Finder
    participant RC as Rate Calculator
    participant SA as Slippage Analyzer
    participant SR as Simulation Result
    
    Q->>SS: Swap Request
    SS->>PF: Find Paths
    PF->>RC: Calculate Rates
    RC->>SA: Analyze Slippage
    SA->>SR: Generate Result
    SR->>Q: Return Simulation
```

## Data Structures Flow

### Universal Token Creation

```mermaid
graph LR
    subgraph "Input Data"
        TX[Transaction Data]
        BL[Block Data]
        AD[Address Data]
    end
    
    subgraph "Processing"
        ET[Extract Tokens]
        CB[Calculate Balances]
        VS[Validate Signatures]
    end
    
    subgraph "Output"
        UT[Universal Token]
        UL[Owner Ledger]
        CS[Contract State]
    end
    
    TX --> ET
    BL --> ET
    AD --> ET
    
    ET --> CB
    CB --> VS
    VS --> UT
    
    UT --> UL
    UT --> CS
```

### Swap Path Discovery

```mermaid
graph TD
    subgraph "Input"
        SR[Swap Request]
        TS[Token States]
    end
    
    subgraph "Path Finding"
        DP[Direct Path]
        CP[Cross-Chain Path]
        MP[Multi-Hop Path]
    end
    
    subgraph "Analysis"
        RC[Rate Calculation]
        SC[Slippage Calculation]
        RA[Risk Assessment]
    end
    
    subgraph "Output"
        BP[Best Path]
        AP[Alternative Paths]
        SR_Out[Simulation Result]
    end
    
    SR --> DP
    SR --> CP
    SR --> MP
    
    DP --> RC
    CP --> RC
    MP --> RC
    
    RC --> SC
    SC --> RA
    
    RA --> BP
    RA --> AP
    BP --> SR_Out
    AP --> SR_Out
```

## Error Handling Flow

### Consensus Ingestion Errors

```mermaid
graph TD
    subgraph "Error Types"
        NE[Network Error]
        PE[Parse Error]
        VE[Validation Error]
        CE[Consensus Error]
    end
    
    subgraph "Error Handling"
        ER[Error Recovery]
        RL[Retry Logic]
        FL[Fallback Logic]
        AL[Alert System]
    end
    
    subgraph "Recovery Actions"
        RB[Retry Block]
        SF[Skip Failed Block]
        FB[Fallback to Backup]
        NA[Notify Admin]
    end
    
    NE --> ER
    PE --> ER
    VE --> ER
    CE --> ER
    
    ER --> RL
    RL --> FL
    FL --> AL
    
    RL --> RB
    FL --> SF
    FL --> FB
    AL --> NA
```

### State Mirror Errors

```mermaid
graph TD
    subgraph "Error Types"
        WE[WASM Error]
        ME[Memory Error]
        QE[Query Error]
        SE[State Error]
    end
    
    subgraph "Error Handling"
        WR[WASM Restart]
        MR[Memory Reset]
        QR[Query Retry]
        SR[State Recovery]
    end
    
    subgraph "Recovery Actions"
        RI[Runtime Initialization]
        MS[Memory Sanitization]
        QC[Query Cache]
        SS[State Snapshot]
    end
    
    WE --> WR
    ME --> MR
    QE --> QR
    SE --> SR
    
    WR --> RI
    MR --> MS
    QR --> QC
    SR --> SS
```

## Performance Monitoring Flow

### Metrics Collection

```mermaid
graph LR
    subgraph "Data Sources"
        CI[Consensus Ingestor]
        SM[State Mirror]
        SS[Swap Simulator]
        QL[Query Layer]
    end
    
    subgraph "Metrics"
        TP[Throughput]
        LT[Latency]
        AC[Accuracy]
        AV[Availability]
    end
    
    subgraph "Analysis"
        AG[Aggregation]
        AL[Alerting]
        RP[Reporting]
        VI[Visualization]
    end
    
    CI --> TP
    SM --> LT
    SS --> AC
    QL --> AV
    
    TP --> AG
    LT --> AG
    AC --> AG
    AV --> AG
    
    AG --> AL
    AG --> RP
    AG --> VI
```

## Security Validation Flow

### Data Integrity Checks

```mermaid
graph TD
    subgraph "Input Validation"
        SV[Signature Validation]
        MV[Merkle Validation]
        CV[Consensus Validation]
        TV[Transaction Validation]
    end
    
    subgraph "Processing Validation"
        DV[Deterministic Validation]
        RV[Runtime Validation]
        QV[Query Validation]
        SV2[State Validation]
    end
    
    subgraph "Output Validation"
        RV2[Result Validation]
        CV2[Consistency Validation]
        AV[Accuracy Validation]
        FV[Final Validation]
    end
    
    SV --> DV
    MV --> DV
    CV --> DV
    TV --> DV
    
    DV --> RV
    RV --> QV
    QV --> SV2
    
    SV2 --> RV2
    RV2 --> CV2
    CV2 --> AV
    AV --> FV
```

## Testing Flow

### Test Execution Pipeline

```mermaid
graph LR
    subgraph "Test Types"
        UT[Unit Tests]
        IT[Integration Tests]
        PT[Performance Tests]
        ST[Security Tests]
    end
    
    subgraph "Test Execution"
        TR[Test Runner]
        CR[Coverage Report]
        PR[Performance Report]
        SR[Security Report]
    end
    
    subgraph "Validation"
        CV[Coverage Validation]
        PV[Performance Validation]
        SV[Security Validation]
        OV[Overall Validation]
    end
    
    UT --> TR
    IT --> TR
    PT --> TR
    ST --> TR
    
    TR --> CR
    TR --> PR
    TR --> SR
    
    CR --> CV
    PR --> PV
    SR --> SV
    
    CV --> OV
    PV --> OV
    SV --> OV
```

This comprehensive data flow documentation provides a complete picture of how data moves through the Ledgus system, from blockchain ingestion to final query results, including error handling, performance monitoring, and security validation.
