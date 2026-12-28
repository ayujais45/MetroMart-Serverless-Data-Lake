@'
# MetroMart – Complete Serverless Data Lake Architecture

## 1. Project Overview

MetroMart is a serverless data lake prototype designed to
support batch ingestion, simulated streaming, data quality,
incremental processing, governance, recovery and analytics.

## 2. Overall Project Architecture

```mermaid
flowchart TB

    subgraph SOURCE["1. DATA SOURCES"]
        A["Batch Data<br/>CSV / JSON"]
        B["Streaming Events<br/>Simulated Event Stream"]
    end

    subgraph INGESTION["2. DATA INGESTION"]
        C["Batch Ingestion"]
        D["Streaming Ingestion<br/>Kinesis / Local Simulator"]
    end

    subgraph LAKE["3. DATA LAKE STORAGE"]
        E["RAW ZONE<br/>Original Data"]
        F["QUARANTINE ZONE<br/>Invalid / Rejected Records"]
        G["CURATED ZONE<br/>Cleaned and Validated Data"]
    end

    subgraph PROCESSING["4. PROCESSING AND DATA QUALITY"]
        H["Data Validation"]
        I["Data Cleaning and Transformation<br/>Python / PySpark"]
        J["Deduplication and Idempotency"]
        K["Incremental Processing"]
        L["Schema Evolution"]
        M["Data Contract Validation"]
    end

    subgraph GOVERNANCE["5. GOVERNANCE AND SECURITY"]
        N["Access Control<br/>AWS IAM"]
        O["Encryption<br/>AWS KMS"]
        P["Data Catalog<br/>AWS Glue Catalog"]
    end

    subgraph ANALYTICS["6. ANALYTICS AND CONSUMPTION"]
        Q["Amazon Athena"]
        R["Business Analytics<br/>Reports and Queries"]
    end

    subgraph OPERATIONS["7. MONITORING AND RECOVERY"]
        S["CloudWatch<br/>Logs and Alerts"]
        T["Workflow Orchestration<br/>Step Functions / Glue Workflows"]
        U["Backup and Disaster Recovery"]
        V["Late Event Handling<br/>Backfill and Replay"]
    end

    subgraph ADVANCED["8. ADVANCED EXTENSIONS"]
        W["A. Event-Time Windowing"]
        X["B. Schema Evolution"]
        Y["C. Cost Optimization<br/>Parquet and Partitioning"]
        Z["D. Data Contracts"]
        AA["E. Observability and Alerting"]
        AB["F. Small File Compaction"]
        AC["G. Disaster Recovery"]
        AD["H. Infrastructure as Code<br/>Terraform"]
    end

    subgraph TESTING["9. FAILURE INJECTION AND VALIDATION"]
        AE["Duplicate Delivery"]
        AF["Late-Arriving Events"]
        AG["Schema Drift"]
        AH["Partial Pipeline Failure"]
        AI["Permission Denial"]
        AJ["Bad Records"]
    end

    A --> C
    B --> D
    C --> E
    D --> E

    E --> H
    H -->|Valid| I
    H -->|Invalid| F
    I --> J
    J --> K
    K --> G

    L -.-> H
    M -.-> H
    G --> P
    P --> Q
    Q --> R

    N -.-> E
    N -.-> F
    N -.-> G
    O -.-> E
    O -.-> G

    T -.-> C
    T -.-> I
    S -.-> C
    S -.-> I

    U -.-> E
    U -.-> G
    V -.-> K

    W -.-> D
    X -.-> L
    Y -.-> G
    Z -.-> M
    AA -.-> S
    AB -.-> G
    AC -.-> U
    AD -.-> GOVERNANCE

    AE -.-> J
    AF -.-> V
    AG -.-> L
    AH -.-> T
    AI -.-> N
    AJ -.-> H