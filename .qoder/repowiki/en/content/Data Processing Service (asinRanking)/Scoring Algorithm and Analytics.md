# Scoring Algorithm and Analytics

<cite>
**Referenced Files in This Document**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [README.md](file://pcmEngine/README.md)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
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
This document describes the multi-factor scoring system for ASIN ranking with six factors: Brand Quality, Consistency, Revenue Potential, Accessibility, Breadth, and Risk Profile. It explains the scoring methodology, weight configuration, Bayesian shrinkage implementation, statistical analysis techniques, and operational controls. It also covers customization options, threshold settings, and analytical insights generation, grounded in the repository’s Python modules and test suites.

## Project Structure
The scoring system spans two primary areas:
- asinRanking: Python package implementing ASIN scoring, analytics, ingestion, configuration, and export.
- pcmEngine: Python package implementing brand scoring and ranking logic used by downstream consumers.

Key modules:
- asinRanking/src/asin_ranking/scoring.py: Core scoring engine for the six-factor model.
- asinRanking/src/asin_ranking/analytics.py: Statistical summaries and performance metrics.
- pcmEngine/src/pcm_engine/core/brand_scoring.py: Brand quality scoring used by the ASIN pipeline.
- pcmEngine/src/pcm_engine/core/ranking.py: Ranking orchestration and aggregation logic.
- asinRanking/src/asin_ranking/config.py: Weight and threshold configuration.
- asinRanking/src/asin_ranking/helpers.py: Utility functions for normalization and scaling.
- asinRanking/src/asin_ranking/db.py: Data persistence and retrieval.
- asinRanking/src/asin_ranking/export.py: Export utilities for scoring outputs.
- asinRanking/src/asin_ranking/ingest.py: Data ingestion and preprocessing.
- pcmEngine/tests/test_phase5_brand_scoring.py and test_phase5_ranking.py: Behavioral tests validating brand scoring and ranking.

```mermaid
graph TB
subgraph "ASIN Ranking Package"
SR["scoring.py"]
AN["analytics.py"]
CF["config.py"]
HP["helpers.py"]
DB["db.py"]
EX["export.py"]
IG["ingest.py"]
end
subgraph "PCM Engine Package"
BS["brand_scoring.py"]
RK["ranking.py"]
end
BS --> SR
CF --> SR
HP --> SR
DB --> SR
SR --> AN
SR --> EX
SR --> IG
RK --> SR
```

**Diagram sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Core Components
- Six-factor scoring engine: Computes normalized scores per factor, applies weights, and derives composite rankings.
- Brand quality scoring: Provides brand-level signals consumed by ASIN scoring.
- Analytics module: Aggregates statistics, percentiles, and performance diagnostics.
- Configuration: Centralizes weights, thresholds, and normalization parameters.
- Helpers: Implements scaling, normalization, and safe aggregation utilities.
- Persistence and export: Stores computed scores and exports standardized outputs.
- Ingestion: Prepares raw inputs for scoring.

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)

## Architecture Overview
The ASIN scoring pipeline integrates PCM Engine brand scoring with asinRanking’s six-factor model. Inputs are ingested, normalized, and scored per factor. Weights and thresholds from configuration drive the composite score. Analytics produce summary statistics and diagnostics. Outputs are persisted and exported.

```mermaid
sequenceDiagram
participant Ingest as "Ingest"
participant Brand as "Brand Scoring"
participant Score as "Six-Factor Scoring"
participant Analytic as "Analytics"
participant Persist as "Persistence"
participant Export as "Export"
Ingest->>Brand : "Normalized brand features"
Brand-->>Score : "Brand Quality signal"
Ingest->>Score : "Consistency, Revenue Potential,<br/>Accessibility, Breadth, Risk Profile"
Score->>Score : "Apply weights and Bayesian shrinkage"
Score->>Analytic : "Per-factor contributions and diagnostics"
Score->>Persist : "Store ASIN scores"
Persist->>Export : "Export standardized results"
Export-->>Export : "Final ranked ASINs"
```

**Diagram sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)

## Detailed Component Analysis

### Six-Factor ASIN Scoring Engine
The engine computes per-factor scores, normalizes them, applies weights, and produces a composite score with Bayesian shrinkage toward global means. It supports configurable thresholds and percentile-based categorization.

Key responsibilities:
- Factor normalization and scaling via helper utilities.
- Weighted aggregation with configurable factor weights.
- Bayesian shrinkage to stabilize estimates for low-volume or sparse data.
- Contribution calculation per factor to the composite score.
- Threshold-based classification and percentile ranking.

```mermaid
flowchart TD
Start(["Start Scoring"]) --> LoadCfg["Load Weights and Thresholds"]
LoadCfg --> Normalize["Normalize Factors<br/>and Apply Scaling"]
Normalize --> Weights["Multiply by Factor Weights"]
Weights --> Shrink["Bayesian Shrinkage<br/>to Global Means"]
Shrink --> Contributions["Compute Factor Contributions"]
Contributions --> Thresholds["Apply Thresholds<br/>and Percentile Categorization"]
Thresholds --> Output(["Return Scores and Diagnostics"])
```

**Diagram sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

### Brand Quality Scoring (PCM Engine)
Brand scoring provides a foundational quality signal used by ASIN scoring. It encapsulates brand-level signals derived from product and sales data.

Responsibilities:
- Aggregate brand-level metrics.
- Produce normalized brand quality scores.
- Integrate with ASIN scoring pipeline.

```mermaid
sequenceDiagram
participant PCM as "PCM Engine"
participant Brand as "Brand Scoring"
participant ASIN as "ASIN Scoring"
PCM->>Brand : "Brand features"
Brand-->>ASIN : "Brand Quality score"
ASIN->>ASIN : "Combine with other factors"
```

**Diagram sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

### Analytics and Performance Metrics
The analytics module generates descriptive statistics, percentiles, and diagnostics for factor distributions and model performance. It supports insights generation for interpretability and monitoring.

Responsibilities:
- Compute distributional summaries (percentiles, quartiles).
- Track contribution distributions per factor.
- Provide diagnostics for score stability and skew.

```mermaid
flowchart TD
AStart(["Compute Analytics"]) --> Dist["Factor Distributions"]
Dist --> Contrib["Contribution Analysis"]
Contrib --> Diagnostics["Stability and Skew Metrics"]
Diagnostics --> Insights(["Insights Report"])
```

**Diagram sources**
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)

**Section sources**
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)

### Configuration, Thresholds, and Customization
Weights and thresholds are centralized for easy customization and deployment control. The configuration module defines:
- Factor weights for weighted aggregation.
- Thresholds for classification and percentile bins.
- Normalization parameters for scaling.

Customization options:
- Adjust factor weights to reflect business priorities.
- Modify thresholds to change classification boundaries.
- Tune normalization parameters for robustness.

**Section sources**
- [config.py](file://asinRanking/src/asin_ranking/config.py)

### Data Ingestion and Persistence
Ingestion prepares raw inputs for scoring, while persistence stores computed scores for later export and reporting.

Responsibilities:
- Preprocess and validate inputs.
- Persist scores and intermediate results.
- Export standardized outputs for downstream systems.

**Section sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)

### Ranking Orchestration
Ranking orchestrates aggregation and ordering of ASIN scores, ensuring consistent and reproducible results across datasets.

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Dependency Analysis
The scoring system exhibits layered dependencies:
- PCM Engine brand scoring feeds into ASIN scoring.
- Configuration drives scoring behavior.
- Helpers provide shared normalization utilities.
- Analytics consumes scoring outputs for diagnostics.
- Persistence and export integrate with external systems.

```mermaid
graph LR
Config["config.py"] --> Scoring["scoring.py"]
Helpers["helpers.py"] --> Scoring
Brand["brand_scoring.py"] --> Scoring
Scoring --> Analytics["analytics.py"]
Scoring --> DB["db.py"]
Scoring --> Export["export.py"]
Ingest["ingest.py"] --> Scoring
Ranking["ranking.py"] --> Scoring
```

**Diagram sources**
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Performance Considerations
- Normalization and scaling: Ensure bounded factor ranges to prevent dominance by high-variance features.
- Bayesian shrinkage: Stabilizes estimates for low-volume ASINs by pulling scores toward global means, reducing noise.
- Weight tuning: Prioritize factors aligned with business outcomes; monitor contribution distributions to detect imbalances.
- Threshold sensitivity: Adjust thresholds to balance precision/recall-like outcomes; validate with historical data.
- Export batching: Stream large exports to avoid memory pressure during persistence and export.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Factor score anomalies: Verify normalization parameters and handle missing or extreme values.
- Weight drift: Re-calibrate weights periodically using recent performance data.
- Export failures: Confirm database connectivity and disk space; validate export schema compatibility.
- Test discrepancies: Align test expectations with current configuration and scoring logic.

Validation references:
- Brand scoring correctness validated by PCM Engine tests.
- Ranking behavior validated by PCM Engine tests.

**Section sources**
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

## Conclusion
The six-factor ASIN scoring system combines PCM Engine brand signals with robust normalization, weighted aggregation, Bayesian shrinkage, and configurable thresholds. Analytics and persistence enable actionable insights and reliable operations. The modular design supports customization and continuous improvement aligned with business goals.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Factor Definitions and Methodology
- Brand Quality: Derived from PCM Engine brand scoring; serves as a quality anchor.
- Consistency: Measures temporal stability of performance metrics.
- Revenue Potential: Estimates monetization capacity based on traffic and conversion signals.
- Accessibility: Captures ease of acquisition and distribution coverage.
- Breadth: Reflects product category and SKU diversity.
- Risk Profile: Quantifies exposure to volatility, returns, and compliance risks.

Weight configuration and thresholds are adjustable to reflect evolving business priorities.

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)

### Example Scoring Calculation Outline
- Normalize each factor to a common scale.
- Multiply by factor weights.
- Apply Bayesian shrinkage toward global means.
- Sum weighted scores to compute composite rank.
- Classify and percentile rank using configured thresholds.

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)

### Operational Controls and CLI Reference
- CLI commands and usage are documented for ingestion, scoring, and export operations.
- Use CLI reference to validate command syntax and options.

**Section sources**
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)