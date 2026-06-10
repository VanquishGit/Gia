# Data Transformation Pipelines

<cite>
**Referenced Files in This Document**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [README.md](file://pcmEngine/README.md)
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
This document explains the data transformation pipelines used in the PCM Engine, focusing on the column mapping system, type coercion mechanisms, and data normalization processes. It documents how raw input data is transformed into normalized, validated records suitable for downstream analytics and scoring. Practical examples demonstrate custom column mappings, type coercion scenarios, and troubleshooting steps. Performance considerations and optimization techniques for large datasets are also covered.

## Project Structure
The transformation pipeline spans several modules:
- Core transformation logic: column mapping and type coercion
- Data ingestion and parsing: workbook parser and metadata builder
- Analytics pipeline: brand scoring, grouping, and ranking
- Tests: phase-2 validation for column mapping and type coercion

```mermaid
graph TB
subgraph "Core"
CM["column_mapping.py"]
TC["type_coercion.py"]
end
subgraph "Services"
WP["workbook_parser.py"]
MB["metadata_builder.py"]
end
subgraph "Analytics"
BS["brand_scoring.py"]
GRP["grouping.py"]
RK["ranking.py"]
end
subgraph "Tests"
TCM["test_phase2_column_mapping.py"]
TTC["test_phase2_type_coercion.py"]
end
WP --> CM
CM --> TC
TC --> BS
BS --> GRP
GRP --> RK
MB --> WP
TCM --> CM
TTC --> TC
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

**Section sources**
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [README.md](file://pcmEngine/README.md)

## Core Components
This section outlines the primary transformation components and their roles in the pipeline.

- Column Mapping: Establishes canonical field names and applies custom mappings from input schemas to standardized output fields.
- Type Coercion: Converts raw values into appropriate Python types with validation and fallback strategies.
- Workbook Parser: Loads structured workbooks and extracts rows for transformation.
- Metadata Builder: Constructs schema-aware metadata used during parsing and mapping.
- Brand Scoring, Grouping, Ranking: Apply analytics transformations after normalization.

Key responsibilities:
- Normalize inconsistent column names and missing fields
- Enforce data types and apply safe conversions
- Validate values against domain rules
- Prepare data for scoring and aggregation

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Architecture Overview
The transformation pipeline follows a staged workflow:
1. Parse workbook and build metadata
2. Map input columns to canonical names
3. Coerce and validate data types
4. Apply analytics transformations (scoring, grouping, ranking)
5. Produce normalized outputs

```mermaid
sequenceDiagram
participant Parser as "WorkbookParser"
participant Meta as "MetadataBuilder"
participant Mapper as "ColumnMapper"
participant Coercer as "TypeCoercer"
participant Scorer as "BrandScorer"
participant Grp as "Grouping"
participant Rank as "Ranking"
Parser->>Meta : Build schema metadata
Parser->>Mapper : Provide row set
Mapper->>Coercer : Canonicalized fields
Coercer-->>Scorer : Typed records
Scorer->>Grp : Scored groups
Grp->>Rank : Aggregated metrics
Rank-->>Parser : Final ranked results
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Detailed Component Analysis

### Column Mapping System
Purpose:
- Convert input columns to canonical names
- Merge optional fields with defaults
- Support custom per-workbook mappings

Key behaviors:
- Canonicalization: normalize headers to internal field names
- Optional fields: fill missing values with defaults
- Custom mappings: allow per-workbook overrides for input-to-canonical mapping
- Validation: ensure required fields are present after mapping

Common mapping patterns:
- Standardize product identifiers, dates, categories, and metrics
- Map vendor-specific headers to unified schema
- Preserve unknown fields for audit trails

Validation rules:
- Required canonical fields must be present
- Reject rows where essential fields cannot be resolved
- Log unmapped columns for diagnostics

Practical examples:
- Custom column mapping for a supplier workbook: map "SKU" to "product_id", "QTY" to "quantity", and "Unit Price" to "unit_price"
- Handling missing optional fields: if "discount" is absent, populate with zero or null according to policy
- Unknown fields: retain extra columns for logging and debugging

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)

### Type Coercion Mechanisms
Purpose:
- Safely convert raw values to typed fields
- Enforce domain-appropriate types (int, float, datetime, boolean)
- Provide fallbacks and validation errors

Core strategies:
- Numeric coercion: integers and floats with NaN/None handling
- Date/time parsing: flexible formats with strict fallback
- Boolean parsing: recognize multiple truthy/falsy representations
- String normalization: strip whitespace, enforce length limits
- Null handling: distinguish None vs empty string vs "null"

Validation rules:
- Reject out-of-range numeric values
- Fail on ambiguous date formats when strict mode is enabled
- Raise explicit errors for uncoercible strings

Practical examples:
- Converting "1,234.56" to float with locale-aware parsing
- Parsing "2023-12-25" and "12/25/2023" to the same date
- Mapping "true"/"false" variants to boolean True/False
- Handling missing numeric fields as nulls

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

### Data Normalization Processes
Normalization ensures consistent representation across the pipeline:
- Canonical field names via column mapping
- Uniform data types via coercion
- Controlled value ranges and formats
- Audit trail of transformations

Quality gates:
- Presence checks for required fields
- Type verification
- Domain range checks
- Logging of rejected rows with reasons

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

### Transformation Pipeline Workflow
End-to-end flow:
1. WorkbookParser loads workbook and builds metadata
2. MetadataBuilder constructs schema-aware metadata
3. ColumnMapper transforms headers and fills missing fields
4. TypeCoercer validates and converts values
5. BrandScorer computes scores using normalized data
6. Grouping aggregates by brand/product segments
7. Ranking orders results by computed metrics

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load Workbook"]
Load --> BuildMeta["Build Metadata"]
BuildMeta --> MapCols["Map Columns to Canonical Names"]
MapCols --> Coerce["Coerce Types and Validate"]
Coerce --> Score["Compute Brand Scores"]
Score --> Group["Aggregate by Groups"]
Group --> Rank["Rank Results"]
Rank --> End(["Output Normalized Dataset"])
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Error Handling and Data Quality Assurance
Error handling:
- Strict mode: fail fast on invalid coercions or missing required fields
- Graceful mode: log warnings and continue with defaults or nulls
- Row rejection: maintain a rejection log with reasons for invalid rows

Data quality measures:
- Pre-validation: check presence of canonical fields
- Post-validation: verify ranges and types after coercion
- Audit logs: track all transformations and custom mappings applied

Recovery strategies:
- Fallback values for optional fields
- Skip invalid rows while preserving valid ones
- Provide diagnostic reports for repeated failures

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

## Dependency Analysis
Transformation components depend on each other in a layered manner:
- WorkbookParser depends on MetadataBuilder for schema context
- ColumnMapper depends on canonical schemas and custom mapping configs
- TypeCoercer depends on validated canonical fields
- Analytics modules depend on normalized, typed records

```mermaid
graph LR
WP["workbook_parser.py"] --> MB["metadata_builder.py"]
MB --> CM["column_mapping.py"]
CM --> TC["type_coercion.py"]
TC --> BS["brand_scoring.py"]
BS --> GRP["grouping.py"]
GRP --> RK["ranking.py"]
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Performance Considerations
Optimization techniques for large datasets:
- Vectorized operations: prefer batch processing and vectorized type coercion
- Lazy evaluation: defer expensive validations until necessary
- Memory management: process in chunks and avoid loading entire workbooks into memory
- Caching: reuse metadata and mapping configurations across runs
- Parallelization: split workbooks into partitions for concurrent processing
- Indexing: pre-index canonical fields to speed up lookups
- I/O optimization: stream workbook reads and writes

Best practices:
- Minimize repeated coercions by caching results per-field
- Use efficient data structures (e.g., dictionaries keyed by canonical names)
- Profile bottlenecks in mapping and coercion stages
- Monitor memory usage during parsing and scoring phases

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Unmapped columns: verify canonical schema and custom mapping configuration; ensure header normalization matches input
- Type coercion failures: confirm input format consistency; adjust coercion rules or provide defaults
- Missing required fields: add fallback logic or enforce stricter validation
- Performance degradation: enable chunked processing and parallelization; optimize I/O and caching

Diagnostic tips:
- Review rejection logs for patterns in invalid rows
- Compare input headers to canonical names to spot mismatches
- Validate coercion rules against sample data
- Use test suites to reproduce and isolate issues

**Section sources**
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)

## Conclusion
The PCM Engine’s transformation pipeline combines robust column mapping, safe type coercion, and normalized analytics-ready outputs. By enforcing canonical schemas, validating data types, and applying configurable mappings, the system ensures reliable and repeatable results. With careful error handling, quality checks, and performance optimizations, it scales effectively for large datasets while maintaining transparency and traceability.