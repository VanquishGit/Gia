// Filter section components and utilities
// 
// This directory contains modular filter section components that can be
// easily composed in the FilterPanel. Each section handles its own
// gating logic based on configuration state.
//
// To add a new filter section:
// 1. Create a new file: `your-section-filters.tsx`
// 2. Export a component that accepts FilterSection and isConfigured props
// 3. Import and use in filter-panel.tsx

export { FilterSectionGate, MetricsSectionGate } from "./filter-section-gate";
export { AllowBlockFiltersSection } from "./allow-block-filters";
