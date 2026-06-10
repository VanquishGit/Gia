# Workbook Inspection

<cite>
**Referenced Files in This Document**
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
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
10. [Appendices](#appendices)

## Introduction
This document explains the workbook inspection and parsing pipeline used to validate Excel workbooks, detect sheets, infer headers, extract metadata, and compute numeric summaries. It covers:
- Validation and inspection endpoints
- Sheet detection and fallback heuristics
- Header row identification for both ranked products and brand analysis sheets
- Schema extraction via canonical mapping
- Numeric metadata computation and option fields
- Version detection and compatibility checks
- Practical examples of inspection responses, warnings, and error scenarios

## Project Structure
The workbook inspection capability spans the API layer, service layer, schemas, and supporting modules:
- API endpoints expose inspection and parsing
- Services implement detection, parsing, and metadata building
- Schemas define inspection and parsed structures
- Core modules handle column mapping and type coercion
- Tests validate behavior against real workbooks

```mermaid
graph TB
subgraph "API Layer"
R["routes_workbooks.py"]
end
subgraph "Services"
P["workbook_parser.py"]
M["metadata_builder.py"]
end
subgraph "Core"
C["column_mapping.py"]
T["type_coercion.py"]
end
subgraph "Schemas"
S["workbook.py"]
end
subgraph "Tests"
TE1["test_api_workbooks.py"]
TE2["test_phase3_workbook_parser_smoke.py"]
end
subgraph "Tools"
X["inspect_workbook.py"]
end
R --> P
P --> C
P --> T
P --> M
P --> S
TE1 --> R
TE2 --> P
X --> |"example script"| P
```

**Diagram sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [column_mapping.py:1-247](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L1-L247)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [test_api_workbooks.py:1-54](file://pcmEngine/tests/test_api_workbooks.py#L1-L54)
- [test_phase3_workbook_parser_smoke.py:1-16](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py#L1-L16)
- [inspect_workbook.py:1-16](file://asinRanking/tools/inspect_workbook.py#L1-L16)

**Section sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [column_mapping.py:1-247](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L1-L247)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [test_api_workbooks.py:1-54](file://pcmEngine/tests/test_api_workbooks.py#L1-L54)
- [test_phase3_workbook_parser_smoke.py:1-16](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py#L1-L16)
- [inspect_workbook.py:1-16](file://asinRanking/tools/inspect_workbook.py#L1-L16)

## Core Components
- Workbook inspection endpoint: Reads an uploaded workbook, detects sheets, infers minimal header and row counts, and reports warnings.
- Workbook parsing endpoint: Validates presence of required sheets, identifies headers, maps columns to canonical fields, extracts products and brands, computes numeric metadata, and builds option fields for filters.
- Detection and parsing services: Encapsulate sheet detection, header discovery, canonical mapping, and numeric metadata generation.
- Schemas: Define inspection, parsed workbook, and response models.

Key responsibilities:
- Validation: Ensure workbook is a supported Excel format and contains required sheets.
- Sheet detection: Locate “Ranked Products” and “Brand Analysis” sheets with strict and fallback heuristics.
- Header identification: Detect header rows for both ranked products and brand analysis sheets.
- Schema extraction: Map display headers to canonical field IDs using normalization and aliases.
- Metadata collection: Compute numeric statistics and categorical option fields.
- Compatibility: Version detection based on presence of a recognized ranked products sheet.

**Section sources**
- [routes_workbooks.py:19-62](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L62)
- [routes_workbooks.py:65-93](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L93)
- [workbook_parser.py:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)
- [workbook_parser.py:78-111](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L78-L111)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook.py:18-76](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L18-L76)

## Architecture Overview
The inspection and parsing flow connects API endpoints to services and schemas, leveraging core modules for mapping and type coercion.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant OpenPyXL as "openpyxl"
participant Maps as "column_mapping.py"
participant Meta as "metadata_builder.py"
Client->>API : "POST /workbooks/inspect" (xlsx file)
API->>OpenPyXL : "load_workbook(read_only=True)"
API->>Parser : "detect_sheet()"
Parser-->>API : "(ranked, brand, sheets, warnings)"
API->>OpenPyXL : "iterate first row of each sheet"
API-->>Client : "WorkbookInspection"
Client->>API : "POST /workbooks/parse" (xlsx file)
API->>Parser : "parse_workbook_from_xlsx_bytes()"
Parser->>OpenPyXL : "load_workbook(read_only=True)"
Parser->>Parser : "detect_sheet()"
Parser->>Parser : "_find_header_row()/_find_brand_header_row()"
Parser->>Maps : "map_headers_to_canonical()"
Parser->>Meta : "build_numeric_column_metadata()"
Parser-->>API : "ParsedWorkbook"
API-->>Client : "ParseWorkbookResponse"
```

**Diagram sources**
- [routes_workbooks.py:19-62](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L62)
- [routes_workbooks.py:65-93](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L93)
- [workbook_parser.py:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)
- [workbook_parser.py:78-111](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L78-L111)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [column_mapping.py:184-246](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L184-L246)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

## Detailed Component Analysis

### Sheet Detection Algorithm
The detection algorithm identifies target sheets with strict matches first, then applies fallback heuristics. It also collects warnings when recognizable sheets are missing.

```mermaid
flowchart TD
Start(["Start"]) --> GetNames["Get sheet names"]
GetNames --> StrictRanked{"Match '🏆 Ranked Products' or 'Ranked Products'?"}
StrictRanked --> |Yes| RankedFound["ranked = matched name"]
StrictRanked --> |No| RankedFound
StrictRanked --> FallbackRanked{"Scan for 'ranked' (case-insensitive)"}
FallbackRanked --> |Found| RankedFallback["ranked_fallback = first match"]
FallbackRanked --> |None| RankedFound
GetNames --> StrictBrand{"Match '📈 Brand Analysis' or 'Brand Analysis'?"}
StrictBrand --> |Yes| BrandFound["brand = matched name"]
StrictBrand --> |No| BrandFound
StrictBrand --> FallbackBrand{"Scan for 'brand'+'analysis' (case-insensitive)"}
FallbackBrand --> |Found| BrandFallback["brand_fallback = first match"]
FallbackBrand --> |None| BrandFound
RankedFound --> WarnCheck["Build warnings if neither found"]
BrandFound --> WarnCheck
WarnCheck --> Return["Return (ranked, brand, names, warnings)"]
```

**Diagram sources**
- [workbook_parser.py:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)

**Section sources**
- [workbook_parser.py:29-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L29-L75)

### Header Row Identification
Two specialized routines locate the header row:
- General ranked products header detection scans the first 20 rows for known keywords.
- Brand analysis header detection scans the first 20 rows for “brand” or “brand score”.

Both fall back to the first row if no match is found.

```mermaid
flowchart TD
Start(["Start"]) --> IterateRows["Iterate rows 1..20"]
IterateRows --> ExtractRow["Extract row values"]
ExtractRow --> Normalize["Normalize cells (strip, lower)"]
Normalize --> Match{"Contains expected keywords?"}
Match --> |Yes| Found["Return (cells, row_number)"]
Match --> |No| NextRow["Next row"]
NextRow --> IterateRows
IterateRows --> |Exhausted| FirstRow["Return first row as fallback"]
```

**Diagram sources**
- [workbook_parser.py:78-98](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L78-L98)
- [workbook_parser.py:101-111](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L101-L111)

**Section sources**
- [workbook_parser.py:78-111](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L78-L111)

### Schema Extraction Mechanism
Headers are mapped to canonical field IDs using a two-stage process:
- Normalize headers and display names (emoji prefix removal, case-insensitive, whitespace normalization).
- Match display names to canonical IDs; apply aliases if needed.
- Produce mapping results with unmatched headers and missing canonical fields.

```mermaid
classDiagram
class ColumnMappingResult {
+dict~str,int~ mapped
+str[] unmatched_headers
+str[] unmapped_fields
}
class column_mapping {
+normalize_header(header) str
+map_headers_to_canonical(sheet_headers, ingestion_map, aliases) ColumnMappingResult
}
ColumnMappingResult <-- column_mapping : "returned by"
```

**Diagram sources**
- [column_mapping.py:8-246](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L8-L246)

**Section sources**
- [column_mapping.py:168-182](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L168-L182)
- [column_mapping.py:184-246](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L184-L246)

### Numeric Metadata and Option Fields
Numeric metadata is computed per canonical field:
- Coerce raw values to floats where possible.
- Build statistics (count, missing, min, max, mean, percentiles, cardinality).
- Categorical option fields are derived from unique values across products.

```mermaid
sequenceDiagram
participant Parser as "workbook_parser.py"
participant Maps as "column_mapping.py"
participant Meta as "metadata_builder.py"
participant Types as "type_coercion.py"
Parser->>Parser : "Iterate rows after header"
Parser->>Maps : "map_headers_to_canonical()"
Parser->>Types : "safe_float()/safe_int()"
Parser->>Meta : "build_numeric_column_metadata(field_id, label, values)"
Meta-->>Parser : "ColumnMetadata"
Parser->>Parser : "_build_option_fields() collect unique values"
```

**Diagram sources**
- [workbook_parser.py:294-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L294-L331)
- [column_mapping.py:184-246](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L184-L246)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

**Section sources**
- [workbook_parser.py:294-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L294-L331)

### Workbook Version Detection and Compatibility Checking
Version detection is a simple heuristic:
- If a recognized ranked products sheet is present, mark the workbook as “scoring_engine_v1”.
- Otherwise, keep “unknown”.

Compatibility is implied by the presence of required sheets and columns during parsing.

```mermaid
flowchart TD
Start(["Start"]) --> HasRanked{"ranked_sheet_name exists?"}
HasRanked --> |Yes| SetV1["workbook_version = 'scoring_engine_v1'"]
HasRanked --> |No| SetUnknown["workbook_version = 'unknown'"]
SetV1 --> End(["End"])
SetUnknown --> End
```

**Diagram sources**
- [workbook_parser.py:137-140](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L137-L140)
- [routes_workbooks.py:33-36](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L33-L36)

**Section sources**
- [workbook_parser.py:137-140](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L137-L140)
- [routes_workbooks.py:33-36](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L33-L36)

### API Workflows

#### Inspection Endpoint
- Loads the workbook in read-only mode.
- Detects sheets and records warnings.
- Collects minimal sheet metadata (first row header, approximate row count).
- Returns a structured inspection response.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
Client->>API : "POST /workbooks/inspect"
API->>API : "read file bytes"
API->>Parser : "detect_sheet()"
Parser-->>API : "ranked, brand, sheets, warnings"
API-->>Client : "WorkbookInspection"
```

**Diagram sources**
- [routes_workbooks.py:19-62](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L62)
- [workbook_parser.py:41-75](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L41-L75)

**Section sources**
- [routes_workbooks.py:19-62](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L19-L62)

#### Parsing Endpoint
- Loads workbook and validates required sheets.
- Identifies headers and maps columns to canonical fields.
- Extracts products and brands, computes numeric metadata and option fields.
- Returns a compact parse summary.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
Client->>API : "POST /workbooks/parse"
API->>Parser : "parse_workbook_from_xlsx_bytes()"
Parser-->>API : "ParsedWorkbook"
API-->>Client : "ParseWorkbookResponse"
```

**Diagram sources**
- [routes_workbooks.py:65-93](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L93)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)

**Section sources**
- [routes_workbooks.py:65-93](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L93)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)

### Practical Examples

#### Example Inspection Response
- Minimal sheet-level metadata (sheet name, first row header, approximate row count).
- Detected ranked and brand analysis sheets (or null if not found).
- Warnings list indicating missing expected sheets.

Example structure:
- filename: string
- workbook_version: "scoring_engine_v1" or "unknown"
- sheets: list of sheet info with name, header_row, row_count, columns
- ranked_products_sheet: string or null
- brand_analysis_sheet: string or null
- warnings: list of strings

**Section sources**
- [workbook.py:18-25](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L18-L25)
- [routes_workbooks.py:55-62](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L55-L62)
- [workbook_parser.py:114-148](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L114-L148)

#### Example Parse Response
- workbook_id: UUID string
- filename: string
- total_products: integer
- total_brands: integer
- total_categories: integer
- numeric_columns: list of ColumnMetadata
- option_fields: dict mapping categorical field IDs to sorted lists
- warnings: list of strings

**Section sources**
- [workbook.py:78-87](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L78-L87)
- [routes_workbooks.py:84-93](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L84-L93)
- [workbook_parser.py:323-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L323-L331)

#### Warning Handling
Common warnings:
- No recognisable Ranked Products sheet found
- No recognisable Brand Analysis sheet found

These originate from sheet detection logic and are propagated to the inspection response.

**Section sources**
- [workbook_parser.py:64-68](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L64-L68)
- [routes_workbooks.py:61](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L61)

#### Error Scenarios
- Invalid workbook format: caught during load and returned as HTTP 422 with error details.
- Missing ranked products sheet: raises a specific error indicating the requirement.
- Missing required columns: raises a specific error listing missing canonical fields.

HTTP exceptions are raised with status 422 and a detail string.

**Section sources**
- [routes_workbooks.py:26-29](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L26-L29)
- [routes_workbooks.py:71-77](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L71-L77)
- [workbook_parser.py:161-172](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L161-L172)

## Dependency Analysis
The following diagram shows key dependencies among modules involved in inspection and parsing.

```mermaid
graph LR
API["routes_workbooks.py"] --> Parser["workbook_parser.py"]
Parser --> Maps["column_mapping.py"]
Parser --> Types["type_coercion.py"]
Parser --> Meta["metadata_builder.py"]
Parser --> Schemas["workbook.py"]
Tests1["test_api_workbooks.py"] --> API
Tests2["test_phase3_workbook_parser_smoke.py"] --> Parser
Tool["inspect_workbook.py"] --> |"example usage"| Parser
```

**Diagram sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [column_mapping.py:1-247](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L1-L247)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [test_api_workbooks.py:1-54](file://pcmEngine/tests/test_api_workbooks.py#L1-L54)
- [test_phase3_workbook_parser_smoke.py:1-16](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py#L1-L16)
- [inspect_workbook.py:1-16](file://asinRanking/tools/inspect_workbook.py#L1-L16)

**Section sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_parser.py:1-361](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L1-L361)
- [column_mapping.py:1-247](file://pcmEngine/src/pcm_engine/core/column_mapping.py#L1-L247)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [workbook.py:1-102](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L1-L102)
- [test_api_workbooks.py:1-54](file://pcmEngine/tests/test_api_workbooks.py#L1-L54)
- [test_phase3_workbook_parser_smoke.py:1-16](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py#L1-L16)
- [inspect_workbook.py:1-16](file://asinRanking/tools/inspect_workbook.py#L1-L16)

## Performance Considerations
- Read-only mode: Workbooks are loaded with read-only and data-only modes to minimize memory overhead during inspection.
- Limited header scan: Header detection scans up to 20 rows to avoid unnecessary iteration.
- Early termination: Blank rows are skipped during parsing to reduce processing time.
- Minimal inspection payload: Inspection returns only first-row headers and approximate row counts for quick previews.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid Excel file: Ensure the file is a valid .xlsx workbook. The API catches load errors and returns HTTP 422.
- Missing required sheet: The parsing endpoint requires a ranked products sheet; ensure the workbook contains a recognized sheet name.
- Missing required columns: The parser enforces canonical fields for ingestion; ensure headers map to required canonical IDs.
- Unexpected header variations: Use the canonical mapping to align display headers to internal IDs; emoji prefixes and extra whitespace are normalized.

Validation and error handling:
- HTTP 422 responses indicate validation failures with detail messages.
- Warnings help diagnose missing expected sheets without failing the operation.

**Section sources**
- [routes_workbooks.py:26-29](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L26-L29)
- [routes_workbooks.py:71-77](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L71-L77)
- [workbook_parser.py:161-172](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L161-L172)
- [workbook_parser.py:64-68](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L64-L68)

## Conclusion
The workbook inspection and parsing pipeline provides robust validation and schema-aware extraction from Excel workbooks. It supports:
- Quick inspection with minimal overhead
- Reliable sheet detection and header identification
- Canonical schema mapping and numeric metadata computation
- Clear warnings and error reporting for diagnostics

Together, these capabilities enable both basic validation and advanced schema analysis for downstream scoring and filtering.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Example Tool Usage
The example script demonstrates a simple inspection workflow using openpyxl to list headers for specific sheets.

**Section sources**
- [inspect_workbook.py:4-14](file://asinRanking/tools/inspect_workbook.py#L4-L14)

### Test Coverage
- API tests validate successful inspection and parsing responses.
- Parser smoke tests confirm the parsed structure is produced.

**Section sources**
- [test_api_workbooks.py:20-35](file://pcmEngine/tests/test_api_workbooks.py#L20-L35)
- [test_api_workbooks.py:37-54](file://pcmEngine/tests/test_api_workbooks.py#L37-L54)
- [test_phase3_workbook_parser_smoke.py:10-16](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py#L10-L16)