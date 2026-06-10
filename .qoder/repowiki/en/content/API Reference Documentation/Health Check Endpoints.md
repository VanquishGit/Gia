# Health Check Endpoints

<cite>
**Referenced Files in This Document**
- [routes_health.py](file://pcmEngine/src/pcm_engine/api/routes_health.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)
- [main.py](file://pcmEngine/src/pcm_engine/main.py)
- [test_api_health.py](file://pcmEngine/tests/test_api_health.py)
- [__init__.py](file://pcmEngine/src/pcm_engine/__init__.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Endpoint Specification](#endpoint-specification)
3. [Response Schema](#response-schema)
4. [CORS Configuration](#cors-configuration)
5. [Example Requests and Responses](#example-requests-and-responses)
6. [Integration Patterns](#integration-patterns)
7. [Error Handling](#error-handling)
8. [Monitoring and Deployment Verification](#monitoring-and-deployment-verification)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Conclusion](#conclusion)

## Introduction

The health check endpoint provides a simple mechanism to verify the operational status of the pcmEngine API service. This endpoint is essential for monitoring systems, load balancers, and deployment verification processes. The endpoint follows RESTful conventions and returns structured JSON data containing service health information.

The health endpoint is part of the `/api/v1` namespace and is designed to be lightweight and fast, returning minimal data necessary to confirm service availability and basic operational status.

## Endpoint Specification

### HTTP Method and Path
- **Method**: GET
- **Path**: `/api/v1/health`
- **Content-Type**: Not applicable (GET request with no request body)

### Request Format
The health check endpoint accepts standard HTTP GET requests with no required parameters or headers. The endpoint does not process any request body content.

**Section sources**
- [routes_health.py:11-20](file://pcmEngine/src/pcm_engine/api/routes_health.py#L11-L20)

## Response Schema

The health endpoint returns a JSON object containing four primary fields that provide comprehensive service health information.

### Response Fields

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `status` | string | Current operational status of the service | `"healthy"` |
| `version` | string | Current application version | `"0.1.0"` |
| `cached_workbooks` | integer | Count of workbooks currently cached in memory | `0` |
| `cors_origins` | array[string] | List of configured CORS origin domains | `["http://localhost:3000"]` |

### Response Structure
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "cached_workbooks": 0,
  "cors_origins": ["http://localhost:3000"]
}
```

**Section sources**
- [routes_health.py:15-19](file://pcmEngine/src/pcm_engine/api/routes_health.py#L15-L19)
- [__init__.py:5](file://pcmEngine/src/pcm_engine/__init__.py#L5)

## CORS Configuration

The health endpoint inherits CORS (Cross-Origin Resource Sharing) configuration from the main application settings. CORS middleware is globally applied to all API endpoints, including the health check.

### CORS Settings
- **Allowed Origins**: Configurable via environment variable `PCM_CORS_ORIGINS`
- **Default Origin**: `["http://localhost:3000"]` when not explicitly configured
- **Credentials**: Allowed
- **Methods**: All HTTP methods (`GET`, `POST`, `PUT`, `DELETE`, etc.)
- **Headers**: All headers permitted

### Environment Configuration
The CORS origins can be customized using the `PCM_CORS_ORIGINS` environment variable, which accepts a comma-separated list of allowed origins.

**Section sources**
- [config.py:14](file://pcmEngine/src/pcm_engine/config.py#L14)
- [main.py:22-28](file://pcmEngine/src/pcm_engine/main.py#L22-L28)

## Example Requests and Responses

### Successful Response (HTTP 200 OK)
A successful health check returns a 200 status code with the complete health information payload.

**Request**
```
GET /api/v1/health HTTP/1.1
Host: localhost:8000
Accept: application/json
```

**Response**
```
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "healthy",
  "version": "0.1.0",
  "cached_workbooks": 0,
  "cors_origins": ["http://localhost:3000"]
}
```

### Cross-Origin Request Example
When accessed from a browser application hosted on a different origin, the CORS headers enable cross-origin requests.

**Request**
```
GET /api/v1/health HTTP/1.1
Host: api.example.com
Origin: http://localhost:3000
Accept: application/json
```

**Response Headers**
```
Access-Control-Allow-Credentials: true
Access-Control-Allow-Origin: http://localhost:3000
```

**Section sources**
- [test_api_health.py:8-16](file://pcmEngine/tests/test_api_health.py#L8-L16)

## Integration Patterns

### Monitoring System Integration
The health endpoint supports various monitoring and observability patterns:

#### Kubernetes Liveness Probe
```yaml
livenessProbe:
  httpGet:
    path: /api/v1/health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
```

#### Docker Healthcheck
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1
```

#### Load Balancer Health Checks
Reverse proxies and load balancers can use the health endpoint to determine service readiness:
- **Success Condition**: HTTP 200 with `status` field equal to `"healthy"`
- **Timeout**: Typically 5-10 seconds
- **Interval**: Every 30-60 seconds for production environments

### CI/CD Pipeline Verification
Automated deployment verification can include health checks as part of the deployment process:

```bash
# Wait for service to become healthy
until curl -f http://localhost:8000/api/v1/health > /dev/null; do
  sleep 1
done

# Verify specific conditions
curl http://localhost:8000/api/v1/health | jq '.status == "healthy" and .version != null'
```

## Error Handling

### HTTP Status Codes
The health endpoint follows standard HTTP semantics:

| Status Code | Scenario | Response Content |
|-------------|----------|------------------|
| 200 | Service is healthy and operational | Health information payload |
| 500 | Unexpected server error | Error details (if any) |

### Common Error Scenarios

#### Service Unavailable
- **Cause**: Application startup failure or critical initialization error
- **Behavior**: May return non-200 status during startup
- **Resolution**: Check application logs for initialization errors

#### Network Connectivity Issues
- **Cause**: DNS resolution problems or network partition
- **Behavior**: Connection timeouts or refused connections
- **Resolution**: Verify network connectivity and firewall rules

**Section sources**
- [test_api_health.py:10](file://pcmEngine/tests/test_api_health.py#L10)

## Monitoring and Deployment Verification

### Health Check Validation
The health endpoint serves as a critical component in deployment verification workflows:

#### Basic Availability Check
```bash
# Verify service responds
curl -f http://localhost:8000/api/v1/health

# Verify JSON structure
curl http://localhost:8000/api/v1/health | jq '.status and .version and .cached_workbooks'
```

#### Advanced Monitoring Script
```bash
#!/bin/bash
HEALTH_URL="http://localhost:8000/api/v1/health"

# Check response time
RESPONSE_TIME=$(curl -s -w "%{time_total}" $HEALTH_URL -o /dev/null)

# Validate health status
STATUS=$(curl -s $HEALTH_URL | jq -r '.status')
VERSION=$(curl -s $HEALTH_URL | jq -r '.version')

if [ "$STATUS" = "healthy" ] && [ "$RESPONSE_TIME" -lt 2 ]; then
    echo "Service is healthy"
    exit 0
else
    echo "Service unhealthy"
    exit 1
fi
```

### Performance Considerations
- **Response Size**: Minimal JSON payload (typically < 1KB)
- **Processing Time**: Sub-millisecond response time under normal conditions
- **Memory Usage**: No significant memory overhead for health checks

## Troubleshooting Guide

### Common Issues and Solutions

#### Issue: 404 Not Found
**Symptoms**: HTTP 404 error when accessing `/api/v1/health`
**Causes**: 
- Incorrect API base path
- Application not started or not mounted correctly
- Reverse proxy configuration issues

**Solutions**:
- Verify the complete path: `/api/v1/health`
- Check that the FastAPI application is properly initialized
- Confirm reverse proxy is forwarding requests to the correct endpoint

#### Issue: CORS Preflight Failures
**Symptoms**: Browser console shows CORS preflight errors
**Causes**:
- Client making cross-origin requests without proper CORS headers
- Mismatched origin configurations

**Solutions**:
- Ensure `PCM_CORS_ORIGINS` includes the requesting domain
- Verify the `Origin` header matches configured origins
- Check that credentials are properly handled

#### Issue: Version Mismatch
**Symptoms**: Version field appears unexpected or empty
**Causes**:
- Package version not properly set
- Import issues in version detection

**Solutions**:
- Verify `__version__` is properly exported from the package
- Check that the version module is accessible at runtime

#### Issue: Empty CORS Origins Array
**Symptoms**: `cors_origins` field returns an empty array
**Causes**:
- Environment variable not properly formatted
- Configuration loading issues

**Solutions**:
- Set `PCM_CORS_ORIGINS` as a comma-separated string
- Verify environment variable precedence and loading order

**Section sources**
- [config.py:20](file://pcmEngine/src/pcm_engine/config.py#L20)
- [main.py:29](file://pcmEngine/src/pcm_engine/main.py#L29)

## Conclusion

The health check endpoint provides a reliable mechanism for monitoring and verifying the operational status of the pcmEngine API service. Its simple design ensures minimal overhead while providing essential health information including service status, version identification, cache statistics, and CORS configuration details.

The endpoint integrates seamlessly with modern deployment and monitoring practices, supporting container orchestration platforms, load balancers, and automated testing frameworks. Proper configuration of CORS settings and environment variables ensures optimal compatibility across different deployment scenarios.

Regular health checks using this endpoint help maintain service reliability and enable rapid detection of potential issues in production environments.