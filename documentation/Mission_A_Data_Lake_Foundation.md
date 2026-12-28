# MISSION A – DATA LAKE FOUNDATION

## 1. Introduction

The objective of Mission A is to design the foundation of a data lake for the MetroMart retail analytics platform.

A data lake is a centralized storage system that can store large volumes of structured, semi-structured, and unstructured data in their original or processed formats.

MetroMart receives retail information from different sources, such as customer orders, product details, sales transactions, and streaming events.

The proposed data lake architecture organizes this information into different storage layers to support data quality, processing, security, and analytics.

## 2. Objectives

- Design a centralized data lake architecture.
- Organize incoming data into logical storage zones.
- Support batch and streaming data ingestion.
- Separate original, invalid, and processed records.
- Provide a scalable foundation for future data processing.
- Support governance, security, and analytics.

## 3. Data Lake Architecture Flowchart

```mermaid
flowchart TD
    A["Retail Data Sources"] --> B["Data Ingestion Layer"]

    A1["Orders and Transactions"] --> A
    A2["Customer and Product Data"] --> A
    A3["Streaming Events"] --> A

    B --> C["Raw Data Layer - Amazon S3"]

    C --> D["Data Validation and Quality Checks"]

    D -->|Valid Records| E["Curated Data Layer"]
    D -->|Invalid Records| F["Quarantine Data Layer"]

    E --> G["Processed and Organized Data"]
    G --> H["AWS Glue Data Catalog"]
    H --> I["Amazon Athena"]
    I --> J["Retail Analytics and Reports"]

    F --> K["Error Review and Correction"]
    K --> D

    L["IAM and Security Policies"] -.-> C
    L -.-> E
    M["Monitoring and Logging"] -.-> B
    M -.-> D
```

## 4. Architecture Components

### 4.1 Data Sources

The platform receives information from multiple retail systems.

Examples include:
- Customer information.
- Product information.
- Order records.
- Sales transactions.
- Streaming retail events.

### 4.2 Data Ingestion Layer

The ingestion layer collects data from the different sources and transfers it into the data lake.

Two approaches are considered:

- Batch ingestion for periodically received files.
- Streaming ingestion for continuously generated events.

Amazon Kinesis represents the streaming ingestion service in the proposed architecture.

### 4.3 Raw Data Layer

The Raw Layer stores the original incoming data before transformation.

Its purpose is to:
- Preserve source records.
- Maintain data traceability.
- Support future reprocessing.
- Keep the original input available for auditing.

Amazon S3 is the proposed storage service.

### 4.4 Quarantine Data Layer

The Quarantine Layer stores records that fail validation.

Examples include:
- Missing required fields.
- Invalid transaction amounts.
- Incorrect data formats.
- Incomplete records.

These records are separated from valid data so that they do not affect analytics.

### 4.5 Curated Data Layer

The Curated Layer contains validated and processed data.

Its purpose is to:
- Store clean records.
- Maintain consistent data structures.
- Support analytical queries.
- Provide reliable information for reporting.

### 4.6 Data Catalog and Analytics

AWS Glue Data Catalog is proposed to maintain metadata about the datasets.

Amazon Athena is proposed to execute SQL queries on the data stored in the data lake.

### 4.7 Security and Monitoring

IAM represents the access-control mechanism for managing permissions.

Monitoring and logging components help track ingestion and processing activities and identify failures.

## 5. Data Flow Explanation

The proposed data flow works as follows:

1. Retail data is generated from different source systems.
2. The ingestion layer receives batch files and streaming events.
3. Incoming records are stored in the Raw Layer.
4. Data validation checks are performed.
5. Valid records are directed to the Curated Layer.
6. Invalid records are moved to the Quarantine Layer.
7. Metadata is maintained through AWS Glue Data Catalog.
8. Curated datasets are made available for querying through Amazon Athena.
9. Analytics and reports can be generated from the processed data.

## 6. Benefits of the Proposed Architecture

- Centralized storage for retail data.
- Separation of original and processed records.
- Improved data quality.
- Support for batch and streaming ingestion.
- Better data traceability.
- Scalable storage architecture.
- Improved accessibility for analytics.
- Foundation for data governance and security.

## 7. Conclusion

Mission A establishes the architectural foundation for the MetroMart Serverless Data Lake.

The proposed design organizes retail information into Raw, Quarantine, and Curated layers and provides a structured approach to data ingestion, validation, storage, and analytics.

This foundation supports the remaining project missions, including data processing, governance, analytics, and monitoring.

## 8. Implementation Note

This document presents the proposed architecture and design for Mission A. The AWS services are represented as target architecture components. No live AWS resources or cloud deployment are claimed as part of this documentation-only implementation.

