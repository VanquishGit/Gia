# Configuration and Deployment

<cite>
**Referenced Files in This Document**
- [GiantsEye package.json](file://GiantsEye/package.json)
- [GiantsEye next.config.ts](file://GiantsEye/next.config.ts)
- [GiantsEye README.md](file://GiantsEye/README.md)
- [GiantsEye lib/api.ts](file://GiantsEye/lib/api.ts)
- [GiantsEye lib/types.ts](file://GiantsEye/lib/types.ts)
- [pcmEngine pyproject.toml](file://pcmEngine/pyproject.toml)
- [pcmEngine README.md](file://pcmEngine/README.md)
- [pcmEngine src/pcm_engine/config.py](file://pcmEngine/src/pcm_engine/config.py)
- [pcmEngine src/pcm_engine/main.py](file://pcmEngine/src/pcm_engine/main.py)
- [pcmEngine src/pcm_engine/api/routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [pcmEngine src/pcm_engine/api/routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [pcmEngine src/pcm_engine/api/routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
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
This document explains how to configure and deploy the combined frontend (Next.js) and backend (FastAPI) system. It covers environment setup, dependency management, runtime configuration, build processes, containerization options, and production deployment patterns. It also includes development workflow, testing strategies, and CI/CD integration guidance, with practical examples for local setup and troubleshooting.

## Project Structure
The project consists of three primary parts:
- Frontend: Next.js application (GiantsEye) with App Router, TypeScript, and Tailwind CSS
- Backend: FastAPI service (pcmEngine) exposing workbook parsing, portfolio preview/build, and export endpoints
- Shared configuration: Environment variables and build scripts for both components

```mermaid
graph TB
FE["GiantsEye (Next.js)"] --> NC["Next Config<br/>rewrites to backend"]
FE --> API["API Client<br/>/api/v1/*"]
API --> BE["pcmEngine (FastAPI)"]
subgraph "Frontend"
NC
API
end
subgraph "Backend"
BE
end
```

**Diagram sources**
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [GiantsEye lib/api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [pcmEngine src/pcm_engine/main.py:1-58](file://pcmEngine/src/pcm_engine/main.py#L1-L58)

**Section sources**
- [GiantsEye README.md:1-136](file://GiantsEye/README.md#L1-L136)
- [pcmEngine README.md:1-61](file://pcmEngine/README.md#L1-L61)

## Core Components
- Frontend (Next.js)
  - Scripts: dev, build, start, lint
  - Runtime rewrite proxy to backend API
  - Environment variable PCM_ENGINE_URL controls backend base URL
- Backend (FastAPI)
  - Uvicorn server runner
  - Pydantic settings with environment prefix PCM_
  - Health, workbook parsing, and portfolio endpoints

Key configuration touchpoints:
- Frontend environment variable PCM_ENGINE_URL
- Backend environment prefix PCM_ and settings caching

**Section sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [pcmEngine src/pcm_engine/config.py:1-26](file://pcmEngine/src/pcm_engine/config.py#L1-L26)
- [pcmEngine src/pcm_engine/main.py:1-58](file://pcmEngine/src/pcm_engine/main.py#L1-L58)

## Architecture Overview
The frontend proxies API calls to the backend via Next.js rewrites. The backend exposes health, workbook parsing, and portfolio endpoints. The frontend consumes strongly typed schemas mirrored in TypeScript.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Next as "Next.js App Router"
participant Proxy as "Rewrite Proxy"
participant API as "FastAPI App"
Browser->>Next : "GET /"
Next-->>Browser : "SSR page"
Browser->>Next : "POST /api/v1/workbooks/parse"
Next->>Proxy : "Rewrite to PCM_ENGINE_URL/api/v1/workbooks/parse"
Proxy->>API : "POST /api/v1/workbooks/parse"
API-->>Proxy : "ParseWorkbookResponse"
Proxy-->>Next : "JSON response"
Next-->>Browser : "Render results"
```

**Diagram sources**
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [GiantsEye lib/api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [pcmEngine src/pcm_engine/api/routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)

## Detailed Component Analysis

### Frontend Configuration and Environment Management
- Scripts
  - dev: starts Next.js development server
  - build: compiles the Next.js app
  - start: runs the compiled app
  - lint: runs ESLint
- Rewrites
  - All /api/v1/* requests are rewritten to the backend URL controlled by PCM_ENGINE_URL
- Environment variables
  - PCM_ENGINE_URL defaults to localhost when not set

Practical usage
- Local development: set PCM_ENGINE_URL to the backend address (default included)
- Production: override PCM_ENGINE_URL to point to the deployed backend

**Section sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [GiantsEye README.md:120-125](file://GiantsEye/README.md#L120-L125)

### Backend Configuration and Runtime Settings
- Settings model
  - Host, port, CORS origins, cache TTL and limits, max file size, log level
  - Environment prefix PCM_ and .env file support
  - LRU-cached settings retrieval
- Application creation
  - FastAPI app with CORS middleware
  - Health endpoint
  - Workbooks and portfolios routers registered under /api/v1

Operational behavior
- Health endpoint returns status, version, cached workbook count, and CORS origins
- Workbooks endpoint supports inspection and parsing
- Portfolios endpoint supports preview, build, and export

**Section sources**
- [pcmEngine src/pcm_engine/config.py:1-26](file://pcmEngine/src/pcm_engine/config.py#L1-L26)
- [pcmEngine src/pcm_engine/main.py:1-58](file://pcmEngine/src/pcm_engine/main.py#L1-L58)
- [pcmEngine src/pcm_engine/api/routes_health.py:1-21](file://pcmEngine/src/pcm_engine/api/routes_health.py#L1-L21)
- [pcmEngine src/pcm_engine/api/routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [pcmEngine src/pcm_engine/api/routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)

### API Client and Type Safety
- The frontend API client encapsulates all /api/v1 endpoints
- Strongly typed requests/responses mirror backend schemas
- Error handling centralizes HTTP error responses

```mermaid
classDiagram
class ApiClient {
+checkHealth()
+inspectWorkbook(file)
+parseWorkbook(file)
+previewPortfolio(req)
+buildPortfolio(req)
+exportPortfolio(req)
+downloadBlob(blob, filename)
}
class Types {
<<enumerations>>
<<interfaces>>
}
ApiClient --> Types : "uses"
```

**Diagram sources**
- [GiantsEye lib/api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [GiantsEye lib/types.ts:1-294](file://GiantsEye/lib/types.ts#L1-L294)

**Section sources**
- [GiantsEye lib/api.ts:1-140](file://GiantsEye/lib/api.ts#L1-L140)
- [GiantsEye lib/types.ts:1-294](file://GiantsEye/lib/types.ts#L1-L294)

### Build Processes

#### Frontend (Next.js)
- Install dependencies
- Development: npm run dev
- Build: npm run build
- Production start: npm run start
- Linting: npm run lint

```mermaid
flowchart TD
StartFE["Start"] --> InstallFE["Install deps"]
InstallFE --> DevFE["npm run dev"]
InstallFE --> BuildFE["npm run build"]
BuildFE --> StartFEProd["npm run start"]
DevFE --> LintFE["npm run lint"]
StartFEProd --> EndFE["Serve"]
```

**Diagram sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)

**Section sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)

#### Backend (FastAPI)
- Install dependencies
- Development: uvicorn pcm_engine.main:app --reload --port 8000
- Tests: pytest -q
- Packaging: Python packaging via setuptools (pyproject.toml)

```mermaid
flowchart TD
StartBE["Start"] --> InstallBE["Install deps"]
InstallBE --> DevBE["uvicorn --reload"]
InstallBE --> TestBE["pytest -q"]
DevBE --> EndBE["Serve"]
TestBE --> EndBE
```

**Diagram sources**
- [pcmEngine README.md:1-61](file://pcmEngine/README.md#L1-L61)
- [pcmEngine pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)

**Section sources**
- [pcmEngine README.md:1-61](file://pcmEngine/README.md#L1-L61)
- [pcmEngine pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)

### Containerization Options
Recommended approach:
- Multi-stage Docker build
  - Build frontend image with Node.js, install deps, build Next.js app
  - Build backend image with Python 3.11+, install deps, expose port 8000
  - Serve frontend statically and proxy to backend via environment variable
- Alternatively, single container serving both frontend and backend if deployment model allows

Environment configuration inside containers:
- Set PCM_ENGINE_URL to backend address
- Configure backend environment variables with PCM_ prefix (host, port, cors_origins, cache_ttl_seconds, cache_max_entries, max_file_size_mb, log_level)

[No sources needed since this section provides general guidance]

### Production Deployment Patterns
- Option A: Separate services
  - Frontend: static Next.js build served behind a reverse proxy (Nginx/Caddy)
  - Backend: FastAPI app behind a reverse proxy, load balancer if scaled
- Option B: Monorepo with orchestration
  - Docker Compose or Kubernetes to manage both services
  - Use environment variables to route frontend to backend
- Secrets and configuration
  - Store sensitive values in environment variables or secret managers
  - Use .env files locally; avoid committing secrets

[No sources needed since this section provides general guidance]

### Development Workflow
- Start backend first (uvicorn)
- Start frontend (npm run dev)
- Verify health endpoint from frontend
- Iterate on workbook parsing and portfolio endpoints
- Use typed requests/responses to maintain compatibility

**Section sources**
- [pcmEngine README.md:1-61](file://pcmEngine/README.md#L1-L61)
- [GiantsEye README.md:1-136](file://GiantsEye/README.md#L1-L136)

### Testing Strategies
- Backend
  - Unit and integration tests via pytest
  - Test discovery configured in pyproject.toml
- Frontend
  - Use component tests and integration tests with a framework compatible with Next.js
  - Mock API endpoints for isolated testing

**Section sources**
- [pcmEngine pyproject.toml:36-40](file://pcmEngine/pyproject.toml#L36-L40)
- [pcmEngine README.md:25-29](file://pcmEngine/README.md#L25-L29)

### CI/CD Integration
- Pipeline stages
  - Lint and test (frontend and backend)
  - Build artifacts (frontend static build, backend package)
  - Deploy to staging, run smoke tests, promote to production
- Artifacts and caching
  - Cache node_modules and Python virtual environments
  - Publish backend package to a private index if needed

[No sources needed since this section provides general guidance]

## Dependency Analysis
- Frontend depends on Next.js, React, TypeScript, Tailwind CSS, and UI components
- Backend depends on FastAPI, Pydantic, pydantic-settings, Uvicorn, and data processing libraries
- Both components rely on environment variables for runtime configuration

```mermaid
graph LR
FE["Frontend Dependencies"] --> Next["Next.js"]
FE --> React["React"]
FE --> TS["TypeScript"]
FE --> Tailwind["Tailwind CSS"]
BE["Backend Dependencies"] --> FastAPI["FastAPI"]
BE --> Pydantic["Pydantic + pydantic-settings"]
BE --> Uvicorn["Uvicorn"]
BE --> DataLibs["openpyxl, pandas, numpy, XlsxWriter"]
```

**Diagram sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [pcmEngine pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)

**Section sources**
- [GiantsEye package.json:1-39](file://GiantsEye/package.json#L1-L39)
- [pcmEngine pyproject.toml:1-40](file://pcmEngine/pyproject.toml#L1-L40)

## Performance Considerations
- Backend
  - Tune cache TTL and max entries for workbook cache
  - Limit max file size to protect memory usage
  - Adjust logging level for production verbosity
- Frontend
  - Enable production builds and static optimization
  - Use rewrites to minimize cross-origin overhead

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Frontend cannot reach backend
  - Verify PCM_ENGINE_URL points to the running backend
  - Confirm Next.js rewrite target matches backend base URL
- Backend not reachable
  - Check host/port settings and CORS origins
  - Ensure the backend process is listening on the expected port
- Parsing failures
  - Validate workbook sheets and required columns
  - Inspect returned warnings and error details
- Export failures
  - Confirm build succeeded before export
  - Validate workbook ID exists in cache

**Section sources**
- [GiantsEye next.config.ts:1-15](file://GiantsEye/next.config.ts#L1-L15)
- [pcmEngine src/pcm_engine/config.py:1-26](file://pcmEngine/src/pcm_engine/config.py#L1-L26)
- [pcmEngine src/pcm_engine/api/routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [pcmEngine src/pcm_engine/api/routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)

## Conclusion
The system is designed for clean separation of concerns: a Next.js frontend that proxies to a FastAPI backend. Configuration relies on environment variables with sensible defaults, and both components are packaged for straightforward local and production deployments. Following the development workflow, testing strategies, and CI/CD guidance ensures reliable operation across environments.

## Appendices

### Practical Examples

- Local development setup
  - Start backend: uvicorn pcm_engine.main:app --reload --port 8000
  - Start frontend: npm install && npm run dev
  - Open browser to frontend URL; confirm health endpoint works

- Environment configuration
  - Frontend: set PCM_ENGINE_URL to backend address
  - Backend: set PCM_ prefixed variables in .env or OS environment

- Example API interactions
  - Health: GET /api/v1/health
  - Workbook parse: POST /api/v1/workbooks/parse with multipart/form-data
  - Portfolio export: POST /api/v1/portfolios/export with JSON payload

**Section sources**
- [pcmEngine README.md:1-61](file://pcmEngine/README.md#L1-L61)
- [GiantsEye README.md:1-136](file://GiantsEye/README.md#L1-L136)
- [pcmEngine src/pcm_engine/api/routes_health.py:1-21](file://pcmEngine/src/pcm_engine/api/routes_health.py#L1-L21)
- [pcmEngine src/pcm_engine/api/routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [pcmEngine src/pcm_engine/api/routes_portfolios.py:1-87](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py#L1-L87)