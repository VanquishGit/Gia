# Portfolio Construction Engine

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [README.md](file://pcmEngine/README.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)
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
This document explains the portfolio construction engine responsible for building investment portfolios from filtered and scored universes. It focuses on the greedy selection algorithm, budget optimization, and constraint satisfaction mechanisms. It documents the build_portfolios workflow, universe grouping strategies, and portfolio evaluation metrics. Mathematical formulations for cost calculation, revenue estimation, and risk assessment are provided, along with practical guidance for parameter tuning, constraint configuration, and performance optimization.

## Project Structure
The portfolio construction engine resides in the Python backend service under pcmEngine/src/pcm_engine. Key areas:
- API layer: HTTP endpoints for portfolio creation and retrieval
- Services: Business logic for portfolio construction and evaluation
- Core: Data preparation steps (filtering, grouping, ranking, scoring)
- Schemas: Request/response models and enumerations
- Tests: Behavioral validation of portfolio APIs

```mermaid
graph TB
subgraph "API Layer"
R["routes_portfolios.py"]
end
subgraph "Services"
PE["portfolio_engine.py"]
end
subgraph "Core"
F["filtering.py"]
G["grouping.py"]
RK["ranking.py"]
BS["brand_scoring.py"]
end
subgraph "Schemas"
PR["portfolio.py"]
REQ["requests.py"]
E["enums.py"]
end
subgraph "Tests"
T["test_api_portfolios.py"]
end
R --> PE
PE --> F
PE --> G
PE --> RK
PE --> BS
PE --> PR
PE --> REQ
PE --> E
T --> R
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

**Section sources**
- [README.md](file://pcmEngine/README.md)
- [ARCHITECTURE.md](file://pcmEngine/docs/ARCHITECTURE.md)

## Core Components
- Greedy selection algorithm: Iteratively selects assets that maximize value per unit of budget subject to constraints.
- Budget optimization: Ensures total cost does not exceed the allocated budget while maximizing return or minimizing risk.
- Constraint satisfaction: Enforces limits on group exposure, sector weights, turnover, and other portfolio-level restrictions.
- Universe grouping strategies: Segments the asset universe by categories (e.g., brand, category, region) to manage diversification and concentration.
- Portfolio evaluation metrics: Measures cost, revenue, risk-adjusted return, turnover, and constraint violations.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

## Architecture Overview
The portfolio construction pipeline integrates filtering, grouping, ranking, and scoring to produce optimized portfolios. The API receives requests, delegates to the portfolio engine, and returns structured results.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant CoreF as "filtering.py"
participant CoreG as "grouping.py"
participant CoreR as "ranking.py"
participant CoreS as "brand_scoring.py"
Client->>API : "POST /portfolios/build"
API->>Engine : "build_portfolios(request)"
Engine->>CoreF : "apply_filters(universe, filters)"
CoreF-->>Engine : "filtered universe"
Engine->>CoreG : "group_universe(filtered)"
CoreG-->>Engine : "groups"
Engine->>CoreR : "rank_groups(groups)"
CoreR-->>Engine : "ranked groups"
Engine->>CoreS : "score_brands(ranked)"
CoreS-->>Engine : "scores"
Engine-->>API : "portfolio result"
API-->>Client : "portfolio response"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

## Detailed Component Analysis

### Greedy Selection Algorithm
Greedy selection constructs a portfolio by iteratively choosing the highest-value asset that fits within remaining budget and constraints. The process:
- Initialize empty portfolio and remaining budget
- Compute candidate set from filtered and grouped universe
- Select the next asset that maximizes value per unit cost or minimizes risk per unit cost
- Deduct selected asset cost from budget and update constraints
- Repeat until budget exhausted or no feasible candidates remain

```mermaid
flowchart TD
Start(["Start"]) --> Init["Initialize portfolio and remaining budget"]
Init --> Candidates["Compute candidate set from filtered universe"]
Candidates --> HasCandidates{"Any candidates left?"}
HasCandidates --> |No| Done(["Done"])
HasCandidates --> |Yes| Score["Score candidates (value/risk per unit cost)"]
Score --> Feasible{"Feasible under constraints?"}
Feasible --> |No| NextIter["Skip and continue iteration"]
Feasible --> |Yes| Select["Select best candidate"]
Select --> Update["Deduct cost and update constraints"]
Update --> Candidates
NextIter --> Candidates
Done --> End(["End"])
```

Practical considerations:
- Candidate scoring can incorporate revenue estimates, risk metrics, and turnover impact.
- Constraints include budget, group exposure caps, sector weight limits, and turnover thresholds.
- Early stopping conditions prevent infinite loops when constraints are overly restrictive.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

### Budget Optimization
Budget optimization ensures the portfolio adheres to a fixed budget while optimizing an objective function (e.g., total revenue, risk-adjusted return). The formulation:
- Minimize sum of costs subject to:
  - Total cost <= budget
  - Group exposure constraints
  - Sector weight limits
  - Turnover bounds
- Alternatively, maximize total revenue subject to cost and constraint limits.

Implementation tips:
- Use a residual-capacity model where remaining budget decreases after each selection.
- Track cumulative group exposures and sector weights to enforce caps.
- Apply penalty terms for turnover to discourage excessive rebalancing.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)

### Constraint Satisfaction Mechanisms
Constraints are enforced during selection to maintain diversification and risk control:
- Group exposure caps: Limit total exposure per group (e.g., brand or category).
- Sector weight limits: Cap exposure by sector classification.
- Turnover constraints: Restrict number or value of assets changed relative to benchmark.
- Minimum/maximum position sizes: Prevent very small or oversized positions.

Validation and violation reporting:
- Track constraint violations per iteration.
- Return detailed diagnostics for tuning and debugging.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Universe Grouping Strategies
Grouping segments the asset universe to manage concentration and diversification:
- Brand-level grouping: Consolidates SKUs by brand to limit brand-specific risk.
- Category-level grouping: Aggregates products by product category.
- Region/country grouping: Controls geographic exposure.
- Dynamic buckets: Creates bins based on price, rating, or velocity.

Grouping impacts:
- Reduces dimensionality for optimization.
- Enables targeted exposure controls per group.
- Improves interpretability and regulatory compliance.

**Section sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [PCM_FILTER_SPECIFICATION_v2.md](file://pcmEngine/PCM_FILTER_SPECIFICATION_v2.md)

### Portfolio Evaluation Metrics
Key metrics computed for each portfolio:
- Cost: Sum of selected asset costs.
- Revenue: Sum of estimated revenues from selected assets.
- Risk: Aggregate risk metric (e.g., variance, Value-at-Risk, or volatility proxy).
- Turnover: Number/value of assets added/removed vs. benchmark.
- Constraint violations: Count and severity of violated caps or limits.

These metrics inform trade-offs between return, risk, and feasibility.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### Mathematical Formulations

#### Cost Calculation
Minimize total cost:
$$
\min \sum_{i \in P} c_i
$$
Subject to:
- $ \sum_{i \in P} c_i \leq B $, budget constraint
- Group exposure constraints: $ \sum_{i \in g} c_i \leq B_g $ for each group $ g $
- Sector weight limits: $ w_s^P \leq W_s^{max} $ for each sector $ s $

Where:
- $ P $: set of selected assets
- $ c_i $: cost of asset $ i $
- $ B $: total budget
- $ B_g $: group budget cap
- $ w_s^P $: proportion of sector $ s $ in portfolio $ P $
- $ W_s^{max} $: maximum allowed weight for sector $ s $

#### Revenue Estimation
Maximize total revenue:
$$
\max \sum_{i \in P} r_i
$$
Subject to:
- $ \sum_{i \in P} c_i \leq B $
- Group and sector constraints as above

Where:
- $ r_i $: estimated revenue for asset $ i $

#### Risk Assessment
Aggregate risk measure (example: variance proxy):
$$
\text{Risk}(P) = \sum_{i,j \in P} w_i w_j \sigma_{ij}
$$
Where:
- $ w_i $: weight of asset $ i $ in portfolio $ P $
- $ \sigma_{ij} $: covariance between assets $ i $ and $ j $

Alternative risk measures:
- Conditional Value-at-Risk (CVaR)
- Volatility proxy using factor loadings
- Scenario-based risk under stress periods

Tuning risk aversion:
- Introduce a penalty term: $ \lambda \cdot \text{Risk}(P) $ in the objective.

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### build_portfolios Workflow
The build_portfolios function orchestrates the end-to-end pipeline:
- Parse request parameters (filters, grouping strategy, budget, constraints)
- Apply filtering to reduce the universe
- Group the filtered universe
- Rank groups and assets within groups
- Score brands and compute value/risk metrics
- Run greedy selection respecting budget and constraints
- Evaluate portfolio metrics and return results

```mermaid
sequenceDiagram
participant API as "routes_portfolios.py"
participant PE as "portfolio_engine.py"
participant F as "filtering.py"
participant G as "grouping.py"
participant R as "ranking.py"
participant S as "brand_scoring.py"
API->>PE : "build_portfolios(params)"
PE->>F : "universe = apply_filters(universe, filters)"
PE->>G : "groups = group_universe(universe)"
PE->>R : "ranked = rank_groups(groups)"
PE->>S : "scores = score_brands(ranked)"
PE->>PE : "greedy_selection(scorable, budget, constraints)"
PE-->>API : "portfolio_metrics + composition"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

### Parameter Tuning and Constraint Configuration
Practical guidance:
- Budget allocation: Start with a conservative budget cap and gradually increase to assess capacity utilization.
- Group caps: Set per-group exposure caps based on historical diversification targets; monitor turnover and violations.
- Sector weights: Align sector caps with strategic mandates; adjust dynamically for market shifts.
- Turnover limits: Use turnover thresholds to balance performance and transaction costs.
- Scoring weights: Calibrate revenue vs. risk weights to achieve desired risk-return profile.

Validation:
- Use test suites to assert expected outcomes for constrained scenarios.
- Compare portfolios across parameter sweeps to identify robust configurations.

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Real-World Implementation Considerations
- Data quality: Robust filtering and type coercion improve downstream grouping and ranking accuracy.
- Scalability: Precompute group rankings and scores to accelerate greedy selection.
- Latency: Cache frequently accessed universes and precomputed scores.
- Compliance: Enforce hard constraints first, then optimize soft objectives.
- Monitoring: Track constraint violation rates and turnover to detect configuration drift.

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

## Dependency Analysis
The portfolio engine depends on core modules for data preparation and on schemas for request/response contracts.

```mermaid
graph LR
API["routes_portfolios.py"] --> PE["portfolio_engine.py"]
PE --> F["filtering.py"]
PE --> G["grouping.py"]
PE --> RK["ranking.py"]
PE --> BS["brand_scoring.py"]
PE --> SCH_P["portfolio.py"]
PE --> SCH_REQ["requests.py"]
PE --> SCH_E["enums.py"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Performance Considerations
- Complexity: Greedy selection is O(N log N) for sorting plus iterative selection; worst-case linear scans per iteration depending on constraints.
- Optimization opportunities:
  - Index group memberships and scores for fast lookup.
  - Maintain sorted lists of candidates by score to avoid repeated recomputation.
  - Use incremental updates for group exposure and turnover.
  - Parallelize scoring across groups where appropriate.
- Memory: Cache intermediate results (group rankings, scores) to minimize recomputation.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No feasible solution: Relax budget or group caps; verify filters do not eliminate viable candidates.
- Excessive turnover: Increase turnover threshold or adjust benchmark; review scoring weights.
- Violated constraints: Inspect group caps and sector weights; validate input enums and numeric ranges.
- Slow performance: Profile greedy selection; optimize candidate scoring and constraint checks.

Validation via tests:
- Use API tests to assert successful builds and error responses for invalid inputs.

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Conclusion
The portfolio construction engine combines filtering, grouping, ranking, and scoring with a greedy selection algorithm to produce efficient portfolios under budget and constraint limits. By tuning parameters and monitoring metrics, practitioners can balance return, risk, and operational constraints effectively.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Endpoint Reference
- Build portfolios: POST /portfolios/build
  - Request body: Filters, grouping strategy, budget, constraints, and scoring parameters
  - Response: Portfolio composition, metrics, and diagnostics

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)