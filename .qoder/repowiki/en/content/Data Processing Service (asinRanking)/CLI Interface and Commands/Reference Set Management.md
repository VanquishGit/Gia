# Reference Set Management

<cite>
**Referenced Files in This Document**
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [inspect_workbook.py](file://asinRanking/tools/inspect_workbook.py)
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
This document provides comprehensive guidance for reference set management in the asinRanking system, focusing on three commands: ref-seed-category-stats, ref-list, and ref-activate. It explains how to import Keepa category statistics from Excel workbooks, manage reference sets across marketplaces, and control activation states. Practical examples demonstrate seeding reference data, handling multiple reference sets, and troubleshooting common operational issues. Workbook formatting requirements and validation processes are also covered to ensure reliable ingestion and operation.

## Project Structure
Reference set management is implemented within the asinRanking Python package. The CLI orchestrates command parsing and delegates to dedicated functions in the reference module. Supporting tools assist with workbook inspection and validation.

```mermaid
graph TB
CLI["CLI Module<br/>Command Parsing"] --> RefCmd["Reference Command Handlers<br/>seed/list/activate"]
RefCmd --> RefOps["Reference Operations<br/>DB CRUD & Validation"]
RefOps --> DB["SQLite Database<br/>reference_sets & reference_categories"]
Tools["Workbook Inspection Tool<br/>inspect_workbook.py"] --> RefOps
```

**Diagram sources**
- [cli.py:142-166](file://asinRanking/src/asin_ranking/cli.py#L142-L166)
- [reference.py:72-203](file://asinRanking/src/asin_ranking/reference.py#L72-L203)

**Section sources**
- [cli.py:142-166](file://asinRanking/src/asin_ranking/cli.py#L142-L166)
- [reference.py:72-203](file://asinRanking/src/asin_ranking/reference.py#L72-L203)

## Core Components
- ref-seed-category-stats: Imports Keepa category statistics from an Excel workbook into a new or updated reference set. Supports marketplace selection, versioning, optional naming, and activation control.
- ref-list: Lists available reference sets with optional marketplace filtering. Shows active indicator, ID, version, marketplace, and category count.
- ref-activate: Activates a specific reference set per marketplace/type, deactivating others in the same group.

Key behaviors:
- Workbooks are validated for existence and processed via pandas to extract category data.
- Reference sets are uniquely identified by type, marketplace, and version.
- Activation enforces a single active reference set per marketplace/type group.

**Section sources**
- [CLI_REFERENCE.md:32-78](file://asinRanking/CLI_REFERENCE.md#L32-L78)
- [cli.py:34-64](file://asinRanking/src/asin_ranking/cli.py#L34-L64)
- [reference.py:72-108](file://asinRanking/src/asin_ranking/reference.py#L72-L108)

## Architecture Overview
The reference set management workflow connects CLI commands to database operations with workbook ingestion and validation.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI Parser"
participant Handler as "Command Handler"
participant RefOps as "Reference Ops"
participant DB as "SQLite DB"
User->>CLI : Invoke ref-seed-category-stats
CLI->>Handler : Parse args (workbook, marketplace, version, name, activate)
Handler->>RefOps : seed_category_stats(...)
RefOps->>RefOps : Validate workbook exists
RefOps->>RefOps : Load Excel data (pandas)
RefOps->>DB : Upsert reference_set (type=category_stats)
RefOps->>DB : Insert reference_categories
RefOps->>DB : Optionally activate set (per marketplace/type)
DB-->>RefOps : reference_set_id
RefOps-->>Handler : reference_set_id
Handler-->>User : Print seeded reference set ID
User->>CLI : Invoke ref-list [--marketplace]
CLI->>Handler : Parse args
Handler->>RefOps : list_reference_sets(marketplace?)
RefOps->>DB : Query reference_sets with counts
DB-->>RefOps : Rows with category_count
RefOps-->>Handler : Rows
Handler-->>User : Print formatted list
User->>CLI : Invoke ref-activate <id>
CLI->>Handler : Parse args
Handler->>RefOps : activate_reference_set(id)
RefOps->>DB : Deactivate others (same marketplace/type)
RefOps->>DB : Activate target set
DB-->>RefOps : Commit
RefOps-->>Handler : Done
Handler-->>User : Print activation confirmation
```

**Diagram sources**
- [cli.py:34-64](file://asinRanking/src/asin_ranking/cli.py#L34-L64)
- [reference.py:72-108](file://asinRanking/src/asin_ranking/reference.py#L72-L108)
- [reference.py:159-203](file://asinRanking/src/asin_ranking/reference.py#L159-L203)

## Detailed Component Analysis

### ref-seed-category-stats
Purpose:
- Seed or update a versioned reference set containing Keepa category statistics from an Excel workbook.

Inputs and options:
- workbook: Path to the Excel workbook (.xlsx).
- marketplace: Marketplace code (default: co.uk).
- version: Version string for the reference set.
- name: Optional display name for the reference set.
- no-activate: Prevents automatic activation of the newly created or updated reference set.

Processing steps:
- Validates workbook existence.
- Reads the workbook using pandas.
- Computes a checksum for the workbook.
- Determines reference name and version (defaults if not provided).
- Checks for an existing reference set with the same type, marketplace, and version.
- Upserts the reference_set record with metadata and checksum.
- Deletes previous category entries for the set and inserts new category records.
- Optionally activates the reference set for the given marketplace/type.

Activation control:
- By default, the new or updated reference set is marked active for its marketplace/type group.
- Use --no-activate to keep it inactive.

Marketplace options:
- Supported values are determined by the application’s marketplace configuration; default is co.uk.

Workbook requirements:
- Must be a valid Excel (.xlsx) file.
- Must contain category statistics suitable for ingestion into reference_categories.

```mermaid
flowchart TD
Start(["Start: ref-seed-category-stats"]) --> Validate["Validate workbook exists"]
Validate --> Exists{"Workbook exists?"}
Exists --> |No| Error["Raise FileNotFoundError"]
Exists --> |Yes| Read["Load workbook via pandas"]
Read --> Checksum["Compute checksum"]
Checksum --> DetermineName["Determine name/version"]
DetermineName --> FindExisting["Find existing reference set by type/marketplace/version"]
FindExisting --> Upsert["Upsert reference_set record"]
Upsert --> CleanCats["Delete old category entries"]
CleanCats --> InsertCats["Insert new category entries"]
InsertCats --> Activate{"Activate requested?"}
Activate --> |Yes| SetActive["Set is_active=1 for this set"]
Activate --> |No| SkipActivate["Leave inactive"]
SetActive --> End(["Done"])
SkipActivate --> End
Error --> End
```

**Diagram sources**
- [cli.py:34-46](file://asinRanking/src/asin_ranking/cli.py#L34-L46)
- [reference.py:159-203](file://asinRanking/src/asin_ranking/reference.py#L159-L203)

**Section sources**
- [CLI_REFERENCE.md:32-52](file://asinRanking/CLI_REFERENCE.md#L32-L52)
- [cli.py:34-46](file://asinRanking/src/asin_ranking/cli.py#L34-L46)
- [reference.py:159-203](file://asinRanking/src/asin_ranking/reference.py#L159-L203)

### ref-list
Purpose:
- List all available reference sets with optional marketplace filtering.

Behavior:
- Without marketplace filter: lists all reference sets ordered by active status first, then by descending ID.
- With marketplace filter: restricts results to the specified marketplace.
- Output includes an asterisk (*) for the active set, along with ID, version, marketplace, and category count.

```mermaid
flowchart TD
Start(["Start: ref-list"]) --> Query["Build SQL query"]
Query --> Filter{"Marketplace filter?"}
Filter --> |Yes| Market["WHERE marketplace = ?"]
Filter --> |No| All["Select all"]
Market --> Group["GROUP BY reference_set_id<br/>COUNT categories"]
All --> Group
Group --> Order["ORDER BY is_active DESC, id DESC"]
Order --> Fetch["Fetch rows"]
Fetch --> Print["Print formatted list"]
Print --> End(["Done"])
```

**Diagram sources**
- [cli.py:48-58](file://asinRanking/src/asin_ranking/cli.py#L48-L58)
- [reference.py:72-93](file://asinRanking/src/asin_ranking/reference.py#L72-L93)

**Section sources**
- [CLI_REFERENCE.md:56-78](file://asinRanking/CLI_REFERENCE.md#L56-L78)
- [cli.py:48-58](file://asinRanking/src/asin_ranking/cli.py#L48-L58)
- [reference.py:72-93](file://asinRanking/src/asin_ranking/reference.py#L72-L93)

### ref-activate
Purpose:
- Mark a specific reference set as active for its marketplace/type group, automatically deactivating others in that group.

Behavior:
- Validates the existence of the target reference set.
- Deactivates all reference sets sharing the same marketplace and type.
- Activates the specified reference set.
- Commits the transaction.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI Parser"
participant Handler as "Command Handler"
participant RefOps as "Reference Ops"
participant DB as "SQLite DB"
User->>CLI : ref-activate <id>
CLI->>Handler : Parse reference_set_id
Handler->>RefOps : activate_reference_set(id)
RefOps->>DB : SELECT marketplace,type FROM reference_sets WHERE id=?
DB-->>RefOps : Row
RefOps->>DB : UPDATE reference_sets SET is_active=0 WHERE marketplace=? AND type=?
RefOps->>DB : UPDATE reference_sets SET is_active=1 WHERE id=?
DB-->>RefOps : Commit
RefOps-->>Handler : Done
Handler-->>User : "Reference set X is now active."
```

**Diagram sources**
- [cli.py:60-64](file://asinRanking/src/asin_ranking/cli.py#L60-L64)
- [reference.py:96-108](file://asinRanking/src/asin_ranking/reference.py#L96-L108)

**Section sources**
- [CLI_REFERENCE.md:80-96](file://asinRanking/CLI_REFERENCE.md#L80-L96)
- [cli.py:60-64](file://asinRanking/src/asin_ranking/cli.py#L60-L64)
- [reference.py:96-108](file://asinRanking/src/asin_ranking/reference.py#L96-L108)

## Dependency Analysis
- CLI depends on the reference module for command handlers.
- The reference module performs database operations against SQLite tables reference_sets and reference_categories.
- Workbooks are ingested via pandas; checksums are computed for integrity verification.
- Activation logic ensures referential consistency by enforcing a single active reference set per marketplace/type.

```mermaid
graph LR
CLI["cli.py"] --> RefOps["reference.py"]
RefOps --> DB["SQLite DB"]
RefOps --> Pandas["pandas (Excel IO)"]
RefOps --> Hash["sha256 checksum"]
```

**Diagram sources**
- [cli.py:12-12](file://asinRanking/src/asin_ranking/cli.py#L12-L12)
- [reference.py:159-203](file://asinRanking/src/asin_ranking/reference.py#L159-L203)

**Section sources**
- [cli.py:12-12](file://asinRanking/src/asin_ranking/cli.py#L12-L12)
- [reference.py:159-203](file://asinRanking/src/asin_ranking/reference.py#L159-L203)

## Performance Considerations
- Batch operations: Category insertion occurs after deleting prior entries for the reference set, minimizing redundant writes.
- Indexing: Ensure database indexes exist on reference_sets(marketplace, type) and reference_categories(reference_set_id) for efficient queries.
- Large workbooks: Consider memory usage when loading Excel files; process incrementally if datasets grow substantially.
- Activation updates: Single UPDATE statements handle deactivation and activation, reducing overhead.

## Troubleshooting Guide
Common issues and resolutions:
- Workbook not found:
  - Symptom: File not found error during seeding.
  - Resolution: Verify the workbook path and permissions.
  - Section sources
    - [reference.py:168-169](file://asinRanking/src/asin_ranking/reference.py#L168-L169)
- No reference sets found:
  - Symptom: Empty list when running ref-list.
  - Resolution: Seed a reference set first or adjust marketplace filter.
  - Section sources
    - [cli.py:52-54](file://asinRanking/src/asin_ranking/cli.py#L52-L54)
- Reference set not found during activation:
  - Symptom: Error indicating the reference set does not exist.
  - Resolution: Confirm the ID exists and rerun ref-list to verify state.
  - Section sources
    - [reference.py:101-102](file://asinRanking/src/asin_ranking/reference.py#L101-L102)
- Multiple active sets:
  - Symptom: Unexpectedly multiple active reference sets.
  - Resolution: Use ref-activate to ensure only one active set per marketplace/type.
  - Section sources
    - [reference.py:104-107](file://asinRanking/src/asin_ranking/reference.py#L104-L107)
- Workbook formatting:
  - Symptom: Ingestion errors or missing data.
  - Resolution: Inspect workbook structure using the provided inspection tool and align columns to expected schema.
  - Section sources
    - [CLI_REFERENCE.md:32-52](file://asinRanking/CLI_REFERENCE.md#L32-L52)
    - [inspect_workbook.py](file://asinRanking/tools/inspect_workbook.py)

Practical examples:
- Seeding reference data:
  - Example invocation: ref-seed-category-stats with workbook path, version, and marketplace.
  - Section sources
    - [CLI_REFERENCE.md:49-52](file://asinRanking/CLI_REFERENCE.md#L49-L52)
- Managing multiple reference sets:
  - List reference sets filtered by marketplace to compare versions and counts.
  - Section sources
    - [CLI_REFERENCE.md:67-70](file://asinRanking/CLI_REFERENCE.md#L67-L70)
- Troubleshooting workbook issues:
  - Use the inspection tool to validate structure and column names before ingestion.
  - Section sources
    - [CLI_REFERENCE.md:32-52](file://asinRanking/CLI_REFERENCE.md#L32-L52)
    - [inspect_workbook.py](file://asinRanking/tools/inspect_workbook.py)

## Conclusion
Reference set management enables robust, versioned ingestion of Keepa category statistics with marketplace-aware activation controls. The commands provide a clear workflow for seeding, listing, and activating reference sets while ensuring data integrity through validation and upsert semantics. Following the workbook formatting guidelines and using the inspection tool helps prevent ingestion issues and supports reliable operations across multiple marketplaces.