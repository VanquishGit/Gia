# Analysis and Run Management

<cite>
**Referenced Files in This Document**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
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
10. [Appendices](#appendices)

## Introduction
This document explains the analysis and run management capabilities centered around two primary commands:
- list-runs: enumerates historical scoring runs for tracking status and outcomes.
- run: orchestrates a complete pipeline from dataset import, analysis, to export in a single operation.

It covers run_id lifecycle, status tracking, performance-related metrics surfaced via run history, and practical automation patterns such as scheduled jobs and run comparisons. Guidance is also included for optimizing performance with large datasets, managing memory, and diagnosing failures.

## Project Structure
The run management functionality is implemented in the asinRanking Python package. The CLI wires together ingestion, analysis, and export operations, while the scoring module manages run creation, persistence, and reporting.

```mermaid
graph TB
CLI["CLI Module<br/>cli.py"] --> Ingest["Ingestion<br/>ingest.py"]
CLI --> Scoring["Scoring Engine<br/>scoring.py"]
CLI --> Export["Exporters<br/>export.py"]
CLI --> DB["Database Utilities<br/>db.py"]
Scoring --> DB
Ingest --> DB
Export --> DB
```

**Diagram sources**
- [cli.py:16-225](file://asinRanking/src/asin_ranking/cli.py#L16-L225)
- [scoring.py:719-760](file://asinRanking/src/asin_ranking/scoring.py#L719-L760)
- [ingest.py:136-200](file://asinRanking/src/asin_ranking/ingest.py#L136-L200)
- [export.py:567-623](file://asinRanking/src/asin_ranking/export.py#L567-L623)
- [db.py:274-320](file://asinRanking/src/asin_ranking/db.py#L274-L320)

**Section sources**
- [cli.py:16-225](file://asinRanking/src/asin_ranking/cli.py#L16-L225)

## Core Components
- CLI orchestration: Provides subcommands for import-dataset, list-datasets, analyze, list-runs, export-xlsx, export-csv, update-approval-status, and run.
- Ingestion: Imports Keepa CSV datasets into SQLite, optionally applying a query filter and assigning a dataset name.
- Scoring engine: Creates and tracks runs, persists run metadata, and exposes run listing and analysis execution.
- Export: Produces XLSX or CSV outputs for a given run, and enriches outputs with approval statuses.
- Database utilities: Ensures application directories and database readiness.

Key command behaviors:
- list-runs: Lists run identifiers, dataset names, status, and counts of entities and brands.
- run: Performs import → analyze → export in sequence and prints run_id for downstream use.

**Section sources**
- [cli.py:74-139](file://asinRanking/src/asin_ranking/cli.py#L74-L139)
- [cli.py:183-213](file://asinRanking/src/asin_ranking/cli.py#L183-L213)
- [CLI_REFERENCE.md:81-171](file://asinRanking/CLI_REFERENCE.md#L81-L171)
- [CLI_REFERENCE.md:321-365](file://asinRanking/CLI_REFERENCE.md#L321-L365)

## Architecture Overview
The run management architecture connects CLI commands to ingestion, analysis, and export layers, all backed by a SQLite database.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant DB as "SQLite (db.py)"
participant Ingest as "Ingest (ingest.py)"
participant Score as "Scoring (scoring.py)"
participant Exp as "Export (export.py)"
User->>CLI : "run" with CSV and options
CLI->>DB : "ensure_db()"
CLI->>Ingest : "import_keepa_dataset(csv, query, name)"
Ingest->>DB : "persist dataset"
DB-->>Ingest : "dataset_id"
CLI->>Score : "run_analysis(dataset_id, reference_set_id, profile)"
Score->>DB : "insert/update run metadata"
DB-->>Score : "run_id"
CLI->>Exp : "export_run_xlsx(run_id, output)"
Exp->>DB : "read run and entities"
DB-->>Exp : "run data"
Exp-->>CLI : "export path"
CLI-->>User : "print dataset_id, run_id, export path"
```

**Diagram sources**
- [cli.py:130-139](file://asinRanking/src/asin_ranking/cli.py#L130-L139)
- [ingest.py:136-200](file://asinRanking/src/asin_ranking/ingest.py#L136-L200)
- [scoring.py:730-760](file://asinRanking/src/asin_ranking/scoring.py#L730-L760)
- [export.py:567-623](file://asinRanking/src/asin_ranking/export.py#L567-L623)
- [db.py:274-320](file://asinRanking/src/asin_ranking/db.py#L274-L320)

## Detailed Component Analysis

### list-runs Command
Purpose:
- Enumerate scoring runs with status and summary counts to monitor progress and outcomes.

Behavior:
- Retrieves run records ordered by descending run identifier.
- Prints concise summaries per run including dataset name, status, and counts of entities and brands.
- Uses the scoring module’s listing function to query the database.

Outputs:
- Human-readable rows containing run metadata and counts.

```mermaid
flowchart TD
Start(["Invoke list-runs"]) --> BuildConn["Build DB connection"]
BuildConn --> QueryRuns["Query scoring runs joined with datasets"]
QueryRuns --> Iterate{"Any runs?"}
Iterate --> |No| PrintNone["Print 'No runs found'"]
Iterate --> |Yes| PrintRows["Print id, dataset, status, entities, brands"]
PrintNone --> End(["Exit"])
PrintRows --> End
```

**Diagram sources**
- [cli.py:92-101](file://asinRanking/src/asin_ranking/cli.py#L92-L101)
- [scoring.py:719-728](file://asinRanking/src/asin_ranking/scoring.py#L719-L728)

**Section sources**
- [cli.py:92-101](file://asinRanking/src/asin_ranking/cli.py#L92-L101)
- [scoring.py:719-728](file://asinRanking/src/asin_ranking/scoring.py#L719-L728)
- [CLI_REFERENCE.md:363-365](file://asinRanking/CLI_REFERENCE.md#L363-L365)

### run Command (End-to-End Pipeline)
Purpose:
- Execute import, analysis, and export in one step, returning a run_id for subsequent actions.

Workflow:
- Import dataset from CSV (with optional query and name).
- Run analysis with selected reference set and profile.
- Export results to XLSX (default path derived from run_id).

Outputs:
- Printed dataset_id, run_id, and export destination.

```mermaid
sequenceDiagram
participant CLI as "CLI (cli.py)"
participant Ingest as "Ingest (ingest.py)"
participant Score as "Scoring (scoring.py)"
participant Exp as "Export (export.py)"
participant DB as "SQLite (db.py)"
CLI->>DB : "ensure_db()"
CLI->>Ingest : "import_keepa_dataset(csv, query, name)"
Ingest->>DB : "persist dataset"
DB-->>Ingest : "dataset_id"
CLI->>Score : "run_analysis(dataset_id, reference_set_id, profile)"
Score->>DB : "persist run metadata"
DB-->>Score : "run_id"
CLI->>Exp : "export_run_xlsx(run_id, output)"
Exp->>DB : "read run and entities"
DB-->>Exp : "run data"
Exp-->>CLI : "export path"
CLI-->>CLI : "print ids and paths"
```

**Diagram sources**
- [cli.py:130-139](file://asinRanking/src/asin_ranking/cli.py#L130-L139)
- [ingest.py:136-200](file://asinRanking/src/asin_ranking/ingest.py#L136-L200)
- [scoring.py:730-760](file://asinRanking/src/asin_ranking/scoring.py#L730-L760)
- [export.py:567-623](file://asinRanking/src/asin_ranking/export.py#L567-L623)
- [db.py:274-320](file://asinRanking/src/asin_ranking/db.py#L274-L320)

**Section sources**
- [cli.py:130-139](file://asinRanking/src/asin_ranking/cli.py#L130-L139)
- [CLI_REFERENCE.md:348-352](file://asinRanking/CLI_REFERENCE.md#L348-L352)

### Run History and Metrics
The scoring module builds a run history that includes computed statistics for each run, enabling trend analysis and performance monitoring.

Key metrics exposed:
- Status, entity count, brand count
- Creation and completion timestamps
- Derived statistics: top score, average score, median score, p90 score, and standard deviation

```mermaid
flowchart TD
Start(["Build run history"]) --> QueryRuns["SELECT runs and join dataset"]
QueryRuns --> Loop{"For each run"}
Loop --> FetchEntities["Fetch entities for run"]
FetchEntities --> Stats["Compute score distribution stats"]
Stats --> Append["Append run with stats"]
Append --> Loop
Loop --> |Done| ReturnHist["Return history list"]
```

**Diagram sources**
- [export.py:567-598](file://asinRanking/src/asin_ranking/export.py#L567-L598)

**Section sources**
- [export.py:567-598](file://asinRanking/src/asin_ranking/export.py#L567-L598)

### Run_id Lifecycle and Status Tracking
- Creation: run_analysis inserts a new run record and assigns a run_id.
- Execution: scoring updates run status and counts as processing proceeds.
- Completion: run metadata includes timestamps and counts for downstream reporting and export.

Status monitoring:
- list-runs displays current status and counts for quick visibility.
- Run history augments this with computed statistics for deeper insights.

**Section sources**
- [scoring.py:730-760](file://asinRanking/src/asin_ranking/scoring.py#L730-L760)
- [cli.py:92-101](file://asinRanking/src/asin_ranking/cli.py#L92-L101)

### Practical Workflows

#### Automated Processing Pipelines
- Use the run command to process incoming Keepa exports and produce standardized outputs.
- Integrate with external schedulers or CI systems to trigger runs on new datasets.

#### Scheduled Analysis Jobs
- Schedule periodic runs against refreshed datasets to maintain up-to-date rankings.
- Monitor outcomes via list-runs and alert on failure states.

#### Run Comparison Workflows
- Compare run histories to evaluate impact of reference set changes or scoring profile updates.
- Use run history statistics to compare distributions across runs.

**Section sources**
- [CLI_REFERENCE.md:321-365](file://asinRanking/CLI_REFERENCE.md#L321-L365)

## Dependency Analysis
The CLI depends on ingestion, scoring, export, and database utilities. The scoring module encapsulates run lifecycle and persistence, while export consumes run data from the database.

```mermaid
graph LR
CLI["cli.py"] --> Ingest["ingest.py"]
CLI --> Score["scoring.py"]
CLI --> Export["export.py"]
CLI --> DB["db.py"]
Score --> DB
Export --> DB
Ingest --> DB
```

**Diagram sources**
- [cli.py:16-225](file://asinRanking/src/asin_ranking/cli.py#L16-L225)
- [scoring.py:719-760](file://asinRanking/src/asin_ranking/scoring.py#L719-L760)
- [ingest.py:136-200](file://asinRanking/src/asin_ranking/ingest.py#L136-L200)
- [export.py:567-623](file://asinRanking/src/asin_ranking/export.py#L567-L623)
- [db.py:274-320](file://asinRanking/src/asin_ranking/db.py#L274-L320)

**Section sources**
- [cli.py:16-225](file://asinRanking/src/asin_ranking/cli.py#L16-L225)

## Performance Considerations
- Batch processing: Prefer the run command for end-to-end throughput to minimize intermediate steps.
- Memory management for large datasets:
  - Use incremental processing patterns where feasible.
  - Limit result sets and avoid loading entire datasets into memory unnecessarily.
  - Ensure database indexes exist for frequent joins (e.g., datasets and scoring runs).
- Export sizing:
  - Export to XLSX for richer formatting; CSV for lightweight distribution.
- I/O optimization:
  - Persist exports to fast storage paths.
  - Avoid repeated reads by caching run context where appropriate.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No runs found:
  - Confirm that datasets were imported and analyses were executed.
  - Verify database connectivity and path resolution.
- Missing reference set activation:
  - Activate a reference set before running analysis if none is active.
- Approval merge conflicts:
  - Ensure the target sheet exists or allow defaults; confirm workbook paths and permissions.
- Large dataset slowness:
  - Break datasets into smaller segments or adjust scoring profile complexity.
  - Review database performance and indexing.

**Section sources**
- [cli.py:96-101](file://asinRanking/src/asin_ranking/cli.py#L96-L101)
- [CLI_REFERENCE.md:81-171](file://asinRanking/CLI_REFERENCE.md#L81-L171)

## Conclusion
The list-runs and run commands provide a streamlined mechanism for tracking analysis history and executing end-to-end workflows. By leveraging run_id and run history metrics, teams can automate pipelines, schedule regular jobs, and compare outcomes across runs. Proper database hygiene, incremental processing, and careful export strategies support reliable performance at scale.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Command Reference Highlights
- list-runs: Lists run identifiers, dataset names, status, and counts.
- run: Imports dataset, runs analysis, exports XLSX, and prints run_id for downstream use.

**Section sources**
- [cli.py:183-213](file://asinRanking/src/asin_ranking/cli.py#L183-L213)
- [CLI_REFERENCE.md:321-365](file://asinRanking/CLI_REFERENCE.md#L321-L365)