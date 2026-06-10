# CLI Interface and Commands

<cite>
**Referenced Files in This Document**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [pyproject.toml](file://asinRanking/pyproject.toml)
- [README.md](file://asinRanking/README.md)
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
This document describes the asinRanking command-line interface (CLI) and its commands. It covers initialization, reference data seeding, dataset import, analysis runs, exports, and approval status updates. It also documents configuration options, common workflows, and troubleshooting guidance.

## Project Structure
The CLI is implemented as a Python package with a single entry point registered via setuptools. The CLI module orchestrates subcommands that delegate to dedicated modules for configuration, database setup, ingestion, scoring, export, and approval updates.

```mermaid
graph TB
subgraph "CLI Package"
CLI["cli.py<br/>Entry point and parsers"]
Config["config.py<br/>Resolve paths and ensure dirs"]
DB["db.py<br/>Connect and migrate SQLite"]
Ref["reference.py<br/>Reference set seeding and activation"]
Ingest["ingest.py<br/>Keepa CSV import and normalization"]
Score["scoring.py<br/>Run scoring analysis"]
Export["export.py<br/>XLSX/CSV export"]
Approval["approval.py<br/>Approval status merge"]
end
CLI --> Config
CLI --> DB
CLI --> Ref
CLI --> Ingest
CLI --> Score
CLI --> Export
CLI --> Approval
```

**Diagram sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:267-292](file://asinRanking/src/asin_ranking/db.py#L267-L292)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [scoring.py:731-886](file://asinRanking/src/asin_ranking/scoring.py#L731-L886)
- [export.py:826-883](file://asinRanking/src/asin_ranking/export.py#L826-L883)
- [approval.py:199-220](file://asinRanking/src/asin_ranking/approval.py#L199-L220)

**Section sources**
- [pyproject.toml:20-21](file://asinRanking/pyproject.toml#L20-L21)
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)

## Core Components
- Command dispatcher and argument parsing: [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- Path resolution and directory creation: [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- Database connection and migrations: [db.py:267-292](file://asinRanking/src/asin_ranking/db.py#L267-L292)
- Reference data seeding and activation: [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- Dataset import and normalization: [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- Scoring analysis orchestration: [scoring.py:731-886](file://asinRanking/src/asin_ranking/scoring.py#L731-L886)
- Export to XLSX/CSV: [export.py:826-883](file://asinRanking/src/asin_ranking/export.py#L826-L883)
- Approval status merge: [approval.py:199-220](file://asinRanking/src/asin_ranking/approval.py#L199-L220)

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:267-292](file://asinRanking/src/asin_ranking/db.py#L267-L292)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [scoring.py:731-886](file://asinRanking/src/asin_ranking/scoring.py#L731-L886)
- [export.py:826-883](file://asinRanking/src/asin_ranking/export.py#L826-L883)
- [approval.py:199-220](file://asinRanking/src/asin_ranking/approval.py#L199-L220)

## Architecture Overview
The CLI composes a pipeline of operations: initialize database, seed reference data, import datasets, run scoring, export results, and optionally update approval statuses.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "cli.main()"
participant DB as "ensure_db()"
participant Ref as "seed_category_stats()"
participant Ingest as "import_keepa_dataset()"
participant Score as "run_analysis()"
participant Export as "export_run_xlsx()/export_run_csv()"
participant Approval as "update_output_approval_status()"
User->>CLI : asin-ranking init-db [--app-home] [--db]
CLI->>DB : ensure_db(db_path)
DB-->>CLI : Connection ready
CLI-->>User : "Database ready at {db_path}"
User->>CLI : asin-ranking ref-seed-category-stats <workbook> [--marketplace] [--version] [--name] [--no-activate]
CLI->>Ref : seed_category_stats(...)
Ref-->>CLI : reference_set_id
CLI-->>User : "Reference set {id} seeded"
User->>CLI : asin-ranking import-dataset <csv> [--query] [--name]
CLI->>Ingest : import_keepa_dataset(...)
Ingest-->>CLI : dataset_id
CLI-->>User : "Dataset imported with id={dataset_id}"
User->>CLI : asin-ranking analyze --dataset-id <id> [--reference-set-id] [--profile]
CLI->>Score : run_analysis(dataset_id, reference_set_id, profile)
Score-->>CLI : run_id
CLI-->>User : "Analysis completed with run_id={run_id}"
User->>CLI : asin-ranking export-xlsx --run-id <id> [--output]
CLI->>Export : export_run_xlsx(run_id, output)
Export-->>CLI : destination
CLI-->>User : "XLSX exported to {destination}"
User->>CLI : asin-ranking export-csv --run-id <id> [--output]
CLI->>Export : export_run_csv(run_id, output)
Export-->>CLI : destination
CLI-->>User : "CSV exported to {destination}"
User->>CLI : asin-ranking update-approval-status <output_workbook> <approval_dataset> [--destination] [--sheet]
CLI->>Approval : update_output_approval_status(...)
Approval-->>CLI : destination, matched, total
CLI-->>User : "Approval statuses updated..."
```

**Diagram sources**
- [cli.py:28-140](file://asinRanking/src/asin_ranking/cli.py#L28-L140)
- [db.py:275-280](file://asinRanking/src/asin_ranking/db.py#L275-L280)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [scoring.py:731-886](file://asinRanking/src/asin_ranking/scoring.py#L731-L886)
- [export.py:826-883](file://asinRanking/src/asin_ranking/export.py#L826-L883)
- [approval.py:199-220](file://asinRanking/src/asin_ranking/approval.py#L199-L220)

## Detailed Component Analysis

### Global Options
- --app-home PATH: Application home directory. Defaults to current working directory.
- --db PATH: Path to the SQLite database file. Defaults to {app-home}/data/asin_ranking.sqlite3.

These options are supported by all commands and control where data and exports are stored.

**Section sources**
- [cli.py:144-145](file://asinRanking/src/asin_ranking/cli.py#L144-L145)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)
- [CLI_REFERENCE.md:5-11](file://asinRanking/CLI_REFERENCE.md#L5-L11)

### Command: init-db
- Purpose: Initialize the SQLite database and schema.
- Syntax: asin-ranking init-db
- Options:
  - --app-home PATH
  - --db PATH
- Behavior:
  - Resolves paths via resolve_app_paths.
  - Ensures directories exist.
  - Creates/connects to the SQLite database and closes the connection.
- Output: Prints the database path that is ready.

**Section sources**
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:275-280](file://asinRanking/src/asin_ranking/db.py#L275-L280)
- [CLI_REFERENCE.md:14-28](file://asinRanking/CLI_REFERENCE.md#L14-L28)

### Command: ref-seed-category-stats
- Purpose: Seed global Keepa category stats as a reference set.
- Syntax: asin-ranking ref-seed-category-stats <workbook> [OPTIONS]
- Arguments:
  - <workbook>: Path to the Keepa category stats workbook (.xlsx).
- Options:
  - --marketplace MARKETPLACE: Marketplace code (default: co.uk).
  - --version VERSION: Version string for reference set.
  - --name NAME: Optional name for reference set.
  - --no-activate: Do not mark this reference set as active.
- Behavior:
  - Loads workbook, computes checksum, inserts or updates reference set.
  - Seeds reference categories and aliases; optionally activates.
- Output: Prints the reference set identifier.

**Section sources**
- [cli.py:34-45](file://asinRanking/src/asin_ranking/cli.py#L34-L45)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [CLI_REFERENCE.md:32-52](file://asinRanking/CLI_REFERENCE.md#L32-L52)

### Command: ref-list
- Purpose: List available reference sets.
- Syntax: asin-ranking ref-list [OPTIONS]
- Options:
  - --marketplace MARKETPLACE: Filter by marketplace (optional).
- Output:
  - Lists reference sets with activity marker, version, marketplace, and category count.

**Section sources**
- [cli.py:48-57](file://asinRanking/src/asin_ranking/cli.py#L48-L57)
- [reference.py:72-93](file://asinRanking/src/asin_ranking/reference.py#L72-L93)
- [CLI_REFERENCE.md:56-77](file://asinRanking/CLI_REFERENCE.md#L56-L77)

### Command: ref-activate
- Purpose: Mark a reference set as active for scoring.
- Syntax: asin-ranking ref-activate <reference_set_id>
- Arguments:
  - <reference_set_id>: Integer ID of the reference set.
- Behavior:
  - Deactivates others in the same marketplace/type, activates the selected set.
- Output: Confirmation message.

**Section sources**
- [cli.py:60-64](file://asinRanking/src/asin_ranking/cli.py#L60-L64)
- [reference.py:96-108](file://asinRanking/src/asin_ranking/reference.py#L96-L108)
- [CLI_REFERENCE.md:81-95](file://asinRanking/CLI_REFERENCE.md#L81-L95)

### Command: import-dataset
- Purpose: Import a Keepa CSV dataset into SQLite.
- Syntax: asin-ranking import-dataset <csv> [OPTIONS]
- Arguments:
  - <csv>: Path to Keepa CSV export file.
- Options:
  - --query PATH: Optional path to Keepa query file (.json or .txt).
  - --name NAME: Optional dataset name (defaults to CSV filename stem).
- Behavior:
  - Validates CSV existence, parses optional query, normalizes fields, persists raw and normalized rows.
- Output: Prints the imported dataset identifier.

**Section sources**
- [cli.py:67-71](file://asinRanking/src/asin_ranking/cli.py#L67-L71)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [CLI_REFERENCE.md:99-122](file://asinRanking/CLI_REFERENCE.md#L99-L122)

### Command: list-datasets
- Purpose: List imported datasets.
- Syntax: asin-ranking list-datasets
- Output:
  - Lists datasets with id, name, row count, locale, and import timestamp.

**Section sources**
- [cli.py:74-82](file://asinRanking/src/asin_ranking/cli.py#L74-L82)
- [ingest.py:251-255](file://asinRanking/src/asin_ranking/ingest.py#L251-L255)
- [CLI_REFERENCE.md:126-143](file://asinRanking/CLI_REFERENCE.md#L126-L143)

### Command: analyze
- Purpose: Run scoring analysis on an imported dataset.
- Syntax: asin-ranking analyze --dataset-id <id> [OPTIONS]
- Options:
  - --dataset-id ID: Required. Dataset ID to analyze.
  - --reference-set-id ID: Optional. Reference set ID; defaults to active set.
  - --profile PROFILE: Scoring profile name (default: default).
- Behavior:
  - Validates dataset and reference set existence.
  - Executes aggregation, derived metrics, scoring, and brand aggregation.
  - Persists entity and brand scores, marks run as completed.
- Output: Prints the run identifier.

**Section sources**
- [cli.py:85-89](file://asinRanking/src/asin_ranking/cli.py#L85-L89)
- [scoring.py:731-886](file://asinRanking/src/asin_ranking/scoring.py#L731-L886)
- [CLI_REFERENCE.md:147-168](file://asinRanking/CLI_REFERENCE.md#L147-L168)

### Command: list-runs
- Purpose: List all completed scoring runs.
- Syntax: asin-ranking list-runs
- Output:
  - Lists runs with id, dataset name, status, entity count, and brand count.

**Section sources**
- [cli.py:92-100](file://asinRanking/src/asin_ranking/cli.py#L92-L100)
- [scoring.py:720-728](file://asinRanking/src/asin_ranking/scoring.py#L720-L728)
- [CLI_REFERENCE.md:172-190](file://asinRanking/CLI_REFERENCE.md#L172-L190)

### Command: export-xlsx
- Purpose: Export a scoring run to a formatted XLSX workbook.
- Syntax: asin-ranking export-xlsx --run-id <id> [OPTIONS]
- Options:
  - --run-id ID: Required. Run ID to export.
  - --output PATH: Optional output file path (default: {app-home}/exports/run-{id}.xlsx).
- Behavior:
  - Builds comprehensive workbook with multiple sheets (Summary, Distribution, Ranked Products, Variation Families, Brand Analysis, Category Metrics, Fulfillment Metrics, Product Family Metrics, Brand x Category, Risk Flags, Budget Analysis, Methodology, Family Drilldown, Brand Drilldown, Category Drilldown, Run Comparison).
- Output: Prints the destination path.

**Section sources**
- [cli.py:103-108](file://asinRanking/src/asin_ranking/cli.py#L103-L108)
- [export.py:886-1200](file://asinRanking/src/asin_ranking/export.py#L886-L1200)
- [CLI_REFERENCE.md:194-233](file://asinRanking/CLI_REFERENCE.md#L194-L233)

### Command: export-csv
- Purpose: Export a scoring run to a flat CSV file.
- Syntax: asin-ranking export-csv --run-id <id> [OPTIONS]
- Options:
  - --run-id ID: Required. Run ID to export.
  - --output PATH: Optional output file path (default: {app-home}/exports/run-{id}.csv).
- Behavior:
  - Writes a flattened CSV of entity-level records with computed metrics.
- Output: Prints the destination path.

**Section sources**
- [cli.py:111-116](file://asinRanking/src/asin_ranking/cli.py#L111-L116)
- [export.py:826-883](file://asinRanking/src/asin_ranking/export.py#L826-L883)
- [CLI_REFERENCE.md:236-256](file://asinRanking/CLI_REFERENCE.md#L236-L256)

### Command: update-approval-status
- Purpose: Merge approval statuses from an external approval dataset into an existing XLSX workbook.
- Syntax: asin-ranking update-approval-status <output_workbook> <approval_dataset> [OPTIONS]
- Arguments:
  - <output_workbook>: Path to the output XLSX workbook to update.
  - <approval_dataset>: Path to approval data file (.xls, .xlsx, or .csv).
- Options:
  - --destination PATH: Optional output path (default: updates workbook in place).
  - --sheet SHEET_NAME: Sheet to update (default: Ranked Products).
- Behavior:
  - Loads approval statuses from CSV/XLS/XLSX.
  - Finds ASIN columns and writes normalized approval status into the workbook.
  - Updates group summary sheets and highlights blocked rows.
- Output: Prints destination path and matching statistics.

**Section sources**
- [cli.py:119-127](file://asinRanking/src/asin_ranking/cli.py#L119-L127)
- [approval.py:199-220](file://asinRanking/src/asin_ranking/approval.py#L199-L220)
- [CLI_REFERENCE.md:260-285](file://asinRanking/CLI_REFERENCE.md#L260-L285)

### Command: run
- Purpose: End-to-end pipeline: import → analyze → export in one step.
- Syntax: asin-ranking run <csv> [OPTIONS]
- Arguments:
  - <csv>: Path to Keepa CSV export file.
- Options:
  - --query PATH: Optional path to Keepa query file.
  - --name NAME: Optional dataset name.
  - --reference-set-id ID: Optional reference set ID.
  - --profile PROFILE: Scoring profile (default: default).
  - --output PATH: Optional output XLSX path.
- Behavior:
  - Calls import-dataset, analyze, then export-xlsx.
- Output: Prints dataset id, run id, and export destination.

**Section sources**
- [cli.py:130-139](file://asinRanking/src/asin_ranking/cli.py#L130-L139)
- [CLI_REFERENCE.md:289-317](file://asinRanking/CLI_REFERENCE.md#L289-L317)

### Practical Workflows and Batch Processing
- Full pipeline (Import → Analyze → Export → Apply Approvals)
  - Initialize database, seed reference data, convert Excel to CSV if needed, import dataset, run analysis, export XLSX, apply approval statuses.
- Quick end-to-end
  - Single run command to import, analyze, and export.
- View available data
  - List reference sets, datasets, and runs.
- Re-export existing run
  - List runs to discover run_id, export XLSX, and optionally re-apply approvals.

**Section sources**
- [CLI_REFERENCE.md:321-378](file://asinRanking/CLI_REFERENCE.md#L321-L378)

## Dependency Analysis
The CLI delegates to modules with clear responsibilities. The following diagram shows import-time dependencies among the CLI and its modules.

```mermaid
graph LR
CLI["cli.py"] --> CFG["config.py"]
CLI --> DB["db.py"]
CLI --> REF["reference.py"]
CLI --> ING["ingest.py"]
CLI --> SCR["scoring.py"]
CLI --> EXP["export.py"]
CLI --> APP["approval.py"]
```

**Diagram sources**
- [cli.py:7-13](file://asinRanking/src/asin_ranking/cli.py#L7-L13)

**Section sources**
- [cli.py:7-13](file://asinRanking/src/asin_ranking/cli.py#L7-L13)

## Performance Considerations
- Large datasets: Expect longer import and analysis times proportional to row counts. Use appropriate hardware and ensure sufficient disk I/O.
- Export size: XLSX export creates many worksheets and extensive formatting; expect larger files and longer write times.
- Database growth: Over time, the SQLite database accumulates normalized data, scoring results, and exports metadata. Periodic maintenance and archiving of old runs can help manage size.
- Parallelization: The CLI is single-threaded per command. For batch processing, run multiple commands sequentially or leverage external job schedulers.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- "Dataset file not found"
  - Ensure the CSV path is absolute or relative from the current working directory.
  - Use --app-home to set the context directory if needed.
- "Run {id} was not found"
  - List available runs: asin-ranking list-runs.
  - Verify the run_id is correct.
- "Module not found" (xlrd, xlutils, etc.)
  - Reinstall the package: pip install -e .
- Path issues on Windows
  - Use absolute paths or paths relative to the current working directory.
  - Use --app-home to ensure consistent database location.
  - Wrap paths with spaces in quotes.

**Section sources**
- [CLI_REFERENCE.md:429-446](file://asinRanking/CLI_REFERENCE.md#L429-L446)

## Conclusion
The asinRanking CLI provides a complete pipeline for importing Keepa datasets, running repeatable scoring analyses, exporting structured reports, and integrating approval statuses. By understanding the commands, their options, and typical workflows, users can automate routine tasks and maintain reproducible scoring runs.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Options
- --app-home PATH: Application home directory. Defaults to current working directory.
- --db PATH: Path to the SQLite database file. Defaults to {app-home}/data/asin_ranking.sqlite3.

**Section sources**
- [cli.py:144-145](file://asinRanking/src/asin_ranking/cli.py#L144-L145)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)
- [CLI_REFERENCE.md:5-11](file://asinRanking/CLI_REFERENCE.md#L5-L11)

### Directory Structure
- data/: SQLite database and imported files.
- exports/: Generated XLSX and CSV outputs.
- src/asin_ranking/: CLI and core modules.

**Section sources**
- [CLI_REFERENCE.md:405-425](file://asinRanking/CLI_REFERENCE.md#L405-L425)

### Example Quick Start
- Initialize database, seed reference data, import dataset, run analysis, export XLSX, or use the run command for end-to-end processing.

**Section sources**
- [README.md:16-48](file://asinRanking/README.md#L16-L48)