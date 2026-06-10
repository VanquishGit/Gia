# Export and Reporting Commands

<cite>
**Referenced Files in This Document**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [check_highlights.py](file://asinRanking/tools/check_highlights.py)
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
This document explains three export-related commands used to produce analytical reports from scored product datasets:
- export-xlsx: Generates a richly formatted Excel workbook containing ranked products and supporting summary sheets.
- export-csv: Produces a flat CSV file optimized for downstream processing and integration.
- update-approval-status: Integrates external approval statuses from a Seller Assistant dataset into an existing output workbook, enabling in-place updates.

It covers command usage, output customization, workbook formatting, and practical automation workflows.

## Project Structure
The export commands are implemented in the asinRanking package and complemented by a separate XLSX exporter service used by the pcmEngine portfolio tooling. The CLI wires the commands to their underlying implementations, while the export module orchestrates workbook creation and data aggregation.

```mermaid
graph TB
CLI["CLI Parser<br/>cli.py"] --> CMD_XLSX["Command: export-xlsx<br/>cli.py"]
CLI --> CMD_CSV["Command: export-csv<br/>cli.py"]
CLI --> CMD_APPROVAL["Command: update-approval-status<br/>cli.py"]
CMD_XLSX --> IMPL_XLSX["Workbook Exporter<br/>export.py"]
CMD_CSV --> IMPL_CSV["CSV Exporter<br/>export.py"]
CMD_APPROVAL --> APPROVAL_UPDATER["Approval Updater<br/>export.py"]
IMPL_XLSX --> XLSX_WRITER["Excel Writer<br/>xlsxwriter"]
IMPL_CSV --> CSV_WRITER["CSV Writer<br/>csv module"]
PCM_XLSX["Portfolio XLSX Exporter<br/>xlsx_exporter.py"] --> XLSX_WRITER
```

**Diagram sources**
- [cli.py:103-204](file://asinRanking/src/asin_ranking/cli.py#L103-L204)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)
- [xlsx_exporter.py:1-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L1-L415)

**Section sources**
- [cli.py:103-204](file://asinRanking/src/asin_ranking/cli.py#L103-L204)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

## Core Components
- export-xlsx
  - Purpose: Produce a formatted Excel workbook for a given scoring run.
  - Inputs: run-id, optional output path.
  - Outputs: XLSX workbook with sheets such as Ranked Products and Summary.
  - Customization: Output path via --output; defaults to an exports directory under the application home.
- export-csv
  - Purpose: Produce a flat CSV for a given scoring run.
  - Inputs: run-id, optional output path.
  - Outputs: CSV file for downstream systems.
  - Customization: Output path via --output; defaults to an exports directory under the application home.
- update-approval-status
  - Purpose: Merge external approval statuses into an existing workbook.
  - Inputs: path to output workbook, path to approval dataset (XLS/XLSX/CSV), optional destination path, optional sheet name.
  - Behavior: Updates the workbook in place by default; supports selecting a target sheet (defaults to “Ranked Products”).

Key behaviors:
- Output path resolution uses application home and database path to locate the exports directory when not explicitly provided.
- Workbook formatting for export-xlsx follows a consistent style guide (fonts, colors, number formats) to improve readability.

**Section sources**
- [cli.py:103-204](file://asinRanking/src/asin_ranking/cli.py#L103-L204)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

## Architecture Overview
The export commands are thin CLI wrappers around internal export functions. The export module builds structured datasets from scoring runs and writes them to either XLSX or CSV. Approval updates leverage workbook parsing and in-place edits.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant Impl as "Exporter (export.py)"
participant FS as "Filesystem"
User->>CLI : "export-xlsx --run-id N [--output PATH]"
CLI->>Impl : export_run_xlsx(connection, run_id, output)
Impl->>FS : Write XLSX workbook
FS-->>Impl : Path to written file
Impl-->>CLI : Destination path
CLI-->>User : "XLSX exported to <path>"
```

**Diagram sources**
- [cli.py:103-108](file://asinRanking/src/asin_ranking/cli.py#L103-L108)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

## Detailed Component Analysis

### export-xlsx Command
- Functionality
  - Reads a scoring run and aggregates derived metrics.
  - Writes a multi-sheet workbook:
    - Summary: high-level statistics and run metadata.
    - Ranked Products: detailed product rankings with computed fields and links.
    - Additional analysis sheets (as constructed by the exporter).
- Formatting
  - Uses a shared format palette for consistent fonts, colors, borders, and number formats.
  - Numeric and currency formats applied for financial metrics.
  - Conditional formatting indicators for score bands.
- Output Path Customization
  - If --output is omitted, defaults to a filename under the application’s exports directory resolved from app-home and db path.
- Practical Notes
  - The workbook includes clickable internal links to facilitate navigation across sheets.
  - Formatting aligns with downstream expectations for dashboards and reporting tools.

```mermaid
flowchart TD
Start(["export-xlsx invoked"]) --> ResolveOutput["Resolve output path<br/>--output or default"]
ResolveOutput --> FetchRun["Fetch run metadata and entities"]
FetchRun --> BuildSheets["Build summary and detail sheets"]
BuildSheets --> ApplyFormatting["Apply shared formats<br/>fonts, borders, numbers"]
ApplyFormatting --> WriteXLSX["Write XLSX to disk"]
WriteXLSX --> Done(["Export complete"])
```

**Diagram sources**
- [cli.py:103-108](file://asinRanking/src/asin_ranking/cli.py#L103-L108)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)
- [xlsx_exporter.py:23-163](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L23-L163)

**Section sources**
- [cli.py:103-108](file://asinRanking/src/asin_ranking/cli.py#L103-L108)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)
- [xlsx_exporter.py:23-163](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L23-L163)

### export-csv Command
- Functionality
  - Exports a flattened tabular representation of the ranked product dataset for easy ingestion by BI tools, scripts, or APIs.
- Output Path Customization
  - If --output is omitted, defaults to a CSV filename under the application’s exports directory resolved from app-home and db path.
- Use Cases
  - Ideal for ETL pipelines, statistical analysis, and programmatic downstream processing.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant Impl as "Exporter (export.py)"
participant FS as "Filesystem"
User->>CLI : "export-csv --run-id N [--output PATH]"
CLI->>Impl : export_run_csv(connection, run_id, output)
Impl->>FS : Write CSV file
FS-->>Impl : Path to written file
Impl-->>CLI : Destination path
CLI-->>User : "CSV exported to <path>"
```

**Diagram sources**
- [cli.py:111-116](file://asinRanking/src/asin_ranking/cli.py#L111-L116)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

**Section sources**
- [cli.py:111-116](file://asinRanking/src/asin_ranking/cli.py#L111-L116)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

### update-approval-status Command
- Purpose
  - Integrate external approval statuses (e.g., from a Seller Assistant dataset) into an existing output workbook.
- Behavior
  - Loads the workbook and identifies the target sheet (defaults to “Ranked Products”; otherwise uses the first sheet if the named sheet is missing).
  - Merges approval data by matching ASINs to update columns such as approval status and related flags.
  - Writes the updated workbook to the same path (in-place) unless a destination path is provided.
- Sheet Selection
  - --sheet controls which sheet receives updates; defaults to “Ranked Products”.
- Destination Control
  - --destination allows writing to a new file path while keeping the original unchanged.
- Practical Notes
  - Useful for iterative reporting workflows where approval decisions are finalized after initial scoring/export.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant Impl as "Updater (export.py)"
participant WB as "WorkBook"
User->>CLI : "update-approval-status <output_wb> <approval_dataset> [--destination PATH] [--sheet NAME]"
CLI->>Impl : update_output_approval_status(output_wb, approval_dataset, destination, sheet)
Impl->>WB : Open workbook and select target sheet
Impl->>Impl : Match ASINs and merge approval fields
Impl->>WB : Save workbook (in-place or to destination)
WB-->>Impl : Confirmation
Impl-->>CLI : Destination path and match stats
CLI-->>User : "Approval statuses updated..."
```

**Diagram sources**
- [cli.py:119-127](file://asinRanking/src/asin_ranking/cli.py#L119-L127)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

**Section sources**
- [cli.py:119-127](file://asinRanking/src/asin_ranking/cli.py#L119-L127)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)

## Dependency Analysis
- CLI depends on:
  - Application path resolution and database initialization.
  - Export functions for XLSX and CSV generation.
  - Approval updater for workbook modifications.
- Export module depends on:
  - Scoring run data and derived metrics.
  - Workbook and CSV writers.
- Formatting consistency:
  - The pcmEngine exporter defines a shared format palette that mirrors the asinRanking workbook styles, ensuring visual continuity across tools.

```mermaid
graph LR
CLI["cli.py"] --> EXPORT["export.py"]
CLI --> APPROVAL["export.py (approval updater)"]
EXPORT --> XLSXWRITER["xlsxwriter"]
EXPORT --> CSVWRITER["csv module"]
PCM_EXPORT["xlsx_exporter.py"] --> XLSXWRITER
```

**Diagram sources**
- [cli.py:103-204](file://asinRanking/src/asin_ranking/cli.py#L103-L204)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)
- [xlsx_exporter.py:1-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L1-L415)

**Section sources**
- [cli.py:103-204](file://asinRanking/src/asin_ranking/cli.py#L103-L204)
- [export.py:1-200](file://asinRanking/src/asin_ranking/export.py#L1-L200)
- [xlsx_exporter.py:1-415](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L1-L415)

## Performance Considerations
- XLSX generation:
  - Multi-sheet workbooks and extensive formatting can increase write time. Prefer exporting to CSV for very large datasets when interactivity is not required.
- Approval updates:
  - Matching by ASIN across large workbooks can be I/O bound. Ensure the workbook is closed before invoking the updater and keep the approval dataset in memory-efficient formats.
- Output path defaults:
  - Using default paths avoids extra argument parsing overhead and reduces risk of I/O errors.

## Troubleshooting Guide
- Missing “Ranked Products” sheet
  - The updater falls back to the first sheet if the named sheet is absent. Verify sheet names using the inspection tool.
- Highlighted rows detection
  - A helper script demonstrates how to scan for highlighted cells in the workbook, useful for validating conditional formatting or manual edits.
- Workbook inspection
  - A helper script lists headers for key sheets to confirm expected columns are present.

Practical checks:
- Confirm the workbook contains the expected sheets before running approvals.
- Validate that the approval dataset includes the ASIN column used for matching.
- If in-place edits fail, specify a destination path to avoid locking issues.

**Section sources**
- [cli.py:119-127](file://asinRanking/src/asin_ranking/cli.py#L119-L127)
- [check_highlights.py:1-19](file://asinRanking/tools/check_highlights.py#L1-L19)
- [inspect_workbook.py:1-16](file://asinRanking/tools/inspect_workbook.py#L1-L16)

## Conclusion
The export-xlsx, export-csv, and update-approval-status commands provide a cohesive reporting toolkit:
- Use export-xlsx for interactive, formatted workbooks with rich visuals and navigable sheets.
- Use export-csv for lightweight, machine-readable exports suitable for automation and analytics.
- Use update-approval-status to integrate external approval data into existing workbooks, enabling iterative reporting workflows with minimal disruption.

These commands support flexible output paths, consistent formatting, and robust in-place editing, making them suitable for automated pipelines and collaborative reporting environments.