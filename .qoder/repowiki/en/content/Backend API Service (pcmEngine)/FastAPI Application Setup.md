# FastAPI Application Setup

<cite>
**Referenced Files in This Document**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)
- [pcmEngine/README.md](file://pcmEngine/README.md)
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
This document explains how to set up and configure a FastAPI application using the application factory pattern, middleware configuration, CORS settings, and environment-driven configuration management. It covers the initialization process, dependency injection patterns, and runtime settings, with practical examples for both beginners and advanced users. The focus is on the pcmEngine module, which demonstrates a clean separation of concerns, environment-aware configuration, and modular route registration.

## Project Structure
The FastAPI application resides under the pcmEngine package. The structure organizes configuration, API routes, core services, and schemas into distinct modules. The application factory creates the FastAPI instance, registers routers, applies middleware, and loads environment-specific settings.

```mermaid
graph TB
A["pcmEngine/src/pcm_engine/main.py"] --> B["pcmEngine/src/pcm_engine/config.py"]
A --> C["pcmEngine/src/pcm_engine/api/__init__.py"]
C --> D["pcmEngine/src/pcm_engine/api/routes_health.py"]
C --> E["pcmEngine/src/pcm_engine/api/routes_portfolios.py"]
C --> F["pcmEngine/src/pcm_engine/api/routes_workbooks.py"]
G["pcmEngine/pyproject.toml"] --> A
H["pcmEngine/README.md"] --> A
```

**Diagram sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)
- [pcmEngine/README.md](file://pcmEngine/README.md)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)
- [pcmEngine/README.md](file://pcmEngine/README.md)

## Core Components
- Application Factory: Creates and configures the FastAPI instance, registers routers, and applies middleware.
- Configuration Module: Centralizes environment-driven settings and runtime parameters.
- API Router Registry: Aggregates route modules for modular endpoint definition.
- Health and Business Routes: Example endpoints for health checks and domain-specific resources.

Key responsibilities:
- Application Factory: Initialize app, load configuration, register routers, apply middleware.
- Configuration: Define defaults, read environment variables, and expose typed settings.
- API Registry: Import and mount route modules to keep routing logic decoupled.
- Route Modules: Define endpoints and integrate with services and schemas.

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

## Architecture Overview
The application follows a layered architecture:
- Entry Point: main.py constructs the FastAPI app via the factory.
- Configuration Layer: Reads environment variables and sets runtime settings.
- Routing Layer: Modular route registration through api/__init__.py.
- Domain Services: Core logic implemented in separate modules (not shown here but referenced by routes).
- Middleware: Applied centrally during app creation.

```mermaid
graph TB
subgraph "Application Layer"
M["main.py<br/>App Factory"]
CFG["config.py<br/>Settings & Env"]
API["api/__init__.py<br/>Router Registry"]
end
subgraph "Route Modules"
H["routes_health.py"]
P["routes_portfolios.py"]
W["routes_workbooks.py"]
end
subgraph "External"
ENV["Environment Variables"]
UVICORN["Uvicorn Server"]
end
M --> CFG
M --> API
API --> H
API --> P
API --> W
CFG <-- ENV
M --> UVICORN
```

**Diagram sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)

## Detailed Component Analysis

### Application Factory Pattern
The application factory encapsulates app creation, configuration loading, router registration, and middleware application. It ensures consistent initialization across environments and supports dependency injection by exposing a callable that returns a configured FastAPI instance.

Practical steps:
- Create the FastAPI app instance.
- Load configuration from the configuration module.
- Register route modules via the API registry.
- Apply middleware globally (e.g., CORS, logging).
- Expose the app for server startup.

Example references:
- [Application factory entry](file://pcmEngine/src/pcm_engine/main.py)
- [Router registry import](file://pcmEngine/src/pcm_engine/api/__init__.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

### Middleware Configuration
Middleware is applied during app construction to handle cross-cutting concerns such as CORS, logging, and request/response transformations. The factory pattern centralizes middleware setup, ensuring uniform behavior across deployments.

Typical middleware categories:
- CORS: Enable cross-origin requests for frontend integration.
- Logging: Capture request logs for observability.
- Security: Add rate limiting, authentication hooks, or request validation.

Example references:
- [CORS middleware application](file://pcmEngine/src/pcm_engine/main.py)
- [Router registration](file://pcmEngine/src/pcm_engine/api/__init__.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

### CORS Settings
CORS configuration controls which origins, methods, and headers are permitted for cross-origin requests. Configure allowed origins, methods, headers, and credentials based on deployment needs.

Recommended approach:
- Allowlist specific origins in production.
- Use wildcards cautiously in development.
- Align exposed headers and methods with route definitions.

Example references:
- [CORS configuration location](file://pcmEngine/src/pcm_engine/main.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)

### Environment Configuration Management
Environment variables drive configuration values such as database URLs, service endpoints, logging levels, and feature flags. The configuration module reads these variables and provides typed settings to the rest of the application.

Best practices:
- Define defaults for local development.
- Use strict typing for configuration fields.
- Separate sensitive values from code using environment variables.
- Document required and optional variables.

Example references:
- [Configuration module](file://pcmEngine/src/pcm_engine/config.py)
- [Project metadata and dependencies](file://pcmEngine/pyproject.toml)

**Section sources**
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)

### Application Initialization Process
The initialization sequence ensures the app is ready for requests:
1. Import configuration and create settings.
2. Instantiate the FastAPI app.
3. Register routers from the API registry.
4. Apply middleware globally.
5. Expose the app for the ASGI server.

Sequence diagram:

```mermaid
sequenceDiagram
participant U as "Uvicorn"
participant M as "main.py"
participant C as "config.py"
participant R as "api/__init__.py"
U->>M : "Import app factory"
M->>C : "Load environment settings"
M->>R : "Import and register routers"
M-->>U : "Return configured FastAPI app"
U-->>U : "Serve requests"
```

**Diagram sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

### Dependency Injection Patterns
Dependency injection enables loose coupling and testability. Injectables can include database sessions, external clients, caches, and configuration instances. The factory pattern exposes a callable app that can be extended with dependency providers.

Common patterns:
- Global dependencies: Injected once per app lifecycle.
- Per-request dependencies: Provided via FastAPI Depends for scoped lifetimes.
- Configuration dependencies: Typed settings injected as singletons.

Example references:
- [App factory returning the configured instance](file://pcmEngine/src/pcm_engine/main.py)
- [Router imports for endpoint binding](file://pcmEngine/src/pcm_engine/api/__init__.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

### Runtime Settings
Runtime settings govern server behavior, logging verbosity, and operational modes. These are typically derived from environment variables and loaded early in the initialization process.

Examples:
- Server host/port bindings.
- Debug mode toggles.
- Logging level and structured logging options.

Example references:
- [Environment-driven settings](file://pcmEngine/src/pcm_engine/config.py)

**Section sources**
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)

### Practical Examples

#### Basic Setup for Beginners
- Create the app factory in main.py.
- Define minimal configuration in config.py with sensible defaults.
- Register a simple health route in routes_health.py.
- Run with an ASGI server (e.g., Uvicorn) pointing to the app factory.

References:
- [App factory](file://pcmEngine/src/pcm_engine/main.py)
- [Health route](file://pcmEngine/src/pcm_engine/api/routes_health.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)

#### Advanced Configuration Options
- Centralize CORS settings and apply them in the factory.
- Integrate structured logging and metrics middleware.
- Parameterize server settings (host, port, log level) via environment variables.
- Use dependency providers for database sessions and external service clients.

References:
- [CORS and middleware application](file://pcmEngine/src/pcm_engine/main.py)
- [Router registry](file://pcmEngine/src/pcm_engine/api/__init__.py)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)

## Dependency Analysis
The application exhibits low coupling and high cohesion:
- main.py depends on config.py and api/__init__.py.
- api/__init__.py depends on route modules for endpoint registration.
- Route modules depend on schemas and services (external to this view).
- pyproject.toml defines project metadata and dependencies.

```mermaid
graph LR
MAIN["main.py"] --> CONF["config.py"]
MAIN --> APIREG["api/__init__.py"]
APIREG --> HEALTH["routes_health.py"]
APIREG --> PORTF["routes_portfolios.py"]
APIREG --> WORKB["routes_workbooks.py"]
PY["pyproject.toml"] --> MAIN
```

**Diagram sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)

**Section sources**
- [pcmEngine/src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine/src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [pcmEngine/src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine/pyproject.toml](file://pcmEngine/pyproject.toml)

## Performance Considerations
- Keep middleware lightweight; avoid heavy synchronous work in global middleware.
- Use asynchronous route handlers and dependency providers to prevent blocking.
- Centralize configuration loading to minimize repeated I/O during startup.
- Tune server settings (workers, keep-alive, timeouts) according to deployment scale.

## Troubleshooting Guide
Common issues and resolutions:
- Missing environment variables: Ensure required keys are present in the environment; provide defaults in config.py for local runs.
- CORS errors: Verify allowed origins, methods, and headers match client requests.
- Router import failures: Confirm route modules are imported in the API registry and mounted correctly.
- Startup hangs: Check for blocking operations in the factory or route handlers.

References:
- [Configuration module](file://pcmEngine/src/pcm_engine/config.py)
- [API registry](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [Health route](file://pcmEngine/src/pcm_engine/api/routes_health.py)

**Section sources**
- [pcmEngine/src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine/src/pcm_engine/api/__init__.py](file://pcmEngine/src/pcm_engine/api/__init__.py)
- [pcmEngine/src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)

## Conclusion
The pcmEngine module demonstrates a robust FastAPI setup using the application factory pattern, centralized configuration, modular routing, and middleware application. By following the outlined practices—environment-driven settings, explicit middleware configuration, and dependency injection—you can build scalable APIs that are easy to initialize, configure, and deploy across diverse environments.