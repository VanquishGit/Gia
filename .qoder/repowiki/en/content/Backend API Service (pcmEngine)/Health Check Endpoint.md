# Health Check Endpoint

<cite>
**Referenced Files in This Document**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)
- [__init__.py](file://pcmEngine/src/pcm_engine/__init__.py)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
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
This document describes the health check endpoint implementation for the pcmEngine service. It covers the endpoint specification, response format, system status evaluation, and integration with monitoring systems. It also provides practical usage examples, response interpretation guidelines, and troubleshooting advice for both operational monitoring and development debugging scenarios.

## Project Structure
The health check endpoint is implemented as part of the FastAPI application and registered under the /api/v1 base path. The endpoint is defined in a dedicated module and wired into the main application factory.

```mermaid
graph TB
A["FastAPI App<br/>main.create_app()"] --> B["Include Router<br/>/api/v1/health"]
B --> C["Health Route Handler<br/>GET /api/v1/health"]
C --> D["Response Builder<br/>Status, Version, Cache Count, CORS Origins"]
```

**Diagram sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)

**Section sources**
- [main.py:15-39](file://pcmEngine/src/pcm_engine/main.py#L15-L39)
- [routes_health.py:8-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L8-L20)

## Core Components
- Health route definition: Declares a GET endpoint at /api/v1/health and returns a JSON object containing status, version, cached workbook count, and CORS origins.
- Application wiring: The health router is included in the main application factory with the /api/v1 prefix.
- Configuration integration: The endpoint reads runtime settings (CORS origins) via the settings provider.
- Version integration: The endpoint exposes the package version from the module’s version constant.

Key implementation references:
- Health handler function and response shape: [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- Application registration with prefix: [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- Settings provider and CORS origins: [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- Package version constant: [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

**Section sources**
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

## Architecture Overview
The health endpoint participates in the standard FastAPI request lifecycle. It reads configuration, constructs a response, and returns it to the client.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant Router as "Health Router"
participant Handler as "Health Handler"
participant Config as "Settings Provider"
Client->>App : "GET /api/v1/health"
App->>Router : "Route match"
Router->>Handler : "Invoke handler()"
Handler->>Config : "get_settings()"
Config-->>Handler : "Settings(cors_origins)"
Handler-->>Client : "JSON {status, version, cached_workbooks, cors_origins}"
```

**Diagram sources**
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- [config.py:23-25](file://pcmEngine/src/pcm_engine/config.py#L23-L25)

## Detailed Component Analysis

### Health Endpoint Specification
- Path: /api/v1/health
- Method: GET
- Authentication: Not required by current implementation
- Response Type: JSON object with specific fields

Response fields:
- status: String indicating system health ("healthy")
- version: String representing the service version
- cached_workbooks: Integer count of cached workbooks (placeholder)
- cors_origins: Array of strings representing allowed CORS origins

Behavior:
- Returns HTTP 200 OK on successful processing
- Response shape is intentionally stable to accommodate future cache metrics

Endpoint definition reference:
- Route registration and handler: [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- Application prefix binding: [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

**Section sources**
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

### Health Check Logic and Status Evaluation
Current logic:
- Reads runtime settings to include CORS origins in the response
- Hardcodes status to "healthy"
- Returns a stable response shape with placeholders for future enhancements

```mermaid
flowchart TD
Start(["Handler Entry"]) --> LoadSettings["Load Settings via get_settings()"]
LoadSettings --> BuildResponse["Build Response:<br/>status='healthy'<br/>version=package_version<br/>cached_workbooks=0<br/>cors_origins=settings.cors_origins"]
BuildResponse --> ReturnOK["Return 200 OK"]
```

**Diagram sources**
- [routes_health.py:12-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L12-L20)
- [config.py:23-25](file://pcmEngine/src/pcm_engine/config.py#L23-L25)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

**Section sources**
- [routes_health.py:12-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L12-L20)
- [config.py:23-25](file://pcmEngine/src/pcm_engine/config.py#L23-L25)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

### Integration with Monitoring Systems
- HTTP 200 indicates successful health; monitoring systems can poll this endpoint to detect outages
- The response includes version and CORS origins, useful for verifying deployment correctness and configuration
- cached_workbooks is reserved for future cache health metrics

Integration references:
- Endpoint registration under /api/v1: [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- Stable response shape for compatibility: [routes_health.py:14](file://pcmEngine/src/pcm_engine/api/routes_health.py#L14)

**Section sources**
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- [routes_health.py:14](file://pcmEngine/src/pcm_engine/api/routes_health.py#L14)

### Practical Usage Examples

- Basic curl command:
  - curl -s http://localhost:8000/api/v1/health
  - Expected response: HTTP 200 with JSON body containing status, version, cached_workbooks, and cors_origins

- Using a test client (as shown in tests):
  - The test suite demonstrates retrieving the endpoint and asserting response shape and status code

Test references:
- Test client usage and assertions: [test_api_health.py:8-16](file://pcmEngine/tests/test_api_health.py#L8-L16)

**Section sources**
- [test_api_health.py:8-16](file://pcmEngine/tests/test_api_health.py#L8-L16)

### Response Interpretation Guidelines
- status: "healthy" indicates the service is responding normally
- version: Matches the deployed package version; mismatches may indicate stale deployments
- cached_workbooks: Current placeholder value is 0; future versions may reflect actual cache entries
- cors_origins: Confirms configured allowed origins; misconfiguration here can cause client-side CORS errors

Interpretation references:
- Response fields and stability note: [routes_health.py:15-19](file://pcmEngine/src/pcm_engine/api/routes_health.py#L15-L19)

**Section sources**
- [routes_health.py:15-19](file://pcmEngine/src/pcm_engine/api/routes_health.py#L15-L19)

## Dependency Analysis
The health endpoint depends on:
- Application router registration for endpoint exposure
- Settings provider for CORS origins
- Package version constant for version reporting

```mermaid
graph LR
HealthHandler["Health Handler<br/>routes_health.health()"] --> SettingsProvider["Settings Provider<br/>get_settings()"]
HealthHandler --> VersionConst["Version Constant<br/>__version__"]
AppFactory["App Factory<br/>create_app()"] --> HealthRouter["Health Router<br/>/api/v1/health"]
HealthRouter --> HealthHandler
```

**Diagram sources**
- [routes_health.py:12-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L12-L20)
- [config.py:23-25](file://pcmEngine/src/pcm_engine/config.py#L23-L25)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

**Section sources**
- [routes_health.py:12-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L12-L20)
- [config.py:23-25](file://pcmEngine/src/pcm_engine/config.py#L23-L25)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

## Performance Considerations
- The handler performs minimal computation (reading settings and returning a static status), resulting in low-latency responses suitable for frequent polling
- No database or external service calls are involved in the current implementation
- Future enhancements (e.g., cache metrics) should maintain this lightweight characteristic to preserve monitoring utility

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

Common issues and resolutions:
- Non-200 response:
  - Verify service is running and listening on the configured host/port
  - Confirm the /api/v1 prefix is correct and the health router is included
  - References: [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

- Unexpected status value:
  - The handler currently hardcodes "healthy"; if modified later, update monitoring thresholds accordingly
  - References: [routes_health.py:16](file://pcmEngine/src/pcm_engine/api/routes_health.py#L16)

- CORS-related failures:
  - Ensure the client origin is included in cors_origins
  - References: [config.py:14](file://pcmEngine/src/pcm_engine/config.py#L14), [routes_health.py:19](file://pcmEngine/src/pcm_engine/api/routes_health.py#L19)

- Version mismatch:
  - Compare response version with expected deployment version
  - References: [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

Validation via tests:
- The test suite validates the endpoint returns 200 and includes required fields
- References: [test_api_health.py:8-16](file://pcmEngine/tests/test_api_health.py#L8-L16)

**Section sources**
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)
- [routes_health.py:16](file://pcmEngine/src/pcm_engine/api/routes_health.py#L16)
- [config.py:14](file://pcmEngine/src/pcm_engine/config.py#L14)
- [routes_health.py:19](file://pcmEngine/src/pcm_engine/api/routes_health.py#L19)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)
- [test_api_health.py:8-16](file://pcmEngine/tests/test_api_health.py#L8-L16)

## Conclusion
The health check endpoint provides a lightweight, stable mechanism for monitoring service availability and basic configuration verification. Its current implementation returns essential metadata and maintains a consistent response shape for future extensibility. Operators can rely on HTTP 200 responses for uptime monitoring, while developers can use the endpoint during local debugging to confirm routing and configuration.