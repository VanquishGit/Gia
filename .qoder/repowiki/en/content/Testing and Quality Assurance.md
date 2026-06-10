# Testing and Quality Assurance

<cite>
**Referenced Files in This Document**
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [testing.md](file://pcmEngine/docs/testing.md)
- [api.md](file://pcmEngine/docs/api.md)
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)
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
This document provides a comprehensive guide to testing and quality assurance across the PCM Engine project. It explains the testing framework, methodologies, and quality standards used in the Python backend, focusing on unit testing, API endpoint testing, phase-based component testing, and integration-style smoke tests. It also covers test organization, mock strategies, assertion patterns, debugging techniques, and continuous integration practices tailored to the project’s structure.

## Project Structure
The testing effort is primarily located under the pcmEngine/tests directory and is complemented by documentation under pcmEngine/docs. The testing strategy is organized around:
- API endpoint tests validating HTTP routes and response shapes
- Phase-based unit tests covering core engine components (column mapping, type coercion, workbook parsing, filtering, grouping, scoring, ranking)
- Integration-style smoke tests for end-to-end workbook parsing

```mermaid
graph TB
subgraph "PCM Engine Tests"
T_API_HEALTH["test_api_health.py"]
T_API_PORTFOLIOS["test_api_portfolios.py"]
T_API_WORKBOOKS["test_api_workbooks.py"]
T_API_EXPORT["test_api_export.py"]
T_PHASE2_CM["test_phase2_column_mapping.py"]
T_PHASE2_TC["test_phase2_type_coercion.py"]
T_PHASE3_SMOKE["test_phase3_workbook_parser_smoke.py"]
T_PHASE4_FILTER["test_phase4_filtering.py"]
T_PHASE5_SCORE["test_phase5_brand_scoring.py"]
T_PHASE5_GROUP["test_phase5_grouping.py"]
T_PHASE5_RANK["test_phase5_ranking.py"]
end
subgraph "Test Configuration"
PYPROJECT["pyproject.toml"]
DOCS_TESTING["docs/testing.md"]
end
PYPROJECT --> T_API_HEALTH
PYPROJECT --> T_API_PORTFOLIOS
PYPROJECT --> T_API_WORKBOOKS
PYPROJECT --> T_API_EXPORT
PYPROJECT --> T_PHASE2_CM
PYPROJECT --> T_PHASE2_TC
PYPROJECT --> T_PHASE3_SMOKE
PYPROJECT --> T_PHASE4_FILTER
PYPROJECT --> T_PHASE5_SCORE
PYPROJECT --> T_PHASE5_GROUP
PYPROJECT --> T_PHASE5_RANK
DOCS_TESTING --> T_API_HEALTH
DOCS_TESTING --> T_API_PORTFOLIOS
DOCS_TESTING --> T_API_WORKBOOKS
DOCS_TESTING --> T_API_EXPORT
DOCS_TESTING --> T_PHASE2_CM
DOCS_TESTING --> T_PHASE2_TC
DOCS_TESTING --> T_PHASE3_SMOKE
DOCS_TESTING --> T_PHASE4_FILTER
DOCS_TESTING --> T_PHASE5_SCORE
DOCS_TESTING --> T_PHASE5_GROUP
DOCS_TESTING --> T_PHASE5_RANK
```

**Diagram sources**
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [testing.md](file://pcmEngine/docs/testing.md)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

**Section sources**
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [testing.md](file://pcmEngine/docs/testing.md)

## Core Components
This section outlines the testing framework and methodologies used in the PCM Engine project.

- Test Runner and Configuration
  - Pytest is configured via the project’s Python packaging configuration. Tests are executed using pytest discovery and markers.
  - The configuration defines test paths, markers, and plugins used during CI runs.

- Test Organization by Phase
  - Phase 2: Column mapping and type coercion
  - Phase 3: Workbook parser smoke tests
  - Phase 4: Filtering
  - Phase 5: Brand scoring, grouping, and ranking
  - API tests: Health, portfolios, workbooks, export

- Assertion Patterns
  - Assertions focus on response status codes, JSON body keys, and structural shape validations.
  - For business logic, assertions validate computed outputs against expected structures and values derived from fixtures.

- Mock Strategies
  - Tests commonly mock external dependencies (e.g., cache, parsers, exporters) to isolate units and control inputs.
  - Fixtures provide reusable test data and mocked environments.

- Continuous Integration
  - CI pipelines leverage the configured test runner and markers to execute targeted suites per phase or feature area.

**Section sources**
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [testing.md](file://pcmEngine/docs/testing.md)

## Architecture Overview
The testing architecture aligns with the backend service’s layered design: API routes delegate to services, which orchestrate core components. Tests target each layer with appropriate isolation and mocking.

```mermaid
graph TB
subgraph "API Layer"
R_HEALTH["routes_health.py"]
R_PORTFOLIOS["routes_portfolios.py"]
R_WORKBOOKS["routes_workbooks.py"]
end
subgraph "Service Layer"
S_PORTFOLIO["services/portfolio_engine.py"]
S_CACHE["services/workbook_cache.py"]
S_PARSER["services/workbook_parser.py"]
S_EXPORTER["services/xlsx_exporter.py"]
end
subgraph "Core Layer"
C_COLMAP["core/column_mapping.py"]
C_TYPECOERCION["core/type_coercion.py"]
C_FILTER["core/filtering.py"]
C_GROUP["core/grouping.py"]
C_SCORING["core/brand_scoring.py"]
C_RANK["core/ranking.py"]
end
subgraph "Tests"
T_API_HEALTH["test_api_health.py"]
T_API_PORTFOLIOS["test_api_portfolios.py"]
T_API_WORKBOOKS["test_api_workbooks.py"]
T_API_EXPORT["test_api_export.py"]
T_PHASE2_CM["test_phase2_column_mapping.py"]
T_PHASE2_TC["test_phase2_type_coercion.py"]
T_PHASE3_SMOKE["test_phase3_workbook_parser_smoke.py"]
T_PHASE4_FILTER["test_phase4_filtering.py"]
T_PHASE5_SCORE["test_phase5_brand_scoring.py"]
T_PHASE5_GROUP["test_phase5_grouping.py"]
T_PHASE5_RANK["test_phase5_ranking.py"]
end
T_API_HEALTH --> R_HEALTH
T_API_PORTFOLIOS --> R_PORTFOLIOS
T_API_WORKBOOKS --> R_WORKBOOKS
T_API_EXPORT --> R_WORKBOOKS
R_PORTFOLIOS --> S_PORTFOLIO
R_WORKBOOKS --> S_CACHE
R_WORKBOOKS --> S_PARSER
R_WORKBOOKS --> S_EXPORTER
S_PORTFOLIO --> C_FILTER
S_PORTFOLIO --> C_GROUP
S_PORTFOLIO --> C_SCORING
S_PORTFOLIO --> C_RANK
T_PHASE2_CM --> C_COLMAP
T_PHASE2_TC --> C_TYPECOERCION
T_PHASE3_SMOKE --> S_PARSER
T_PHASE4_FILTER --> C_FILTER
T_PHASE5_SCORE --> C_SCORING
T_PHASE5_GROUP --> C_GROUP
T_PHASE5_RANK --> C_RANK
```

**Diagram sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

## Detailed Component Analysis

### API Endpoint Testing
API tests validate route behavior, request handling, and response correctness. They typically:
- Send HTTP requests to endpoints
- Assert status codes and JSON structure
- Verify presence of required keys and shapes
- Use mocks to stub downstream services

```mermaid
sequenceDiagram
participant Client as "Test Client"
participant Route as "routes_health.py"
participant Service as "portfolio_engine.py"
participant Exporter as "xlsx_exporter.py"
Client->>Route : GET "/health"
Route-->>Client : 200 OK JSON
Client->>Route : POST "/portfolios"
Route->>Service : process_portfolio_request(...)
Service-->>Route : portfolio_result
Route-->>Client : 200 OK JSON
Client->>Route : POST "/workbooks/export"
Route->>Exporter : build_export(...)
Exporter-->>Route : bytes/stream
Route-->>Client : 200 OK Binary
```

**Diagram sources**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

Key test files:
- Health endpoint: [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- Portfolios endpoint: [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- Workbooks endpoint: [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- Export endpoint: [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

Assertion patterns observed:
- Status code checks
- JSON keys presence and structure validation
- Binary response validation for export

Mock strategies:
- Route-level mocks for service dependencies
- Exporter mocks to return deterministic outputs

**Section sources**
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

### Phase 2: Column Mapping and Type Coercion
These tests validate data transformation steps prior to workbook parsing and scoring.

- Column mapping ensures expected headers are recognized and mapped consistently.
- Type coercion validates safe conversion of raw values to expected types.

```mermaid
flowchart TD
Start(["Start Phase 2 Tests"]) --> CM["Column Mapping<br/>column_mapping.py"]
CM --> TC["Type Coercion<br/>type_coercion.py"]
TC --> Validate["Assert Mapped Columns and Coerced Types"]
Validate --> End(["End"])
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

Test files:
- Column mapping: [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- Type coercion: [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

Assertion patterns:
- Header normalization and mapping correctness
- Type conversion fidelity and error handling

**Section sources**
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

### Phase 3: Workbook Parser Smoke Test
This test validates end-to-end workbook parsing with representative datasets, ensuring the parser can handle realistic inputs without crashing.

```mermaid
sequenceDiagram
participant Test as "test_phase3_workbook_parser_smoke.py"
participant Parser as "workbook_parser.py"
participant Cache as "workbook_cache.py"
Test->>Parser : parse_workbook(data)
Parser->>Cache : cache_worksheet_metadata(...)
Cache-->>Parser : cached_refs
Parser-->>Test : parsed_structure
Test-->>Test : assert structure and keys
```

**Diagram sources**
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)

Test file:
- Parser smoke: [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)

Assertion patterns:
- Structural shape validation of parsed workbook
- Presence of expected sheets and rows

**Section sources**
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)

### Phase 4: Filtering
Filtering tests validate that filters are applied correctly to reduce datasets to expected subsets.

```mermaid
flowchart TD
Input["Raw Dataset"] --> Filter["filtering.py"]
Filter --> Output["Filtered Dataset"]
Output --> Assert["Assert Subset Properties"]
```

**Diagram sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)

Test file:
- Filtering: [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)

Assertion patterns:
- Count and membership checks
- Field-level value validations after filtering

**Section sources**
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)

### Phase 5: Brand Scoring, Grouping, and Ranking
These tests validate the scoring pipeline: grouping records by brand, computing scores, and producing ranked results.

```mermaid
flowchart TD
Start(["Start Phase 5 Tests"]) --> Group["grouping.py"]
Group --> Score["brand_scoring.py"]
Score --> Rank["ranking.py"]
Rank --> Validate["Assert Grouped Scores and Rankings"]
Validate --> End(["End"])
```

**Diagram sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

Test files:
- Brand scoring: [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- Grouping: [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- Ranking: [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

Assertion patterns:
- Grouping correctness and score aggregation
- Ranking order and tie-breaking behavior

**Section sources**
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

## Dependency Analysis
The tests depend on the module structure and rely on mocks to isolate units. Understanding these dependencies helps in writing maintainable tests and avoiding brittle mocks.

```mermaid
graph LR
T_API_HEALTH["test_api_health.py"] --> R_HEALTH["routes_health.py"]
T_API_PORTFOLIOS["test_api_portfolios.py"] --> R_PORTFOLIOS["routes_portfolios.py"]
T_API_WORKBOOKS["test_api_workbooks.py"] --> R_WORKBOOKS["routes_workbooks.py"]
T_API_EXPORT["test_api_export.py"] --> R_WORKBOOKS
R_PORTFOLIOS --> S_PORTFOLIO["portfolio_engine.py"]
R_WORKBOOKS --> S_CACHE["workbook_cache.py"]
R_WORKBOOKS --> S_PARSER["workbook_parser.py"]
R_WORKBOOKS --> S_EXPORTER["xlsx_exporter.py"]
S_PORTFOLIO --> C_FILTER["filtering.py"]
S_PORTFOLIO --> C_GROUP["grouping.py"]
S_PORTFOLIO --> C_SCORING["brand_scoring.py"]
S_PORTFOLIO --> C_RANK["ranking.py"]
T_PHASE2_CM["test_phase2_column_mapping.py"] --> C_COLMAP["column_mapping.py"]
T_PHASE2_TC["test_phase2_type_coercion.py"] --> C_TYPECOERCION["type_coercion.py"]
T_PHASE3_SMOKE["test_phase3_workbook_parser_smoke.py"] --> S_PARSER
T_PHASE4_FILTER["test_phase4_filtering.py"] --> C_FILTER
T_PHASE5_SCORE["test_phase5_brand_scoring.py"] --> C_SCORING
T_PHASE5_GROUP["test_phase5_grouping.py"] --> C_GROUP
T_PHASE5_RANK["test_phase5_ranking.py"] --> C_RANK
```

**Diagram sources**
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- [test_api_export.py](file://pcmEngine/tests/test_api_export.py)
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

**Section sources**
- [pyproject.toml](file://pcmEngine/pyproject.toml)
- [api.md](file://pcmEngine/docs/api.md)

## Performance Considerations
- Prefer small, focused fixtures to minimize test runtime.
- Use caching and memoization in mocks where appropriate to avoid repeated computation.
- Keep API tests synchronous and deterministic; avoid heavy I/O unless necessary.
- For smoke tests, limit dataset sizes while preserving representative characteristics.

## Troubleshooting Guide
Common issues and resolutions:
- Failing API tests due to missing keys or unexpected shapes
  - Validate route handlers return consistent JSON structures.
  - Add explicit assertions for required keys and types.
- Brittle mocks causing frequent test churn
  - Limit mocks to essential dependencies; prefer real implementations for simple logic.
  - Use stable fixtures and deterministic inputs.
- Phase test failures due to upstream changes
  - Run individual phase suites to isolate failing components.
  - Update tests when core transformations change, but keep assertions focused on observable behavior.
- CI flakiness
  - Ensure deterministic ordering for ranking and grouping tests.
  - Avoid time-sensitive assertions; mock time-dependent components.

## Conclusion
The PCM Engine employs a pragmatic, phase-based testing strategy that scales from unit-level validations to API and integration-style smoke tests. By isolating components with mocks, validating observable outputs, and organizing tests by functional phases, the suite remains maintainable and effective at catching regressions across the scoring pipeline.

## Appendices

### Appendix A: API Testing Reference
- Health endpoint: [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- Portfolios endpoint: [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- Workbooks endpoint: [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
- Export endpoint: [test_api_export.py](file://pcmEngine/tests/test_api_export.py)

### Appendix B: Phase-Based Unit Tests
- Column mapping: [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- Type coercion: [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- Workbook parser smoke: [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- Filtering: [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- Brand scoring: [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- Grouping: [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- Ranking: [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

### Appendix C: Configuration and CI Notes
- Test runner configuration: [pyproject.toml](file://pcmEngine/pyproject.toml)
- Testing methodology overview: [testing.md](file://pcmEngine/docs/testing.md)
- API route documentation: [api.md](file://pcmEngine/docs/api.md)