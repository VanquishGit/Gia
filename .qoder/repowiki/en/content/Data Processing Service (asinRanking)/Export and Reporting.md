# Export and Reporting

<cite>
**Referenced Files in This Document**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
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
This document describes the export and reporting system responsible for generating formatted reports and exporting data from the scoring and portfolio engines. It covers:
- XLSX workbook creation with rich formatting and multiple sheets
- CSV export functionality
- Approval status integration into existing workbooks
- Template structures and formatting options
- Data mapping and aggregation
- Quality control measures
- Examples of custom export configurations, batch processing, and integration with external systems
- File compression, encoding options, and output validation

## Project Structure
The export system spans two primary subsystems:
- asinRanking: legacy export pipeline for scoring runs, including XLSX and CSV exports and approval status updates
- pcmEngine: modern portfolio export pipeline producing XLSX with standardized formatting and API integration

```mermaid
graph TB
subgraph "Asin Ranking"
AR_EXP["export.py<br/>XLSX/CSV export, run context building"]
AR_APP["approval.py<br/>Approval status integration"]
end
subgraph "PCM Engine"
PE_XLSX["xlsx_exporter.py<br/>Portfolio XLSX exporter"]
PE_API_T["test_api_export.py<br/>Integration tests"]
end
subgraph "Frontend"
FE_API["api.ts<br/>Next.js API client"]
FE_PB["PortfolioBuilder.tsx<br/>Build/export UI flow"]
end
FE_PB --> FE_API
FE_API --> PE_API_T
PE_API_T --> PE_XLSX
AR_EXP --> AR_APP
```

**Diagram sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [api.ts](file://GiantsEye/lib/api.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)

## Core Components
- Asin Ranking export pipeline
  - Builds run context (scores, derived fields, aggregations)
  - Generates XLSX with multiple sheets and styles
  - Writes CSV with UTF-8 encoding
  - Records export metadata
- PCM Engine portfolio exporter
  - Produces XLSX with consistent formatting and multiple sheets
  - Supports brand vs ASIN presentation modes
  - Returns in-memory workbook bytes
- Approval status integration
  - Loads approval datasets (CSV/XLSX/XLS)
  - Updates target workbook with approval and IP concern columns
  - Applies styles and merges headers consistently

Key capabilities:
- Template-driven workbook creation with reusable formats
- Data-driven sheet composition and autofilters
- Numeric, currency, percentage, and text formatting
- Export metadata logging and validation via tests

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

## Architecture Overview
End-to-end export flow from frontend to backend and workbook generation.

```mermaid
sequenceDiagram
participant UI as "Frontend UI"
participant API as "Next.js API Client"
participant Test as "Integration Test"
participant Engine as "Portfolio Exporter"
participant FS as "Filesystem"
UI->>API : "Build portfolio"
API-->>UI : "BuildResponse"
UI->>API : "Export portfolios"
API->>Test : "POST /portfolios/export"
Test->>Engine : "export_portfolios_to_xlsx_bytes(BuildResponse)"
Engine-->>Test : "bytes (XLSX)"
Test-->>UI : "200 OK, XLSX content"
UI->>FS : "Save file"
```

**Diagram sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Asin Ranking Export Pipeline
Responsibilities:
- Build run context from database and analytics
- Export XLSX with multiple sheets (summary, ranked products, drilldowns)
- Export CSV with UTF-8 encoding
- Record export metadata

Key elements:
- Run context builder aggregates entities, brands, distributions, and matrices
- XLSX writer creates worksheets, applies formats, writes headers and data, sets autofilters
- CSV writer uses DictWriter with UTF-8 encoding and writes entity rows
- Export records are inserted into the exports table

```mermaid
flowchart TD
Start(["Start export_run_xlsx"]) --> Ctx["_build_run_context(run_id)"]
Ctx --> Sheets["Create worksheets<br/>Summary, Ranked Products,<br/>Variation Families, etc."]
Sheets --> Formats["Define formats<br/>titles, headers, numbers, currency"]
Formats --> WriteData["Write data blocks<br/>summary, tables, drilldowns"]
WriteData --> Save["Close workbook"]
Save --> End(["Return Path"])
Start2(["Start export_run_csv"]) --> Ctx2["_build_run_context(run_id)"]
Ctx2 --> CSV["Open file with UTF-8 encoding"]
CSV --> Header["Write header row"]
Header --> Rows["Iterate entities and write rows"]
Rows --> Record["_record_export('csv')"]
Record --> End2(["Return Path"])
```

**Diagram sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)

### PCM Engine Portfolio Exporter
Responsibilities:
- Produce XLSX with a Summary sheet and one sheet per portfolio
- Support brand-view and ASIN-view presentation modes
- Apply consistent formatting and numeric formats
- Return in-memory workbook bytes

Key elements:
- Format registry with reusable formats for titles, headers, metrics, currencies, and score bands
- Summary sheet: portfolio-level KPIs
- Portfolio sheet: breakdown and selection lists with nested ASINs or brands
- Score formatting switches color based on thresholds

```mermaid
classDiagram
class XlsxExporter {
+export_portfolios_to_xlsx_bytes(build_response, filename) bytes
-_add_formats(wb) dict
-_score_format(fmts, score) Any
-_write_summary_sheet(wb, fmts, results) void
-_write_portfolio_sheet(wb, fmts, portfolio) void
-_write_brand_view(ws, fmts, selected, row) void
-_write_asin_view(ws, fmts, selected, row) void
}
```

**Diagram sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Approval Status Integration
Responsibilities:
- Load approval status datasets from CSV/XLSX/XLS
- Map ASINs to approval statuses
- Update target workbook with Approval Status and IP Concern columns
- Style and merge headers appropriately across sheets

Key elements:
- Normalize approval status values
- Detect and update appropriate sheet by name or default to first sheet
- Copy formats from neighboring cells and adjust widths
- Maintain snapshot of approval status counts in Summary sheet

```mermaid
flowchart TD
A["Load approval dataset"] --> B["Normalize and extract ASINs"]
B --> C["Open target workbook"]
C --> D{"Sheet exists?"}
D -- Yes --> E["Use named sheet"]
D -- No --> F["Use first sheet"]
E --> G["Find or append status columns"]
F --> G
G --> H["Copy formats from neighbor cells"]
H --> I["Write Approval Status and IP Concern headers"]
I --> J["Write status values per ASIN"]
J --> K["Optionally update Summary snapshot"]
K --> L["Save workbook"]
```

**Diagram sources**
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

**Section sources**
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

### Frontend Integration and API Flow
Responsibilities:
- Build portfolio from workbook and filters
- Export resulting portfolios to XLSX via API
- Validate response content type and size

Key elements:
- Next.js API client wraps /api/v1 endpoints
- Portfolio builder composes export payload (filters, portfolio config, construction params)
- Integration test validates content type and non-empty response

```mermaid
sequenceDiagram
participant PB as "PortfolioBuilder.tsx"
participant API as "api.ts"
participant TE as "test_api_export.py"
participant PE as "xlsx_exporter.py"
PB->>API : "buildPortfolio()"
API-->>PB : "BuildResponse"
PB->>API : "export_portfolios(BuildResponse)"
API->>TE : "POST /portfolios/export"
TE->>PE : "export_portfolios_to_xlsx_bytes()"
PE-->>TE : "bytes"
TE-->>API : "200 OK, XLSX bytes"
API-->>PB : "XLSX bytes"
```

**Diagram sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
- [api.ts](file://GiantsEye/lib/api.ts)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Dependency Analysis
- asinRanking export depends on:
  - SQLite-backed scoring run data
  - Analytics helpers for derived metrics
  - xlsxwriter for XLSX creation
  - csv module for CSV writing
- pcmEngine exporter depends on:
  - Portfolio schemas for typed input
  - xlsxwriter for XLSX creation
  - FastAPI test client for integration tests
- Approval integration depends on:
  - openpyxl for XLSX updates
  - xlrd and xlutils for legacy XLS support
  - CSV reader for approval datasets

```mermaid
graph LR
AR_EXP["asinRanking.export.py"] --> XW["xlsxwriter"]
AR_EXP --> CSV["csv"]
AR_EXP --> ANA["Analytics helpers"]
PE_XLSX["pcm_engine.xlsx_exporter.py"] --> XW2["xlsxwriter"]
PE_XLSX --> SCHEMA["Portfolio schemas"]
AR_APP["asinRanking.approval.py"] --> OPX["openpyxl"]
AR_APP --> XL["xlrd / xlutils"]
AR_APP --> CSV2["csv"]
```

**Diagram sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

## Performance Considerations
- XLSX generation
  - Use in-memory workbook option to reduce disk I/O
  - Reuse formats to minimize style overhead
  - Batch writes and avoid repeated column width adjustments
- Data processing
  - Precompute aggregations and derived fields in run context builders
  - Sort and group data once; reuse computed structures
- Encoding and I/O
  - Prefer UTF-8 for CSV; ensure filesystem supports the encoding
  - Stream large CSVs if needed, though current implementation writes all at once
- Formatting
  - Limit conditional formatting to essential thresholds
  - Merge headers judiciously to reduce cell count

## Troubleshooting Guide
Common issues and resolutions:
- Unsupported workbook type
  - Ensure target workbook extension is .xlsx, .xlsm, or .xls
  - Verify approval integration handles supported formats
- Missing approval status column
  - Confirm presence of an ASIN column and a status column in the approval dataset
  - Normalize headers to expected keys before mapping
- Export returns empty or invalid content
  - Validate build response contains portfolios and selections
  - Check integration test assertions for content type and length
- Formatting anomalies
  - Confirm sheet names are valid and within Excel limits
  - Ensure numeric formats align with locale expectations

**Section sources**
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

## Conclusion
The export system combines robust data aggregation, standardized formatting, and flexible output channels to produce high-quality reports. The asinRanking pipeline offers comprehensive XLSX and CSV exports with approval integration, while the pcmEngine pipeline focuses on portfolio exports with consistent styling and API-driven workflows. Together, they provide extensible templates for custom export configurations, batch processing, and external system integrations.

## Appendices

### Template Structures and Formatting Options
- Asin Ranking XLSX
  - Multiple sheets: Summary, Distribution, Ranked Products, Variation Families, Brand Analysis, Category Metrics, Fulfillment Metrics, Product Family Metrics, Brand x Category, Risk Flags, Budget Analysis, Methodology, Family Drilldown, Brand Drilldown, Category Drilldown, Run Comparison
  - Formats include titles, section headers, column headers, numeric/currency/percentage formats, and hyperlinks
- PCM Engine XLSX
  - Summary sheet: portfolio-level KPIs
  - Portfolio sheets: brand-view or ASIN-view with nested items
  - Formats include title, section header, column header, metric label/value, currency, and score thresholds

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Data Mapping and Aggregation
- Run context mapping
  - Entities, brands, distributions, deciles, concentration metrics, and run history
  - Derived fields: percentiles, z-scores, score bands, share percentages
- Portfolio mapping
  - Selected items mapped to either brand or ASIN view
  - Nested product lists with scores, revenue, and pricing metrics

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

### Approval Status Integration Details
- Loading datasets
  - CSV: UTF-8-SIG decoding
  - XLSX/XLS: openpyxl/xlrd parsing
- Mapping and updating
  - ASIN extraction and normalization
  - Column insertion and header merging
  - Summary snapshot updates

**Section sources**
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)

### Custom Export Configurations
- PCM Engine export payload highlights
  - Filters: parameter ranges
  - Portfolio: level and presentation mode
  - Construction: budget, purchase discount, MOQ, max concentration
  - Schema version and filename
- Asin Ranking export
  - Run ID and output path
  - Automatic CSV and XLSX generation with run context

**Section sources**
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)

### Batch Processing and External Integrations
- Batch processing
  - Iterate over multiple runs or portfolios and export to distinct files
  - Use export metadata to track outputs
- External systems
  - Approvals dataset ingestion from CSV/XLSX/XLS
  - API-driven export flow via Next.js proxy to pcmEngine

**Section sources**
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [api.ts](file://GiantsEye/lib/api.ts)

### File Compression, Encoding, and Validation
- File compression
  - XLSX is a ZIP-based format; workbook creation uses in-memory buffers to optimize I/O
- Encoding
  - CSV written with UTF-8 encoding
  - Approval CSV reader supports UTF-8-SIG
- Output validation
  - Integration tests assert content type and minimum size
  - Export records logged for auditability

**Section sources**
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)