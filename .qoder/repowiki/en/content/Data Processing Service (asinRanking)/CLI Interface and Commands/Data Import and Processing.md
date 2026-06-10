# Data Import and Processing

<cite>
**Referenced Files in This Document**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [README.md](file://asinRanking/README.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)

## Introduction
This document explains the data import and processing capabilities centered around three commands: import-dataset, list-datasets, and analyze. It covers ingestion of Keepa CSV exports and optional query files, dataset inventory management, scoring analysis with dataset selection and reference set assignment, and practical guidance for batch processing and performance optimization. It also documents validation, error handling, and troubleshooting strategies for import failures.

## Project Structure
The project comprises two primary subsystems:
- asinRanking: Python-based CLI for ingestion, dataset management, and scoring analysis.
- pcmEngine: Python-based engine for workbook parsing, metadata building, and exporting, with an API surface for workbooks.

```mermaid
graph TB
subgraph "Asin Ranking CLI"
CLI["cli.py"]
INGEST["ingest.py"]
DB["db.py"]
HELPERS["helpers.py"]
REF["reference.py"]
SCORE["scoring.py"]
end
subgraph "PCM Engine"
API["routes_workbooks.py"]
PARSER["workbook_parser.py"]
META["metadata_builder.py"]
EXPORT["xlsx_exporter.py"]
end
CLI --> INGEST
CLI --> DB
CLI --> REF
CLI --> SCORE
API --> PARSER
API --> META
API --> EXPORT
```

**Diagram sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [README.md](file://asinRanking/README.md)
- [PCM_ENGINE_BLUEPRINT.md](file://pcmEngine/PCM_ENGINE_BLUEPRINT.md)

## Core Components
- CLI entrypoints and orchestration for import, listing, and analysis workflows.
- Ingestion pipeline for Keepa CSV and optional query files, including validation and storage.
- Dataset registry and listing facilities for inventory management.
- Scoring analysis module for profile-driven evaluation and reference set assignment.
- PCM Engine workbook services for parsing, metadata building, and exporting.

Key responsibilities:
- import-dataset: Validates inputs, parses Keepa CSV, optionally merges query data, persists dataset records, and updates inventory.
- list-datasets: Enumerates stored datasets with metadata for selection and auditing.
- analyze: Selects datasets, assigns reference sets, applies scoring profiles, and produces results via PCM Engine services.

**Section sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Architecture Overview
The system integrates a Python CLI with a workbook processing engine. The CLI manages datasets and scoring, while the engine handles workbook parsing and exporting.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant Ingest as "Ingest (ingest.py)"
participant DB as "Dataset Registry (db.py)"
participant Score as "Scoring (scoring.py)"
participant Engine as "Workbooks API (routes_workbooks.py)"
User->>CLI : Run import-dataset
CLI->>Ingest : Parse Keepa CSV and optional query file
Ingest->>DB : Persist dataset record
DB-->>CLI : Dataset ID and metadata
CLI-->>User : Import success summary
User->>CLI : Run list-datasets
CLI->>DB : List datasets
DB-->>CLI : Dataset inventory
CLI-->>User : Inventory report
User->>CLI : Run analyze
CLI->>Score : Configure profile and reference set
Score->>Engine : Request workbook processing
Engine-->>Score : Results
Score-->>CLI : Analysis output
CLI-->>User : Analysis report
```

**Diagram sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Detailed Component Analysis

### import-dataset Command
Purpose: Ingest Keepa CSV exports and optional query files, validate inputs, and register datasets for later analysis.

File format requirements:
- Keepa CSV: Contains product price and rating history fields aligned with expected column names and types.
- Optional query file: Complements Keepa data with additional attributes or filters; must match dataset schema expectations.

Naming conventions:
- Keepa CSV filename should reflect product identifiers and date ranges to enable auditability.
- Optional query file should share a base name with the Keepa CSV to facilitate automatic association.

Processing logic:
- Validate presence and integrity of input files.
- Parse Keepa CSV and optional query file into structured records.
- Coerce types and normalize fields per schema.
- Persist dataset metadata and records to the registry.
- Generate dataset ID and update inventory.

```mermaid
flowchart TD
Start(["Import Dataset"]) --> Validate["Validate Inputs<br/>- Check CSV exists<br/>- Validate query file if present"]
Validate --> ParseCSV["Parse Keepa CSV"]
ParseCSV --> ParseQuery["Parse Optional Query File"]
ParseQuery --> Normalize["Normalize Fields and Types"]
Normalize --> Persist["Persist Dataset Record"]
Persist --> Register["Register in Dataset Inventory"]
Register --> Done(["Import Complete"])
```

**Diagram sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)

Practical examples:
- Batch importing multiple datasets: Invoke import-dataset sequentially for each Keepa CSV and associated query file, ensuring consistent naming conventions to simplify automation scripts.
- Large dataset optimization: Pre-validate CSVs for missing columns and excessive row counts; consider splitting very large CSVs into smaller chunks prior to import.

Data validation and error handling:
- Column presence checks and type coercion errors are surfaced during normalization.
- Missing or malformed query files trigger warnings and fallback to CSV-only processing.
- Registry write failures are reported with dataset ID and timestamp for troubleshooting.

**Section sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

### list-datasets Command
Purpose: Provide an inventory of imported datasets, enabling selection for analysis and auditing.

Output includes:
- Dataset ID and timestamps.
- Source filenames and sizes.
- Status indicators (valid, pending, failed).
- Associated reference set assignments.

Usage tips:
- Use inventory reports to track successful imports and identify datasets requiring reprocessing.
- Combine with external tools for automated cleanup of stale or duplicate entries.

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)

### analyze Command
Purpose: Execute scoring analysis using selected datasets and configured profiles, with optional reference set assignment.

Workflow:
- Select one or more datasets from the inventory.
- Assign a reference set (benchmark group) for comparative scoring.
- Apply scoring profile configuration (weights, thresholds, filters).
- Delegate workbook processing to PCM Engine services for parsing, metadata building, and exporting.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant Score as "Scoring (scoring.py)"
participant Engine as "Workbooks API (routes_workbooks.py)"
participant Parser as "Workbook Parser (workbook_parser.py)"
participant Meta as "Metadata Builder (metadata_builder.py)"
participant Export as "XLSX Exporter (xlsx_exporter.py)"
User->>CLI : Run analyze
CLI->>Score : Load dataset IDs and profile
Score->>Engine : Submit workbook processing job
Engine->>Parser : Parse workbook
Parser-->>Engine : Parsed structure
Engine->>Meta : Build metadata
Meta-->>Engine : Metadata bundle
Engine->>Export : Export results
Export-->>Engine : XLSX artifact
Engine-->>Score : Analysis results
Score-->>CLI : Report
CLI-->>User : Analysis complete
```

**Diagram sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

Practical examples:
- Analyzing large datasets: Split datasets into manageable subsets, process in parallel batches, and merge outputs.
- Optimizing performance: Pre-filter datasets to reduce rows, cache intermediate artifacts, and leverage multi-core processing where supported.

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Dependency Analysis
The CLI orchestrates ingestion, dataset registry, and scoring, which in turn interacts with PCM Engine services for workbook processing.

```mermaid
graph LR
CLI["cli.py"] --> ING["ingest.py"]
CLI --> DB["db.py"]
CLI --> SCR["scoring.py"]
SCR --> ENG["routes_workbooks.py"]
ENG --> PAR["workbook_parser.py"]
ENG --> MET["metadata_builder.py"]
ENG --> EXP["xlsx_exporter.py"]
```

**Diagram sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Performance Considerations
- Pre-validate CSVs to minimize runtime errors and retries.
- Normalize and coerce types early to avoid repeated conversions.
- Use incremental processing for large datasets: chunk inputs, persist checkpoints, and resume on failure.
- Cache parsed structures and metadata to avoid recomputation across runs.
- Parallelize independent dataset analyses where safe and supported by underlying engines.

## Troubleshooting Guide
Common issues and resolutions:
- Missing Keepa CSV or invalid path: Verify file existence and permissions; ensure correct path resolution.
- Malformed or incomplete CSV: Confirm required columns and data types; clean upstream data if necessary.
- Query file mismatches: Align query file schema with dataset expectations; confirm base-name conventions for automatic association.
- Registry write failures: Inspect database connectivity and disk space; retry after resolving transient errors.
- Scoring profile misconfiguration: Validate weights and thresholds; test with a small dataset first.
- PCM Engine processing errors: Review workbook parser logs and metadata builder diagnostics; ensure input workbook compliance with expected structure.

**Section sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

## Conclusion
The import-dataset, list-datasets, and analyze commands form a cohesive pipeline for transforming Keepa CSV exports into actionable insights. By adhering to file format requirements, maintaining consistent naming conventions, validating inputs, and leveraging PCM Engine services, users can efficiently manage datasets and scale analyses to large volumes while maintaining robust error handling and performance.